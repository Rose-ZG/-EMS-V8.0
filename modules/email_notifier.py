import smtplib
import time
import cv2
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.header import Header
from html import escape

from modules.logger import Logger


def _elog(fn):
    log = Logger.instance()
    if log:
        fn(log)


class EmailNotifier:
    def __init__(self, smtp_config):
        self.config = dict(smtp_config)
        try:
            port = int(self.config.get("port"))
        except (TypeError, ValueError):
            port = 0
        self.config["port"] = port
        self.configuration_error = None
        if not 1 <= port <= 65535:
            self.configuration_error = "SMTP 端口无效，请检查邮件配置。"
        elif not all((self.config.get(key) or "").strip() for key in ("server", "user", "password")):
            self.configuration_error = "SMTP 配置不完整，请检查服务器、账号和授权码。"

    def send_fall_alert(
        self, receiver_email, frame, location="客厅", *, test=False, occurred_at=None
    ):
        """向单个联系人发送告警或测试邮件，返回 SMTP 接收结果。"""
        if not receiver_email or self.configuration_error:
            return False

        msg = MIMEMultipart()
        occurred_at = occurred_at or time.strftime('%Y-%m-%d %H:%M:%S')
        subject = "【EMS 测试邮件】邮件通知检查" if test else "【紧急警报】检测到跌倒或求助"
        msg['Subject'] = Header(f"{subject} - {occurred_at}", 'utf-8')
        msg['From'] = f"ElderMonitorSystem <{self.config['user']}>"
        msg['To'] = receiver_email

        image = None
        try:
            encoded, buffer = cv2.imencode('.jpg', frame)
            if encoded:
                image = MIMEImage(buffer.tobytes(), _subtype="jpeg")
                image.add_header('Content-ID', '<ems_image>')
                filename = "ems-test.jpg" if test else "fall.jpg"
                image.add_header('Content-Disposition', 'attachment', filename=filename)
        except cv2.error as exc:
            _elog(lambda log: log.error(f"邮件图片处理失败: {exc}"))

        if test:
            body = f"<p>这是一封 EMS 通知测试邮件，无需采取行动。</p><p>测试时间：{occurred_at}</p>"
        else:
            body = (
                "<h2>检测到跌倒或求助，请尽快核实现场情况。</h2>"
                f"<p>告警时间：{occurred_at}</p><p>设备位置：{escape(location)}</p>"
            )
        if image is not None:
            description = "测试图片" if test else "现场抓拍"
            body += f'<img src="cid:ems_image" alt="{description}" style="max-width: 600px;">'
        msg.attach(MIMEText(body, 'html', 'utf-8'))
        if image is not None:
            msg.attach(image)

        server = None
        try:
            server = smtplib.SMTP_SSL(self.config["server"], self.config["port"], timeout=15)
            server.login(self.config["user"], self.config["password"])
            refused = server.sendmail(self.config["user"], [receiver_email], msg.as_string())
            if refused:
                raise smtplib.SMTPRecipientsRefused(refused)
        except (OSError, smtplib.SMTPException) as exc:
            _elog(lambda log: log.error(f"邮件发送失败 ({receiver_email}): {exc}"))
            return False
        finally:
            if server is not None:
                try:
                    server.close()
                except OSError as exc:
                    _elog(lambda log: log.warn(f"关闭 SMTP 连接失败: {exc}"))

        _elog(lambda log: log.success(f"邮件服务器已接收发往 {receiver_email} 的邮件"))
        return True
