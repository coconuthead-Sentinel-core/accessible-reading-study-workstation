"""Real-Tk & static regression tests for the 2026-12-18 First-Screen QA Batch.

Covers defects Q1–Q23 plus the three owner decisions:
- Session End 3-box form (no grab_set, mic/clipboard wired, End session in Study)
- Option B Real Archive (atomic archive, hidden at 0 leftovers, View/Restore/Delete)
- Unified left-to-right room bar, Matrix/Planner in Planning, no phantom timer,
  visible optional Focus Timer on Matrix.

Uses gui_base._shared_root() (AGENTS.md #12) and isolates study_db.STUDY_DB
and HANDOFF_STATE_PATH to a temp directory (never touches live files).
"""
import ast
import json
import os
import sqlite3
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

_APP = os.path.join(_REPO, "sentinel_personal_development.py")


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


class StaticContractBatch20261218Test(unittest.TestCase):
    """Static checks for AST-verifiable Q1–Q23 contracts."""

    @classmethod
    def setUpClass(cls):
        with open(_APP, encoding="utf-8") as f:
            cls.src = f.read()
        cls.tree = ast.parse(cls.src)

    def _func(self, name):
        for n in ast.walk(self.tree):
            if isinstance(n, ast.FunctionDef) and n.name == name:
                return n
        raise AssertionError(f"{name} not found")

    def test_ink_passes_hex_white_so_wcag_dark_ink_actually_works(self):
        import sentinel_personal_development as app_mod
        self.assertEqual(app_mod._ink(app_mod.ACCENT_GREEN), app_mod.BG_DARK)
        self.assertEqual(app_mod._ink(app_mod.ACCENT_AMBER), app_mod.BG_DARK)
        self.assertEqual(app_mod._ink(app_mod.ACCENT_GOLD), app_mod.BG_DARK)
        self.assertEqual(app_mod._ink(app_mod.BG_DARK), "#ffffff")

    def test_session_end_has_no_grab_set_and_drops_tasks_remaining_box(self):
        fn = self._func("open_session_end_wizard")
        calls = [n.func.attr for n in ast.walk(fn)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
        self.assertNotIn("grab_set", calls,
                         "Session End regained grab_set() — freezes floating toolbar")
        self.assertIn("_attach_clipboard_menu", calls)
        strs = {n.value for n in ast.walk(fn)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        self.assertNotIn("Tasks remaining / unfinished", strs)
        self.assertIn("Tasks completed this session", strs)
        self.assertIn("Blockers (be specific)", strs)
        self.assertIn("Next session's primary task", strs)

    def test_ask_text_and_lead_editor_enroll_mic_and_kp_enter(self):
        for fn_name in ("_ask_text", "_open_scoreboard_editor"):
            fn = self._func(fn_name)
            strs = {n.value for n in ast.walk(fn)
                    if isinstance(n, ast.Constant) and isinstance(n.value, str)}
            self.assertIn("<KP_Enter>", strs, f"{fn_name} missing <KP_Enter>")
            self.assertIn("<Escape>", strs, f"{fn_name} missing <Escape>")
            # Every _attach_clipboard_menu call in these two editors must set
            # track_for_mic=True (not False).
            for call in ast.walk(fn):
                if (isinstance(call, ast.Call)
                        and isinstance(call.func, ast.Attribute)
                        and call.func.attr == "_attach_clipboard_menu"):
                    for kw in call.keywords:
                        if kw.arg == "track_for_mic":
                            self.assertIs(kw.value.value, True,
                                          f"{fn_name} regressed to track_for_mic=False")

    def test_tabbar_carries_ai_chat_and_all_seven_rooms_in_left_to_right_order(self):
        fn = self._func("_build_session_start_panel")
        texts = []
        for call in sorted((n for n in ast.walk(fn) if isinstance(n, ast.Call)),
                           key=lambda node: (node.lineno, node.col_offset)):
            if (isinstance(call.func, ast.Attribute) and call.func.attr == "Button"
                    and call.args and isinstance(call.args[0], ast.Name)
                    and call.args[0].id == "tabbar"):
                texts.extend(kw.value.value for kw in call.keywords
                             if kw.arg == "text" and isinstance(kw.value, ast.Constant))
        self.assertEqual(
            texts,
            [
                "🤖 AI Chat",
                "Check-In",
                "🏰 City Gates",
                "🎯 Goals",
                "📋 Plan",
                "💰 Treasury",
                "📊 Track",
                "📓 Study",
            ],
        )
        strs = {n.value for n in ast.walk(fn)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        self.assertNotIn("More rooms:", strs)
        self.assertNotIn("Treasury follows Ideas.", strs)
        self.assertNotIn("Timer (min):", strs)
        self.assertNotIn("Begin Session  ▶", strs)


class RealTkBatch20261218Test(unittest.TestCase):
    """Real-Tk integration proofs using gui_base._shared_root() and isolated temp DB."""

    @classmethod
    def setUpClass(cls):
        if tk is None:
            raise unittest.SkipTest("Tkinter unavailable")
        import gui_base
        from lyceum.db import db_location, study_db
        import sentinel_personal_development as app_mod

        cls._dir = tempfile.mkdtemp(prefix="qa_batch_2026_12_18_")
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
        cls.app = app_mod.BookReader(cls.root)
        cls.root.update()

    @classmethod
    def tearDownClass(cls):
        from lyceum.db import study_db
        for attr in ("_session_end_win", "_archive_viewer_win", "_planning_win",
                     "_matrix_win", "_planner_win", "_scoreboard_editor_win",
                     "_study_win"):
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
        study_db.STUDY_DB = cls._saved_db
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff

    def setUp(self):
        # Reset temp DB tables + handoff JSON cleanly before each test.
        con = sqlite3.connect(self._db)
        con.execute("DELETE FROM archived_work")
        con.execute("DELETE FROM planner_tasks")
        con.execute("DELETE FROM eisenhower")
        con.execute("DELETE FROM lead_measure_marks")
        con.commit()
        con.close()
        if os.path.exists(self._handoff):
            os.unlink(self._handoff)
        self.app._stop_timer(announce=False)
        if getattr(self.app, "_refresh_session_briefing", None):
            self.app._refresh_session_briefing()
        self.app._refresh_session_end_button({})
        self.root.update()

    def test_q5_q6_q7_q8_q9_session_end_wizard_and_study_bar(self):
        now_iso = datetime.now().isoformat(timespec="microseconds")
        state = {
            "session_start_iso": now_iso,
            "session_start_date": date.today().isoformat(),
            "session_primary_task": "Verify end-of-session flow",
        }
        self.assertTrue(self.app._save_handoff_state(state))
        self.app.open_study_workspace()
        self.app._refresh_session_end_button(state)
        self.root.update_idletasks()

        # Q9 / Q38 / Q46: End control appears on BOTH top bars and Focus card
        # inside the floating toolbar displays the active sitting task.
        self.assertIsNone(self.app._study_session_end_bar)
        self.assertIn("Verify end-of-session flow", self.app._ftb_focus_var.get())
        self.assertTrue(self.app._study_session_end_btn.winfo_manager())
        self.assertTrue(self.app._session_end_button.winfo_manager())

        # Open Session End wizard: must NOT grab, must have 3 inputs + hook.
        self.app.open_session_end_wizard()
        self.root.update_idletasks()
        win = self.app._session_end_win
        self.assertIsNotNone(win)
        self.assertIsNone(win.grab_current(), "Session End must not hold grab_set")
        self.assertIsNotNone(getattr(self.app, "_ftb_inline_input", None))

        widgets = _walk_widgets(win)
        texts = [w for w in widgets if isinstance(w, tk.Text)]
        entries = [w for w in widgets if isinstance(w, tk.Entry)]
        self.assertEqual(len(texts), 2, "Expected 2 Text blocks (completed, blockers)")
        self.assertEqual(len(entries), 1, "Expected 1 Entry (next primary task)")
        for field in (*texts, *entries):
            self.assertTrue(field.bind("<Button-3>"), "Missing right-click menu")

        # Fill all 3 fields and invoke Save handoff button.
        texts[0].insert("1.0", "Finished QA walk")
        texts[1].insert("1.0", "None")
        entries[0].insert(0, "Next sitting goal")
        save_btn = next(
            w for w in widgets
            if isinstance(w, tk.Button) and "Save handoff" in str(w.cget("text"))
        )
        self.assertEqual(str(save_btn.cget("fg")), self.app_mod.BG_DARK)
        save_btn.invoke()
        self.root.update_idletasks()

        # Handoff saved, End session hidden in both places, hook cleared.
        saved = self.app._load_handoff_state()
        self.assertEqual(saved["tasks_completed"], "Finished QA walk")
        self.assertEqual(saved["next_session_primary_task"], "Next sitting goal")
        self.assertEqual(saved["session_primary_task"], "Next sitting goal")
        self.assertIn("No active sitting", self.app._ftb_focus_var.get())
        self.assertEqual(self.app._study_session_end_btn.winfo_manager(), "")
        self.assertEqual(self.app._session_end_button.winfo_manager(), "")
        self.assertIsNone(getattr(self.app, "_ftb_inline_input", None))

    def test_q11_q12_q13_scoreboard_card_contrast_and_editor(self):
        # Mark first lead measure done -> green card must use dark ink.
        rows = self.app._db_query(
            "SELECT id FROM lead_measures WHERE active=1 ORDER BY sort_order, id")
        self.assertTrue(rows)
        mid = rows[0][0]
        self.app._toggle_lead_measure(mid)
        self.root.update_idletasks()
        card = self.app._scoreboard_card_by_id[mid]
        self.assertEqual(str(card.cget("takefocus")), "1")
        self.assertTrue(card.bind("<space>"))
        self.assertTrue(card.bind("<Return>"))
        for lbl in [w for w in card.winfo_children() if isinstance(w, tk.Label)]:
            self.assertEqual(str(lbl.cget("fg")), self.app_mod.BG_DARK)

        # Open editor -> hook registered, <KP_Enter> & <Escape> bound, no grab.
        self.app._open_scoreboard_editor()
        self.root.update_idletasks()
        ewin = self.app._scoreboard_editor_win
        self.assertIsNotNone(ewin)
        self.assertIsNone(ewin.grab_current())
        self.assertTrue(ewin.bind("<KP_Enter>"))
        self.assertTrue(ewin.bind("<Escape>"))
        self.assertIsNotNone(getattr(self.app, "_ftb_inline_input", None))
        ewin.destroy()
        self.app._scoreboard_editor_win = None

    def test_q15_real_archive_hides_at_zero_and_restores_items(self):
        # Initially 0 leftovers -> Archive leftover work button is hidden.
        self.app._refresh_session_briefing()
        self.root.update_idletasks()
        self.assertEqual(self.app._archive_leftover_btn.winfo_manager(), "")

        # Seed 1 Do Now open line + 1 open planner task -> button appears.
        now_iso = datetime.now().isoformat()
        today_iso = date.today().isoformat()
        self.app._db_exec(
            "INSERT OR REPLACE INTO eisenhower (quadrant, body, updated_at) "
            "VALUES ('do', ?, ?)", ("[ ] Call pharmacy", now_iso))
        self.app._planner_insert_task(today_iso, "Review schedule")
        self.app._refresh_session_briefing()
        self.root.update_idletasks()
        self.assertTrue(self.app._archive_leftover_btn.winfo_manager())

        # Click Archive leftover work -> moves both into archived_work, hides btn.
        self.app._archive_leftover_btn.invoke()
        self.root.update_idletasks()
        self.assertEqual(self.app._archive_leftover_btn.winfo_manager(), "")
        arch_rows = self.app._db_query("SELECT source, body FROM archived_work")
        self.assertEqual(len(arch_rows), 2)
        self.assertIn("(2)", str(self.app._view_archive_btn.cget("text")))

        # Open View archive -> restore first item -> returns to active list.
        self.app._open_archived_work_viewer()
        self.root.update_idletasks()
        awin = self.app._archive_viewer_win
        self.assertIsNotNone(awin)
        self.assertIsNone(awin.grab_current())
        widgets = _walk_widgets(awin)
        lb = next(w for w in widgets if isinstance(w, tk.Listbox))
        self.assertEqual(lb.size(), 2)
        lb.selection_set(0)
        restore_btn = next(
            w for w in widgets
            if isinstance(w, tk.Button) and "Restore" in str(w.cget("text"))
        )
        restore_btn.invoke()
        self.root.update_idletasks()
        self.assertEqual(lb.size(), 1)
        remaining_arch = self.app._db_query("SELECT COUNT(*) FROM archived_work")[0][0]
        self.assertEqual(remaining_arch, 1)
        awin.destroy()
        self.app._archive_viewer_win = None

    def test_q17_q18_q19_primary_task_persists_mic_declines_readonly_and_notes_save(self):
        # Q17: edited session_primary_task wins over older next_session_primary_task.
        self.app._save_handoff_state({
            "session_primary_task": "Edited draft task",
            "next_session_primary_task": "Old previous handoff task",
            "session_notes": "Line one\nLine two",
        })
        host = tk.Frame(self.root)
        self.app._build_session_start_panel(host, dismiss=lambda: None)
        self.root.update_idletasks()
        task_entry, notes_text = self.app._session_setup_widgets
        self.assertEqual(task_entry.get(), "Edited draft task")

        # Q19: Session notes has a paired Scrollbar and toolbar Save flushes.
        notes_siblings = notes_text.master.winfo_children()
        self.assertTrue(any(isinstance(w, tk.Scrollbar) for w in notes_siblings))
        notes_text.insert(tk.END, "\nLine three")
        self.app._set_mic_target(notes_text)
        self.assertTrue(self.app._session_setup_save_from_toolbar())
        reloaded = self.app._load_handoff_state()
        self.assertIn("Line three", reloaded["session_notes"])

        # Q18: clicking read-only Last session + starting mic declines cleanly.
        readonly_boxes = [
            w for w in _walk_widgets(host)
            if isinstance(w, tk.Text) and str(w.cget("state")) == "disabled"
        ]
        self.assertTrue(readonly_boxes)
        self.app._study_set_read_target(readonly_boxes[0])
        was_whisper = self.app_mod.HAS_WHISPER
        self.app_mod.HAS_WHISPER = True
        try:
            self.app._start_mic()
        finally:
            self.app_mod.HAS_WHISPER = was_whisper
        self.assertFalse(self.app.is_listening)
        self.assertIn("read-only", self.app.status_var.get().lower())
        host.destroy()

    def test_q22_q23_planning_has_matrix_and_matrix_has_optional_visible_timer(self):
        # Plan hub includes Priority Table and Weekly Schedule doors.
        self.app.open_planning_hub()
        self.root.update_idletasks()
        pwin = self.app._planning_win
        self.assertIsNotNone(pwin)
        btn_texts = [
            str(w.cget("text")) for w in _walk_widgets(pwin)
            if isinstance(w, tk.Button)
        ]
        self.assertIn("🎯 Priority Table", btn_texts)
        self.assertIn("🗓 Weekly Schedule", btn_texts)
        pwin.destroy()
        self.app._planning_win = None

        # Opening Priority Table exposes a real visible, non-starved Focus Timer.
        self.app.open_matrix_room()
        self.root.update()
        self.root.update_idletasks()
        mwin = self.app._matrix_win
        self.assertIsNotNone(mwin)
        self.assertIsNotNone(self.app.timer_button)
        self.assertTrue(self.app.timer_button.winfo_exists())
        self.assertTrue(self.app.timer_button.winfo_manager())
        # Measure real width & right edge against the Priority Table window.
        btn_w = self.app.timer_button.winfo_width()
        win_w = mwin.winfo_width()
        btn_right = (self.app.timer_button.winfo_rootx()
                     - mwin.winfo_rootx() + btn_w)
        self.assertGreaterEqual(btn_w, 40, "Focus Timer button starved/clipped")
        self.assertLessEqual(btn_right, win_w, "Focus Timer clips past right edge")
        self.assertFalse(self.app._timer_running)
        self.assertIn("Timer", str(self.app.timer_button.cget("text")))
        # Starting and stopping the visible timer works cleanly.
        self.app.timer_button.invoke()
        self.root.update_idletasks()
        self.assertTrue(self.app._timer_running)
        self.assertIn("Stop", str(self.app.timer_button.cget("text")))
        self.app.timer_button.invoke()
        mwin.destroy()
        self.app._matrix_win = None
        self.root.update_idletasks()
        self.assertFalse(self.app._timer_running)
        self.assertEqual(self.app.timer_display_var.get(), "00:00")


if __name__ == "__main__":
    unittest.main()
