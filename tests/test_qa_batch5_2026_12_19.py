"""Real-Tk layout & contract regression tests for Batch 5 (2026-12-19, Q37–Q40).

Proves with real Tk geometry measurements (AGENTS.md #11 & #12):
- Q37: Five rock-solid curated voices (Amy, Ryan-high, Joe, Cori, Alan),
  retired unstable en_US-ryan-medium filtered out, and backtick emojis stripped.
- Q38: On BOTH the Main Dashboard bar and the Study Workspace bar, `⏹ End` sits
  immediately left of `— Minimize` on the exact same row (`winfo_rooty()`),
  with exact same pixel width and exact same pixel height — both within each
  bar and across the two windows.
- Q39: Study Workspace bar flows Companion -> Study & Notes -> Review -> Library
  with `🤖 AI Chat` at slot #1 and `📝 Study Notes` active at slot #2.
- Q40: Main Dashboard bar leads with `🤖 AI Chat` at slot #1, opens `Check-In`
  active at slot #2, and drops the redundant inline bottom `Chat` / `End` row.
"""
import os
import sys
import tempfile
import unittest
from datetime import date, datetime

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

from lyceum.session_front import (
    STUDY_BAR_ORDER,
    WINDOW_END_LABEL,
    WINDOW_MIN_LABEL,
)
from lyceum.text_norm import normalize_for_speech
from lyceum.tts_voices import DEFAULT_VOICES, RETIRED_VOICES, sort_voice_filenames


def _walk_widgets(root_w):
    out = []
    try:
        children = list(root_w.winfo_children())
    except Exception:
        return out
    for ch in children:
        out.append(ch)
        out.extend(_walk_widgets(ch))
    return out


class Batch5KernelContractsTest(unittest.TestCase):
    """Pure headless proofs for Q37 (5 stable voices + backtick emoji strip)."""

    def test_q37_five_voices_and_retired_ryan_medium_excluded(self):
        self.assertEqual(len(DEFAULT_VOICES), 5)
        self.assertIn("en_US-ryan-high", DEFAULT_VOICES)
        self.assertIn("en_US-joe-medium", DEFAULT_VOICES)
        self.assertNotIn("en_US-ryan-medium", DEFAULT_VOICES)
        self.assertIn("en_US-ryan-medium", RETIRED_VOICES)
        filtered = sort_voice_filenames([
            "en_US-ryan-medium.onnx",
            "en_US-ryan-high.onnx",
            "en_US-joe-medium.onnx",
            "en_US-amy-medium.onnx",
        ])
        self.assertEqual(
            filtered,
            ["en_US-amy-medium.onnx", "en_US-ryan-high.onnx", "en_US-joe-medium.onnx"],
        )

    def test_q37_failing_batch4_sentence_has_no_emojis_or_urls(self):
        sample = (
            "Batch 4 (`Q34` URL/link speech cleaner, `Q35` Speed pill width fix, "
            "plus `PrintWindow` toolbar screenshots showing `🐢 Slowest` and "
            "`🐇 Faster` with zero clipping)."
        )
        cleaned = normalize_for_speech(sample)
        self.assertNotIn("🐢", cleaned)
        self.assertNotIn("🐇", cleaned)
        self.assertIn("Slowest", cleaned)
        self.assertIn("Faster", cleaned)


