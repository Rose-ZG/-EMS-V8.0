import os
from string import Template

from PySide6.QtCore import QPointF, QRectF, QSettings, QSize, Qt
from PySide6.QtGui import (
    QColor, QFont, QFontDatabase, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF,
)
from PySide6.QtWidgets import (
    QButtonGroup, QComboBox, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QScrollArea, QSizePolicy, QSlider, QStackedWidget,
    QTextEdit, QVBoxLayout, QWidget,
)


from modules._resource import resource_path


# One semantic palette per theme; STYLE refers to these names, never to raw colors.
_BASE = {
    # window
    "bg": "#eef3f2", "bg2": "#e1ebe9",
    "text": "#12343a", "muted": "#587578",
    # sidebar
    "sideTop": "#13393d", "sideBottom": "#0b2529",
    "sideText": "#e9f4f2", "sideMuted": "#9fc7c0",
    "divider": "#2b585c",
    "navHover": "#18454a", "navActive": "#1f5559", "navActiveText": "#ffffff",
    "navBar": "#62d9bb", "navFocus": "#87d6c4",
    # surfaces
    "card": "#ffffff", "cardBorder": "#dde8e6", "cardBorderWidth": "1px",
    "accent": "#15806f", "accentSoft": "#e2f2ee", "accentText": "#0f5f52",
    # buttons
    "btn": "#ffffff", "btnText": "#173a40",
    "btnBorder": "#c6d8d5", "btnBorderWidth": "1px",
    "btnHover": "#eff7f5", "btnPressed": "#dcece8",
    "btnDisabled": "#e9efee", "btnDisabledText": "#7d9597",
    "primaryTop": "#1b917e", "primaryBottom": "#0f6a5c",
    "primaryHoverTop": "#21a189", "primaryHoverBottom": "#127765",
    "primaryText": "#ffffff", "primaryFocus": "#0a4a40",
    "danger": "#b4372f", "dangerBorder": "#e7c0bb", "dangerHover": "#fdf1ef",
    # inputs
    "inputBg": "#ffffff", "inputBorder": "#c6d8d5", "inputFocus": "#15806f",
    "onAccent": "#ffffff",
    # video & log
    "videoTop": "#12292e", "videoBottom": "#0a1b1f",
    "videoText": "#d7e8e5", "videoBorder": "#0d2226",
    "logBg": "#0f2529", "logText": "#dbe9e6", "logBorder": "#0b1e21",
    # status tones
    "idleBg": "#e9f0ef", "idleText": "#2c4d50", "idleBar": "#6f8d8e",
    "okBg": "#daf2e8", "okText": "#0f5144", "okBar": "#17907a",
    "warnBg": "#fff1d6", "warnText": "#6f4509", "warnBar": "#c98616",
    "alarmBg": "#fde4e1", "alarmText": "#8a2a26", "alarmBar": "#d0483f",
    "sourceBg": "#eef3f2",
    # controls
    "sliderGroove": "#d3e2df", "sliderFill": "#17907a",
    "handle": "#ffffff", "handleHover": "#e6f5f1",
    "scroll": "#b9cdc9", "scrollHover": "#8fb0aa",
    "segBg": "#dde8e6", "segBorder": "#cfdedb", "segText": "#4d6b6e",
    "segActive": "#ffffff", "segActiveText": "#0f5f52",
    "shadow": "rgba(15, 52, 56, 0.12)",
    # type
    "font": "18px", "titleFont": "30px", "sectionFont": "21px",
    "smallFont": "16px", "logFont": "16px",
}

