"""Real-Tk & static regression tests for the 2026-12-18 Batch 2 QA Sprint.

Covers defects & approved owner decisions Q24-Q31:
- Q24: Piper neural voice compatibility pin (v1.0.0) + loud stderr capture +
       SAPI fallback (never silently highlighting with zero audio).
- Q25: City Gates slider thumbs clearly visible against dark trough + readout.
- Q26: Approved 7-tab Sentinel names & third-party brand scrub in visible UI.
- Q27: Unified _pulse_button restoring _base_bg (no stuck pink/purple tabs).
- Q28: Green Begin Session removed; auto-start on Check-In edit; Priority Table
       and Weekly Schedule moved out of Study into dedicated Plan windows.
- Q29/Q30: Responsive full-width bordered card layout shared by Plan, Treasury,
           and Track (zero maximized blank right-hand void in Treasury).
- Q31: Purpose and Scoreboard live inside Tab 1 (Check-In) ONLY; switching to
       City Gates or Goals hides them completely.

Uses gui_base._shared_root() (AGENTS.md #12) and isolates study_db.STUDY_DB
and HANDOFF_STATE_PATH to a temp directory (never touches live files).
"""
import ast
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import date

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


class StaticBatch2ContractsTest(unittest.TestCase):
    """Static checks for Q24-Q31 invariants."""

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

    def test_q24_piper_read_captures_stderr_and_falls_back(self):
        fn = self._func("_ftb_read_toggle")
        src_slice = ast.get_source_segment(self.src, fn) or ""
        self.assertIn("stderr=subprocess.PIPE", src_slice,
                      "Piper call must capture stderr instead of discarding it")
        self.assertIn("ftb-read: piper FAILED", src_slice,
                      "Piper failure must log a breadcrumb")
        self.assertIn("Windows voice", src_slice,
                      "Piper failure must warn user and fall back to Windows voice")

    def test_q27_all_four_nudge_flashers_delegate_to_pulse_button(self):
        for name in ("_flash_ideas_button", "_flash_ten_goals_button",
                     "_flash_vision_button", "_flash_review_button"):
            fn = self._func(name)
            calls = {n.func.attr for n in ast.walk(fn)
                     if isinstance(n, ast.Call)
                     and isinstance(n.func, ast.Attribute)}
            self.assertIn("_pulse_button", calls,
                          f"{name} regressed away from unified _pulse_button")

    def test_q26_and_q28_study_tabs_exclude_matrix_and_planner(self):
        fn = self._func("open_study_workspace")
        src_slice = ast.get_source_segment(self.src, fn) or ""
        self.assertNotIn('("matrix",', src_slice)
        self.assertNotIn('("planner",', src_slice)


