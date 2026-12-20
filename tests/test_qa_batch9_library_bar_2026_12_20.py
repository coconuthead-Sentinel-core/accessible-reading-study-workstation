"""Real-Tk & headless regression tests for Batch 9 (2026-12-20, Q49).

Uses gui_base._shared_root() (AGENTS.md #12), temp_study_db + temp LIBRARY_DIR
isolation, and real Tk pixel measurements (AGENTS.md #11) to prove:
- Q49: Library moves its navigation & tool bar cleanly to the TOP (above Search
  and the Book Name / Reader panes), deletes the dead empty lib_tools strip and
  legacy bottom button bar, puts all 7 dark Study tabs in exact Study order
  (🤖 AI Chat at slot #1 through 🗂 Card Grid), places the 3 colored Library
  tools (➕ Add files…, 🧠 Harvest terms, 🌧 Ambience) right behind them at
  matching button height inside a wrapping _FlowFrame, and pins [— Minimize]
  at the top-right bookend.
- Clicking 🗂 Card Grid from Library's top bar opens Study Workspace on 'grid'.
- Narrowing Library wraps buttons cleanly via _FlowFrame without clipping.
"""
import os
import sys
import tempfile
import unittest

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
    LIBRARY_BAR_ORDER,
    SESSION_END_BUTTON_ATTRS,
    STUDY_BAR_ORDER,
    STUDY_DARK_TABS,
    WINDOW_CTRL_WIDTH,
    WINDOW_END_LABEL,
    WINDOW_MIN_LABEL,
)


class Batch9LibraryBarKernelTest(unittest.TestCase):
    def test_q49_library_bar_order_matches_study_dark_tabs_plus_library_tools(self):
        self.assertEqual(len(STUDY_DARK_TABS), 7)
        self.assertEqual(LIBRARY_BAR_ORDER[:7], STUDY_BAR_ORDER[:7])
        self.assertEqual(LIBRARY_BAR_ORDER[0], "🤖 AI Chat")
        self.assertEqual(LIBRARY_BAR_ORDER[6], "🗂 Card Grid")
        self.assertNotIn("📂 Open", STUDY_BAR_ORDER)
        self.assertNotIn("➕ Add files…", LIBRARY_BAR_ORDER)
        self.assertEqual(
            LIBRARY_BAR_ORDER[7:],
            ("🧠 Harvest terms", "🌧 Ambience"),
        )