class RealTkBatch5BarSymmetryTest(unittest.TestCase):
    """Real-Tk coordinate proofs using gui_base._shared_root() & temp DB."""

    @classmethod
    def setUpClass(cls):
        if tk is None:
            raise unittest.SkipTest("Tkinter unavailable")
        import gui_base
        from lyceum.db import db_location, study_db
        import sentinel_personal_development as app_mod

        cls._dir = tempfile.mkdtemp(prefix="qa_batch5_2026_12_19_")
        cls._db = os.path.join(cls._dir, "study.db")
        cls._saved_db = study_db.STUDY_DB
        study_db.STUDY_DB = cls._db
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.init_study_db()

        cls.app_mod = app_mod
        cls._saved_handoff = app_mod.HANDOFF_STATE_PATH
        cls._handoff = os.path.join(cls._dir, "HANDOFF_STATE.json")
        app_mod.HANDOFF_STATE_PATH = cls._handoff

        cls.root = gui_base._shared_root()
        cls.root.geometry("1120x680+20+20")
        cls.root.deiconify()
        cls.app = app_mod.BookReader(cls.root)
        cls.root.update()

    @classmethod
    def tearDownClass(cls):
        from lyceum.db import study_db
        for attr in ("_session_end_win", "_study_win"):
            w = getattr(cls.app, attr, None)
            if w is not None:
                try:
                    w.destroy()
                except Exception:
                    pass
        try:
            cls.app._stop_timer(announce=False)
        except Exception:
            pass
        for child in list(cls.root.winfo_children()):
            try:
                child.destroy()
            except Exception:
                pass
        try:
            cls.root.withdraw()
        except Exception:
            pass
        study_db.STUDY_DB = cls._saved_db
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff

    def _activate_sitting(self):
        state = {
            "session_start_iso": datetime.now().isoformat(timespec="microseconds"),
            "session_start_date": date.today().isoformat(),
            "session_primary_task": "Verify Batch 5 bar symmetry",
        }
        self.assertTrue(self.app._save_handoff_state(state))
        self.app._refresh_session_end_button(state)
        self.root.update()

    def test_q38_q40_main_bar_bookends_and_no_bottom_duplicates(self):
        self._activate_sitting()
        self.root.update_idletasks()

        ai_btn = self.app._main_ai_chat_btn
        end_btn = self.app._session_end_button
        min_btn = self.app._main_min_btn
        self.assertTrue(ai_btn.winfo_manager())
        self.assertTrue(end_btn.winfo_manager())
        self.assertTrue(min_btn.winfo_manager())
        self.assertEqual(str(ai_btn.cget("text")), "🤖 AI Chat")
        self.assertEqual(str(end_btn.cget("text")), WINDOW_END_LABEL)
        self.assertEqual(str(min_btn.cget("text")), WINDOW_MIN_LABEL)

        # AI Chat is at the far left of the Main room bar (left of Check-In).
        tabbar = ai_btn.master
        direct_btns = [
            w for w in tabbar.winfo_children()
            if isinstance(w, tk.Button) and w.winfo_manager()
        ]
        self.assertEqual(str(direct_btns[0].cget("text")), "🤖 AI Chat")
        self.assertEqual(str(direct_btns[1].cget("text")), "Check-In")
        self.assertLess(direct_btns[0].winfo_rootx(), direct_btns[1].winfo_rootx())

        # End sits immediately LEFT of Minimize on the EXACT same row,
        # with EXACT same width and height.
        self.assertLess(end_btn.winfo_rootx(), min_btn.winfo_rootx())
        self.assertEqual(end_btn.winfo_rooty(), min_btn.winfo_rooty())
        self.assertEqual(end_btn.winfo_width(), min_btn.winfo_width())
        self.assertEqual(end_btn.winfo_height(), min_btn.winfo_height())

        # Inline Check-In no longer has a duplicate bottom "🤖 Chat" button.
        start_buttons = [
            str(w.cget("text"))
            for w in _walk_widgets(self.app._ss_frames["start"])
            if isinstance(w, tk.Button)
        ]
        self.assertNotIn("🤖 Chat", start_buttons)
        self.assertNotIn("⏹ End session", start_buttons)

    def test_q38_q39_study_bar_order_and_matched_controls_across_both_bars(self):
        self.app.open_study_workspace()
        self._activate_sitting()
        win = self.app._study_win
        win.update()
        win.update_idletasks()

        study_end = self.app._study_session_end_btn
        study_min = self.app._study_min_btn
        main_end = self.app._session_end_button
        main_min = self.app._main_min_btn

        self.assertTrue(study_end.winfo_manager())
        self.assertTrue(study_min.winfo_manager())
        self.assertEqual(str(study_end.cget("text")), WINDOW_END_LABEL)
        self.assertEqual(str(study_min.cget("text")), WINDOW_MIN_LABEL)

        # Study End sits immediately LEFT of Minimize on the exact same row,
        # with exact same width and height — AND matches the Main bar pixels!
        self.assertLess(study_end.winfo_rootx(), study_min.winfo_rootx())
        self.assertEqual(study_end.winfo_rooty(), study_min.winfo_rooty())
        self.assertEqual(study_end.winfo_width(), study_min.winfo_width())
        self.assertEqual(study_end.winfo_height(), study_min.winfo_height())
        self.assertEqual(study_end.winfo_width(), main_end.winfo_width())
        self.assertEqual(study_end.winfo_height(), main_end.winfo_height())
        self.assertEqual(study_min.winfo_width(), main_min.winfo_width())
        self.assertEqual(study_min.winfo_height(), main_min.winfo_height())

        # Study bar order (Q50): 7 untouched dark Study tabs ->
        # Library -> Review -> Prompts (📂 Open retired to toolbar 🟢 Add).
        flow = self.app._study_tab_buttons["ai_chat"].master
        # Simulate live 2-digit due count badge on owner's 1087 px maximized screen.
        self.app._srs_review_btn.configure(text="🧠 Review (12)")
        win.geometry("1087x600+20+20")
        win.update()
        win.update_idletasks()
        flow.finalize()
        win.update()
        win.update_idletasks()
        actual_labels = [
            str(w.cget("text")).lstrip("▸ ").strip()
            for w in flow._flow_items
        ]
        # Review button may carry a due badge like "🧠 Review (12)"; strip count.
        norm_labels = [
            "🧠 Review" if lbl.startswith("🧠 Review") else lbl
            for lbl in actual_labels
        ]
        self.assertEqual(tuple(norm_labels), STUDY_BAR_ORDER)
        self.assertNotIn("📂 Open", norm_labels)
        self.assertEqual(self.app._study_active_tab, "study_notes")

        # Single-row proof: ALL 10 Study buttons (including Prompts) share
        # Row 0 on a 1087 px screen even with "🧠 Review (12)" active — zero orphan Row 2!
        flow_h = flow.winfo_height()
        first_y = flow._flow_items[0].winfo_y()
        first_h = flow._flow_items[0].winfo_height()
        self.assertLessEqual(flow_h, 38, f"Study bar wrapped onto Row 2 (height={flow_h})")
        for item in flow._flow_items:
            self.assertEqual(
                item.winfo_y(), first_y,
                f"Study tab {item.cget('text')!r} dropped off Row 0 (y={item.winfo_y()} != {first_y})",
            )
            self.assertEqual(
                item.winfo_height(), first_h,
                f"Study tab {item.cget('text')!r} height mismatch ({item.winfo_height()} != {first_h})",
            )
            self.assertLessEqual(
                item.winfo_y() + item.winfo_height(),
                flow_h,
                f"Study tab {item.cget('text')!r} clipped below flow height {flow_h}",
            )

        # Q46: Separate Study active-sitting banner removed; Focus card in the
        # floating toolbar carries the active task everywhere.
        self.assertIsNone(self.app._study_session_end_bar)
        self.assertIn("Verify Batch 5 bar symmetry", self.app._ftb_focus_var.get())

        # When sitting ends, BOTH End buttons disappear while Minimize stays
        # and the Focus card returns to its idle prompt.
        self.app._refresh_session_end_button({})
        self.root.update_idletasks()
        self.assertEqual(main_end.winfo_manager(), "")
        self.assertEqual(study_end.winfo_manager(), "")
        self.assertTrue(main_min.winfo_manager())
        self.assertTrue(study_min.winfo_manager())
        self.assertIn("No active sitting", self.app._ftb_focus_var.get())


if __name__ == "__main__":
    unittest.main()
