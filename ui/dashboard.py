import os
from string import Template

from PySide6.QtCore import QEasingCurve, QPointF, QPropertyAnimation, QRectF, QSettings, QSize, Qt
from PySide6.QtGui import (
    QColor, QFont, QFontDatabase, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF,
)
from PySide6.QtWidgets import (
    QButtonGroup, QComboBox, QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QScrollArea, QSizePolicy, QSlider, QStackedWidget,
    QTextEdit, QVBoxLayout, QWidget,
)


from modules._resource import resource_path
from ui.arc_navigation import ArcNavigation


# One semantic palette per theme; STYLE refers to these names, never to raw colors.
_BASE = {
    # window
    "bg": "#f5f4f1", "bg2": "#f5f4f1",
    "text": "#1d1d1f", "muted": "#626269",
    # sidebar
    "sideTop": "#eae8e3", "sideBottom": "#eae8e3",
    "sideText": "#1d1d1f", "sideMuted": "#626269",
    "divider": "#d8d8dc",
    "navHover": "#e2e2e7", "navActive": "#dcdce2", "navActiveText": "#1d1d1f",
    "navBar": "#282827", "navFocus": "#282827",
    # surfaces
    "card": "#ffffff", "cardBorder": "#e2e2e7", "cardBorderWidth": "1px",
    "accent": "#282827", "accentSoft": "#eeede9", "accentText": "#282827",
    # buttons
    "btn": "#f2f2f5", "btnText": "#1d1d1f",
    "btnBorder": "#e5e5ea", "btnBorderWidth": "1px",
    "btnHover": "#e8e8ed", "btnPressed": "#dcdce2",
    "btnDisabled": "#f2f2f5", "btnDisabledText": "#85858c",
    "primaryTop": "#282827", "primaryBottom": "#282827",
    "primaryHoverTop": "#464643", "primaryHoverBottom": "#464643",
    "primaryText": "#ffffff", "primaryFocus": "#62625e",
    "danger": "#b4372f", "dangerBorder": "#e7c0bb", "dangerHover": "#fdf1ef",
    # inputs
    "inputBg": "#fafafa", "inputBorder": "#d2d2d7", "inputFocus": "#282827",
    "onAccent": "#ffffff",
    # video & log
    "videoTop": "#17181c", "videoBottom": "#17181c",
    "videoText": "#c7c7cc", "videoBorder": "#17181c",
    "logBg": "#0f2529", "logText": "#dbe9e6", "logBorder": "#0b1e21",
    # status tones
    "idleBg": "#f2f2f5", "idleText": "#515158", "idleBar": "#85858c",
    "okBg": "#edf7f0", "okText": "#216b3c", "okBar": "#2b8a4b",
    "warnBg": "#fff5e5", "warnText": "#815300", "warnBar": "#b07500",
    "alarmBg": "#fff0ee", "alarmText": "#a52a24", "alarmBar": "#cf362d",
    "sourceBg": "#ffffff",
    # controls
    "sliderGroove": "#e2e2e7", "sliderFill": "#282827",
    "handle": "#ffffff", "handleHover": "#f5f4f1",
    "scroll": "#c2c2c8", "scrollHover": "#9999a1",
    "segBg": "#e7e7eb", "segBorder": "#e7e7eb", "segText": "#626269",
    "segActive": "#ffffff", "segActiveText": "#1d1d1f",
    "shadow": "none",
    # type
    "font": "16px", "titleFont": "28px", "sectionFont": "17px",
    "smallFont": "13px", "logFont": "14px",
    "controlHeight": "40px", "actionHeight": "46px",
}

