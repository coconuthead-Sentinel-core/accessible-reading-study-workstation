"""Headless & real-Tk regression tests for QA Batch 17 (2026-12-29).

Covers:
- #1 Primary task word-wrap, multi-line paste normalization (no glued words),
  and full-text Focus card wrapping without early ellipsis truncation.
- #3 Journal + Study Notes draft-until-Save parity (Green Add opens a blank
  draft with 0 DB writes, no silent autosave, Yellow Save inserts new/updates
  existing supporting multiple entries per day, Study Notes Yellow Save writes
  SQLite study_note_entries instead of NOTES_FILE).
- #4 Intention dialog pre-fills from saved primary task without NameError.
- #5 Quick Start & Focus Block moved to end of Plan Hub; softer wording
  ("Ready when you are").
- #6 Goals + Your Compass consolidation (if_then & measurement added to goals;
  Your Compass shows read-only Goal summary + only If-Then & Measurement).
- #7 + #8 (Phase 1) Today's Goals clearer title/instruction + persistent
  Goal context bar & per-goal carried-over daily 10-step lists.
"""
from __future__ import annotations

import os
import sqlite3
import sys
import unittest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from lyceum import draft_state, focus_arrival, paste_norm, ten_goals_view, toolbar_layout
from lyceum.db import study_db


