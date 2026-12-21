"""Real-Tk regression tests for Batch 13 (2026-12-20, Q53 Option A).

Uses gui_base._shared_root() (AGENTS.md #12), temp_study_db + temp LIBRARY_DIR
isolation, and real Tk layout + click-path assertions (AGENTS.md #11 & #13)
to prove:
- Q53.1: Floating Toolbar docks cleanly to Memory Review ("srs_review"),
  enrolls _srs_card_text for ▶ Read (with working "ftb_reading" highlight on
  the disabled Text surface) and live A−/A+ / Format rescaling, keeps buttons
  unclipped even at 28pt, and returns the toolbar to "main" on close.
- Q53.2: Confusing Anki labels ("1  Again", "2  Hard", "3  Good", "4  Easy")
  are replaced by plain-English companion buttons with live FSRS comeback
  timing ("1  Still learning", "2  Tough", "3  Got it!", "4  Know it cold")
  plus the 1-line companion helper explaining it is a memory timer, not a test.
- Q53.3: Rating a card keeps the comeback confirmation banner visible on the
  next card (fixing the vanishing feedback bug), Traffic Light 🔴 Delete
  safely retires (suspends) the active card and updates the queue/badge, and
  deleting a term in Glossary retires its Memory Review card immediately so
  stale terms never haunt the deck.
"""
import os
import sys
import tempfile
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


