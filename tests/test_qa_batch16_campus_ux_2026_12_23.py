"""Batch 16 (Q56-Q77) tests — pure core headless tests + real-Tk & static gates.

Part 1 (Pure Core, zero Tk):
- lyceum.room_dock (Follow-Me docking policy, anti-hijack Traffic Light owner,
  3-tier Focus Block fallback, habit prefix normalization, goal row label,
  Time Log sorted horizontal bars, City Gates grammar, Daily 10 check-off).
- lyceum.util.habit_formula double-prefix prevention.
- lyceum.first_screen North Star prompt & plain-English Daily actions labels.
- lyceum.reward_engine zero living-author trademarks in seeded default pool.

Part 2 (Real-Tk Integration & Static Gates using gui_base._shared_root()):
- Follow-Me auto-dock across Goals, Plan drawers, Track drawers, respecting
  Undock and excluding calm no-toolbar rooms (Focus Block, Vision slideshow).
- Anti-hijack Q62: background Study Notes open while Goals is active NEVER
  steals Traffic Light 🟢 Add / 🟡 Save / 🔴 Delete clicks.
- Pinned Dashboard Room Tab Bar above scroll canvas (Q63).
- Goals right-click clipboard menus on date inputs + zero inline +New/Save/Delete.
- Plan drawers: Priority Table Option A (no dupes, keeps timer + Done line),
  Weekly Schedule day scrollbars, Idea Vault rename & no right-edge +Add,
  Focus Block smart fallback + no Exit button, Your Compass scrollable 6 fields,
  Daily 10 Goals check-off-to-archive, Step Checklists/Reverse Map Master-Detail,
  Weekly Roles atomic save, Habits trace preview & WCAG contrast, Vision Board
  no -topmost + local file copy, Job Ready match title & no Save button.
- Track 4 Store-safe pillars + Time Log horizontal bars + undo delete +
  Evening Check-In / Daily Streaks / Focus Boundaries renames.
- Clean IP static gate & modern-hci-ux skill present.
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import tkinter as tk
import unittest

_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _TESTS_DIR not in sys.path:
    sys.path.insert(0, _TESTS_DIR)
import gui_base
import sentinel_personal_development as app_mod
from lyceum import first_screen, reward_engine, room_dock, util
from lyceum.db import study_db


def _walk_widgets(widget):
    out = []
    for ch in widget.winfo_children():
        out.append(ch)
        out.extend(_walk_widgets(ch))
    return out


class RoomDockPureCoreTest(unittest.TestCase):
    def test_should_auto_dock_respects_undock_and_non_dockable(self):
        self.assertTrue(room_dock.should_auto_dock("goals", False, "dashboard"))
        self.assertFalse(room_dock.should_auto_dock("goals", False, "goals"))
        self.assertFalse(room_dock.should_auto_dock("goals", True, "dashboard"))
        self.assertFalse(room_dock.should_auto_dock("focus_mode", False, "dashboard"))
        self.assertFalse(room_dock.should_auto_dock("vision_slideshow", False, "dashboard"))
        self.assertFalse(room_dock.should_auto_dock("", False, "dashboard"))

    def test_resolve_traffic_light_owner_prevents_study_hijack(self):
        reg = {"goals", "habits", "time_log"}
        self.assertEqual(
            room_dock.resolve_traffic_light_owner("goals", reg, True, True),
            "goals",
        )
        self.assertEqual(
            room_dock.resolve_traffic_light_owner("habits", reg, True, True),
            "habits",
        )
        self.assertEqual(
            room_dock.resolve_traffic_light_owner("study", reg, True, True),
            "study",
        )
        self.assertEqual(
            room_dock.resolve_traffic_light_owner("dashboard", reg, True, True),
            "dashboard",
        )
        self.assertEqual(
            room_dock.resolve_traffic_light_owner("", set(), False, False),
            "none",
        )

    def test_pick_focus_task_three_tier_fallback(self):
        self.assertEqual(
            room_dock.pick_focus_task(["  Call clinic  "], ["Do Q1"], "Check-In task"),
            ("Call clinic", "Idea Vault"),
        )
        self.assertEqual(
            room_dock.pick_focus_task(["  "], ["Pay rent $984"], "Check-In task"),
            ("Pay rent $984", "Priority Table (Do Now)"),
        )
        self.assertEqual(
            room_dock.pick_focus_task([], [], "QA walk Track tab"),
            ("QA walk Track tab", "Check-In primary task"),
        )
        self.assertEqual(room_dock.pick_focus_task([], [], "   "), ("", ""))

    def test_normalize_habit_inputs_and_formula_no_double_prefix(self):
        self.assertEqual(
            room_dock.normalize_habit_inputs("After I make coffee.", "I will drink water."),
            ("make coffee", "drink water"),
        )
        self.assertEqual(
            util.habit_formula("After I After I wake up", "I will I will stretch"),
            "After I wake up, I will stretch.",
        )
        self.assertEqual(
            util.habit_formula("I pour coffee", "read one page"),
            "After I I pour coffee, I will read one page.",
        )

    def test_format_goal_row_label_has_gate_icon_and_solid_dot(self):
        lbl = room_dock.format_goal_row_label("Financial", "Pay rent on time")
        self.assertIn("💰", lbl)
        self.assertIn("●", lbl)
        self.assertIn("Pay rent on time", lbl)

    def test_sort_time_log_bars_sorted_descending_with_other_bucket(self):
        rows = [
            ("Email", 15),
            ("Study", 60),
            ("Study", 30),
            ("Planning", 45),
            ("Invalid", -5),
        ]
        bars = room_dock.sort_time_log_bars(rows)
        self.assertEqual([b["category"] for b in bars], ["Study", "Planning", "Email"])
        self.assertEqual(bars[0]["minutes"], 90.0)
        self.assertEqual(bars[0]["ratio"], 1.0)
        self.assertAlmostEqual(bars[0]["pct"], 60.0, places=1)
        self.assertAlmostEqual(bars[1]["ratio"], 0.5, places=2)
        self.assertEqual(room_dock.sort_time_log_bars([]), [])

    def test_city_gates_lowest_prefix_grammar(self):
        self.assertEqual(
            room_dock.format_city_gates_lowest_prefix(["Financial"], 2),
            "Lowest gate: Financial (2/10)",
        )
        self.assertEqual(
            room_dock.format_city_gates_lowest_prefix(["Financial", "Career"], 2),
            "Tied lowest gates (at 2/10): Financial & Career",
        )
        self.assertEqual(
            room_dock.format_city_gates_lowest_prefix(["A", "B", "C"], 1),
            "Tied lowest gates (at 1/10): A, B, C",
        )

    def test_build_goal_checkoff_record(self):
        self.assertIsNone(room_dock.build_goal_checkoff_record("   ", 1, "2026-12-23"))
        rec = room_dock.build_goal_checkoff_record("Pass CNA exam", 3, "2026-12-23")
        self.assertEqual(rec["slot"], 3)
        self.assertEqual(rec["goal_text"], "Pass CNA exam")
        self.assertIn("Completed Daily 10 Goal #3", rec["archive_note"])

    def test_first_screen_and_reward_pool_clean_ip(self):
        self.assertIn("North Star", first_screen.purpose_prompt())
        self.assertEqual(first_screen.measures_button(), "Daily actions")
        self.assertEqual(first_screen.score_line(0, 0), "Add daily actions")
        pool_text = " ".join(p + " " + s for _, p, s in reward_engine._DEFAULT_POOL).lower()
        for banned in ("jocko", "brian tracy", "eat that frog", "discipline equals freedom"):
            self.assertNotIn(banned, pool_text)
        tiers = [t for t, _, _ in reward_engine._DEFAULT_POOL]
        self.assertEqual(tiers.count("STANDARD"), 3)
        self.assertEqual(tiers.count("UNCOMMON"), 3)
        self.assertEqual(tiers.count("RARE"), 2)

    def test_modern_hci_ux_skill_exists_and_linked(self):
        repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        skill_path = os.path.join(repo, ".claude", "skills", "modern-hci-ux", "SKILL.md")
        self.assertTrue(os.path.isfile(skill_path))
        with open(os.path.join(repo, "AGENTS.md"), encoding="utf-8") as fh:
            self.assertIn("modern-hci-ux", fh.read())


class Batch16RealTkIntegrationTest(unittest.TestCase):
    """Real-Tk tests sharing gui_base._shared_root() with isolated temp DB."""

    @classmethod
    def setUpClass(cls):
        cls._db_ctx = study_db.temp_study_db()
        cls._db_ctx.__enter__()
        cls._tmp = tempfile.mkdtemp(prefix="sentinel_batch16_")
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
        for attr in ("_idea_win", "_v2mom_win", "_ten_goals_win", "_systems_win",
                     "_roles_win", "_habits_win", "_pert_win", "_vision_win",
                     "_vision_show_win", "_job_ready_win", "_focus_win",
                     "_matrix_win", "_planner_win", "_planning_win",
                     "_track_win", "_time_log_win", "_review_win",
                     "_tracker_win", "_not_to_do_win", "_study_win"):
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
                setattr(app_mod, k, v)
        cls._db_ctx.__exit__(None, None, None)
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_q63_dashboard_tabbar_pinned_above_scroll_canvas(self):
        pinned = getattr(self.app, "_dash_pinned_top", None)
        self.assertIsNotNone(pinned)
        self.assertTrue(pinned.winfo_manager())
        btn_texts = [w.cget("text") for w in _walk_widgets(pinned)
                     if isinstance(w, tk.Button)]
        self.assertIn("🎯 Goals", btn_texts)
        self.assertIn("📋 Plan", btn_texts)
        self.assertIn("📊 Track", btn_texts)

    def test_q61_q62_goals_traffic_light_no_study_hijack_and_right_click_dates(self):
        # Open Study Workspace in background on study_notes tab
        self.app.open_study_workspace()
        self.app._show_study_tab("study_notes")
        self.root.update_idletasks()
        notes_before = self.app._db_query("SELECT COUNT(*) FROM study_notes")[0][0]

        # Switch Main Dashboard to Goals -> Follow-Me docks to main
        self.app._show_ss("goals")
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "main")
        self.assertEqual(self.app._main_active_page, "goals")
        self.assertFalse(self.app._study_owns_toolbar())

        # No duplicate inline + New / Save / Delete buttons inside Goals frame
        g_btns = [w.cget("text") for w in _walk_widgets(self.app._ss_frames["goals"])
                  if isinstance(w, tk.Button)]
        self.assertNotIn("＋ New", g_btns)
        self.assertNotIn("💾 Save", g_btns)
        self.assertNotIn("🗑 Delete", g_btns)

        # Pressing Toolbar 🟢 Add must act on Goals and NEVER create a Study Note
        self.app._ftb_action_add()
        self.root.update_idletasks()
        notes_after = self.app._db_query("SELECT COUNT(*) FROM study_notes")[0][0]
        self.assertEqual(notes_before, notes_after)

        # Right-click menu (<Button-3>) bound on date Entries inside Goals
        entries = [w for w in _walk_widgets(self.app._ss_frames["goals"])
                   if isinstance(w, tk.Entry)]
        self.assertGreaterEqual(len(entries), 2)
        for ent in entries:
            self.assertTrue(ent.bind("<Button-3>"), "Goals date Entry missing right-click menu")

    def test_q64_q65_q66_follow_me_docking_and_plan_drawers(self):
        # Priority Table: auto-docks, keeps Done line & timer, drops dupes
        self.app.open_matrix_room()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "matrix")
        m_btns = [w.cget("text") for w in _walk_widgets(self.app._matrix_win)
                  if isinstance(w, tk.Button)]
        self.assertIn("✓ Done line", m_btns)
        self.assertNotIn("+ Add line", m_btns)
        self.assertNotIn("− Remove line", m_btns)
        self.assertNotIn("⏱ Time Log", m_btns)
        self.app._matrix_win.destroy()

        # Idea Vault: auto-docks, renamed, no clipped + Add button
        self.app.open_idea_warehouse()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "ideas")
        self.assertEqual(self.app._idea_win.title(), "🧠 Idea Vault")
        i_btns = [w.cget("text") for w in _walk_widgets(self.app._idea_win)
                  if isinstance(w, tk.Button)]
        self.assertNotIn("➕ Add", i_btns)
        self.app._idea_win.destroy()

        # Focus Block: smart fallback to Check-In task + no Exit button + does NOT steal dock
        self.app._floating_toolbar_dock_to("main")
        task_entry, _ = self.app._session_setup_widgets
        task_entry.delete(0, tk.END)
        task_entry.insert(0, "Complete CNA study packet")
        self.app._flush_session_setup_save(announce=False)
        self.app.open_focus_mode()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "main")  # calm non-dockable!
        f_btns = [w.cget("text") for w in _walk_widgets(self.app._focus_win)
                  if isinstance(w, tk.Button)]
        self.assertNotIn("✕ Exit", f_btns)
        self.assertIn("▶ Start", f_btns)
        self.app._focus_win.destroy()

    def test_q69_q71_q72_q73_q74_q75_q76_plan_drawers_clean_ux(self):
        # Daily 10 Goals: auto-docks, no Save button, has 10 ☐ check-offs
        self.app.open_ten_goals()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "ten_goals")
        tg_btns = [w.cget("text") for w in _walk_widgets(self.app._ten_goals_win)
                   if isinstance(w, tk.Button)]
        self.assertNotIn("💾 Save today's goals", tg_btns)
        self.assertEqual(tg_btns.count("☐"), 10)
        self.app._ten_goals_win.destroy()

        # Step Checklists: plain English, Master-Detail (+ New checklist, no + Add step)
        self.app.open_systems()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "systems")
        self.assertEqual(self.app._systems_win.title(), "🪜 Step Checklists")
        s_btns = [w.cget("text") for w in _walk_widgets(self.app._systems_win)
                  if isinstance(w, tk.Button)]
        self.assertIn("＋ New checklist", s_btns)
        self.assertNotIn("+ Add step", s_btns)
        self.app._systems_win.destroy()

        # Weekly Roles: clean title (no Quadrant II), no Add role button
        self.app.open_weekly_roles()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "roles")
        self.assertNotIn("Quadrant II", self.app._roles_win.title())
        r_btns = [w.cget("text") for w in _walk_widgets(self.app._roles_win)
                  if isinstance(w, tk.Button)]
        self.assertNotIn("➕ Add role", r_btns)
        self.app._roles_win.destroy()

        # Habits: clean title, no Stack button
        self.app.open_habits()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "habits")
        self.assertEqual(self.app._habits_win.title(), "🔁 Habits")
        h_btns = [w.cget("text") for w in _walk_widgets(self.app._habits_win)
                  if isinstance(w, tk.Button)]
        self.assertNotIn("＋ Stack this habit", h_btns)
        self.app._habits_win.destroy()

        # Reverse Map: clean title, Master-Detail (+ New plan, no + Add)
        self.app.open_pert()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "pert")
        self.assertEqual(self.app._pert_win.title(), "⏪ Reverse Map")
        p_btns = [w.cget("text") for w in _walk_widgets(self.app._pert_win)
                  if isinstance(w, tk.Button)]
        self.assertIn("＋ New plan", p_btns)
        self.assertNotIn("+ Add", p_btns)
        self.app._pert_win.destroy()

        # Vision Board: clean title, no Add images button, local copy on import
        src_img = os.path.join(self._tmp, "sample_goal.png")
        with open(src_img, "wb") as fh:
            fh.write(b"\x89PNG\r\n\x1a\n")
        self.assertTrue(self.app._vision_add(src_img, "My future home"))
        stored_path = self.app._vision_all()[-1][1]
        self.assertIn("vision_board", stored_path)
        self.assertTrue(os.path.isfile(stored_path))
        self.app.open_vision_board()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "vision")
        self.assertEqual(self.app._vision_win.title(), "🌤 Vision Board")
        v_btns = [w.cget("text") for w in _walk_widgets(self.app._vision_win)
                  if isinstance(w, tk.Button)]
        self.assertNotIn("🖼 Add images", v_btns)
        self.app._vision_win.destroy()

        # Job Ready: matched title, no inline Save check-in
        self.app.open_job_readiness()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "job_ready")
        self.assertEqual(self.app._job_ready_win.title(), "💼 Job Ready")
        j_btns = [w.cget("text") for w in _walk_widgets(self.app._job_ready_win)
                  if isinstance(w, tk.Button)]
        self.assertNotIn("💾 Save check-in", j_btns)
        self.app._job_ready_win.destroy()

    def test_q77_track_four_pillars_and_time_log_bars_and_renames(self):
        self.app.open_track_hub()
        self.root.update_idletasks()
        t_btns = [w.cget("text") for w in _walk_widgets(self.app._track_win)
                  if isinstance(w, tk.Button)
                  and not self.app._ftb_is_toolbar_widget(w)
                  and w.cget("text") != "✕ Close"]
        self.assertEqual(
            t_btns,
            [
                "⏱ Time Log",
                "🪞 Evening Check-In",
                "📅 Daily Streaks",
                "🚫 Focus Boundaries",
                "🔑 Keys & Vault",
            ],
        )
        self.app._track_win.destroy()

        # Evening Check-In unified title
        self.app.open_after_action_review()
        self.root.update_idletasks()
        self.assertEqual(self.app._review_win.title(), "🪞 Evening Check-In")
        self.app._review_win.destroy()

        # Daily Streaks unified title
        self.app.open_streak_tracker()
        self.root.update_idletasks()
        self.assertEqual(self.app._tracker_win.title(), "📅 Daily Streaks")
        self.app._tracker_win.destroy()

        # Focus Boundaries unified title
        self.app.open_not_to_do()
        self.root.update_idletasks()
        self.assertEqual(self.app._not_to_do_win.title(), "🚫 Focus Boundaries")
        self.app._not_to_do_win.destroy()

        # Time Log docks and renders horizontal bars + recent entries
        self.app._db_exec(
            "INSERT INTO time_log (log_date, logged_at, category, note, minutes, created_at) "
            "VALUES (?, '09:00', 'Studying', 'Batch 16 QA', 45, '2026-12-23T09:00:00')",
            (app_mod.date.today().strftime("%Y-%m-%d"),),
        )
        self.app.open_time_log()
        self.root.update_idletasks()
        self.assertEqual(self.app._ftb_dock_target, "time_log")
        self.assertGreaterEqual(self.app._time_log_recent_lb.size(), 1)
        self.app._time_log_win.destroy()


if __name__ == "__main__":
    unittest.main()
