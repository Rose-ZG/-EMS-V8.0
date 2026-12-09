import os
import re

from PySide6.QtCore import QPointF, QRectF, QSettings, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QScrollArea, QSizePolicy, QSlider, QStackedWidget,
    QTextEdit, QVBoxLayout, QWidget,
)


from modules._resource import resource_path


STYLE = """
QWidget#dashboard { background: #edf2f1; color: #142d30; }
QWidget { color: #142d30; font-size: 18px; }
QFrame#sidebar { background: #102e32; border-radius: 20px; }
QFrame#card { background: #ffffff; border: 1px solid #d7e3e1; border-radius: 18px; }
QLabel#brand { color: white; font-size: 25px; font-weight: bold; }
QLabel#sidebarCaption { color: #bdd7d3; }
QLabel#heading { font-size: 32px; font-weight: bold; }
QLabel#section { font-size: 22px; font-weight: bold; }
QLabel#muted { color: #344f52; }
QLabel#video { background: #10282d; border-radius: 14px; color: #dfedeb; font-size: 21px; }
QPushButton, QComboBox, QLineEdit {
    background: #f5f8f7; border: 1px solid #bacdca; border-radius: 9px;
    min-height: 44px; padding: 0 13px;
}
QPushButton { font-weight: bold; }
QPushButton:hover { background: #e2efec; }
QPushButton:focus, QComboBox:focus, QLineEdit:focus { border: 2px solid #168173; }
QPushButton:disabled { color: #425b5c; background: #e9efee; }
QPushButton[nav="true"] { color: #e1efed; background: transparent; border-color: transparent; text-align: left; padding: 0 7px; }
QPushButton[nav="true"]:hover, QPushButton[nav="true"]:checked { background: #245356; color: white; }
QPushButton[nav="true"]:focus { border: 2px solid #87d6c4; }
QPushButton#primary { background: #11685a; color: white; min-height: 54px; font-size: 18px; }
QPushButton#primary:hover { background: #0e574c; }
QPushButton#primary:disabled { background: #e9efee; color: #425b5c; }
QPushButton#reset { color: #8b302c; min-height: 54px; font-size: 18px; }
QLabel#status { font-weight: bold; font-size: 22px; padding: 14px; border-radius: 10px; border-left: 5px solid #527071; }
QLabel#source { color: #344f52; background: #e8efef; border-radius: 8px; padding: 8px 12px; }
QScrollArea, QWidget#settingsContent { background: transparent; }
QComboBox QAbstractItemView { background: #ffffff; color: #142d30; selection-background-color: #11685a; selection-color: #fff; }
QComboBox#themePicker { min-width: 120px; }
QLineEdit { selection-background-color: #245356; selection-color: #fff; }
QTextEdit#activityLog { background: #10282d; color: #dfedeb; padding: 12px; }
QFrame#divider { background: #416263; max-height: 1px; }
QLabel#status[tone="idle"] { background: #e8efef; color: #27494c; }
QLabel#status[tone="ok"] { background: #d9f0e7; color: #105346; border-left-color: #168173; }
QLabel#status[tone="warn"] { background: #fff0d2; color: #704409; border-left-color: #9c630d; }
QLabel#status[tone="alarm"] { background: #fbe2df; color: #862b29; border-left-color: #ae423c; }
QTextEdit { background: #f5f8f7; border: 1px solid #d7e3e1; border-radius: 10px; padding: 8px; }
QSlider { min-height: 44px; }
QSlider::groove:horizontal { background: #c4d7d4; height: 6px; border-radius: 3px; }
QSlider::handle:horizontal { background: #11685a; width: 24px; margin: -9px 0; border-radius: 12px; }
QSlider:focus { border: 2px solid #168173; border-radius: 8px; }
"""