THEMES = {
    "day": ("浅色", _BASE),
    "night": ("深色", dict(
        _BASE,
        bg="#1c1c1e", bg2="#1c1c1e", text="#f5f4f1", muted="#b0b0b8",
        sideTop="#252527", sideBottom="#252527",
        sideText="#f5f4f1", sideMuted="#b0b0b8", divider="#3a3a3e",
        navHover="#323235", navActive="#3c3c40", navActiveText="#ffffff",
        navBar="#deded8", navFocus="#deded8",
        card="#2c2c2e", cardBorder="#3a3a3c",
        accent="#deded8", accentSoft="#3a3a37", accentText="#e8e8e2",
        btn="#3a3a3c", btnText="#f5f4f1", btnBorder="#444448",
        btnHover="#48484c", btnPressed="#505055",
        btnDisabled="#303033", btnDisabledText="#92929a",
        primaryTop="#deded8", primaryBottom="#deded8", primaryText="#202020",
        primaryHoverTop="#eeeeea", primaryHoverBottom="#eeeeea",
        primaryFocus="#e8e8e2",
        danger="#ff9c94", dangerBorder="#6b3a3a", dangerHover="#3a2629",
        inputBg="#242426", inputBorder="#505055", inputFocus="#deded8",
        onAccent="#06231d",
        videoTop="#111113", videoBottom="#111113",
        videoText="#cfe0df", videoBorder="#111113",
        logBg="#0b181d", logText="#d5e4e4", logBorder="#1d333c",
        idleBg="#38383c", idleText="#d1d1d6", idleBar="#92929a",
        okBg="#143d33", okText="#aef0d4", okBar="#35c29f",
        warnBg="#4a3615", warnText="#ffe0a3", warnBar="#e0a030",
        alarmBg="#4f2a2d", alarmText="#ffd3d0", alarmBar="#ef6a60",
        sourceBg="#2c2c2e",
        sliderGroove="#505055", sliderFill="#deded8",
        handle="#e9f3f4", handleHover="#ffffff",
        scroll="#626269", scrollHover="#85858c",
        segBg="#303033", segBorder="#303033", segText="#b0b0b8",
        segActive="#505055", segActiveText="#ffffff",
        shadow="none",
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
    background: $bg;
}
QWidget { color: $text; font-size: $font; }

/* Sidebar */
QFrame#sidebar {
    background: $sideTop;
    border-radius: 0px;
}
QLabel#brand { color: $sideText; font-size: 25px; font-weight: 600; }
QLabel#sidebarCaption { color: $sideMuted; font-size: $smallFont; }
QFrame#divider { background: $divider; border: none; min-height: 1px; max-height: 1px; }
QLabel#privacyDot {
    background: $navBar; border-radius: 4px;
    min-width: 8px; max-width: 8px; min-height: 8px; max-height: 8px;
}
QPushButton[nav="true"] {
    color: $sideMuted; background: transparent; border: 2px solid transparent; border-radius: 12px;
    min-height: $controlHeight; padding: 0 10px; text-align: left; font-weight: 500;
}
QPushButton[nav="true"]:hover { background: $navHover; color: $sideText; }
QPushButton[nav="true"]:checked { background: $navActive; color: $navActiveText; }
QPushButton[nav="true"]:focus { border-color: $navFocus; }
QPushButton[nav="true"]:checked:focus { border-color: $navFocus; }

/* Header */
QLabel#heading { font-size: $titleFont; font-weight: 600; color: $text; }
QLabel#subheading { font-size: $smallFont; color: $muted; }
QFrame#segment { background: $segBg; border: 1px solid $segBorder; border-radius: 14px; }
QPushButton[seg="true"] {
    background: transparent; color: $segText; border: 2px solid transparent; border-radius: 10px;
    min-height: 32px; padding: 0 14px; font-size: $smallFont; font-weight: 600;
}
QPushButton[seg="true"]:hover { color: $text; }
QPushButton[seg="true"]:checked { background: $segActive; color: $segActiveText; }
QPushButton[seg="true"]:focus { border-color: $accent; }
QPushButton[seg="true"]:checked:focus { border-color: $accent; }

/* Cards and text */
QFrame#card {
    background: $card; border: $cardBorderWidth solid $cardBorder; border-radius: 16px;
}
QLabel#section { font-size: $sectionFont; font-weight: 600; color: $text; }
QLabel#muted { color: $muted; }
QLabel#tag {
    color: $accentText; background: $accentSoft; border-radius: 10px;
    padding: 3px 10px; font-size: $smallFont; font-weight: 600;
}
QLabel#value {
    color: $accentText; background: $accentSoft; border-radius: 9px;
    padding: 2px 10px; font-weight: 600; min-width: 30px;
}

/* Video */
QLabel#video {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 $videoTop, stop:1 $videoBottom);
    border: 1px solid $videoBorder; border-radius: 16px; color: $videoText; font-size: 21px;
}
QLabel#source { color: $muted; padding: 4px 0; font-size: $smallFont; }

/* Status */
QLabel#status {
    font-weight: 600; font-size: 21px; padding: 12px; border-radius: 14px;
    border: 1px solid transparent; border-left: 3px solid $idleBar;
    background: $idleBg; color: $idleText;
}
QLabel#status[tone="ok"] { background: $okBg; color: $okText; border-left-color: $okBar; }
QLabel#status[tone="warn"] { background: $warnBg; color: $warnText; border-left-color: $warnBar; }
QLabel#status[tone="alarm"] { background: $alarmBg; color: $alarmText; border-left-color: $alarmBar; }