class RealTkBatch9LibraryBarTest(unittest.TestCase):
    """Real-Tk layout & wiring proofs for Q49 using gui_base._shared_root()."""

    @classmethod
    def setUpClass(cls):
        if tk is None:
            raise unittest.SkipTest("Tkinter unavailable")
        import gui_base
        from lyceum.db import db_location, study_db
        import sentinel_personal_development as app_mod

        cls._dir = tempfile.mkdtemp(prefix="qa_batch9_2026_12_20_")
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

        for w_attr in ("_library_win", "_study_win", "_ftb_win"):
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

    def test_q49_library_top_bar_order_height_placement_and_wrap(self):
        self.app.open_library()
        win = self.app._library_win
        self.assertIsNotNone(win)
        win.geometry("1087x680+10+10")
        win.update()
        self.app._library_flow_bar.finalize()
        win.update_idletasks()
        win.update()

        top_bar = self.app._library_top_bar
        flow = self.app._library_flow_bar
        search_row = self.app._library_search_row
        list_frame = self.app._library_list_frame
        min_btn = self.app._library_min_btn

        # 1. Unified bar lives at the TOP — strictly above Search and Book list,
        #    with zero legacy bottom button bar below list_frame.
        self.assertTrue(top_bar.winfo_manager())
        self.assertLess(top_bar.winfo_rooty(), search_row.winfo_rooty())
        self.assertLess(search_row.winfo_rooty(), list_frame.winfo_rooty())
        self.assertEqual(
            list(win.pack_slaves())[-1],
            list_frame,
            "Book/Reader list_frame should sit at the bottom with no legacy bottom bar",
        )

        # 2. Exact 9-button left-to-right order matching LIBRARY_BAR_ORDER (Q50:
        #    ➕ Add files… retired — floating toolbar 🟢 Add is the single entry).
        items = list(flow._flow_items)
        labels = tuple(str(b.cget("text")) for b in items)
        self.assertEqual(labels, LIBRARY_BAR_ORDER)
        self.assertNotIn("➕ Add files…", labels)

        # 2b. Q50 first-click Traffic Light proof: even while the floating toolbar
        #     is docked on Main (not Library), opening Library immediately routes
        #     🟢 Add -> _library_add_files() and 🔴 Delete -> _library_remove_selected().
        calls = []
        orig_add = self.app._library_add_files
        orig_rem = self.app._library_remove_selected
        self.app._library_add_files = lambda: calls.append("add")
        self.app._library_remove_selected = lambda: calls.append("delete")
        try:
            self.app._ftb_action_add()
            self.app._ftb_action_remove()
        finally:
            self.app._library_add_files = orig_add
            self.app._library_remove_selected = orig_rem
        self.assertEqual(calls, ["add", "delete"])

        # 2c. Study Workspace top bar has no 📂 Open button (10 clean buttons).
        study_flow = self.app._study_tab_buttons["ai_chat"].master
        study_labels = [
            "🧠 Review" if str(b.cget("text")).lstrip("▸ ").startswith("🧠 Review")
            else str(b.cget("text")).lstrip("▸ ").strip()
            for b in study_flow._flow_items
        ]
        self.assertNotIn("📂 Open", study_labels)
        self.assertEqual(tuple(study_labels), STUDY_BAR_ORDER)

        # 3. Single crisp row at 1087 px, uniform button heights, and matched
        #    right-hand [— Minimize] bookend on the same row.
        first_y = items[0].winfo_y()
        first_h = items[0].winfo_height()
        strip_w = flow.winfo_width()
        for btn in items:
            self.assertEqual(btn.winfo_y(), first_y, f"{btn.cget('text')} wrapped unexpectedly")
            self.assertEqual(btn.winfo_height(), first_h, f"{btn.cget('text')} height mismatch")
            self.assertLessEqual(btn.winfo_x() + btn.winfo_width(), strip_w + 1)

        self.assertEqual(str(min_btn.cget("text")), WINDOW_MIN_LABEL)
        self.assertEqual(int(min_btn.cget("width")), WINDOW_CTRL_WIDTH)
        self.assertEqual(min_btn.winfo_height(), first_h)
        self.assertGreater(min_btn.winfo_rootx(), items[-1].winfo_rootx())

        # 4. Clicking Card Grid (slot #7) from Library opens Study on 'grid'.
        grid_btn = items[6]
        self.assertEqual(str(grid_btn.cget("text")), "🗂 Card Grid")
        grid_btn.invoke()
        win.update()
        self.assertEqual(getattr(self.app, "_study_active_tab", None), "grid")

        # 5. Narrowing Library to 680 px wraps cleanly inside _FlowFrame without clipping.
        win.geometry("680x620+10+10")
        win.update()
        flow.reflow()
        win.update_idletasks()
        win.update()
        narrow_w = flow.winfo_width()
        ys = {b.winfo_y() for b in items}
        self.assertGreaterEqual(len(ys), 2, "Expected clean multi-row wrap at 680 px")
        for btn in items:
            self.assertLessEqual(
                btn.winfo_x() + btn.winfo_width(),
                narrow_w + 1,
                f"{btn.cget('text')} clipped at 680 px",
            )
        self.assertLessEqual(
            min_btn.winfo_rootx() + min_btn.winfo_width(),
            win.winfo_rootx() + win.winfo_width() + 2,
        )

    def test_q51_library_end_button_matches_study_and_main_and_syncs_live(self):
        """Q51 3-window alignment proof: Library carries matched [⏹ End] right
        beside [— Minimize], matching Main Dashboard & Study Workspace widths
        and heights and live-syncing on sitting start/end."""
        self.assertIn(("_library_session_end_btn", 0), SESSION_END_BUTTON_ATTRS)
        active_state = {
            "session_start_iso": "2026-12-20T08:00:00",
            "session_start_date": "2026-12-20",
            "session_primary_task": "Verify 3-window End bookend symmetry",
        }
        self.app._save_handoff_state(active_state)
        self.app._refresh_session_end_button(active_state)

        self.app.open_study_workspace()
        swin = self.app._study_win
        swin.geometry("1087x640+10+10")
        swin.update()

        self.app.open_library()
        lwin = self.app._library_win
        lwin.geometry("1087x680+10+10")
        lwin.update()
        self.app._library_flow_bar.finalize()
        lwin.update_idletasks()
        lwin.update()

        lib_end = self.app._library_session_end_btn
        lib_min = self.app._library_min_btn
        study_end = self.app._study_session_end_btn
        study_min = self.app._study_min_btn

        self.assertIsNotNone(lib_end)
        self.assertTrue(lib_end.winfo_manager(), "Library End button should be visible during active sitting")
        self.assertEqual(str(lib_end.cget("text")), WINDOW_END_LABEL)
        self.assertEqual(int(lib_end.cget("width")), WINDOW_CTRL_WIDTH)
        # Directly LEFT of Minimize on the exact same row, identical pixel size.
        self.assertLess(lib_end.winfo_rootx(), lib_min.winfo_rootx())
        self.assertEqual(lib_end.winfo_rooty(), lib_min.winfo_rooty())
        self.assertEqual(lib_end.winfo_width(), lib_min.winfo_width())
        self.assertEqual(lib_end.winfo_height(), lib_min.winfo_height())
        # Matches Study Workspace bookends pixel-for-pixel.
        self.assertEqual(lib_end.winfo_width(), study_end.winfo_width())
        self.assertEqual(lib_end.winfo_height(), study_end.winfo_height())
        self.assertEqual(lib_min.winfo_width(), study_min.winfo_width())
        self.assertEqual(lib_min.winfo_height(), study_min.winfo_height())

        # All 9 Library buttons stay on Row 0 beside [⏹ End] [— Minimize] at 1087 px.
        items = list(self.app._library_flow_bar._flow_items)
        first_y = items[0].winfo_y()
        for btn in items:
            self.assertEqual(btn.winfo_y(), first_y)
        self.assertLess(items[-1].winfo_rootx() + items[-1].winfo_width(), lib_end.winfo_rootx())

        # Ending the sitting hides Library's End button cleanly in lockstep.
        idle_state = {
            "session_start_iso": "2026-12-20T08:00:00",
            "session_end_iso": "2026-12-20T08:30:00",
            "session_start_date": "2026-12-20",
        }
        self.app._refresh_session_end_button(idle_state)
        lwin.update_idletasks()
        self.assertEqual(lib_end.winfo_manager(), "")
        self.assertEqual(study_end.winfo_manager(), "")
        # Restore active state for clean subsequent runs.
        self.app._refresh_session_end_button(active_state)
        lwin.update_idletasks()
        self.assertTrue(lib_end.winfo_manager())


if __name__ == "__main__":
    unittest.main()
