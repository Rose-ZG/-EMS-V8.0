import os
import threading
import time
import unittest
from email import policy
from email.parser import Parser
from unittest.mock import Mock, patch

import numpy as np
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

import main
from modules.email_notifier import EmailNotifier


SMTP_ENV = {
    "SMTP_SERVER": "smtp.example.com",
    "SMTP_PORT": "465",
    "SMTP_USER": "ems@example.com",
    "SMTP_PASSWORD": "test-only",
    "DEFAULT_ALERT_EMAIL": "saved@example.com",
}
FRAME = np.zeros((8, 8, 3), dtype=np.uint8)


class EmailNotifierTests(unittest.TestCase):
    def setUp(self):
        self.notifier = EmailNotifier({"server": "smtp.example.com", "port": 465,
                                       "user": "ems@example.com", "password": "test-only"})

    @patch("modules.email_notifier.smtplib.SMTP_SSL")
    def test_test_and_alert_messages_are_distinguishable(self, smtp):
        smtp.return_value.sendmail.return_value = {}
        occurred_at = "2026-12-09 09:00:00"
        for test, subject, body in (
            (True, "测试邮件", "无需采取行动"),
            (False, "紧急警报", "请尽快核实现场情况"),
        ):
            with self.subTest(test=test):
                self.assertTrue(self.notifier.send_fall_alert(
                    "carer@example.com", FRAME, test=test, occurred_at=occurred_at
                ))
                message = Parser(policy=policy.default).parsestr(
                    smtp.return_value.sendmail.call_args.args[2]
                )
                self.assertIn(subject, message["Subject"])
                self.assertIn(occurred_at, message["Subject"])
                self.assertIn(body, message.get_body().get_content())
                self.assertTrue(any(part.get_content_type() == "image/jpeg" for part in message.walk()))

    @patch("modules.email_notifier.smtplib.SMTP_SSL")
    def test_smtp_refusal_fails_but_close_error_preserves_acceptance(self, smtp):
        server = smtp.return_value
        server.sendmail.return_value = {"carer@example.com": (550, b"Mailbox unavailable")}
        self.assertFalse(self.notifier.send_fall_alert("carer@example.com", FRAME))
        server.close.assert_called_once_with()
        server.sendmail.return_value = {}
        server.close.side_effect = OSError("Connection reset after acceptance")
        self.assertTrue(self.notifier.send_fall_alert("carer@example.com", FRAME))


class EmailControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication([])

    def make_window(self, **smtp_env):
        preferences = Mock()
        preferences.value.return_value = "day"
        logger = patch.object(main.Logger, "_instance", None)
        logger.start()
        self.addCleanup(logger.stop)
        with (
            patch.dict(os.environ, SMTP_ENV | smtp_env),
            patch.object(main.VideoWorker, "start"),
            patch.object(main.Logger, "capture_stdout"),
            patch.object(main, "HardwareManager"),
            patch("ui.dashboard.QSettings", return_value=preferences),
        ):
            window = main.Controller()
        self.addCleanup(window.close)
        self.addCleanup(window.deleteLater)
        window.resize(900, 560)
        window.show()
        self.app.processEvents()
        return window

    def wait_for(self, condition):
        deadline = time.monotonic() + 3
        while not condition() and time.monotonic() < deadline:
            QTest.qWait(10)
        self.assertTrue(condition(), "Timed out waiting for email status")

    @patch("modules.email_notifier.smtplib.SMTP_SSL")
    def test_alert_stays_confirmed_during_slow_and_partly_failed_smtp(self, smtp):
        window = self.make_window()
        window._replace_contacts_from_text("ok@example.com,bad@example.com,ok@example.com")
        release = threading.Event()
        self.addCleanup(release.set)

        def sendmail(_sender, recipients, _message):
            if recipients == ["ok@example.com"]:
                if not release.wait(3):
                    raise TimeoutError("Test did not release the blocked SMTP call")
                return {}
            raise TimeoutError("SMTP timed out")

        server = smtp.return_value
        server.sendmail.side_effect = sendmail
        window.worker.pre_alarm_signal.emit()
        window.worker.emergency_call_signal.emit(FRAME)
        results = window.ui.notification_results
        self.wait_for(lambda: "发送中" in results.toPlainText())
        window.trigger_local_alarm()
        window.process_emergency_alert(FRAME)
        self.assertEqual(window.ui.status_label.text(), "已确认险情")
        self.assertTrue(window.worker.is_alarming)
        self.assertEqual(window.height(), 560)
        release.set()
        self.wait_for(lambda: "发送失败" in results.toPlainText())
        self.assertIn("ok@example.com  ·  邮件服务器已接收", results.toPlainText())
        self.assertIn("bad@example.com  ·  发送失败", results.toPlainText())
        self.assertEqual(server.sendmail.call_count, 2)
        self.assertEqual(window.ui.status_label.text(), "已确认险情")
        window.camera_scan_complete = True
        window.ui.reset_btn.click()
        self.assertFalse(window.worker.is_alarming)
        self.assertEqual(window.ui.status_label.text(), "暂无视频信号")

    @patch("modules.email_notifier.smtplib.SMTP_SSL")
    def test_old_smtp_result_cannot_replace_new_alert(self, smtp):
        window = self.make_window()
        release = threading.Event()
        old_worker = None
        self.addCleanup(release.set)

        def sendmail(_sender, recipients, _message):
            nonlocal old_worker
            if recipients == ["saved@example.com"]:
                old_worker = threading.current_thread()
                if not release.wait(3):
                    raise TimeoutError("Test did not release the old SMTP call")
            return {}

        smtp.return_value.sendmail.side_effect = sendmail
        window.process_emergency_alert(FRAME)
        self.wait_for(lambda: old_worker is not None)
        window.ui.reset_btn.click()
        window.ui.phone_edit.setText("new@example.com")
        window.ui.save_phone_btn.click()
        window.process_emergency_alert(FRAME)
        results = window.ui.notification_results
        self.wait_for(lambda: "new@example.com  ·  邮件服务器已接收" in results.toPlainText())
        release.set()
        old_worker.join(3)
        self.assertFalse(old_worker.is_alive())
        window.update_email_results()
        self.assertEqual(results.toPlainText(), "new@example.com  ·  邮件服务器已接收")
        self.assertEqual(window.ui.status_label.text(), "已确认险情")

    @patch("modules.email_notifier.smtplib.SMTP_SSL")
    def test_testing_draft_address_preserves_saved_alert_recipient(self, smtp):
        window = self.make_window()
        smtp.return_value.sendmail.return_value = {}
        window.ui.phone_edit.setText("draft@example.com")
        window.send_test_email()
        self.assertFalse(window.ui.test_email_btn.isEnabled())
        self.wait_for(window.ui.test_email_btn.isEnabled)
        self.assertIn("draft@example.com", window.ui.test_email_results.toPlainText())
        window.process_emergency_alert(FRAME)
        self.wait_for(lambda: "邮件服务器已接收" in window.ui.notification_results.toPlainText())
        recipients = [call.args[1] for call in smtp.return_value.sendmail.call_args_list]
        self.assertEqual(recipients, [["draft@example.com"], ["saved@example.com"]])

    @patch("modules.email_notifier.smtplib.SMTP_SSL")
    def test_bad_configuration_and_no_recipients_keep_local_alarm(self, smtp):
        window = self.make_window(SMTP_PORT="not-a-port")
        window.process_emergency_alert(FRAME)
        self.assertIn("SMTP 端口无效", window.ui.notification_results.toPlainText())
        self.assertEqual(window.alert_state, "alarm")
        window.reset_system()
        window.contacts = []
        window.process_emergency_alert(FRAME)
        self.assertIn("未配置收件人", window.ui.notification_results.toPlainText())
        self.assertEqual(window.alert_state, "alarm")
        smtp.assert_not_called()