THEMES = {
    "day": ("清晨", _BASE),
    "night": ("夜幕", dict(
        _BASE,
        bg="#0f1b22", bg2="#0a1419", text="#e9f3f4", muted="#9db6bc",
        sideTop="#15323c", sideBottom="#0e232b",
        sideText="#e6f1f2", sideMuted="#8fb1b7", divider="#27505b",
        navHover="#1b3d48", navActive="#214a56", navActiveText="#ffffff",
        navBar="#5fd9b9", navFocus="#87d6c4",
        card="#16262e", cardBorder="#243a44",
        accent="#3cc7a6", accentSoft="#1d3a42", accentText="#9fe9d4",
        btn="#1c3039", btnText="#e3eff0", btnBorder="#35505b",
        btnHover="#24404b", btnPressed="#2b4b57",
        btnDisabled="#1a2a32", btnDisabledText="#6f8990",
        primaryTop="#2bb596", primaryBottom="#1a8a74",
        primaryHoverTop="#36c7a6", primaryHoverBottom="#1f9a82",
        primaryFocus="#7fe3cb",
        danger="#ff9c94", dangerBorder="#6b3a3a", dangerHover="#3a2629",
        inputBg="#12222a", inputBorder="#35505b", inputFocus="#3cc7a6",
        onAccent="#06231d",
        videoTop="#081217", videoBottom="#050c0f",
        videoText="#cfe0df", videoBorder="#1d333c",
        logBg="#0b181d", logText="#d5e4e4", logBorder="#1d333c",
        idleBg="#1d323b", idleText="#cfe0e3", idleBar="#5f7f87",
        okBg="#143d33", okText="#aef0d4", okBar="#35c29f",
        warnBg="#4a3615", warnText="#ffe0a3", warnBar="#e0a030",
        alarmBg="#4f2a2d", alarmText="#ffd3d0", alarmBar="#ef6a60",
        sourceBg="#1d323b",
        sliderGroove="#2d4650", sliderFill="#3cc7a6",
        handle="#e9f3f4", handleHover="#ffffff",
        scroll="#33505a", scrollHover="#4a6b76",
        segBg="#16262e", segBorder="#243a44", segText="#9db6bc",
        segActive="#24404b", segActiveText="#9fe9d4",
        shadow="rgba(0, 0, 0, 0.45)",
    )),
    "contrast": ("高对比", dict(
        _BASE,
        bg="#ffffff", bg2="#ffffff", text="#000000", muted="#1a1a1a",
        sideTop="#000000", sideBottom="#000000",
        sideText="#ffffff", sideMuted="#ffffff", divider="#666666",
        navHover="#2a2a2a", navActive="#ffffff", navActiveText="#000000",
        navBar="#000000", navFocus="#ffff00",
        card="#ffffff", cardBorder="#111111", cardBorderWidth="2px",
        accent="#005747", accentSoft="#e6f2ef", accentText="#00382e",
        btn="#ffffff", btnText="#000000",
        btnBorder="#000000", btnBorderWidth="2px",
        btnHover="#eaeaea", btnPressed="#d4d4d4",
        btnDisabled="#f0f0f0", btnDisabledText="#555555",
        primaryTop="#005747", primaryBottom="#005747",
        primaryHoverTop="#003d33", primaryHoverBottom="#003d33",
        primaryFocus="#000000",
        danger="#a00000", dangerBorder="#000000", dangerHover="#ffecec",
        inputBg="#ffffff", inputBorder="#000000", inputFocus="#005747",
        videoTop="#000000", videoBottom="#000000",
        videoText="#ffffff", videoBorder="#000000",
        logBg="#000000", logText="#ffffff", logBorder="#000000",
        idleBg="#f0f0f0", idleText="#000000", idleBar="#000000",
        okBg="#dff5ea", okText="#00382e", okBar="#005747",
        warnBg="#fff2c2", warnText="#4a2e00", warnBar="#8a5a00",
        alarmBg="#ffd9d6", alarmText="#6b0000", alarmBar="#a00000",
        sourceBg="#f0f0f0",
        sliderGroove="#767676", sliderFill="#005747",
        handle="#ffffff", handleHover="#e6f2ef",
        scroll="#505050", scrollHover="#000000",
        segBg="#ffffff", segBorder="#000000", segText="#000000",
        segActive="#000000", segActiveText="#ffffff",
        shadow="none",
        font="20px", titleFont="32px", sectionFont="23px",
        smallFont="18px", logFont="18px",
    )),
}


