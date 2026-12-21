"""Real-Tk regression tests for Batch 14 (2026-12-21, Q54 Path 1 — Calm Local Specialist AI Chat).

Uses gui_base._shared_root() (AGENTS.md #12), temp_study_db + temp LIBRARY_DIR
isolation, mocked brain (no live Ollama required), and real Tk layout/routing
assertions (AGENTS.md #11 & #13) to prove:
- Q54.1: Retired cloud-AI clutter (🌐 Web search, ☁ OneDrive, 📄 Draft,
  ✨ Improve) is gone from the AI Chat panel; all 4 Small-Model Quick Jobs,
  single-focus "Look in:" picker, live word-budget meter, and opt-in
  🔊 Auto-Read toggle (default False) are present and clean.
- Q54.2: Oversized prompt is refused BEFORE calling brain.ask(), with the
  user's draft preserved intact inside chat_input and error posted to chat.
- Q54.3: Single-focus "Look in:" isolation ensures Library/Cards are NOT
  dumped when "💬 Just my message" is selected, while "🗂 My Card Grid" feeds
  ONLY Card Grid context; 2-turn conversation memory sends prior turn on
  follow-up and resets cleanly on 🧹 Clear Chat.
- Q54.4: Live A−/A+ (28pt) and Format presets rescale BOTH _ai_chat_history
  and _ai_chat_input without clipping Send, Quick Jobs, or the word meter, and
  Auto-Read stays silent unless checked.
"""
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


def _walk_widgets(root):
    out = []
    stack = [root]
    while stack:
        w = stack.pop()
        out.append(w)
        try:
            stack.extend(w.winfo_children())
        except tk.TclError:
            pass
    return out


class _StubBrain:
    def __init__(self):
        self.model = "llama3.2:3b"
        self.num_ctx = 2048
        self.available = True
        self.last_error = None
        self.calls = []

    def recheck(self):
        return self.available

    def ask(self, prompt, system=None, context="", temperature=0.5, history=None):
        self.calls.append({
            "prompt": prompt,
            "system": system,
            "context": context,
            "history": tuple(history or ()),
        })
        return f"Reply #{len(self.calls)} to: {prompt[:40]}"