/* Buttons */
QPushButton {
    background: $btn; color: $btnText; border: $btnBorderWidth solid $btnBorder; border-radius: 12px;
    min-height: $controlHeight; padding: 0 16px; font-weight: 500;
}
QPushButton:hover { background: $btnHover; border-color: $accent; }
QPushButton:pressed { background: $btnPressed; }
QPushButton:focus { border: 2px solid $accent; }
QPushButton:disabled { background: $btnDisabled; color: $btnDisabledText; border-color: $btnDisabled; }
QPushButton#primary {
    background: $primaryTop;
    color: $primaryText; border: 2px solid transparent; border-radius: 14px;
    min-height: $actionHeight; font-weight: 600;
}
QPushButton#primary:hover {
    background: $primaryHoverTop;
}
QPushButton#primary:pressed { background: $primaryBottom; }
QPushButton#primary:focus { border-color: $primaryFocus; }
QPushButton#primary:disabled { background: $btnDisabled; color: $btnDisabledText; border-color: $btnDisabled; }
QPushButton#reset { color: $danger; border-color: $dangerBorder; min-height: $actionHeight; }
QPushButton#reset:hover { background: $dangerHover; border-color: $danger; }
QPushButton#reset:focus { border-color: $danger; }

/* Inputs */
QLineEdit, QComboBox {
    background: $inputBg; color: $text; border: 1px solid $inputBorder; border-radius: 12px;
    min-height: $controlHeight; padding: 0 14px;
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

QTextEdit#notificationResults {
    color: $muted; background: $card; border: none;
    padding: 0; font-size: $smallFont;
}
QTextEdit { background: $inputBg; color: $text; border: 1px solid $inputBorder; border-radius: 10px; padding: 8px; }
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
    return label(text, "section")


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
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar: brand, navigation, privacy note.
        rail = QFrame()
        rail.setObjectName("sidebar")
        self.rail = rail
        rail.setFixedWidth(244)
        nav = QVBoxLayout(rail)
        nav.setContentsMargins(16, 30, 16, 24)
        nav.setSpacing(8)
        brand = QHBoxLayout()
        brand.setSpacing(12)
        self.brand_mark = label("")
        mark = self.brand_mark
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
        self.arc_navigation = ArcNavigation(self.navigation, PAGES, navigation_icon, self.colors)
        nav.addWidget(self.arc_navigation)
        root.addWidget(rail)

        # Header: page title with subtitle, theme switch.
        content = QVBoxLayout()
        content.setContentsMargins(28, 24, 28, 20)
        content.setSpacing(24)
        root.addLayout(content, 1)
        heading = QVBoxLayout()
        heading.setContentsMargins(0, 0, 0, 0)
        heading.setSpacing(2)
        self.title = label("", "heading")
        self.subtitle = label("", "subheading")
        heading.addWidget(self.title)
        self.subtitle.hide()
        header = QHBoxLayout()
        header.addLayout(heading)
        header.addStretch()

        self.theme_keys = list(THEMES)
        self.theme_picker = ChevronComboBox()
        self.theme_picker.setAccessibleName("外观主题")
        for key in self.theme_keys:
            self.theme_picker.addItem(THEMES[key][0], key)
        self.theme_picker.setFixedWidth(108)
        header.addWidget(self.theme_picker)
        self.care_button = QPushButton("关怀模式")
        self.care_button.setObjectName("careMode")
        self.care_button.setCheckable(True)
        self.care_button.setAccessibleDescription("放大文字和操作控件，减少切换动画")
        self.care_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.care_button.setChecked(self.preferences.value("care_mode", False, type=bool) is True)
        self.care_button.toggled.connect(self.toggle_care_mode)
        header.addWidget(self.care_button)
        content.addLayout(header)

        self.page_animation = None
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

        saved_theme = self.preferences.value("theme", "day", type=str)
        initial = self.theme_keys.index(saved_theme) if saved_theme in self.theme_keys else 0
        self.theme_picker.setCurrentIndex(initial)
        self.theme_picker.currentIndexChanged.connect(self.apply_theme)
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
        if self.page_animation is not None:
            self.page_animation.stop()
            self.pages.setGraphicsEffect(None)
            self.page_animation.deleteLater()
            self.page_animation = None
        changed = self.pages.currentIndex() != index
        self.pages.setCurrentIndex(index)
        self.navigation.button(index).setChecked(True)
        self.navigation.button(index).setFocus(Qt.FocusReason.MouseFocusReason)
        if changed and not self.care_button.isChecked():
            effect = QGraphicsOpacityEffect(self.pages)
            self.pages.setGraphicsEffect(effect)
            self.page_animation = QPropertyAnimation(effect, b"opacity", self)
            self.page_animation.setDuration(160)
            self.page_animation.setStartValue(0.82)
            self.page_animation.setEndValue(1.0)
            self.page_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
            self.page_animation.finished.connect(lambda: self.pages.setGraphicsEffect(None))
            self.page_animation.start()

    def set_theme(self, theme):
        """Switch to a theme by key: "day", "night" or "contrast"."""
        if theme in self.theme_keys:
            self.theme_picker.setCurrentIndex(self.theme_keys.index(theme))

    def apply_theme(self, _index=None):
        theme = self.theme_picker.currentData()
        self.colors = dict(THEMES[theme][1])
        care = self.care_button.isChecked()
        if care:
            self.colors.update(font="20px", titleFont="30px", sectionFont="21px",
                               smallFont="17px", logFont="18px", controlHeight="48px", actionHeight="52px")
        self.setStyleSheet(STYLE.substitute(self.colors) + "\nQPushButton#careMode:checked { background: "
                           + self.colors["accentSoft"] + "; border-color: " + self.colors["accent"] + "; }")
        self.arc_navigation.colors = self.colors
        self.arc_navigation.care_mode = care
        for nav_button in self.arc_navigation.buttons:
            nav_button.animation.stop()
            nav_button.set_emphasis(float(nav_button.isChecked()))
        self.arc_navigation.position_buttons()
        self.arc_navigation.update()
        self.rail.setFixedWidth(264 if care else 244)
        ChevronComboBox.chevron_color = QColor(self.colors["muted"])
        self.apply_icons()
        self.preferences.setValue("theme", theme)

    def toggle_care_mode(self, enabled):
        self.preferences.setValue("care_mode", enabled)
        if enabled and self.page_animation is not None:
            self.page_animation.stop()
            self.pages.setGraphicsEffect(None)
        self.apply_theme()

    def apply_icons(self):
        for index, button in enumerate(self.navigation.buttons()):
            button.setIcon(navigation_icon(index, self.colors))
        for button, kind, role in self._glyphs:
            icon = glyph(kind, self.colors[role])
            disabled = glyph(kind, self.colors["btnDisabledText"])
            icon.addPixmap(disabled.pixmap(QSize(44, 44)), QIcon.Mode.Disabled)
            button.setIcon(icon)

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

        actions, action_layout = card(spacing=10)
        actions.setMinimumWidth(262)
        action_layout.addWidget(section_title("当前状态"))
        self.status_label = label("", "status")
        self.status_label.setWordWrap(True)
        action_layout.addWidget(self.status_label)
        self.set_status("正在启动", "idle")
        action_layout.addWidget(section_title("邮件通知"))
        self.notification_results = QTextEdit()
        self.notification_results.setObjectName("notificationResults")
        self.notification_results.setAccessibleName("邮件通知结果")
        self.notification_results.setReadOnly(True)
        self.notification_results.setPlainText("暂无告警通知")
        self.notification_results.setFixedHeight(64)
        action_layout.addWidget(self.notification_results)
        action_layout.addSpacing(8)
        self.call_btn = self.action_button("语音询问", "mic", "primaryText", "primary")
        self.call_btn.setEnabled(False)
        action_layout.addWidget(self.call_btn)
        self.call_btn.setAccessibleDescription("询问老人是否需要帮助。")
        self.snap_btn = self.action_button("保存当前画面", "camera")
        self.snap_btn.setEnabled(False)
        action_layout.addWidget(self.snap_btn)
        action_layout.addSpacing(4)
        self.reset_btn = self.action_button("解除警报", "check", "danger", "reset")
        action_layout.addWidget(self.reset_btn)
        action_layout.addStretch()
        action_scroll = QScrollArea()
        action_scroll.setFrameShape(QFrame.Shape.NoFrame)
        action_scroll.setWidgetResizable(True)
        action_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        action_scroll.setWidget(actions)
        action_scroll.setFixedWidth(282)
        layout.addWidget(action_scroll)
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