class RealTkBatch2Test(unittest.TestCase):
    """Real-Tk integration & layout proofs for Batch 2 (Q24-Q31)."""

    @classmethod
    def setUpClass(cls):
        if tk is None:
            raise unittest.SkipTest("Tkinter unavailable")
        import gui_base
        from lyceum.db import db_location, study_db
        import sentinel_personal_development as app_mod

        cls._dir = tempfile.mkdtemp(prefix="qa_batch2_2026_12_18_")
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
        cls.root.geometry("1200x760+40+40")
        cls.root.deiconify()
        cls.app = app_mod.BookReader(cls.root)
        cls.root.update()

    @classmethod
    def tearDownClass(cls):
        from lyceum.db import study_db
        for attr in ("_matrix_win", "_planner_win", "_planning_win",
                     "_money_panel_win", "_track_win", "_study_win",
                     "_session_end_win"):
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

    def setUp(self):
        con = sqlite3.connect(self._db)
        con.execute("DELETE FROM eisenhower")
        con.execute("DELETE FROM planner_tasks")
        con.commit()
        con.close()
        if os.path.exists(self._handoff):
            os.unlink(self._handoff)
        self.app._show_ss("start")
        self.app._refresh_session_end_button({})
        self.root.update()

    def test_q25_city_gates_sliders_have_visible_thumbs_and_no_ziglar_label(self):
        self.app._show_ss("wheel")
        self.root.update()
        scales = getattr(self.app, "_wheel_scales", {})
        self.assertEqual(len(scales), 8)
        for key, sc in scales.items():
            self.assertNotEqual(str(sc.cget("bg")).lower(),
                                self.app_mod.BG_DARK.lower(),
                                f"{key} slider thumb blends into dark background")
            self.assertEqual(str(sc.cget("sliderrelief")), "raised")
            self.assertEqual(int(sc.cget("showvalue")), 0)
        wheel_texts = " ".join(
            str(w.cget("text")) for w in _walk_widgets(self.app._ss_frames["wheel"])
            if isinstance(w, tk.Label)
        )
        self.assertNotIn("Ziglar", wheel_texts)
        self.assertIn("8 gates of your life", wheel_texts)

    def test_q27_pulse_button_restores_base_color_on_plan_and_track(self):
        plan_btn = self.app._planning_btn
        track_btn = self.app._track_btn
        self.assertEqual(plan_btn._base_bg, self.app_mod.ACCENT_CYAN)
        self.assertEqual(track_btn._base_bg, self.app._TRACK_TAB_COLOR)

        # Simulate interrupted flash: leave button stuck pink, then run
        # _pulse_button(times=0) -> must immediately restore _base_bg.
        plan_btn.configure(bg=self.app_mod.ACCENT_PINK)
        self.app._pulse_button(plan_btn, self.app_mod.ACCENT_PINK, times=0)
        self.assertEqual(str(plan_btn.cget("bg")), self.app_mod.ACCENT_CYAN)

        track_btn.configure(bg=self.app_mod.ACCENT_PURPLE)
        self.app._pulse_button(track_btn, self.app_mod.ACCENT_PURPLE, times=0)
        self.assertEqual(str(track_btn.cget("bg")), self.app._TRACK_TAB_COLOR)

    def test_q28_auto_start_no_begin_button_and_plan_owns_matrix_and_planner(self):
        # 1. No green Begin Session button on Check-In.
        start_buttons = [
            str(w.cget("text")) for w in _walk_widgets(self.app._ss_frames["start"])
            if isinstance(w, tk.Button)
        ]
        self.assertFalse(any("Begin Session" in t for t in start_buttons))

        # 2. Editing Check-In primary task auto-opens a sitting & reveals End session.
        task_entry, _notes_text = self.app._session_setup_widgets
        task_entry.delete(0, tk.END)
        task_entry.insert(0, "Walk Batch 2 rooms")
        self.assertTrue(self.app._flush_session_setup_save(announce=False))
        self.root.update_idletasks()
        saved = self.app._load_handoff_state()
        self.assertTrue(saved.get("session_start_iso"))
        self.assertTrue(self.app._session_end_button.winfo_manager())

        # 3. Study workspace excludes matrix & planner tabs.
        self.app.open_study_workspace()
        self.root.update_idletasks()
        self.assertNotIn("matrix", self.app._study_tab_frames)
        self.assertNotIn("planner", self.app._study_tab_frames)

        # 4. Priority Table opens in its own _matrix_win, carries primary task,
        #    and shows the active-sitting End session bar.
        self.app.open_matrix_room()
        self.root.update()
        mwin = self.app._matrix_win
        self.assertIsNotNone(mwin)
        self.assertTrue(mwin.winfo_exists())
        self.assertTrue(self.app._matrix_session_end_bar.winfo_manager())
        do_body = self.app._eisenhower_widgets["do"].get("1.0", tk.END)
        self.assertIn("Walk Batch 2 rooms", do_body)
        mwin.destroy()
        self.app._matrix_win = None

        # 5. Weekly Schedule opens in its own _planner_win and week nav works.
        self.app.open_planner_room()
        self.root.update()
        plwin = self.app._planner_win
        self.assertIsNotNone(plwin)
        self.assertTrue(plwin.winfo_exists())
        mon_before = self.app._planner_monday
        self.app._planner_next_week()
        self.root.update_idletasks()
        self.assertNotEqual(self.app._planner_monday, mon_before)
        self.assertTrue(self.app._planner_listboxes,
                        "Next-week navigation failed to rebuild Weekly Schedule")
        plwin.destroy()
        self.app._planner_win = None

    def test_q29_q30_treasury_plan_track_use_full_width_cards_and_clean_copy(self):
        forbidden = ("4DX", "V2MOM", "5-4-3-2-1", "Winner's Time Log", "Eisenhower")
        for opener, attr in (
            (self.app.open_money_panel, "_money_panel_win"),
            (self.app.open_planning_hub, "_planning_win"),
            (self.app.open_track_hub, "_track_win"),
        ):
            opener()
            win = getattr(self.app, attr)
            self.assertIsNotNone(win, f"{attr} did not open")
            win.geometry("1100x700+50+50")
            self.root.update()
            self.root.update_idletasks()

            self.assertTrue(win.bind("<Escape>"), f"{attr} missing <Escape> close")
            widgets = _walk_widgets(win)
            canvases = [w for w in widgets if isinstance(w, tk.Canvas)]
            self.assertTrue(canvases, f"{attr} missing responsive scroll canvas")
            # Measure actual inner-frame width vs window width (AGENTS.md #11):
            # catches the old Treasury 60%-blank maximized canvas defect.
            canvas = canvases[0]
            win_items = canvas.find_all()
            self.assertTrue(win_items)
            inner_w = canvas.itemcget(win_items[0], "width")
            self.assertGreaterEqual(
                float(inner_w), win.winfo_width() * 0.85,
                f"{attr} cards do not expand to full window width "
                f"(inner={inner_w}, win={win.winfo_width()})")

            visible_text = " ".join(
                str(w.cget("text")) for w in widgets
                if isinstance(w, (tk.Label, tk.Button))
            )
            for term in forbidden:
                self.assertNotIn(
                    term, visible_text,
                    f"Third-party brand {term!r} still visible in {attr}")
            win.destroy()
            setattr(self.app, attr, None)

    def test_q31_purpose_and_scoreboard_live_inside_check_in_only(self):
        # Tab 1 (Check-In): Purpose + Scoreboard are mapped.
        self.app._show_ss("start")
        self.root.update()
        self.assertTrue(self.app._purpose_bar.winfo_ismapped())
        self.assertTrue(self.app._scoreboard_bar.winfo_ismapped())

        # Tab 2 (City Gates): Purpose + Scoreboard MUST be hidden.
        self.app._show_ss("wheel")
        self.root.update()
        self.assertFalse(self.app._purpose_bar.winfo_ismapped())
        self.assertFalse(self.app._scoreboard_bar.winfo_ismapped())
        self.assertTrue(self.app._ss_frames["wheel"].winfo_ismapped())

        # Tab 3 (Goals): Purpose + Scoreboard stay hidden.
        self.app._show_ss("goals")
        self.root.update()
        self.assertFalse(self.app._purpose_bar.winfo_ismapped())
        self.assertFalse(self.app._scoreboard_bar.winfo_ismapped())
        self.assertTrue(self.app._ss_frames["goals"].winfo_ismapped())

        # Back to Check-In: Purpose + Scoreboard return.
        self.app._show_ss("start")
        self.root.update()
        self.assertTrue(self.app._purpose_bar.winfo_ismapped())
        self.assertTrue(self.app._scoreboard_bar.winfo_ismapped())


if __name__ == "__main__":
    unittest.main()