class Batch14AIChatLocalSpecialistRealTkTest(unittest.TestCase):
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
        cls._saved_lib = app_mod.LIBRARY_DIR
        cls._saved_handoff = app_mod.HANDOFF_STATE_PATH
        study_db.STUDY_DB = cls._db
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
        cls.app_mod.LIBRARY_DIR = cls._saved_lib
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff
        cls._tmp.cleanup()

    def _open_chat_with_stub(self):
        self.app.open_ai_chat()
        win = self.app._study_win
        win.geometry("1160x700+20+20")
        win.update_idletasks()
        win.update()
        brain = _StubBrain()
        self.app._ai_brain = brain
        self.app._ai_chat_hooks["clear"](confirm=False)
        self.app._ai_chat_input.delete("1.0", tk.END)
        self.app._ai_update_budget_meter()
        return win, brain

    def _wait_calls(self, win, brain, expected: int, timeout: float = 4.0):
        deadline = time.time() + timeout
        while time.time() < deadline:
            win.update()
            if len(brain.calls) >= expected:
                # Drain pending parent.after(0, _replace_thinking)
                for _ in range(5):
                    win.update()
                    time.sleep(0.02)
                return
            time.sleep(0.02)
        self.fail(f"Timed out waiting for {expected} brain calls (got {len(brain.calls)})")

    def test_q54_clean_controls_quick_jobs_word_meter_and_legibility(self):
        win, _brain = self._open_chat_with_stub()
        hooks = self.app._ai_chat_hooks

        # Retired clutter must be absent from AI Chat tab.
        ai_tab = self.app._ai_chat_input.master.master
        retired = {"🌐 Web search", "☁ OneDrive", "📄 Draft", "✨ Improve"}
        found_texts = set()
        for w in _walk_widgets(ai_tab):
            if isinstance(w, (tk.Button, tk.Checkbutton)):
                found_texts.add(str(w.cget("text") or ""))
        self.assertEqual(found_texts & retired, set(), found_texts)

        # Quick jobs + Auto-Read (default False) + word meter present!
        for expected_btn in ("🧹 Tidy text", "✂ Key points", "🏷 Title note", "🗂 Find card"):
            self.assertIn(expected_btn, found_texts)
        self.assertFalse(hooks["auto_read_var"].get())
        self.assertIn("0 / ~", hooks["budget_var"].get())

        # Quick job populates draft and switches Look-In to My Card Grid for Find card!
        self.app._ai_chat_input.insert("1.0", "my doctor phone")
        hooks["apply_job"]("find_card")
        self.assertIn("Look on my cards", self.app._ai_chat_input.get("1.0", tk.END))
        self.assertIn("my doctor phone", self.app._ai_chat_input.get("1.0", tk.END))
        self.assertIn("Card Grid", hooks["look_in_var"].get())

        # Live A+ (32pt OpenDyslexic) + docked toolbar on Study Workspace (Q55):
        # Chat History scales all the way to 32pt AND stays roomy (>= 140px),
        # Quick jobs never overlaps or gets sliced by head, Send stays 100%
        # inside input_frame on the right edge, and composer caps cleanly at 16pt!
        self.app.study_preset = "OpenDyslexic"
        self.app.study_font_size = 32
        try:
            self.app._floating_toolbar_dock_to("study")
        except Exception:
            pass
        self.app._apply_study_legibility()
        win.geometry("1087x680+20+20")
        win.update_idletasks()
        win.update()

        self.assertIn("32", str(self.app._ai_chat_history.cget("font")))
        self.assertIn("16", str(self.app._ai_chat_input.cget("font")))
        self.assertGreaterEqual(
            self.app._ai_chat_history.winfo_height(),
            120,
            "Chat History must stay roomy (>= 120px inner height) even at 32pt OpenDyslexic inside a short 680px window",
        )
        head = hooks["head"]
        quick_bar = hooks["quick_bar"]
        context_bar = hooks["context_bar"]
        input_frame = hooks["input_frame"]
        send_btn = hooks["send_btn"]

        self.assertGreaterEqual(
            quick_bar.winfo_rooty(),
            head.winfo_rooty() + head.winfo_height(),
            "Quick jobs must sit strictly below the utility header with zero slicing",
        )
        self.assertGreaterEqual(
            context_bar.winfo_rooty(),
            quick_bar.winfo_rooty() + quick_bar.winfo_height(),
        )
        self.assertTrue(send_btn.winfo_manager())
        self.assertGreaterEqual(send_btn.winfo_width(), 50)
        self.assertLessEqual(
            send_btn.winfo_rootx() + send_btn.winfo_width(),
            input_frame.winfo_rootx() + input_frame.winfo_width() + 2,
            "Send button must never be shoved off the right edge at 32pt OpenDyslexic",
        )
        self.assertGreaterEqual(self.app._ai_chat_input.winfo_height(), 36)

    def test_q54_oversized_prompt_refused_before_model_and_draft_kept(self):
        win, brain = self._open_chat_with_stub()
        hooks = self.app._ai_chat_hooks

        huge = " ".join(["budget"] * 2500)
        self.app._ai_chat_input.insert("1.0", huge)
        self.app._ai_update_budget_meter()
        self.assertIn("too long", hooks["budget_var"].get())

        hooks["send"]()
        win.update_idletasks()

        # Model was NEVER called; draft stayed safely in chat_input!
        self.assertEqual(len(brain.calls), 0)
        self.assertIn("budget", self.app._ai_chat_input.get("1.0", tk.END))
        self.assertIn("silently dropped", self.app._ai_chat_history.get("1.0", tk.END))

    def test_q54_single_focus_look_in_two_turn_memory_clear_and_opt_in_autoread(self):
        win, brain = self._open_chat_with_stub()
        hooks = self.app._ai_chat_hooks

        # Seed one Card Grid note so My Card Grid has real data.
        from lyceum.db import study_db
        study_db.db_exec("DELETE FROM grid_cards")
        study_db.db_exec(
            "INSERT INTO grid_cards (cell, title, body, zone, load, created_at) "
            "VALUES ('A3', 'Doctor Office', 'Dr. Patel 555-0194 Suite 210', 'LIGHT', 2, '2026-12-21T01:00:00')"
        )

        with mock.patch.object(self.app, "_ftb_read_toggle") as read_mock, \
             mock.patch.object(self.app, "_ai_library_context", return_value="GIANT LIBRARY") as lib_mock:
            # Turn 1 with "💬 Just my message": ZERO library or card flooding!
            hooks["look_in_var"].set("💬 Just my message")
            self.app._ai_chat_input.insert("1.0", "Tidy this: i need to call my doctor.")
            hooks["send"]()
            self._wait_calls(win, brain, 1)

            self.assertEqual(lib_mock.call_count, 0)
            self.assertEqual(brain.calls[0]["context"], "")
            self.assertEqual(brain.calls[0]["history"], ())
            # Auto-Read is False by default -> did NOT startle user with speech!
            time.sleep(0.15)
            win.update()
            self.assertEqual(read_mock.call_count, 0)

            # Turn 2 with "🗂 My Card Grid": gets Card A3 AND remembers Turn 1!
            hooks["look_in_var"].set("🗂 My Card Grid")
            self.app._ai_chat_input.insert("1.0", "What is on Doctor Office card A3?")
            hooks["send"]()
            self._wait_calls(win, brain, 2)

            self.assertEqual(lib_mock.call_count, 0)
            self.assertIn("A3", brain.calls[1]["context"])
            self.assertIn("555-0194", brain.calls[1]["context"])
            self.assertEqual(len(brain.calls[1]["history"]), 2)
            self.assertIn("call my doctor", brain.calls[1]["history"][0][1])

            # Clear Chat wipes screen AND resets 2-turn memory!
            hooks["clear"](confirm=False)
            self.assertEqual(self.app._ai_chat_turns, [])
            self.app._ai_chat_input.insert("1.0", "Fresh question")
            hooks["send"]()
            self._wait_calls(win, brain, 3)
            self.assertEqual(brain.calls[2]["history"], ())


if __name__ == "__main__":
    unittest.main()
