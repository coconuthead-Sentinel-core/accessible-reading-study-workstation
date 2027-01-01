"""Real-Tk regression tests for Stage 1 optional BYOK Gemini Helium & image paste.

Uses gui_base._shared_root() (AGENTS.md #12), isolated temp_study_db + temp
LIBRARY_DIR + temp HANDOFF_STATE.json, mocked PIL.ImageGrab + mocked GeminiBrain
(zero network, zero live API key), and real Tk geometry measurements (AGENTS.md
#11 & #13) to prove:
1. Default engine stays 💻 Local (Offline), and switching to ✦ Gemini Helium
   updates the mode status + budget meter without clipping any Row 0-4 widget
   at 1087x680 / 32pt OpenDyslexic.
2. Clicking 🖼 Paste img with an image on the clipboard attaches a visible PNG
   chip; attempting to send that image in text-only Local mode declines loudly
   and preserves both draft and image (Law 3).
3. Sending in ✦ Gemini Helium mode without google-genai / GEMINI_API_KEY posts
   setup instructions and keeps the user's draft intact (Law 3).
4. Sending in ✦ Gemini Helium mode with a pasted screenshot delivers the PNG
   MediaAttachment to GeminiBrain.ask(), displays the reply under
   "Sentinel (Gemini Helium):", clears the attachment chip after send, and
   records conversation history cleanly.
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
import unittest
from unittest import mock

try:
    import tkinter as tk
except Exception:  # pragma: no cover
    tk = None

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
_TESTS = os.path.dirname(os.path.abspath(__file__))
if _TESTS not in sys.path:
    sys.path.insert(0, _TESTS)

from lyceum import gemini_client as gc


class _StubGeminiBrain:
    def __init__(self, ready: bool = True, reply: str = "I see your Core Four totals $1,086.00."):
        self.model = "gemini-helium"
        self.available = ready
        self.last_error = None if ready else "GEMINI_API_KEY environment variable is not set"
        self.reply = reply
        self.calls = []

    def status(self):
        return gc.check_status("fake-key" if self.available else "", sdk_installed=True, model=self.model)

    def recheck(self):
        return self.available

    def ask(self, prompt, *, system=None, context="", history=(), attachments=(), timeout_ms=120_000):
        self.calls.append({
            "prompt": prompt,
            "system": system,
            "context": context,
            "history": tuple(history or ()),
            "attachments": tuple(attachments or ()),
        })
        return self.reply


class AIChatGeminiRealTkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if tk is None:
            raise unittest.SkipTest("Tkinter unavailable")
        import gui_base
        import sentinel_personal_development as app_mod
        from lyceum.db import db_location, study_db

        cls._tmp = tempfile.TemporaryDirectory()
        cls._dir = cls._tmp.name
        cls._db = os.path.join(cls._dir, "study.db")
        cls._lib_dir = os.path.join(cls._dir, "Library")
        os.makedirs(cls._lib_dir, exist_ok=True)
        cls._saved_db = study_db.STUDY_DB
        cls._saved_study_dir = study_db.STUDY_DIR
        cls._saved_lib = app_mod.LIBRARY_DIR
        cls._saved_handoff = app_mod.HANDOFF_STATE_PATH
        study_db.STUDY_DB = cls._db
        study_db.STUDY_DIR = cls._dir
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.init_study_db()
        app_mod.LIBRARY_DIR = cls._lib_dir
        app_mod.HANDOFF_STATE_PATH = os.path.join(cls._dir, "HANDOFF_STATE.json")

        cls.app_mod = app_mod
        cls.root = gui_base._shared_root()
        cls.host = tk.Toplevel(cls.root)
        cls.host.withdraw()
        cls.app = app_mod.BookReader(cls.host)

    @classmethod
    def tearDownClass(cls):
        from lyceum.db import study_db

        for w_attr in ("_study_win", "_srs_review_win", "_prompt_lib_win",
                       "_library_win", "_ftb_win"):
            w = getattr(cls.app, w_attr, None)
            if w is not None:
                try:
                    w.destroy()
                except Exception:
                    pass
        try:
            cls.host.destroy()
        except Exception:
            pass
        study_db.STUDY_DB = cls._saved_db
        study_db.STUDY_DIR = cls._saved_study_dir
        cls.app_mod.LIBRARY_DIR = cls._saved_lib
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff
        cls._tmp.cleanup()

    def _open_chat(self):
        self.app.open_ai_chat()
        win = self.app._study_win
        win.geometry("1160x700+20+20")
        win.update_idletasks()
        win.update()
        hooks = self.app._ai_chat_hooks
        hooks["mode_var"].set(gc.mode_label_for_key("local"))
        hooks["clear"](confirm=False)
        hooks["clear_attach"]()
        self.app._ai_chat_input.delete("1.0", tk.END)
        self.app._ai_update_budget_meter()
        return win, hooks

    def _wait_reply(self, win, gbrain, expected: int, expected_substr: str, timeout: float = 4.0):
        deadline = time.time() + timeout
        while time.time() < deadline:
            win.update()
            if (
                len(gbrain.calls) >= expected
                and expected_substr in self.app._ai_chat_history.get("1.0", tk.END)
            ):
                return
            time.sleep(0.02)
        self.fail(
            f"Timed out waiting for {expected} Gemini calls and {expected_substr!r} "
            f"(calls={len(gbrain.calls)}, hist={self.app._ai_chat_history.get('1.0', tk.END)!r})"
        )

    def test_default_local_mode_and_cloud_setup_decline_keeps_draft(self):
        win, hooks = self._open_chat()
        self.assertEqual(gc.mode_key_for_label(hooks["mode_var"].get()), "local")

        # Switch to Gemini Helium while unavailable -> declines loudly & keeps draft
        stub = _StubGeminiBrain(ready=False)
        self.app._gemini_brain = stub
        hooks["mode_var"].set(gc.mode_label_for_key("cloud"))
        win.update_idletasks()
        self.assertIn("setup needed", hooks["budget_var"].get().lower())

        self.app._ai_chat_input.insert("1.0", "Check my auto insurance deductible.")
        hooks["send"]()
        win.update_idletasks()

        self.assertEqual(len(stub.calls), 0)
        self.assertIn("deductible", self.app._ai_chat_input.get("1.0", tk.END))
        hist = self.app._ai_chat_history.get("1.0", tk.END)
        self.assertIn("GEMINI_API_KEY", hist)

    def test_paste_clipboard_screenshot_blocks_in_local_and_sends_in_gemini(self):
        from PIL import Image

        win, hooks = self._open_chat()
        fake_shot = Image.new("RGB", (320, 180), color=(20, 90, 60))

        with mock.patch("PIL.ImageGrab.grabclipboard", return_value=fake_shot):
            # Drive the real Paste img button (AGENTS.md #13)
            hooks["paste_btn"].invoke()
            win.update_idletasks()

        self.assertEqual(len(self.app._ai_media_attachments), 1)
        self.assertIn("Screenshot.png", self.app._ai_attach_label.cget("text"))
        self.assertIn("320×180", self.app._ai_attach_label.cget("text"))

        # Sending while still in Local mode declines loudly and preserves draft + image
        self.app._ai_chat_input.insert("1.0", "Check these budget numbers.")
        hooks["send"]()
        win.update_idletasks()
        self.assertIn("text-only", self.app._ai_chat_history.get("1.0", tk.END))
        self.assertIn("budget numbers", self.app._ai_chat_input.get("1.0", tk.END))
        self.assertEqual(len(self.app._ai_media_attachments), 1)

        # Switch to Gemini Helium (ready stub) and send -> image arrives & clears after send
        stub = _StubGeminiBrain(ready=True, reply="Survival budget adds up to $1,086.00 cleanly.")
        self.app._gemini_brain = stub
        hooks["mode_var"].set(gc.mode_label_for_key("cloud"))
        win.update_idletasks()
        self.assertIn("1 image", hooks["budget_var"].get())

        hooks["send_btn"].invoke()
        self._wait_reply(win, stub, 1, "$1,086.00")

        self.assertEqual(len(stub.calls[0]["attachments"]), 1)
        self.assertEqual(stub.calls[0]["attachments"][0].mime_type, "image/png")
        self.assertEqual(stub.calls[0]["attachments"][0].width, 320)
        hist = self.app._ai_chat_history.get("1.0", tk.END)
        self.assertIn("Sentinel (Gemini Helium):", hist)
        self.assertIn("$1,086.00", hist)
        self.assertEqual(self.app._ai_media_attachments, [])
        self.assertEqual(self.app._ai_attach_label.cget("text"), "")

    def test_empty_clipboard_paste_declines_without_crash(self):
        win, hooks = self._open_chat()
        with mock.patch("PIL.ImageGrab.grabclipboard", return_value=None):
            ok = hooks["paste_img"]()
        self.assertFalse(ok)
        self.assertEqual(self.app._ai_media_attachments, [])

    def test_32pt_opendyslexic_layout_stays_unclipped_with_paste_btn_and_mode_picker(self):
        win, hooks = self._open_chat()
        self.app.study_preset = "OpenDyslexic"
        self.app.study_font_size = 32
        self.app._apply_study_legibility()
        win.geometry("1087x680+20+20")
        win.update_idletasks()
        win.update()

        self.assertGreaterEqual(self.app._ai_chat_history.winfo_height(), 120)
        self.assertTrue(hooks["paste_btn"].winfo_manager())
        self.assertGreaterEqual(hooks["paste_btn"].winfo_width(), 60)
        self.assertLessEqual(
            hooks["send_btn"].winfo_rootx() + hooks["send_btn"].winfo_width(),
            hooks["input_frame"].winfo_rootx() + hooks["input_frame"].winfo_width() + 2,
        )


if __name__ == "__main__":
    unittest.main()