class Batch13MemoryReviewCompanionRealTkTest(unittest.TestCase):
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

        for w_attr in ("_srs_review_win", "_prompt_lib_win", "_library_win",
                       "_study_win", "_ftb_win"):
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

    def setUp(self):
        # Reset glossary + SRS tables before each test.
        if getattr(self.app, "_srs_review_win", None) is not None:
            try:
                self.app._srs_review_win.destroy()
            except Exception:
                pass
            self.app._srs_review_win = None
            self.app._srs_card_text = None
            self.app._srs_review_hooks = None
        for tbl in ("memory_review_log", "memory_cards", "memory_decks", "glossary"):
            self.app._db_exec(f"DELETE FROM {tbl}")
        # Seed 3 clean real-life Glossary entries.
        now = "2026-12-20T10:00:00"
        for term, defn in (
            ("APR", "Annual percentage rate — the yearly cost of borrowing money."),
            ("Co-pay", "The fixed flat fee you pay at a doctor visit."),
            ("Deductible", "The amount you pay out of pocket before insurance starts paying."),
        ):
            self.app._db_exec(
                "INSERT INTO glossary (term, definition, source, created_at, updated_at) "
                "VALUES (?,?,?,?,?)",
                (term, defn, "test", now, now),
            )

    def test_q53_docked_toolbar_read_target_legibility_and_companion_labels(self):
        self.app.open_srs_review()
        win = self.app._srs_review_win
        self.assertIsNotNone(win)
        win.geometry("1160x680+20+20")
        win.update_idletasks()
        win.update()

        # 1. Floating Toolbar docked directly to Memory Review.
        self.assertEqual(self.app._ftb_dock_target, "srs_review")
        card_txt = self.app._srs_card_text
        self.assertIsInstance(card_txt, tk.Text)
        self.assertIs(self.app._mic_target, card_txt)
        self.assertIs(self.app._ftb_last_focus_target, card_txt)

        # Highlight tag works cleanly on the read-only Text widget for ▶ Read!
        self.app._ftb_paint_read_highlight(card_txt, "1.0", "1.3")
        self.assertTrue(card_txt.tag_ranges("ftb_reading"))
        self.app._ftb_clear_read_highlight()

        # 2. Reveal answer -> plain-English companion buttons + timing + helper!
        hooks = self.app._srs_review_hooks
        hooks["show"]()
        win.update_idletasks()
        win.update()

        btn_texts = [b.cget("text") for b in hooks["rate_btns"]]
        self.assertTrue(btn_texts[0].startswith("1  Still learning\n("), btn_texts)
        self.assertTrue(btn_texts[1].startswith("2  Tough\n("), btn_texts)
        self.assertTrue(btn_texts[2].startswith("3  Got it!\n("), btn_texts)
        self.assertTrue(btn_texts[3].startswith("4  Know it cold\n("), btn_texts)
        for legacy in ("1  Again", "2  Hard", "3  Good", "4  Easy"):
            self.assertNotIn(legacy, btn_texts)

        helper = hooks["helper_var"].get()
        self.assertIn("Not a test", helper)
        self.assertIn("when to bring it back", helper)

        # 3. Live A+ font scaling (28pt) resizes card_txt without clipping buttons!
        self.app.study_font_size = 28
        self.app._apply_study_legibility()
        win.update_idletasks()
        win.update()
        self.assertIn("28", str(card_txt.cget("font")))
        for b in hooks["rate_btns"]:
            self.assertTrue(b.winfo_manager())
            self.assertGreaterEqual(b.winfo_height(), 30)

        # 4. Closing Memory Review returns the docked toolbar cleanly to "main".
        win.event_generate("<Destroy>")
        # Invoke real close handler via WM_DELETE_WINDOW protocol callback.
        self.app.open_srs_review()
        win2 = self.app._srs_review_win
        self.assertEqual(self.app._ftb_dock_target, "srs_review")
        close_cmd = win2.protocol("WM_DELETE_WINDOW")
        win2.tk.call(close_cmd)
        self.assertEqual(self.app._ftb_dock_target, "main")

    def test_q53_feedback_persists_after_rating_and_red_delete_retires_card(self):
        self.app.open_srs_review()
        win = self.app._srs_review_win
        win.update_idletasks()
        hooks = self.app._srs_review_hooks

        first_term = hooks["state"]["current"].front
        hooks["show"]()
        hooks["rate"](3)  # "3  Got it!"
        win.update_idletasks()

        # Feedback banner MUST remain visible on the next card (no instant wipe)!
        fb = hooks["feedback_var"].get()
        self.assertIn(first_term, fb)
        self.assertIn("bring it back", fb)
        # Advanced to second card cleanly.
        second_card = hooks["state"]["current"]
        self.assertIsNotNone(second_card)
        self.assertNotEqual(second_card.front, first_term)

        # Traffic Light 🔴 Delete retires second_card safely (suspended=1, row kept).
        with mock.patch.object(self.app_mod.messagebox, "askyesno", return_value=True):
            self.app._ftb_action_remove()
        win.update_idletasks()

        retired_row = self.app._db_query(
            "SELECT suspended FROM memory_cards WHERE card_id=?",
            (second_card.card_id,),
        )
        self.assertEqual(retired_row, [(1,)])
        self.assertIn("Retired", hooks["feedback_var"].get())
        self.assertIn(second_card.front, hooks["feedback_var"].get())
        # Third card is now active.
        third_card = hooks["state"]["current"]
        self.assertIsNotNone(third_card)
        self.assertNotEqual(third_card.card_id, second_card.card_id)

    def test_q53_glossary_delete_retires_matching_review_card(self):
        # Open Review once so Glossary cards sync into memory_cards.
        self.app.open_srs_review()
        win = self.app._srs_review_win
        win.update_idletasks()
        svc = self.app._srs_service()
        self.assertEqual(svc.stats().due_now, 3)

        # Simulate deleting "Deductible" from Glossary via _delete_glossary_selected.
        self.app.open_study_workspace()
        self.app._show_study_tab("glossary")
        self.app._refresh_tab_glossary()
        idx = next(
            i for i, rec in enumerate(self.app._glossary_records)
            if rec[1] == "Deductible"
        )
        self.app._glossary_listbox.selection_clear(0, tk.END)
        self.app._glossary_listbox.selection_set(idx)
        with mock.patch.object(self.app_mod.messagebox, "askyesno", return_value=True):
            self.app._delete_glossary_selected()

        # Card is immediately retired (suspended=1) and due_now drops 3 -> 2!
        self.assertEqual(svc.stats().due_now, 2)
        rows = self.app._db_query(
            "SELECT suspended FROM memory_cards WHERE source_kind='glossary' AND source_ref='Deductible'"
        )
        self.assertEqual(rows, [(1,)])


if __name__ == "__main__":
    unittest.main()
