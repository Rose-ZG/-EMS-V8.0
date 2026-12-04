import unittest
from unittest.mock import Mock

import numpy as np

from modules.ai_engine import VideoWorker, confirms_safety


class VoiceConfirmationTests(unittest.TestCase):
    def test_only_complete_clear_replies_cancel(self):
        for reply in ("我没事。", "不用帮忙！", "I’m FINE!", "No, thanks.", "I don't need help."):
            with self.subTest(reply=reply):
                self.assertTrue(confirms_safety(reply))

    def test_danger_and_ambiguous_replies_do_not_cancel(self):
        for reply in (
            "", "   ", "no", "ok", "not fine", "not okay", "I’m fine?",
            "Nobody can help me", "I'm fine, but please call a doctor",
            "没事，帮我叫医生", "我不是没事", "不用，现在帮我一下", "听不清楚",
        ):
            with self.subTest(reply=reply):
                self.assertFalse(confirms_safety(reply))

    def test_worker_emits_one_decision_and_cleans_up(self):
        for case in ("safe", "mixed", "silent", "missing", "tts-failed", "tts-error", "asr-error", "follow-up-error"):
            with self.subTest(case=case):
                worker = VideoWorker()
                worker.is_interacting = True
                worker.fall_history.append(1.0)
                self.addCleanup(worker.deleteLater)
                alert = Mock()
                cancel = Mock()
                worker.emergency_call_signal.connect(alert)
                worker.cancel_alarm_signal.connect(cancel)
                assistant = Mock()
                assistant.speak.return_value = case != "tts-failed"
                assistant.record_and_transcribe.return_value = {
                    "safe": "我没事。",
                    "mixed": "没事，帮我叫医生",
                }.get(case, "")
                if case == "tts-error":
                    assistant.speak.side_effect = RuntimeError("speaker disconnected")
                if case == "asr-error":
                    assistant.record_and_transcribe.side_effect = RuntimeError("microphone disconnected")
                if case == "follow-up-error":
                    assistant.speak.side_effect = [True, RuntimeError("speaker disconnected")]
                worker.assistant = None if case == "missing" else assistant

                frame = np.zeros((2, 2, 3), dtype=np.uint8)
                worker.handle_emergency(frame)

                if case == "safe":
                    cancel.assert_called_once_with()
                    alert.assert_not_called()
                else:
                    cancel.assert_not_called()
                    alert.assert_called_once()
                    self.assertIs(alert.call_args.args[0], frame)
                if case in {"tts-failed", "tts-error"}:
                    assistant.record_and_transcribe.assert_not_called()
                self.assertFalse(worker.is_interacting)
                self.assertFalse(worker.fall_history)
