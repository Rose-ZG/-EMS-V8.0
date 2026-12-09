import os
import unittest
from unittest.mock import Mock, patch

from PySide6.QtCore import QAbstractAnimation, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from ui.dashboard import MainDashboard


class DashboardNavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.values = {}
        preferences = Mock()
        preferences.value.side_effect = lambda key, default=None, **kwargs: self.values.get(key, default)
        preferences.setValue.side_effect = self.values.__setitem__
        with patch("ui.dashboard.QSettings", return_value=preferences):
            self.window = MainDashboard()
        self.window.resize(1000, 680)
        self.window.show()
        self.addCleanup(self.window.deleteLater)
        self.addCleanup(self.window.close)

    def test_rapid_navigation_releases_effect_and_preserves_keyboard_access(self):
        for index in (1, 2, 0, 3, 2):
            self.window.navigation.button(index).click()
            QTest.qWait(15)
        QTest.qWait(300)
        self.assertEqual(self.window.pages.currentIndex(), 2)
        self.assertEqual(self.window.navigation.checkedId(), 2)
        self.assertIsNone(self.window.pages.graphicsEffect())
        target = self.window.navigation.button(1)
        target.setFocus(Qt.FocusReason.TabFocusReason)
        QTest.keyClick(target, Qt.Key.Key_Space)
        self.assertEqual(self.window.pages.currentIndex(), 1)

    def test_care_mode_persists_and_disables_navigation_animation(self):
        self.window.care_button.click()
        self.assertIs(self.values["care_mode"], True)
        self.assertEqual(self.window.colors["font"], "20px")
        self.window.navigation.button(2).click()
        self.assertIsNone(self.window.pages.graphicsEffect())
        selected = self.window.navigation.button(2)
        self.assertEqual(selected.animation.state(), QAbstractAnimation.State.Stopped)
        self.assertEqual(selected.get_emphasis(), 1.0)
        self.window.care_button.click()
        self.assertIs(self.values["care_mode"], False)
        self.assertEqual(self.window.colors["font"], "16px")