THEMES = {
    "day": ("清晨", {}),
    "night": ("夜幕", {
        "#edf2f1": "#101d25", "#142d30": "#eff7f8", "#ffffff": "#1b303b",
        "#d7e3e1": "#45606b", "#102e32": "#142833", "#344f52": "#c2d6db",
        "#f5f8f7": "#253e4a", "#bacdca": "#68818b", "#e2efec": "#315362",
        "#425b5c": "#b8cbd0", "#e9efee": "#253945", "#e8efef": "#294452",
        "#27494c": "#e0eef0", "#d9f0e7": "#174739", "#105346": "#b4f2d9",
        "#fff0d2": "#533a17", "#704409": "#ffe2aa", "#fbe2df": "#542b32",
        "#862b29": "#ffd7d9", "#8b302c": "#ffc6c6", "#168173": "#69cbb3",
        "#c4d7d4": "#67888b",
    }),
    "contrast": ("高对比", {
        "#edf2f1": "#ffffff", "#142d30": "#111111", "#102e32": "#101010",
        "#d7e3e1": "#616161", "#bdd7d3": "#ffffff", "#344f52": "#252525",
        "#bacdca": "#505050", "#f5f8f7": "#ffffff", "#11685a": "#005747",
        "#168173": "#007466", "#c4d7d4": "#767676",
    }),
}


def label(text, name=""):
    widget = QLabel(text)
    widget.setObjectName(name)
    return widget


def card(spacing=12):
    frame = QFrame()
    frame.setObjectName("card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(18, 17, 18, 17)
    layout.setSpacing(spacing)
    return frame, layout


def navigation_icon(page):
    icon = QPixmap(36, 36)
    icon.setDevicePixelRatio(2)
    icon.fill(Qt.GlobalColor.transparent)
    painter = QPainter(icon)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor("#d3eee8"))
    pen.setWidthF(1.4)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    if page == 0:
        painter.drawRoundedRect(QRectF(1.5, 2.5, 15, 11), 2, 2)
        painter.drawLine(QPointF(5.5, 16), QPointF(12.5, 16))
    elif page == 1:
        painter.drawRoundedRect(QRectF(3.5, 1.5, 11, 15), 2, 2)
        for y in (6, 9, 12):
            painter.drawLine(QPointF(6.5, y), QPointF(11.5, y))
    elif page == 2:
        for y, x in ((4, 6), (9, 12), (14, 8)):
            painter.drawLine(QPointF(2, y), QPointF(16, y))
            painter.drawLine(QPointF(x, y - 2), QPointF(x, y + 2))
    else:
        painter.drawRoundedRect(QRectF(2, 3.5, 14, 12.5), 2, 2)
        painter.drawLine(QPointF(5.5, 2), QPointF(5.5, 5))
        painter.drawLine(QPointF(12.5, 2), QPointF(12.5, 5))
        painter.drawLine(QPointF(2, 7.5), QPointF(16, 7.5))
    painter.end()
    return QIcon(icon)


class VideoLabel(QLabel):
    def paintEvent(self, event):
        frame = self.pixmap()
        if frame.isNull():
            super().paintEvent(event)
            return
        painter = QPainter(self)
        painter.fillRect(self.rect(), Qt.GlobalColor.black)
        size = frame.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
        target = self.rect()
        target.setSize(size)
        target.moveCenter(self.rect().center())
        painter.drawPixmap(target, frame)