class Batch17PureCoreTest(unittest.TestCase):
    """Part 1: Pure-core & additive SQLite migration tests (zero Tk)."""

    def test_paste_normalization_prevents_glued_words(self):
        self.assertEqual(paste_norm.normalize_single_line_paste(None), "")
        self.assertEqual(
            paste_norm.normalize_single_line_paste("Fix entry field\nand paste\r\nusing\npseudocode"),
            "Fix entry field and paste using pseudocode",
        )
        self.assertEqual(
            paste_norm.normalize_single_line_paste("line1\u2028line2\t\tline3"),
            "line1 line2 line3",
        )
        self.assertEqual(paste_norm.single_line_wrap_rows("short", chars_per_line=58), 2)
        self.assertEqual(paste_norm.single_line_wrap_rows("x" * 180, chars_per_line=58), 4)

    def test_wrap_focus_full_keeps_long_task_readable_without_early_ellipsis(self):
        measure = lambda s: len(s) * 9
        long_task = (
            "🎯 Verify Journal Add, Study Notes Save, Intention dialog, "
            "Your Compass summary, and Today's Goals per-goal step carry-over "
            "across the entire Batch 17 walkthrough without cutting off text"
        )
        wrapped, rows = toolbar_layout.wrap_focus_full(
            long_task, max_width=450, measure_fn=measure, min_lines=2, max_lines=6)
        self.assertGreater(rows, 2)
        self.assertLessEqual(rows, 6)
        self.assertFalse(wrapped.endswith("…"))
        self.assertEqual(" ".join(wrapped.splitlines()), long_task)

        short_wrapped, short_rows = toolbar_layout.wrap_focus_full(
            "🎯 Short task", max_width=450, measure_fn=measure, min_lines=2, max_lines=6)
        self.assertEqual(short_wrapped, "🎯 Short task")
        self.assertEqual(short_rows, 2)

    def test_draft_state_machine_for_journal_and_study_notes(self):
        # Study note untouched stamp counts as blank (prevents ghost rows)
        stamp = "Tue Dec 29, 2026 · 06:00 — "
        self.assertTrue(draft_state.is_study_note_blank(stamp, "", auto_stamp=stamp))
        self.assertTrue(draft_state.is_study_note_blank("", "   ", auto_stamp=stamp))
        self.assertFalse(
            draft_state.is_study_note_blank(stamp + "CNA notes", "", auto_stamp=stamp))
        self.assertFalse(
            draft_state.is_study_note_blank(stamp, "Body text", auto_stamp=stamp))

        # Green Add: warns if unsaved non-blank text, else opens blank draft
        self.assertEqual(draft_state.plan_add_action(None, True, False), "warn_unsaved")
        self.assertEqual(draft_state.plan_add_action(5, True, False), "warn_unsaved")
        self.assertEqual(draft_state.plan_add_action(5, False, False), "open_blank_draft")
        self.assertEqual(draft_state.plan_add_action(None, False, True), "open_blank_draft")
        self.assertEqual(draft_state.plan_add_action(None, True, True), "open_blank_draft")

        # Yellow Save: refuses blank new draft, inserts new, updates open
        self.assertEqual(draft_state.plan_save_action(None, True), "refuse_empty")
        self.assertEqual(draft_state.plan_save_action(None, False), "insert")
        self.assertEqual(draft_state.plan_save_action(7, False), "update")
        self.assertEqual(draft_state.plan_save_action(7, True), "update")

    def test_focus_greeting_softened_to_ready_when_you_are(self):
        self.assertEqual(focus_arrival.focus_greeting(False), "")
        self.assertEqual(focus_arrival.focus_greeting(True), "Ready when you are")

    def test_todays_goals_instruction_and_goal_context_helpers(self):
        self.assertNotIn("memory", ten_goals_view.GOALS_INSTRUCTION.lower())
        self.assertNotIn("already true", ten_goals_view.GOALS_INSTRUCTION.lower())
        self.assertIn("goal", ten_goals_view.GOALS_INSTRUCTION.lower())
        self.assertEqual(
            ten_goals_view.format_goal_context_label(""),
            "🎯 Working on: General / All Goals",
        )
        self.assertEqual(
            ten_goals_view.format_goal_context_label("Pass CNA exam"),
            "🎯 Working on: Pass CNA exam",
        )
        choices = ten_goals_view.build_goal_picker_choices([
            (4, "Pass CNA exam\nExtra line"),
            (9, "Pay rent ahead"),
        ])
        self.assertEqual(choices[0], (0, "General / All Goals"))
        self.assertEqual(choices[1], (4, "Pass CNA exam"))
        self.assertEqual(choices[2], (9, "Pay rent ahead"))
        self.assertEqual(ten_goals_view.resolve_active_goal_id(9, [0, 4, 9]), 9)
        self.assertEqual(ten_goals_view.resolve_active_goal_id(99, [0, 4, 9]), 0)
        self.assertEqual(ten_goals_view.resolve_active_goal_id("bad", [0, 4]), 0)
        note = ten_goals_view.format_today_goal_archive_note(
            "Call testing center", 2, "2026-12-29", "Pass CNA exam")
        self.assertIn("Pass CNA exam", note)
        self.assertIn("Call testing center", note)

    def test_additive_migrations_for_goals_compass_and_goal_daily_steps(self):
        with study_db.temp_study_db() as tmp:
            con = sqlite3.connect(tmp)
            # Pre-Batch-17 `goals` table without if_then/measurement + legacy row
            con.execute("""CREATE TABLE goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT '',
                life_area TEXT NOT NULL DEFAULT 'mental',
                why TEXT NOT NULL DEFAULT '',
                obstacles TEXT NOT NULL DEFAULT '',
                skills_needed TEXT NOT NULL DEFAULT '',
                people_needed TEXT NOT NULL DEFAULT '',
                action_plan TEXT NOT NULL DEFAULT '',
                target_date TEXT NOT NULL DEFAULT '',
                progress INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'active',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL)""")
            con.execute(
                "INSERT INTO goals (title, life_area, why, obstacles, created_at, updated_at) "
                "VALUES ('Renew CNA', 'career', 'Steady income', 'Time', 't', 't')"
            )
            con.commit()
            con.close()

            study_db.init_study_db()

            con = sqlite3.connect(tmp)
            gcols = {r[1] for r in con.execute("PRAGMA table_info(goals)").fetchall()}
            self.assertIn("if_then", gcols)
            self.assertIn("measurement", gcols)
            row = con.execute(
                "SELECT title, if_then, measurement FROM goals WHERE title='Renew CNA'"
            ).fetchone()
            self.assertEqual(row, ("Renew CNA", "", ""))

            # goal_daily_steps exists and supports multiple goals on the same date
            con.execute(
                "INSERT INTO goal_daily_steps (goal_id, entry_date, goals, created_at, updated_at) "
                "VALUES (1, '2026-12-29', 'I study ch 1', 't', 't')"
            )
            con.execute(
                "INSERT INTO goal_daily_steps (goal_id, entry_date, goals, created_at, updated_at) "
                "VALUES (2, '2026-12-29', 'I pay rent', 't', 't')"
            )
            con.commit()
            cnt = con.execute(
                "SELECT COUNT(*) FROM goal_daily_steps WHERE entry_date='2026-12-29'"
            ).fetchone()[0]
            self.assertEqual(cnt, 2)
            con.close()


