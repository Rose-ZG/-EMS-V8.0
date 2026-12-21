import importlib.util
import os

from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QTextEdit, QVBoxLayout

from modules._resource import resource_path
from ui.dashboard import THEMES


def dialog_stylesheet(colors):
    """Dialog styling that reuses the dashboard's "清晨" palette."""
    return f"""
    QDialog {{ background: {colors["bg"]}; }}
    QLabel {{ color: {colors["text"]}; font-size: 16px; }}
    QLabel#title {{ font-size: 22px; font-weight: 700; }}
    QLabel#body {{ color: {colors["muted"]}; }}
    QTextEdit {{
        background: {colors["logBg"]}; color: {colors["logText"]};
        border: 1px solid {colors["logBorder"]}; border-radius: 12px; padding: 10px 12px;
        font-size: 14px;
        font-family: "Cascadia Mono", "Consolas", "DejaVu Sans Mono",
                     "Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC";
    }}
    QPushButton {{
        background: {colors["btn"]}; color: {colors["btnText"]};
        border: 1px solid {colors["btnBorder"]}; border-radius: 10px;
        min-height: 36px; padding: 0 20px; font-size: 16px; font-weight: 600;
    }}
    QPushButton:hover {{ background: {colors["btnHover"]}; border-color: {colors["accent"]}; }}
    QPushButton:focus {{ border: 2px solid {colors["accent"]}; }}
    QPushButton#primary {{
        background: {colors["primaryBottom"]}; color: {colors["primaryText"]};
        border: 2px solid {colors["primaryBottom"]};
    }}
    QPushButton#primary:hover {{
        background: {colors["primaryTop"]}; border-color: {colors["primaryTop"]};
    }}
    QScrollBar:vertical {{ background: transparent; width: 10px; margin: 6px 2px 6px 0; }}
    QScrollBar::handle:vertical {{ background: {colors["scroll"]}; border-radius: 5px; min-height: 40px; }}
    QScrollBar::handle:vertical:hover {{ background: {colors["scrollHover"]}; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
    """


class SetupDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("EMS Setup Check")
        self.resize(560, 360)
        self.setStyleSheet(dialog_stylesheet(THEMES["day"][1]))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(12)

        title = QLabel("Some runtime pieces are missing.")
        title.setObjectName("title")
        layout.addWidget(title)

        body = QLabel(
            "The app can still start in a limited mode, but AI, voice, or hardware features may stay disabled until these items are added."
        )
        body.setObjectName("body")
        body.setWordWrap(True)
        body.setMinimumWidth(1)  # let the label wrap instead of widening the dialog
        layout.addWidget(body)

        details = QTextEdit()
        details.setReadOnly(True)
        details.setPlainText("\n".join(self.missing_items()))
        layout.addWidget(details, 1)

        buttons = QHBoxLayout()
        buttons.setSpacing(12)
        buttons.addStretch()

        continue_button = QPushButton("Continue")
        continue_button.setObjectName("primary")
        continue_button.clicked.connect(self.accept)
        buttons.addWidget(continue_button)

        exit_button = QPushButton("Exit")
        exit_button.clicked.connect(self.reject)
        buttons.addWidget(exit_button)

        layout.addLayout(buttons)

    @classmethod
    def missing_items(cls):
        items = []

        if not os.path.exists(resource_path(".env")):
            items.append("Missing .env file for SMTP settings.")
        if not os.path.exists(resource_path("models/whisper-small")):
            items.append("Missing local Whisper model directory: models/whisper-small")
        if not os.path.exists(resource_path("models/piper")):
            items.append("Missing local piper model directory: models/piper")

        for module_name in ("ultralytics", "torch", "faster_whisper", "sounddevice", "serial", "dotenv"):
            if importlib.util.find_spec(module_name) is None:
                items.append(f"Missing Python package: {module_name}")

        return items or ["No setup issues detected."]

    @classmethod
    def needs_setup(cls):
        return cls.missing_items() != ["No setup issues detected."]
