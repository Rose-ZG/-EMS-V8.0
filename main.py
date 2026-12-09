import logging
import os
import platform
import subprocess
import sys
import threading
import time
from queue import Empty, SimpleQueue

import cv2
import numpy as np
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QFileDialog, QMainWindow

from modules._resource import ensure_runtime_dirs, resource_path
from modules.ai_engine import VideoWorker
from modules.email_notifier import EmailNotifier
from modules.hardware_ctrl import HardwareManager
from modules.logger import Logger
from ui.dashboard import MainDashboard
from ui.setup_dialog import SetupDialog

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*_args, **_kwargs):
        return False


if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

os.environ["OPENCV_LOG_LEVEL"] = "FATAL"
os.environ["OPENCV_FFMPEG_LOGLEVEL"] = "-8"
os.environ["OPENCV_VIDEOIO_DEBUG"] = "0"

np.set_printoptions(suppress=True)

for logger_name in ("ultralytics", "faster_whisper", "PIL", "matplotlib"):
    logging.getLogger(logger_name).setLevel(logging.ERROR)

load_dotenv(resource_path(".env"))


class Controller(QMainWindow):
    def __init__(self):
        super().__init__()
        self.os_type = platform.system()
        self.available_cams = []
        self.contacts = []
        self.is_fall_ongoing = False
        self.fall_start_time = None

        self.setWindowTitle("EMS 居家守护")
        self.resize(1200, 730)
        self.setMinimumSize(900, 560)
        self._apply_window_icon()

        self.ui = MainDashboard()
        self.setCentralWidget(self.ui)

        self.log = Logger()
        self.log.signal.message.connect(self.ui.append_log_html)
        self.log.capture_stdout()

        self.hw = HardwareManager()
        self.worker = VideoWorker(debug=False)
        self.worker.cameras_found.connect(self.update_camera_list, Qt.QueuedConnection)
        self.worker.emergency_call_signal.connect(self.process_emergency_alert, Qt.QueuedConnection)
        self.worker.pre_alarm_signal.connect(self.trigger_local_alarm, Qt.QueuedConnection)
        self.worker.cancel_alarm_signal.connect(self.reset_system, Qt.QueuedConnection)

        self._bind_ui()
        self._setup_email_contacts()

        self.sync_params()
        self.last_frame_time = 0.0
        self.alert_state = None
        self.email_results = SimpleQueue()
        self.email_batches = {}
        self.camera_scan_complete = False
        self.preview_timer = QTimer(self)
        self.preview_timer.setInterval(66)
        self.preview_timer.timeout.connect(self.update_preview)
        self.preview_timer.start()
        self.worker.start()
        for issue in SetupDialog.missing_items():
            if issue != "No setup issues detected.":
                self.log.warn(issue)
        self.log.info("EMS controller started.")

    def _apply_window_icon(self):
        for candidate in ("assets/ems-logo.ico", "assets/ems-logo.png"):
            icon_path = resource_path(candidate)
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
                return

    def _bind_ui(self):
        self.ui.ref_btn.clicked.connect(self.refresh_cameras)
        self.ui.import_video_btn.clicked.connect(self.import_test_video)
        self.ui.cam_selector.currentIndexChanged.connect(self.change_camera)
        self.ui.t_slider.valueChanged.connect(self.sync_params)
        self.ui.c_slider.valueChanged.connect(self.sync_params)
        self.ui.reset_btn.clicked.connect(self.reset_system)
        self.ui.snap_btn.clicked.connect(lambda: self.save_snapshot("MANUAL"))
        self.ui.open_btn.clicked.connect(self.open_folder)
        self.ui.call_btn.clicked.connect(self.call_for_help)
        self.ui.save_phone_btn.clicked.connect(self.save_phone_number)
        self.ui.test_email_btn.clicked.connect(self.send_test_email)

    def _setup_email_contacts(self):
        self.smtp_config = {
            "server": os.environ.get("SMTP_SERVER", "smtp.qq.com"),
            "port": os.environ.get("SMTP_PORT", "465"),
            "user": os.environ.get("SMTP_USER", ""),
            "password": os.environ.get("SMTP_PASSWORD", ""),
        }
        self.email_notifier = EmailNotifier(self.smtp_config)

        raw_emails = os.environ.get("DEFAULT_ALERT_EMAIL", "") or self.smtp_config.get("user", "")
        self._replace_contacts_from_text(raw_emails)
        if self.contacts:
            self.ui.phone_edit.setText(", ".join(contact["email"] for contact in self.contacts))

    def _replace_contacts_from_text(self, email_text: str):
        self.contacts = []
        email_list = [item.strip() for item in email_text.split(",") if item.strip()]
        for index, email in enumerate(email_list, start=1):
            name = f"Emergency Contact {index}" if len(email_list) > 1 else "Emergency Contact"
            self.contacts.append({"name": name, "email": email, "phone": "", "enabled": True})

    def sync_params(self):
        slider_val = self.ui.t_slider.value()
        self.worker.threshold = 2.0 - (slider_val / 100.0)
        self.worker.angle_threshold = 95 - slider_val
        self.worker.conf_val = self.ui.c_slider.value() / 100.0

    def update_preview(self):
        self.update_email_results()
        frame = self.worker.latest_frame
        now = time.monotonic()
        self.ui.call_btn.setEnabled(self.worker.assistant is not None and not self.worker.is_interacting)
        if frame and now - frame[3] < 3:
            image, is_fall, fps, timestamp, is_test = frame
            if timestamp != self.last_frame_time:
                self.last_frame_time = timestamp
                self.ui.video_label.setPixmap(QPixmap.fromImage(image))
                self.ui.fps_label.setText(f"帧率 {fps:.0f}")
                self.ui.source_label.setText("本地测试视频" if is_test else "摄像头画面")
                self.ui.snap_btn.setEnabled(True)
            if not self.alert_state:
                if not self.worker.model:
                    self.ui.set_status("仅预览 · 检测不可用", "warn")
                elif is_fall:
                    self.ui.set_status("疑似跌倒", "warn")
                else:
                    self.ui.set_status("监护中", "ok")
        elif self.camera_scan_complete:
            if self.ui.snap_btn.isEnabled() or self.ui.video_label.text() != "等待视频信号":
                self.ui.video_label.setText("等待视频信号")
                self.ui.fps_label.setText("帧率 —")
                self.ui.source_label.setText("请在设备与设置中检查视频源")
                self.ui.snap_btn.setEnabled(False)
            if not self.alert_state:
                self.ui.set_status("暂无视频信号", "idle")

    def process_emergency_alert(self, frame):
        if self.alert_state == "alarm":
            return
        self.worker.is_alarming = True
        self.alert_state = "alarm"
        self.ui.set_status("已确认险情", "alarm")
        self.log.alert("Voice confirmation marked this event as an emergency.")
        self.send_alert_email(frame)

    def trigger_local_alarm(self):
        if self.alert_state == "alarm":
            return
        self.alert_state = "confirming"
        self.ui.set_status("疑似跌倒 · 正在确认", "warn")
        self.hw.alert_with_voice(active=True)
        self.log.alert("Visual fall detection triggered local alarm.")

    def call_for_help(self):
        if self.worker.is_interacting or self.worker.assistant is None:
            return
        self.log.info("Manual help check started.")
        self.worker.assistant.speak("We detected something unusual. Do you need help?")

    def reset_system(self):
        self.worker.is_alarming = False
        self.is_fall_ongoing = False
        self.fall_start_time = None
        self.worker.fall_history.clear()
        self.alert_state = None
        self.update_preview()
        self.hw.alert_with_voice(active=False)
        self.log.success("System reset complete.")

    def send_alert_email(self, fall_frame):
        self.email_batches.pop("alert", None)
        recipients = (
            contact["email"] for contact in self.contacts
            if contact.get("enabled") and contact.get("email")
        )
        self.start_email_batch("alert", fall_frame, recipients)

    def start_email_batch(self, kind, frame, recipients):
        contacts = tuple(dict.fromkeys(recipients))
        test_email = kind == "test"
        widget = self.ui.test_email_results if test_email else self.ui.notification_results
        widget.show()
        if not contacts:
            widget.setPlainText("未发送：未配置收件人。")
            self.log.warn("No email recipients are configured.")
            return

        notifier = self.email_notifier
        if notifier.configuration_error:
            widget.setPlainText(f"未发送：{notifier.configuration_error}")
            self.log.warn(notifier.configuration_error)
            return

        statuses = dict.fromkeys(contacts, "等待发送")
        self.email_batches[kind] = statuses
        self.show_email_results(kind, statuses)
        if test_email:
            self.ui.test_email_btn.setEnabled(False)

        results = self.email_results
        logger = self.log
        occurred_at = time.strftime("%Y-%m-%d %H:%M:%S")

        def send():
            for email in contacts:
                results.put((kind, statuses, email, "发送中"))
                try:
                    accepted = notifier.send_fall_alert(
                        email, frame, location="EMS device", test=test_email, occurred_at=occurred_at
                    )
                except Exception as exc:
                    logger.error(f"Email send failed for {email}: {exc}")
                    accepted = False
                results.put((kind, statuses, email, "邮件服务器已接收" if accepted else "发送失败"))

        try:
            threading.Thread(target=send, name=f"ems-email-{kind}", daemon=True).start()
        except RuntimeError as exc:
            logger.error(f"Could not start email worker: {exc}")
            for email in contacts:
                results.put((kind, statuses, email, "发送失败"))

    def update_email_results(self):
        while True:
            try:
                kind, statuses, email, result = self.email_results.get_nowait()
            except Empty:
                return
            if self.email_batches.get(kind) is statuses:
                statuses[email] = result
                self.show_email_results(kind, statuses)
                if all(
                    status not in {"等待发送", "发送中"} for status in statuses.values()
                ):
                    del self.email_batches[kind]
                    if kind == "test":
                        self.ui.test_email_btn.setEnabled(True)

    def show_email_results(self, kind, statuses):
        widget = self.ui.notification_results if kind == "alert" else self.ui.test_email_results
        widget.setPlainText("\n".join(f"{email}  ·  {status}" for email, status in statuses.items()))

    def save_phone_number(self):
        email_text = self.ui.phone_edit.text().strip()
        if email_text and "@" in email_text:
            self._replace_contacts_from_text(email_text)
            self.ui.contact_feedback.setText("联系人邮箱已更新。")
            self.ui.contact_feedback.show()
            self.log.success("Emergency contact email updated.")
        else:
            self.ui.contact_feedback.setText("请输入有效的联系人邮箱。")
            self.ui.contact_feedback.show()
            self.log.error("Please enter at least one valid email address.")

    def send_test_email(self):
        if "test" in self.email_batches:
            return
        recipients = (item.strip() for item in self.ui.phone_edit.text().split(","))

        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, "EMS Test Email", (120, 240), cv2.FONT_HERSHEY_SIMPLEX,
                    1.2, (255, 255, 255), 3)
        self.start_email_batch("test", frame, (email for email in recipients if email))

    def refresh_cameras(self):
        self.ui.ref_btn.setEnabled(False)
        self.worker.scan_requested = True

    def update_camera_list(self, available, selected):
        selector = self.ui.cam_selector
        selector.blockSignals(True)
        selector.clear()
        self.available_cams = available
        self.camera_scan_complete = True
        selector.setPlaceholderText("选择摄像头" if available else "未发现摄像头")
        selector.addItems([f"摄像头 {index + 1}" for index in available])
        selector.setCurrentIndex(available.index(selected) if selected in available else -1)
        selector.blockSignals(False)
        self.ui.ref_btn.setEnabled(True)

    def change_camera(self, index):
        if 0 <= index < len(self.available_cams):
            self.worker.request_camera_switch(self.available_cams[index])

    def import_test_video(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择测试视频",
            "",
            "Video Files (*.mp4 *.avi *.mov *.mkv *.flv *.wmv)",
        )
        if file_path:
            self.ui.cam_selector.setCurrentIndex(-1)
            self.worker.request_video_file(file_path)
            self.ui.navigation.button(0).click()
            self.log.info(f"Switched to local video: {os.path.basename(file_path)}")

    def save_snapshot(self, prefix):
        folder = resource_path("records")
        os.makedirs(folder, exist_ok=True)
        file_path = os.path.join(folder, f"{prefix}_{time.strftime('%H%M%S')}.jpg")
        if not self.ui.video_label.pixmap().isNull():
            self.ui.video_label.pixmap().save(file_path)
            self.log.info(f"Snapshot saved: {os.path.basename(file_path)}")

    def open_folder(self):
        folder = resource_path("records")
        os.makedirs(folder, exist_ok=True)
        if self.os_type == "Windows":
            os.startfile(folder)
        elif self.os_type == "Darwin":
            subprocess.run(["open", folder], check=False)
        else:
            subprocess.run(["xdg-open", folder], check=False)

    def closeEvent(self, event):
        self.preview_timer.stop()
        self.worker.stop()
        self.hw.close()
        event.accept()


if __name__ == "__main__":
    ensure_runtime_dirs("records", "temp", "models")
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = Controller()
    window.show()
    sys.exit(app.exec())