class MainDashboard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboard")
        self.apply_readable_font()
        self.preferences = QSettings("EMS", "Desktop")
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(18)

        rail = QFrame()
        rail.setObjectName("sidebar")
        rail.setFixedWidth(174)
        nav = QVBoxLayout(rail)
        nav.setContentsMargins(16, 22, 16, 20)
        nav.setSpacing(10)
        brand = QHBoxLayout()
        mark = label("")
        logo = QPixmap(resource_path("assets/ems-logo.png"))
        mark.setPixmap(logo.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio,
                                  Qt.TransformationMode.SmoothTransformation))
        brand.addWidget(mark)
        brand.addWidget(label("EMS", "brand"), 1)
        nav.addLayout(brand)
        nav.addWidget(label("居家守护", "sidebarCaption"))
        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        nav.addSpacing(6)
        nav.addWidget(divider)
        nav.addSpacing(6)
        root.addWidget(rail)

        content = QVBoxLayout()
        content.setContentsMargins(0, 3, 0, 0)
        content.setSpacing(12)
        root.addLayout(content, 1)
        self.title = label("", "heading")
        header = QHBoxLayout()
        header.addWidget(self.title, 1)
        theme_label = label("主题", "muted")
        self.theme_picker = QComboBox()
        self.theme_picker.setObjectName("themePicker")
        self.theme_picker.setAccessibleName("界面主题")
        for key, (title, _) in THEMES.items():
            self.theme_picker.addItem(title, key)
        theme_label.setBuddy(self.theme_picker)
        header.addWidget(theme_label)
        header.addWidget(self.theme_picker)
        content.addLayout(header)
        self.pages = QStackedWidget()
        content.addWidget(self.pages, 1)
        self.navigation = QButtonGroup(self)

        pages = (
            ("监护首页", self.monitor_page()),
            ("事件记录", self.records_page()),
            ("设备与设置", self.settings_page()),
            ("照护计划", self.plans_page()),
        )
        for index, (title, page) in enumerate(pages):
            self.pages.addWidget(page)
            button = QPushButton(navigation_icon(index), title)
            button.setProperty("nav", True)
            button.setCheckable(True)
            self.navigation.addButton(button, index)
            nav.addWidget(button)
        nav.addStretch()
        nav.addWidget(label("画面在本机分析", "sidebarCaption"))
        self.navigation.idClicked.connect(self.pages.setCurrentIndex)
        self.pages.currentChanged.connect(lambda index: self.title.setText(pages[index][0]))
        self.navigation.button(0).setChecked(True)
        self.title.setText(pages[0][0])
        saved_theme = self.preferences.value("theme", "day", type=str)
        self.theme_picker.setCurrentIndex(max(0, self.theme_picker.findData(saved_theme)))
        self.theme_picker.currentIndexChanged.connect(self.apply_theme)
        self.apply_theme()

    def apply_readable_font(self):
        families = ("Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC")
        if os.name == "nt" and not QFontDatabase.hasFamily(families[0]):
            font_dir = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
            QFontDatabase.addApplicationFont(os.path.join(font_dir, "msyh.ttc"))
            QFontDatabase.addApplicationFont(os.path.join(font_dir, "msyhbd.ttc"))
        font = QFont(self.font())
        font.setFamilies([family for family in families if QFontDatabase.hasFamily(family)]
                         + [font.family()])
        self.setFont(font)

    def apply_theme(self, _index=None):
        theme = self.theme_picker.currentData()
        colors = THEMES[theme][1]
        # Replace all palette colors in one pass so replacement values never cascade.
        style = re.sub(r"#[0-9a-f]{6}(?![0-9a-f])", lambda match: colors.get(match[0], match[0]), STYLE)
        if theme == "contrast":
            style = style.replace("font-size: 18px", "font-size: 20px")
        self.setStyleSheet(style)
        self.preferences.setValue("theme", theme)

    def monitor_page(self):
        page = QWidget()
        layout = QHBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        preview, preview_layout = card()
        header = QHBoxLayout()
        header.addWidget(label("实时画面", "section"))
        header.addStretch()
        self.fps_label = label("帧率 —", "muted")
        header.addWidget(self.fps_label)
        preview_layout.addLayout(header)
        self.video_label = VideoLabel("正在启动监护…")
        self.video_label.setObjectName("video")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        self.video_label.setMinimumHeight(250)
        preview_layout.addWidget(self.video_label, 1)
        self.source_label = label("等待视频源", "source")
        preview_layout.addWidget(self.source_label)
        layout.addWidget(preview, 1)

        actions, action_layout = card()
        actions.setFixedWidth(276)
        action_layout.addWidget(label("当前状态", "section"))
        self.status_label = label("", "status")
        self.status_label.setWordWrap(True)
        action_layout.addWidget(self.status_label)
        self.set_status("正在启动", "idle")
        action_layout.addWidget(label("最近一次告警邮件", "section"))
        self.notification_results = QTextEdit()
        self.notification_results.setAccessibleName("邮件通知结果")
        self.notification_results.setReadOnly(True)
        self.notification_results.setPlainText("暂无告警通知")
        self.notification_results.setFixedHeight(76)
        action_layout.addWidget(self.notification_results)
        action_layout.addWidget(label("常用操作", "section"))
        self.call_btn = QPushButton("语音询问")
        self.call_btn.setObjectName("primary")
        self.call_btn.setEnabled(False)
        action_layout.addWidget(self.call_btn)
        self.call_btn.setAccessibleDescription("询问老人是否需要帮助。")
        self.snap_btn = QPushButton("保存当前画面")
        self.snap_btn.setEnabled(False)
        action_layout.addWidget(self.snap_btn)
        action_layout.addStretch()
        self.reset_btn = QPushButton("解除警报")
        self.reset_btn.setObjectName("reset")
        action_layout.addWidget(self.reset_btn)
        layout.addWidget(actions)
        return page

    def records_page(self):
        page, layout = card()
        header = QHBoxLayout()
        header.addWidget(label("运行日志", "section"))
        header.addStretch()
        self.open_btn = QPushButton("打开抓拍文件夹")
        header.addWidget(self.open_btn)
        layout.addLayout(header)
        self.log_box = QTextEdit()
        self.log_box.setObjectName("activityLog")
        self.log_box.setReadOnly(True)
        self.log_box.document().setMaximumBlockCount(300)
        layout.addWidget(self.log_box, 1)
        return page

    def settings_page(self):
        inner = QWidget()
        inner.setObjectName("settingsContent")
        layout = QVBoxLayout(inner)
        layout.setContentsMargins(0, 0, 4, 0)
        layout.setSpacing(12)
        devices, device_layout = card()
        device_layout.addWidget(label("视频源", "section"))
        row = QHBoxLayout()
        self.cam_selector = QComboBox()
        self.cam_selector.setAccessibleName("选择摄像头")
        self.cam_selector.setPlaceholderText("等待检测摄像头")
        self.ref_btn = QPushButton("刷新摄像头")
        self.import_video_btn = QPushButton("导入测试视频")
        row.addWidget(self.cam_selector, 1)
        row.addWidget(self.ref_btn)
        row.addWidget(self.import_video_btn)
        device_layout.addLayout(row)
        layout.addWidget(devices)

        contacts, contact_layout = card()
        contact_layout.addWidget(label("紧急联系人", "section"))
        row = QHBoxLayout()
        self.phone_edit = QLineEdit()
        self.phone_edit.setAccessibleName("紧急联系人邮箱")
        self.phone_edit.setPlaceholderText("邮箱地址，多个地址用英文逗号分隔")
        self.save_phone_btn = QPushButton("保存邮箱")
        self.test_email_btn = QPushButton("发送测试邮件")
        contact_layout.addWidget(self.phone_edit)
        row.addStretch()
        row.addWidget(self.save_phone_btn)
        row.addWidget(self.test_email_btn)
        contact_layout.addLayout(row)
        self.contact_feedback = label("", "muted")
        self.contact_feedback.setWordWrap(True)
        self.contact_feedback.hide()
        contact_layout.addWidget(self.contact_feedback)
        self.test_email_results = QTextEdit()
        self.test_email_results.setAccessibleName("测试邮件结果")
        self.test_email_results.setReadOnly(True)
        self.test_email_results.setFixedHeight(86)
        self.test_email_results.hide()
        contact_layout.addWidget(self.test_email_results)
        layout.addWidget(contacts)

        advanced, advanced_layout = card()
        advanced_layout.addWidget(label("跌倒检测参数", "section"))
        self.t_slider = self.add_slider(advanced_layout, "跌倒判定灵敏度", 30, 90, 60)
        self.c_slider = self.add_slider(advanced_layout, "检测置信度阈值", 10, 90, 50)
        layout.addWidget(advanced)
        layout.addStretch()

        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        return scroll

    def plans_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(label("规划中 · 功能预览", "muted"))
        for title, description in (
            ("服药提醒", "设置用药时间，并记录老人是否已确认。"),
            ("家属协同", "邀请家人共同接收通知，查看事件处理进度。"),
            ("设备自检", "检查摄像头、麦克风和声光报警器的连接状态。"),
        ):
            frame, body = card()
            body.addWidget(label(title, "section"))
            body.addWidget(label(description, "muted"))
            layout.addWidget(frame)
        layout.addStretch()
        return page

    def add_slider(self, layout, title, minimum, maximum, default):
        value = label(f"{title}  {default}", "muted")
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setAccessibleName(title)
        slider.setRange(minimum, maximum)
        slider.setValue(default)
        slider.valueChanged.connect(lambda current: value.setText(f"{title}  {current}"))
        layout.addWidget(value)
        layout.addWidget(slider)
        return slider

    def set_status(self, text, tone):
        if self.status_label.text() == text:
            return
        self.status_label.setText(text)
        self.status_label.setProperty("tone", tone)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)

    def append_log_html(self, html):
        self.log_box.append(html)
