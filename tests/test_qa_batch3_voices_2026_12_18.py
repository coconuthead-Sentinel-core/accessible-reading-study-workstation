"""Regression tests for Batch 3 (Q32 Piper speech clarity & Q33 UK voices).

Verifies:
- Both Piper speak paths (_ftb_read_toggle and read_aloud) route chunks through
  lyceum.reading.piper_utterances() and pass --sentence_silence to piper.exe.
- Voice discovery formats curated US & UK voices via voice_display_label() and
  orders them via sort_voice_filenames().
- End-to-end speech pipeline strips markdown/emojis and caps every utterance
  well below Piper VITS's duration-collapse threshold.
"""
import ast
import os
import unittest

from lyceum.reading import piper_utterances
from lyceum.text_norm import normalize_for_speech

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_APP = os.path.join(_REPO, "sentinel_personal_development.py")


class Batch3VoicePipelineWiringTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(_APP, encoding="utf-8") as f:
            cls.src = f.read()
        cls.tree = ast.parse(cls.src)

    def _bookreader_method_src(self, name: str) -> str:
        for cls_node in ast.walk(self.tree):
            if isinstance(cls_node, ast.ClassDef) and cls_node.name == "BookReader":
                for item in cls_node.body:
                    if isinstance(item, ast.FunctionDef) and item.name == name:
                        return ast.get_source_segment(self.src, item) or ""
        raise AssertionError(f"BookReader.{name} not found")

    def test_ftb_read_toggle_splits_piper_utterances_and_adds_sentence_silence(self):
        body = self._bookreader_method_src("_ftb_read_toggle")
        self.assertIn("piper_utterances", body)
        self.assertIn("--sentence_silence", body)

    def test_speak_piper_splits_piper_utterances_and_adds_sentence_silence(self):
        body = self._bookreader_method_src("_speak_piper")
        self.assertIn("piper_utterances", body)
        self.assertIn("--sentence_silence", body)

    def test_voice_picker_uses_friendly_labels_and_curated_sort(self):
        init_src = self._bookreader_method_src("__init__")
        self.assertIn("sort_voice_filenames", init_src)
        self.assertIn("voice_display_label", init_src)

    def test_end_to_end_gps_markdown_paragraph_clean_and_short(self):
        raw = (
            "You're remembering something real from the GPS era (like Garmin's "
            "famous Australian voice, Karen Jacobsen, who later became Australian "
            "Siri, and TomTom's voice packs) and from voice-UX research: "
            "**humans have a very low tolerance for an annoying or robotic voice.** "
            "Even when two tools do the exact same job, people leave a calm, "
            "pleasant voice turned *on* — and mute or abandon a grating one within "
            "minutes.\n"
            "- 🎧 **Sentinel is a companion you actually listen to** — especially "
            "after a 12-hour shift → check items 2–5."
        )
        cleaned = normalize_for_speech(raw)
        utterances = piper_utterances(cleaned)
        self.assertGreaterEqual(len(utterances), 3)
        for u in utterances:
            self.assertLessEqual(len(u), 220)
            self.assertNotIn("*", u)
            self.assertNotIn("🎧", u)
            self.assertNotIn("—", u)
            self.assertNotIn("→", u)
        joined = " ".join(utterances)
        self.assertIn("twelve-hour shift", joined)
        self.assertIn("two to five", joined)


if __name__ == "__main__":
    unittest.main()