STYLE = Template("""
QWidget#dashboard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 $bg, stop:1 $bg2);
}
QWidget { color: $text; font-size: $font; }

/* Sidebar */
QFrame#sidebar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 $sideTop, stop:1 $sideBottom);
    border-radius: 22px;
}
QLabel#brand { color: $sideText; font-size: 25px; font-weight: 700; }
QLabel#sidebarCaption { color: $sideMuted; font-size: $smallFont; }
QFrame#divider { background: $divider; border: none; min-height: 1px; max-height: 1px; }
QLabel#privacyDot {
    background: $navBar; border-radius: 4px;
    min-width: 8px; max-width: 8px; min-height: 8px; max-height: 8px;
}
QPushButton[nav="true"] {
    color: $sideMuted; background: transparent; border: 2px solid transparent; border-radius: 12px;
    min-height: 44px; padding: 0 10px 0 16px; text-align: left; font-weight: 600;
}
QPushButton[nav="true"]:hover { background: $navHover; color: $sideText; }
QPushButton[nav="true"]:checked { background: $navActive; color: $navActiveText; }
QPushButton[nav="true"]:focus { border-color: $navFocus; }
QPushButton[nav="true"]:checked:focus { border-color: $navActive; }

/* Header */
QLabel#heading { font-size: $titleFont; font-weight: 700; color: $text; }
QLabel#subheading { font-size: $smallFont; color: $muted; }
QFrame#segment { background: $segBg; border: 1px solid $segBorder; border-radius: 14px; }
QPushButton[seg="true"] {
    background: transparent; color: $segText; border: 2px solid transparent; border-radius: 10px;
    min-height: 32px; padding: 0 14px; font-size: $smallFont; font-weight: 600;
}
QPushButton[seg="true"]:hover { color: $text; }
QPushButton[seg="true"]:checked { background: $segActive; color: $segActiveText; }
QPushButton[seg="true"]:focus { border-color: $accent; }
QPushButton[seg="true"]:checked:focus { border-color: $segActive; }

/* Cards and text */
QFrame#card {
    background: $card; border: $cardBorderWidth solid $cardBorder; border-radius: 18px;
}
QFrame#accentBar { background: $accent; border-radius: 2px; }
QLabel#section { font-size: $sectionFont; font-weight: 700; color: $text; }
QLabel#muted { color: $muted; }
QLabel#tag {
    color: $accentText; background: $accentSoft; border-radius: 10px;
    padding: 3px 10px; font-size: $smallFont; font-weight: 600;
}
QLabel#value {
    color: $accentText; background: $accentSoft; border-radius: 9px;
    padding: 2px 10px; font-weight: 700; min-width: 30px;
}

/* Video */
QLabel#video {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 $videoTop, stop:1 $videoBottom);
    border: 1px solid $videoBorder; border-radius: 16px; color: $videoText; font-size: 21px;
}
QLabel#source { color: $muted; background: $sourceBg; border-radius: 10px; padding: 8px 12px; }

/* Status */
QLabel#status {
    font-weight: 700; font-size: 21px; padding: 16px; border-radius: 14px;
    border: 1px solid transparent; border-left: 6px solid $idleBar;
    background: $idleBg; color: $idleText;
}
QLabel#status[tone="ok"] { background: $okBg; color: $okText; border-left-color: $okBar; }
QLabel#status[tone="warn"] { background: $warnBg; color: $warnText; border-left-color: $warnBar; }
QLabel#status[tone="alarm"] { background: $alarmBg; color: $alarmText; border-left-color: $alarmBar; }

/* Buttons */
QPushButton {
    background: $btn; color: $btnText; border: $btnBorderWidth solid $btnBorder; border-radius: 12px;
    min-height: 44px; padding: 0 16px; font-weight: 600;
}
QPushButton:hover { background: $btnHover; border-color: $accent; }
QPushButton:pressed { background: $btnPressed; }
QPushButton:focus { border: 2px solid $accent; }
QPushButton:disabled { background: $btnDisabled; color: $btnDisabledText; border-color: $btnDisabled; }
QPushButton#primary {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 $primaryTop, stop:1 $primaryBottom);
    color: $primaryText; border: 2px solid transparent; border-radius: 14px;
    min-height: 50px; font-weight: 700;
}
QPushButton#primary:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 $primaryHoverTop, stop:1 $primaryHoverBottom);
}
QPushButton#primary:pressed { background: $primaryBottom; }
QPushButton#primary:focus { border-color: $primaryFocus; }
QPushButton#primary:disabled { background: $btnDisabled; color: $btnDisabledText; border-color: $btnDisabled; }
QPushButton#reset { color: $danger; border-color: $dangerBorder; min-height: 50px; }
QPushButton#reset:hover { background: $dangerHover; border-color: $danger; }
QPushButton#reset:focus { border-color: $danger; }

/* Inputs */
QLineEdit, QComboBox {
    background: $inputBg; color: $text; border: 1px solid $inputBorder; border-radius: 12px;
    min-height: 44px; padding: 0 14px;
    selection-background-color: $accent; selection-color: $onAccent;
}
QLineEdit:focus, QComboBox:focus { border: 2px solid $inputFocus; }
QComboBox::drop-down { border: none; width: 34px; }
QComboBox::down-arrow { image: none; width: 0; height: 0; }
QComboBox QAbstractItemView {
    background: $card; color: $text; border: 1px solid $cardBorder; border-radius: 12px; padding: 6px;
    outline: none; selection-background-color: $accent; selection-color: $onAccent;
}
QComboBox QAbstractItemView::item { min-height: 36px; padding: 0 10px; border-radius: 8px; }

/* Settings */
QScrollArea, QWidget#settingsContent { background: transparent; }
QSlider { min-height: 40px; }
QSlider::groove:horizontal { background: $sliderGroove; height: 8px; border-radius: 4px; }
QSlider::sub-page:horizontal { background: $sliderFill; height: 8px; border-radius: 4px; }
QSlider::handle:horizontal {
    background: $handle; border: 3px solid $sliderFill; width: 18px; height: 18px;
    margin: -8px 0; border-radius: 12px;
}
QSlider::handle:horizontal:hover { background: $handleHover; }
QSlider:focus { border: 2px solid $accent; border-radius: 10px; }

/* Log */
QTextEdit#activityLog {
    background: $logBg; color: $logText; border: 1px solid $logBorder; border-radius: 14px;
    padding: 12px 14px; font-size: $logFont;
    font-family: "Cascadia Mono", "Consolas", "DejaVu Sans Mono", "Noto Sans Mono CJK SC",
                 "Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC";
}

/* Scrollbars */
QScrollBar:vertical { background: transparent; width: 10px; margin: 6px 2px 6px 0; }
QScrollBar::handle:vertical { background: $scroll; border-radius: 5px; min-height: 40px; }
QScrollBar::handle:vertical:hover { background: $scrollHover; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 0 6px 2px 6px; }
QScrollBar::handle:horizontal { background: $scroll; border-radius: 5px; min-width: 40px; }
QScrollBar::handle:horizontal:hover { background: $scrollHover; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }
""")