class Batch17RealTkIntegrationTest(unittest.TestCase):
    """Part 2: Real-Tk proofs for all 7 Batch 17 items using gui_base._shared_root()."""

    @classmethod
    def setUpClass(cls):
        import shutil
        import tempfile
        import tkinter as tk
        _tests = os.path.dirname(os.path.abspath(__file__))
        if _tests not in sys.path:
            sys.path.insert(0, _tests)
        import gui_base
        import sentinel_personal_development as app_mod

        cls.tk = tk
        cls._shutil = shutil
        cls._app_mod = app_mod
        cls._db_ctx = study_db.temp_study_db()
        cls._db_ctx.__enter__()
        cls._tmp = tempfile.mkdtemp(prefix="sentinel_batch17_")
        cls._saved = {
            "HANDOFF_STATE_PATH": app_mod.HANDOFF_STATE_PATH,
            "SESSION_STATE_PATH": app_mod.SESSION_STATE_PATH,
            "_QA_DEBUG_LOG": app_mod._QA_DEBUG_LOG,
            "LIBRARY_DIR": app_mod.LIBRARY_DIR,
            "NOTES_FILE": app_mod.NOTES_FILE,
            "STUDY_DIR": app_mod.STUDY_DIR,
            "study_db_dir": study_db.STUDY_DIR,
        }
        app_mod.HANDOFF_STATE_PATH = os.path.join(cls._tmp, "HANDOFF_STATE.json")
        app_mod.SESSION_STATE_PATH = os.path.join(cls._tmp, "session.json")
        app_mod._QA_DEBUG_LOG = os.path.join(cls._tmp, "qa_debug.log")
        app_mod.LIBRARY_DIR = os.path.join(cls._tmp, "library")
        os.makedirs(app_mod.LIBRARY_DIR, exist_ok=True)
        app_mod.NOTES_FILE = os.path.join(cls._tmp, "notes.md")
        app_mod.STUDY_DIR = cls._tmp
        study_db.STUDY_DIR = cls._tmp

        cls.root = gui_base._shared_root()
        for ch in list(cls.root.winfo_children()):
            try:
                ch.destroy()
            except Exception:
                pass
        cls.root.geometry("1120x740+20+20")
        cls.app = app_mod.BookReader(cls.root)
        cls.root.update_idletasks()

    @classmethod
    def tearDownClass(cls):
        for attr in ("_study_win", "_idea_win", "_v2mom_win", "_ten_goals_win",
                     "_planning_win", "_focus_win", "_matrix_win"):
            w = getattr(cls.app, attr, None)
            if w is not None:
                try:
                    w.destroy()
                except Exception:
                    pass
        for ch in list(cls.root.winfo_children()):
            try:
                ch.destroy()
            except Exception:
                pass
        for k, v in cls._saved.items():
            if k == "study_db_dir":
                study_db.STUDY_DIR = v
            else:
                setattr(cls._app_mod, k, v)
        cls._db_ctx.__exit__(None, None, None)
        cls._shutil.rmtree(cls._tmp, ignore_errors=True)

    @staticmethod
    def _walk(widget):
        out = []
        for ch in widget.winfo_children():
            out.append(ch)
            out.extend(Batch17RealTkIntegrationTest._walk(ch))
        return out

    def test_01_primary_task_wraps_normalizes_multiline_paste_and_full_focus_card(self):
        tk = self.tk
        task_entry, _notes = self.app._session_setup_widgets
        self.assertIsInstance(task_entry, tk.Text)
        self.assertEqual(str(task_entry.cget("wrap")), "word")

        # Multi-line paste via clipboard <<Paste>> must convert newlines to spaces
        task_entry.delete(0, tk.END)
        self.root.clipboard_clear()
        self.root.clipboard_append("Fix entry field\nand paste\r\nusing\npseudocode")
        self.root.update_idletasks()
        task_entry._on_paste()
        self.root.update_idletasks()
        self.assertEqual(
            task_entry.get(),
            "Fix entry field and paste using pseudocode",
        )
        self.assertNotIn("fieldand", task_entry.get())
        self.assertNotIn("usingpseudocode", task_entry.get())

        # Focus card wraps full long task without early ellipsis cut
        long_task = (
            "Verify Journal Add, Study Notes Save, Intention dialog, Your Compass "
            "summary, and Today's Goals per-goal step carry-over completely"
        )
        task_entry.delete(0, tk.END)
        task_entry.insert(0, long_task)
        self.app._flush_session_setup_save(announce=False)
        self.root.update_idletasks()
        shown = " ".join(self.app._ftb_focus_var.get().splitlines())
        self.assertIn("per-goal step carry-over completely", shown)
        self.assertFalse(shown.endswith("…"))

    def test_03_journal_add_opens_draft_until_save_and_allows_multiple_per_day(self):
        tk = self.tk
        self.app._db_exec("DELETE FROM journal")
        self.app.open_study_workspace()
        self.app._show_study_tab("journal")
        self.app._study_win.deiconify()
        self.app._floating_toolbar_dock_to("study")
        self.app._study_win.update_idletasks()

        # 1. Green Add opens blank draft — ZERO rows inserted yet!
        self.app._ftb_action_add()
        self.app._study_win.update_idletasks()
        self.assertIsNone(self.app._journal_current_id)
        self.assertEqual(self.app._db_query("SELECT COUNT(*) FROM journal")[0][0], 0)

        # 2. Yellow Save on blank draft refuses cleanly (0 rows)
        self.app._ftb_action_save()
        self.assertEqual(self.app._db_query("SELECT COUNT(*) FROM journal")[0][0], 0)
        self.assertIn("Nothing to save", self.app.status_var.get())

        # 3. Typing stays draft until Yellow Save (no background timer!)
        self.app._journal_body.insert("1.0", "Morning journal reflection #1")
        self.app._journal_body.edit_modified(True)
        self.app._on_journal_modified()
        self.assertIsNone(getattr(self.app, "_journal_save_after_id", None))
        self.assertEqual(self.app._db_query("SELECT COUNT(*) FROM journal")[0][0], 0)

        # 4. Bumping Green Add while dirty protects draft without saving or wiping
        self.app._ftb_action_add()
        self.assertEqual(self.app._db_query("SELECT COUNT(*) FROM journal")[0][0], 0)
        self.assertIn("Morning journal reflection #1",
                      self.app._journal_body.get("1.0", tk.END))
        self.assertIn("Unsaved", self.app.status_var.get())

        # 5. Yellow Save commits entry #1
        self.app._ftb_action_save()
        self.assertEqual(self.app._db_query("SELECT COUNT(*) FROM journal")[0][0], 1)

        # 6. Second Green Add on SAME day opens fresh blank draft (still 1 row!)
        self.app._ftb_action_add()
        self.assertIsNone(self.app._journal_current_id)
        self.assertEqual(self.app._journal_body.get("1.0", tk.END).strip(), "")
        self.assertEqual(self.app._db_query("SELECT COUNT(*) FROM journal")[0][0], 1)

        # 7. Type entry #2 + Yellow Save -> 2 distinct entries on the SAME day!
        self.app._journal_body.insert("1.0", "Afternoon journal reflection #2")
        self.app._journal_dirty = True
        self.app._ftb_action_save()
        rows = self.app._db_query("SELECT entry_date, body FROM journal ORDER BY id")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][0], rows[1][0])
        self.assertIn("reflection #1", rows[0][1])
        self.assertIn("reflection #2", rows[1][1])

    def test_03_study_notes_add_and_save_write_sqlite_not_notes_file_and_allow_multiple(self):
        tk = self.tk
        self.app._db_exec("DELETE FROM study_note_entries")
        if os.path.exists(self._app_mod.NOTES_FILE):
            os.unlink(self._app_mod.NOTES_FILE)
        self.app.open_study_workspace()
        self.app._show_study_tab("study_notes")
        self.app._study_win.deiconify()
        self.app._floating_toolbar_dock_to("study")
        self.app._study_win.update_idletasks()

        # 1. Green Add creates 0 SQLite rows (even with auto-stamped title!)
        self.app._ftb_action_add()
        self.assertIsNone(self.app._study_notes_entry_id)
        self.assertEqual(
            self.app._db_query("SELECT COUNT(*) FROM study_note_entries")[0][0], 0)

        # 2. Yellow Save on untouched stamp-only draft refuses cleanly (0 ghost rows)
        self.app._ftb_action_save()
        self.assertEqual(
            self.app._db_query("SELECT COUNT(*) FROM study_note_entries")[0][0], 0)

        # 3. Type note #1 — no background autosave timer!
        self.app._study_notes_title_var.set("CNA Chapter 4")
        self.app._study_notes_widget.insert("1.0", "Vital signs summary")
        self.app._study_notes_widget.edit_modified(True)
        self.app._on_study_notes_modified()
        self.assertIsNone(getattr(self.app, "_study_notes_save_after_id", None))
        self.assertEqual(
            self.app._db_query("SELECT COUNT(*) FROM study_note_entries")[0][0], 0)

        # 4. Yellow Save via toolbar saves to study_note_entries (NOT NOTES_FILE!)
        self.app._ftb_action_save()
        self.assertFalse(os.path.exists(self._app_mod.NOTES_FILE))
        self.assertEqual(
            self.app._db_query("SELECT COUNT(*) FROM study_note_entries")[0][0], 1)

        # 5. Second Green Add + type + Yellow Save -> 2 distinct Study Notes today!
        self.app._ftb_action_add()
        self.assertIsNone(self.app._study_notes_entry_id)
        self.assertEqual(
            self.app._db_query("SELECT COUNT(*) FROM study_note_entries")[0][0], 1)
        self.app._study_notes_title_var.set("CNA Chapter 5")
        self.app._study_notes_widget.insert("1.0", "Infection control")
        self.app._study_notes_dirty = True
        self.app._ftb_action_save()
        rows = self.app._db_query(
            "SELECT title, body FROM study_note_entries ORDER BY id")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][0], "CNA Chapter 4")
        self.assertEqual(rows[1][0], "CNA Chapter 5")

    def test_04_intention_dialog_opens_without_nameerror_and_prefills_primary_task(self):
        tk = self.tk
        self.app._save_handoff_state({
            "session_primary_task": "Practice CNA skills test",
        })
        self.app.open_idea_warehouse()
        self.app._idea_win.update_idletasks()
        cal_btns = [
            w for w in self._walk(self.app._idea_win)
            if isinstance(w, tk.Button) and str(w.cget("text")) == "Intention"
        ]
        self.assertTrue(cal_btns, "Intention button not found in Idea Vault")
        before_tops = {w for w in self.app._idea_win.winfo_children()
                       if isinstance(w, tk.Toplevel)}
        cal_btns[0].invoke()
        self.root.update_idletasks()
        after_tops = [w for w in self.app._idea_win.winfo_children()
                      if isinstance(w, tk.Toplevel) and w not in before_tops]
        self.assertEqual(len(after_tops), 1, "Intention dialog failed to open")
        dlg = after_tops[0]
        try:
            entries = [w for w in self._walk(dlg) if isinstance(w, tk.Entry)]
            self.assertGreaterEqual(len(entries), 4,
                                    "Intention dialog aborted early before building fields")
            self.assertEqual(entries[0].get(), "Practice CNA skills test")
        finally:
            dlg.destroy()
            self.app._idea_win.destroy()

    def test_05_plan_hub_places_quick_start_and_focus_block_last_and_softens_greeting(self):
        tk = self.tk
        self.app.open_planning_hub()
        self.app._planning_win.update_idletasks()
        card_btns = [
            str(w.cget("text")) for w in self._walk(self.app._planning_win)
            if isinstance(w, tk.Button)
            and not self.app._ftb_is_toolbar_widget(w)
            and str(w.cget("text")) != "✕ Close"
        ]
        self.assertIn("✍ Today's Goals", card_btns)
        self.assertNotIn("✍ Daily 10 Goals", card_btns)
        self.assertEqual(card_btns[-2:], ["🚀 Quick Start", "🎯 Focus Block"])
        self.app._planning_win.destroy()

        self.app.open_focus_mode()
        self.app._focus_win.update_idletasks()
        lbl_texts = [
            str(w.cget("text")) for w in self._walk(self.app._focus_win)
            if isinstance(w, tk.Label)
        ]
        self.assertNotIn("Do it now!", lbl_texts)
        self.app._focus_win.destroy()

    def test_06_compass_removed_and_goals_keep_if_then_measurement(self):
        tk = self.tk
        self.app.open_planning_hub()
        self.root.update_idletasks()
        planning_win = self.app._planning_win
        self.assertIsNotNone(planning_win)
        try:
            button_labels = [
                str(w.cget("text")) for w in self._walk(planning_win)
                if isinstance(w, tk.Button)
            ]
            self.assertNotIn("🧭 Your Compass", button_labels)
            self.assertFalse(
                any("Your Compass" in label for label in button_labels))
        finally:
            planning_win.destroy()
            self.app._planning_win = None

        self.app._db_exec("DELETE FROM goals")
        gid = self.app._db_exec(
            "INSERT INTO goals (title, life_area, why, obstacles, if_then, "
            "measurement, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
            ("Pass CNA exam", "career", "Better pay and stability",
             "Tired after night shifts", "old if-then", "old measurement",
             "2026-12-29", "2026-12-29"),
        )
        self.app._show_ss("goals")
        self.app._open_goals_on_id(gid)
        self.root.update_idletasks()
        widgets = self._walk(self.app._ss_frames["goals"])

        def field_after(label_prefix):
            for index, widget in enumerate(widgets):
                if (isinstance(widget, tk.Label)
                        and str(widget.cget("text")).startswith(label_prefix)):
                    for candidate in widgets[index + 1:]:
                        if isinstance(candidate, tk.Text):
                            return candidate
            self.fail("Goals field not found: " + label_prefix)

        if_then = field_after("If-Then plan")
        measurement = field_after("Measurement")
        if_then.delete("1.0", tk.END)
        if_then.insert("1.0", "If I feel tired, then I review 5 flashcards.")
        measurement.delete("1.0", tk.END)
        measurement.insert("1.0", "Pass state CNA written + skills test.")
        self.app._goals_hooks["save"]()
        self.root.update_idletasks()
        saved = self.app._db_query(
            "SELECT if_then, measurement FROM goals WHERE id=?", (gid,))[0]
        self.assertEqual(
            saved,
            ("If I feel tired, then I review 5 flashcards.",
             "Pass state CNA written + skills test."),
        )

    def test_07_and_08_todays_goals_context_bar_and_per_goal_carry_over(self):
        self.app._db_exec("DELETE FROM goals")
        self.app._db_exec("DELETE FROM goal_journal")
        self.app._db_exec("DELETE FROM goal_daily_steps")
        g1 = self.app._db_exec(
            "INSERT INTO goals (title, life_area, status, created_at, updated_at) "
            "VALUES ('Pass CNA exam', 'career', 'active', '2026-12-28', '2026-12-28')")
        g2 = self.app._db_exec(
            "INSERT INTO goals (title, life_area, status, created_at, updated_at) "
            "VALUES ('Pay rent ahead', 'financial', 'active', '2026-12-28', '2026-12-28')")
        # Seed yesterday's steps for g2 to verify per-goal carry-over!
        self.app._db_exec(
            "INSERT INTO goal_daily_steps (goal_id, entry_date, goals, created_at, updated_at) "
            "VALUES (?, '2020-01-01', 'I set aside rent money', 't', 't')", (g2,))

        self.app.open_ten_goals()
        self.app._ten_goals_win.update_idletasks()
        self.assertEqual(self.app._ten_goals_win.title(), "✍ Today's Goals")
        self.assertIn("Working on:", self.app._ten_goals_ctx_var.get())

        # Switch to Goal 1, save steps
        self.app._ten_goals_pick_var.set("Pass CNA exam")
        self.app._ten_goals_win.update_idletasks()
        self.assertEqual(self.app._ten_goals_ctx_var.get(), "🎯 Working on: Pass CNA exam")
        self.app._ten_goals_entries[0][0].set("study chapter 4 for 20 minutes")
        self.app._ftb_action_save()
        self.app._ten_goals_win.update_idletasks()

        # Switch to Goal 2 -> must load Goal 2's carried-over step (NOT Goal 1's!)
        self.app._ten_goals_pick_var.set("Pay rent ahead")
        self.app._ten_goals_win.update_idletasks()
        self.assertEqual(self.app._ten_goals_ctx_var.get(), "🎯 Working on: Pay rent ahead")
        self.assertEqual(self.app._ten_goals_entries[0][0].get(), "set aside rent money")

        # Close and reopen -> remembers active_goal_id (Goal 2)!
        self.app._ten_goals_win.destroy()
        self.app._ten_goals_win = None
        self.app.open_ten_goals()
        self.app._ten_goals_win.update_idletasks()
        self.assertEqual(self.app._ten_goals_ctx_var.get(), "🎯 Working on: Pay rent ahead")
        self.assertEqual(self.app._ten_goals_entries[0][0].get(), "set aside rent money")
        self.app._ten_goals_win.destroy()


if __name__ == "__main__":
    unittest.main()
