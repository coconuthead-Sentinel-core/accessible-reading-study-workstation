"""GATE-04: the neural voices were gone and the app never said so."""
import os
import tempfile
import unittest

from lyceum import tts_status


class AvailabilityTest(unittest.TestCase):

    def _tree(self, exe=True, vdir=True, model=True):
        d = tempfile.mkdtemp()
        piper = os.path.join(d, "piper.exe")
        voices = os.path.join(d, "voices")
        if exe:
            open(piper, "w").close()
        if vdir:
            os.makedirs(voices, exist_ok=True)
            if model:
                open(os.path.join(voices, "en_US-amy.onnx"), "w").close()
        return piper, voices

    def test_a_complete_install_is_available_and_silent(self):
        """An app that announces every WORKING feature trains the user
        to ignore its messages."""
        piper, voices = self._tree()
        self.assertTrue(tts_status.is_available(piper, voices))
        self.assertEqual(tts_status.describe(piper, voices), "")
        self.assertEqual(tts_status.status_line(piper, voices), "")

    def test_the_owners_actual_state_is_reported(self):
        """piper.exe exists: False / voices/ is a directory: False."""
        piper, voices = self._tree(exe=False, vdir=False)
        self.assertFalse(tts_status.is_available(piper, voices))
        msg = tts_status.describe(piper, voices)
        self.assertIn("speech engine and its voices are not installed", msg)

    def test_an_engine_with_no_models_is_as_mute_as_no_engine(self):
        piper, voices = self._tree(model=False)
        self.assertFalse(tts_status.is_available(piper, voices))
        self.assertIn("no voice files", tts_status.describe(piper, voices))

    def test_models_with_no_engine_are_distinguished(self):
        """Three causes, three repairs. Collapsing them into one vague
        message hides which one applies."""
        piper, voices = self._tree(exe=False)
        self.assertIn("speech engine is not",
                      tts_status.describe(piper, voices))

    def test_every_failure_names_the_script_that_fixes_it(self):
        """Telling someone a thing is missing without telling them how
        to get it back is half a message."""
        for kwargs in ({"exe": False}, {"vdir": False}, {"model": False},
                       {"exe": False, "vdir": False}):
            piper, voices = self._tree(**kwargs)
            with self.subTest(**kwargs):
                self.assertIn(tts_status.INSTALLER,
                              tts_status.describe(piper, voices))

    def test_every_failure_says_what_is_being_used_instead(self):
        """The owner was silently served a lower-quality voice. He must
        be told that is what is happening."""
        piper, voices = self._tree(exe=False, vdir=False)
        self.assertIn("Windows voice", tts_status.describe(piper, voices))

    def test_an_unreadable_folder_is_reported_not_crashed_on(self):
        self.assertFalse(tts_status.is_available("\x00bad", "\x00bad"))

    def test_the_picker_entry_reads_as_a_warning_not_a_voice(self):
        """It sits in a list of things that can speak. It must not look
        like one of them."""
        self.assertTrue(tts_status.MISSING_ENTRY.startswith("⚠"))
        self.assertIn("not installed", tts_status.MISSING_ENTRY)


if __name__ == "__main__":
    unittest.main()