PAGES = (
    ("监护首页", "实时画面、当前状态与常用操作"),
    ("事件记录", "运行日志与抓拍文件"),
    ("设备与设置", "视频源、紧急联系人与跌倒检测参数"),
    ("照护计划", "规划中的功能预览"),
)


def label(text, name=""):
    widget = QLabel(text)
    widget.setObjectName(name)
    return widget


def card(spacing=12):
    frame = QFrame()
    frame.setObjectName("card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(22, 20, 22, 20)
    layout.setSpacing(spacing)
    return frame, layout


def section_title(text):
    """Section heading with a short accent bar in front of the text."""
    holder = QWidget()
    row = QHBoxLayout(holder)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(10)
    bar = QFrame()
    bar.setObjectName("accentBar")
    bar.setFixedSize(5, 20)
    row.addWidget(bar)
    row.addWidget(label(text, "section"))
    return holder


def _pen(color, width=1.7):
    pen = QPen(QColor(color))
    pen.setWidthF(width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return pen


def _canvas(size):
    """Transparent pixmap at 2x device pixel ratio, painted in logical coordinates."""
    pixmap = QPixmap(size * 2, size * 2)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    return pixmap, painter


def _arrow_head(painter, tip, direction, length=4.4, half_width=2.5):
    dx, dy = direction
    norm = (dx * dx + dy * dy) ** 0.5
    dx, dy = dx / norm, dy / norm
    base = QPointF(tip.x() - dx * length, tip.y() - dy * length)
    left = QPointF(base.x() - dy * half_width, base.y() + dx * half_width)
    right = QPointF(base.x() + dy * half_width, base.y() - dx * half_width)
    painter.setBrush(painter.pen().color())
    painter.drawPolygon(QPolygonF([tip, left, right]))
    painter.setBrush(Qt.BrushStyle.NoBrush)


def _navigation_pixmap(page, color):
    pixmap, painter = _canvas(24)
    painter.setPen(_pen(color, 1.6))
    if page == 0:      # 监护首页：显示器 + 心电线
        painter.drawRoundedRect(QRectF(3.5, 4, 17, 12), 2.5, 2.5)
        painter.drawPolyline(QPolygonF([
            QPointF(6.5, 10.2), QPointF(9, 10.2), QPointF(10.6, 7.4),
            QPointF(12.8, 12.8), QPointF(14.3, 10.2), QPointF(17.5, 10.2),
        ]))
        painter.drawLine(QPointF(12, 16), QPointF(12, 19.5))
        painter.drawLine(QPointF(8, 19.5), QPointF(16, 19.5))
    elif page == 1:    # 事件记录：文档
        painter.drawRoundedRect(QRectF(5.5, 3, 13, 18), 2.5, 2.5)
        for y in (8, 12, 16):
            painter.drawLine(QPointF(8.5, y), QPointF(15.5, y))
    elif page == 2:    # 设备与设置：滑杆
        for y, x in ((6.5, 9), (12, 15), (17.5, 10)):
            painter.drawLine(QPointF(4, y), QPointF(20, y))
            painter.setBrush(painter.pen().color())
            painter.drawEllipse(QPointF(x, y), 1.9, 1.9)
            painter.setBrush(Qt.BrushStyle.NoBrush)
    else:              # 照护计划：日历
        painter.drawRoundedRect(QRectF(4, 5.5, 16, 15), 2.5, 2.5)
        painter.drawLine(QPointF(8, 3.5), QPointF(8, 7.5))
        painter.drawLine(QPointF(16, 3.5), QPointF(16, 7.5))
        painter.drawLine(QPointF(4, 10), QPointF(20, 10))
    painter.end()
    return pixmap


def navigation_icon(page, colors):
    """Line icon for a sidebar entry; the checked state uses the accent color."""
    icon = QIcon()
    icon.addPixmap(_navigation_pixmap(page, colors["sideMuted"]),
                   QIcon.Mode.Normal, QIcon.State.Off)
    icon.addPixmap(_navigation_pixmap(page, colors["navBar"]),
                   QIcon.Mode.Normal, QIcon.State.On)
    return icon


def glyph(kind, color):
    """Small line glyph for action buttons, drawn in a 22x22 logical box."""
    pixmap, painter = _canvas(22)
    painter.setPen(_pen(color))
    if kind == "mic":
        painter.drawRoundedRect(QRectF(8, 2.5, 6, 11), 3, 3)
        painter.drawArc(QRectF(4.5, 6.5, 13, 10.5), 180 * 16, 180 * 16)
        painter.drawLine(QPointF(11, 17), QPointF(11, 20))
        painter.drawLine(QPointF(7.5, 20), QPointF(14.5, 20))
    elif kind == "camera":
        painter.drawRoundedRect(QRectF(3, 6.5, 16, 11.5), 2.5, 2.5)
        painter.drawEllipse(QPointF(11, 12.25), 3.2, 3.2)
        painter.drawPolyline(QPolygonF([
            QPointF(7.5, 6.5), QPointF(9, 4.5), QPointF(13, 4.5), QPointF(14.5, 6.5),
        ]))
    elif kind == "check":
        painter.drawEllipse(QPointF(11, 11), 8, 8)
        painter.drawPolyline(QPolygonF([QPointF(7.2, 11.3), QPointF(10, 14.2), QPointF(15, 8)]))
    elif kind == "refresh":
        painter.drawArc(QRectF(4, 4, 14, 14), 55 * 16, 275 * 16)
        _arrow_head(painter, QPointF(18.3, 12.3), (0.5, -0.87))
    elif kind == "folder":
        painter.drawPolygon(QPolygonF([
            QPointF(3, 6), QPointF(8.5, 6), QPointF(10.5, 8.5),
            QPointF(19, 8.5), QPointF(19, 17.5), QPointF(3, 17.5),
        ]))
    elif kind == "video":
        painter.drawRoundedRect(QRectF(3, 5, 16, 12), 2.5, 2.5)
        painter.drawPolygon(QPolygonF([QPointF(9, 8.3), QPointF(9, 13.7), QPointF(14, 11)]))
    elif kind == "save":
        painter.drawPolyline(QPolygonF([QPointF(4.5, 11.5), QPointF(9, 16), QPointF(17.5, 6.5)]))
    elif kind == "mail":
        painter.drawRoundedRect(QRectF(3, 5, 16, 12), 2.5, 2.5)
        painter.drawPolyline(QPolygonF([QPointF(3.8, 6.8), QPointF(11, 12), QPointF(18.2, 6.8)]))
    painter.end()
    return QIcon(pixmap)


class ChevronComboBox(QComboBox):
    """QComboBox that paints its own chevron so the arrow follows the theme."""

    chevron_color = QColor(_BASE["muted"])

    def paintEvent(self, event):
        super().paintEvent(event)
        color = QColor(self.chevron_color)
        if not self.isEnabled():
            color.setAlphaF(0.45)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(_pen(color, 2.0))
        center_x = self.width() - 19
        center_y = self.height() / 2
        painter.drawPolyline(QPolygonF([
            QPointF(center_x - 5, center_y - 2.5),
            QPointF(center_x, center_y + 2.5),
            QPointF(center_x + 5, center_y - 2.5),
        ]))


class NavButton(QPushButton):
    """Sidebar entry that paints a short accent bar while it is checked."""

    accent_color = QColor(_BASE["navBar"])

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.isChecked():
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.accent_color)
        height = 22
        painter.drawRoundedRect(QRectF(6, (self.height() - height) / 2, 4, height), 2, 2)


class VideoLabel(QLabel):
    """Video surface that keeps its rounded corners while frames are shown."""

    RADIUS = 16

    def paintEvent(self, event):
        frame = self.pixmap()
        if frame.isNull():
            super().paintEvent(event)
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()), self.RADIUS, self.RADIUS)
        painter.setClipPath(clip)
        painter.fillRect(self.rect(), Qt.GlobalColor.black)
        size = frame.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
        target = QRectF(0, 0, size.width(), size.height())
        target.moveCenter(QRectF(self.rect()).center())
        painter.drawPixmap(target, frame, QRectF(frame.rect()))


