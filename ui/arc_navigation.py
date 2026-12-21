import math

from PySide6.QtCore import QEasingCurve, Property, QPropertyAnimation, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QPushButton, QWidget


class GlassNavigationButton(QPushButton):
    """Native, keyboard-accessible button with an animated glass selection."""

    def __init__(self, icon, text, parent):
        super().__init__(icon, text, parent)
        self._emphasis = 0.0
        self.keyboard_focus = False
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.animation = QPropertyAnimation(self, b"emphasis", self)
        self.animation.setDuration(220)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(self.animate_selection)

    def get_emphasis(self):
        return self._emphasis

    def set_emphasis(self, value):
        self._emphasis = value
        self.parentWidget().position_buttons()
        self.update()

    emphasis = Property(float, get_emphasis, set_emphasis)

    def animate_selection(self, checked):
        self.animation.stop()
        target = float(checked)
        if self.parentWidget().care_mode:
            self.set_emphasis(target)
            return
        self.animation.setStartValue(self._emphasis)
        self.animation.setEndValue(target)
        self.animation.start()

    def focusInEvent(self, event):
        self.keyboard_focus = event.reason() in (
            Qt.FocusReason.TabFocusReason, Qt.FocusReason.BacktabFocusReason,
            Qt.FocusReason.ShortcutFocusReason,
        )
        super().focusInEvent(event)
        self.update()

    def focusOutEvent(self, event):
        self.keyboard_focus = False
        super().focusOutEvent(event)
        self.update()

    def paintEvent(self, event):
        panel = self.parentWidget()
        colors = panel.colors
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        bounds = QRectF(self.rect()).adjusted(2, 2, -2, -3)
        if self._emphasis > 0:
            painter.save()
            painter.setOpacity(self._emphasis)
            shadow = bounds.translated(0, 2)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(0, 0, 0, 12))
            painter.drawRoundedRect(shadow, 16, 16)
            if colors["cardBorderWidth"] == "2px":
                painter.setBrush(QColor(colors["navActive"]))
            else:
                glass = QLinearGradient(bounds.topLeft(), bounds.bottomRight())
                dark = QColor(colors["sideTop"]).lightness() < 128
                glass.setColorAt(0, QColor(255, 255, 255, 62 if dark else 230))
                glass.setColorAt(1, QColor(255, 255, 255, 18 if dark else 100))
                painter.setBrush(glass)
            dark = QColor(colors["sideTop"]).lightness() < 128
            painter.setPen(QPen(QColor(255, 255, 255, 70 if dark else 245), 1))
            painter.drawRoundedRect(bounds, 16, 16)
            painter.restore()
        elif self.underMouse():
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(colors["navHover"]))
            painter.drawRoundedRect(bounds, 14, 14)
        if self.keyboard_focus:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(colors["navFocus"]), 1.5))
            painter.drawRoundedRect(bounds, 16, 16)
        font = QFont(self.font())
        font.setPixelSize((19 if panel.care_mode else 15) + round(self._emphasis * 3))
        font.setWeight(QFont.Weight.DemiBold if self.isChecked() else QFont.Weight.Normal)
        painter.setFont(font)
        painter.setPen(QColor(colors["navActiveText"] if self.isChecked() else colors["sideMuted"]))
        offset = 1 if self.isDown() else 0
        icon_size = 23 if panel.care_mode else 20
        state = QIcon.State.On if self.isChecked() else QIcon.State.Off
        self.icon().paint(painter, 15, (self.height() - icon_size) // 2 + offset,
                          icon_size, icon_size, state=state)
        painter.drawText(self.rect().adjusted(45, offset, -8, 0), Qt.AlignmentFlag.AlignVCenter, self.text())


class ArcNavigation(QWidget):
    """A shallow arc of ruler ticks behind real navigation controls."""

    def __init__(self, group, pages, icon_factory, colors, parent=None):
        super().__init__(parent)
        self.colors = colors
        self.care_mode = False
        self.setMinimumHeight(310)
        self.buttons = []
        for index, (title, _subtitle) in enumerate(pages):
            button = GlassNavigationButton(icon_factory(index, colors), title, self)
            group.addButton(button, index)
            self.buttons.append(button)

    def position_buttons(self):
        for index, button in enumerate(self.buttons):
            y = 38 + index * 67
            curve = math.sin((index / 3) * math.pi)
            x = 24 + round(curve * 30) - round(button.get_emphasis() * 8)
            height = (54 if self.care_mode else 46) + round(button.get_emphasis() * 8)
            button.setGeometry(x, y - height // 2, self.width() - x - 4, height)

    def resizeEvent(self, event):
        self.position_buttons()
        super().resizeEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = QColor(self.colors["sideMuted"])
        for tick in range(37):
            t = tick / 36
            y = 10 + t * 258
            x = 6 + math.sin(t * math.pi) * 27
            color.setAlpha(125 if tick % 3 == 0 else 48)
            painter.setPen(QPen(color, 1))
            length = 9 if tick % 3 == 0 else 4
            painter.drawLine(int(x), int(y), int(x + length), int(y))