class MainDashboard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboard")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.apply_readable_font()
        self.preferences = QSettings("EMS", "Desktop")
        self.colors = THEMES["day"][1]
        self._glyphs = []
        root = QHBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(20)

        # Sidebar: brand, navigation, privacy note.
        rail = QFrame()
        rail.setObjectName("sidebar")
        rail.setFixedWidth(200)
        nav = QVBoxLayout(rail)
        nav.setContentsMargins(16, 22, 16, 20)
        nav.setSpacing(8)
        brand = QHBoxLayout()
        brand.setSpacing(12)
        mark = label("")
        logo = QPixmap(resource_path("assets/ems-logo.png"))
        mark.setPixmap(logo.scaled(46, 46, Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation))
        brand.addWidget(mark)
        brand_text = QVBoxLayout()
        brand_text.setContentsMargins(0, 0, 0, 0)
        brand_text.setSpacing(0)
        brand_text.addWidget(label("EMS", "brand"))
        brand_text.addWidget(label("居家守护", "sidebarCaption"))
        brand.addLayout(brand_text)
        brand.addStretch()
        nav.addLayout(brand)
        nav.addSpacing(14)
        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        nav.addWidget(divider)
        nav.addSpacing(10)
        # Navigation comes first in the tab order, so it takes the window's initial focus.
        self.navigation = QButtonGroup(self)
        for index, (title, _subtitle) in enumerate(PAGES):
            button = NavButton(navigation_icon(index, self.colors), title)
            button.setProperty("nav", True)
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFocusPolicy(Qt.FocusPolicy.TabFocus)
            button.setIconSize(QSize(26, 26))
            self.navigation.addButton(button, index)
            nav.addWidget(button)
        root.addWidget(rail)

        # Header: page title with subtitle, theme switch.
        content = QVBoxLayout()
        content.setContentsMargins(4, 2, 4, 0)
        content.setSpacing(16)
        root.addLayout(content, 1)
        heading = QVBoxLayout()
        heading.setContentsMargins(0, 0, 0, 0)
        heading.setSpacing(2)
        self.title = label("", "heading")
        self.subtitle = label("", "subheading")
        heading.addWidget(self.title)
        heading.addWidget(self.subtitle)
        header = QHBoxLayout()
        header.addLayout(heading)
        header.addStretch()
        header.addWidget(label("主题", "muted"))
        segment = QFrame()
        segment.setObjectName("segment")
        segment_layout = QHBoxLayout(segment)
        segment_layout.setContentsMargins(4, 4, 4, 4)
        segment_layout.setSpacing(2)
        self.theme_keys = list(THEMES)
        self.theme_picker = QButtonGroup(self)
        for index, key in enumerate(self.theme_keys):
            button = QPushButton(THEMES[key][0])
            button.setProperty("seg", True)
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFocusPolicy(Qt.FocusPolicy.TabFocus)
            self.theme_picker.addButton(button, index)
            segment_layout.addWidget(button)
        header.addWidget(segment)
        content.addLayout(header)

        self.pages = QStackedWidget()
        content.addWidget(self.pages, 1)

        self._page_meta = tuple(
            (title, subtitle, build())
            for (title, subtitle), build in zip(PAGES, (
                self.monitor_page, self.records_page, self.settings_page, self.plans_page,
            ))
        )
        for _title, _subtitle, page in self._page_meta:
            self.pages.addWidget(page)
        nav.addStretch()
        privacy = QHBoxLayout()
        privacy.setContentsMargins(6, 0, 0, 0)
        privacy.setSpacing(8)
        dot = label("", "privacyDot")
        dot.setFixedSize(8, 8)
        privacy.addWidget(dot)
        privacy.addWidget(label("画面在本机分析", "sidebarCaption"))
        privacy.addStretch()
        nav.addLayout(privacy)

        self.navigation.idClicked.connect(self.navigate)
        self.pages.currentChanged.connect(self.show_page_header)
        self.navigation.button(0).setChecked(True)
        self.show_page_header(0)

        self.theme_picker.idClicked.connect(self.apply_theme)
        saved_theme = self.preferences.value("theme", "day", type=str)
        initial = self.theme_keys.index(saved_theme) if saved_theme in self.theme_keys else 0
        self.theme_picker.button(initial).setChecked(True)
        self.apply_theme()
        self.navigation.button(0).setFocus()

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

    def show_page_header(self, index):
        title, subtitle, _page = self._page_meta[index]
        self.title.setText(title)
        self.subtitle.setText(subtitle)

    def navigate(self, index):
        """Show a page; focus follows the selection so no stale ring is left behind."""
        self.pages.setCurrentIndex(index)
        self.navigation.button(index).setFocus()

    def set_theme(self, theme):
        """Switch to a theme by key: "day", "night" or "contrast"."""
        if theme in self.theme_keys:
            self.theme_picker.button(self.theme_keys.index(theme)).setChecked(True)
            self.apply_theme()

    def apply_theme(self, _index=None):
        button = self.theme_picker.checkedButton()
        if button is None:
            return
        theme = self.theme_keys[self.theme_picker.id(button)]
        self.colors = THEMES[theme][1]
        self.setStyleSheet(STYLE.substitute(self.colors))
        ChevronComboBox.chevron_color = QColor(self.colors["muted"])
        NavButton.accent_color = QColor(self.colors["navBar"])
        self.apply_shadows(self.colors["shadow"])
        self.apply_icons()
        button.setFocus()
        self.preferences.setValue("theme", theme)

    def apply_shadows(self, shadow):
        for frame in self.findChildren(QFrame, "card"):
            if shadow == "none":
                frame.setGraphicsEffect(None)
                continue
            effect = frame.graphicsEffect()
            if not isinstance(effect, QGraphicsDropShadowEffect):
                effect = QGraphicsDropShadowEffect(frame)
                effect.setOffset(0, 5)
                effect.setBlurRadius(24)
                frame.setGraphicsEffect(effect)
            effect.setColor(QColor(shadow))

    def apply_icons(self):
        for index, button in enumerate(self.navigation.buttons()):
            button.setIcon(navigation_icon(index, self.colors))
        for button, kind, role in self._glyphs:
            button.setIcon(glyph(kind, self.colors[role]))

    def action_button(self, text, kind, role="accent", name=""):
        """Push button with a line glyph; the glyph color follows the theme."""
        button = QPushButton(text)
        if name:
            button.setObjectName(name)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        button.setIconSize(QSize(22, 22))
        self._glyphs.append((button, kind, role))
        return button

    def monitor_page(self):
        page = QWidget()
        layout = QHBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)

        preview, preview_layout = card()
        header = QHBoxLayout()
        header.addWidget(section_title("实时画面"))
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
        actions.setFixedWidth(300)
        action_layout.addWidget(section_title("当前状态"))
        self.status_label = label("", "status")
        self.status_label.setWordWrap(True)
        action_layout.addWidget(self.status_label)
        self.set_status("正在启动", "idle")
        action_layout.addWidget(section_title("最近一次告警邮件"))
        self.notification_results = QTextEdit()
        self.notification_results.setAccessibleName("邮件通知结果")
        self.notification_results.setReadOnly(True)
        self.notification_results.setPlainText("暂无告警通知")
        self.notification_results.setFixedHeight(76)
        action_layout.addWidget(self.notification_results)
        action_layout.addWidget(section_title("常用操作"))
        self.call_btn = self.action_button("语音询问", "mic", "primaryText", "primary")
        self.call_btn.setEnabled(False)
        action_layout.addWidget(self.call_btn)
        self.call_btn.setAccessibleDescription("询问老人是否需要帮助。")
        self.snap_btn = self.action_button("保存当前画面", "camera")
        self.snap_btn.setEnabled(False)
        action_layout.addWidget(self.snap_btn)
        action_layout.addStretch()
        self.reset_btn = self.action_button("解除警报", "check", "danger", "reset")
        action_layout.addWidget(self.reset_btn)
        layout.addWidget(actions)
        return page

    def records_page(self):
        page, layout = card()
        header = QHBoxLayout()
        header.addWidget(section_title("运行日志"))
        header.addStretch()
        self.open_btn = self.action_button("打开抓拍文件夹", "folder")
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
        layout.setContentsMargins(4, 6, 12, 6)
        layout.setSpacing(18)
        devices, device_layout = card()
        device_layout.addWidget(section_title("视频源"))
        row = QHBoxLayout()
        row.setSpacing(12)
        self.cam_selector = ChevronComboBox()
        self.cam_selector.setAccessibleName("选择摄像头")
        self.cam_selector.setPlaceholderText("等待检测摄像头")
        self.ref_btn = self.action_button("刷新摄像头", "refresh")
        self.import_video_btn = self.action_button("导入测试视频", "video")
        row.addWidget(self.cam_selector, 1)
        row.addWidget(self.ref_btn)
        row.addWidget(self.import_video_btn)
        device_layout.addLayout(row)
        layout.addWidget(devices)

        contacts, contact_layout = card()
        contact_layout.addWidget(section_title("紧急联系人"))
        self.phone_edit = QLineEdit()
        self.phone_edit.setAccessibleName("紧急联系人邮箱")
        self.phone_edit.setPlaceholderText("邮箱地址，多个地址用英文逗号分隔")
        self.save_phone_btn = self.action_button("保存邮箱", "save")
        self.test_email_btn = self.action_button("发送测试邮件", "mail")
        contact_layout.addWidget(self.phone_edit)
        row = QHBoxLayout()
        row.setSpacing(12)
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
        advanced_layout.addWidget(section_title("跌倒检测参数"))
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
        layout.setSpacing(16)
        intro = QHBoxLayout()
        intro.setSpacing(10)
        intro.addWidget(label("规划中", "tag"))
        intro.addWidget(label("以下功能尚未开放，仅作预览。", "muted"))
        intro.addStretch()
        layout.addLayout(intro)
        for title, description in (
            ("服药提醒", "设置用药时间，并记录老人是否已确认。"),
            ("家属协同", "邀请家人共同接收通知，查看事件处理进度。"),
            ("设备自检", "检查摄像头、麦克风和声光报警器的连接状态。"),
        ):
            frame, body = card()
            body.addWidget(section_title(title))
            body.addWidget(label(description, "muted"))
            layout.addWidget(frame)
        layout.addStretch()
        return page

    def add_slider(self, layout, title, minimum, maximum, default):
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        value = label(str(default), "value")
        value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(label(title, "muted"))
        row.addStretch()
        row.addWidget(value)
        layout.addLayout(row)
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setAccessibleName(title)
        slider.setRange(minimum, maximum)
        slider.setValue(default)
        slider.valueChanged.connect(lambda current: value.setText(str(current)))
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
