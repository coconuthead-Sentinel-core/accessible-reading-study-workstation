"""Regression tests for Study Reader sash-layout callback lifecycle.

Covers the d91afcb defect where BookReader._place_reader_sashes queued
untracked body.after(150, ...) retries on hidden/tiny panes, accumulating
timers on repeated setup and emitting Tcl ``invalid command name`` background
errors when the Study window was destroyed before 150 ms while root survived.

Uses GuiTestCase (withdrawn shared Tk root) and isolates all paths to
temporary directories so live user data is never touched.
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

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from gui_base import GuiTestCase
from lyceum.db import db_location, study_db
import sentinel_personal_development as spd


def _pump_events(root: "tk.Tk", seconds: float) -> None:
    """Run the surviving root's event loop for at least ``seconds``."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        root.update()
        time.sleep(0.01)
    root.update()


def _after_ids(root: "tk.Tk") -> list[str]:
    """Return all currently scheduled Tcl ``after`` timer IDs on ``root``."""
    raw = root.tk.call("after", "info")
    return list(raw) if raw else []


class ReaderSashLifecycleTest(GuiTestCase):
    """Lifecycle and layout tests for BookReader._build_tab_reader / _place_reader_sashes."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory(prefix="sf_reader_sash_")
        self._saved_db = study_db.STUDY_DB
        self._saved_study_dir = study_db.STUDY_DIR
        self._saved_notes = spd.NOTES_FILE
        self._saved_handoff = spd.HANDOFF_STATE_PATH
        self._saved_session = spd.SESSION_STATE_PATH

        study_db.STUDY_DB = os.path.join(self._tmpdir.name, "study.db")
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.STUDY_DIR = self._tmpdir.name
        spd.NOTES_FILE = os.path.join(self._tmpdir.name, "notes.md")
        spd.HANDOFF_STATE_PATH = os.path.join(self._tmpdir.name, "HANDOFF_STATE.json")
        spd.SESSION_STATE_PATH = os.path.join(self._tmpdir.name, "session.json")

        self._windows: list["tk.Toplevel"] = []

    def tearDown(self):
        for win in self._windows:
            try:
                if win.winfo_exists():
                    win.destroy()
            except Exception:
                pass
        try:
            self.root.update_idletasks()
        except Exception:
            pass
        study_db.STUDY_DB = self._saved_db
        study_db.STUDY_DIR = self._saved_study_dir
        spd.NOTES_FILE = self._saved_notes
        spd.HANDOFF_STATE_PATH = self._saved_handoff
        spd.SESSION_STATE_PATH = self._saved_session
        self._tmpdir.cleanup()

    def _make_reader_shell(self) -> spd.BookReader:
        """Create a minimal BookReader instance bound to self.root."""
        app = spd.BookReader.__new__(spd.BookReader)
        app.root = self.root
        app.font_family = "Segoe UI"
        app.font_size = 16
        app.HIGHLIGHT_COLORS = {"Yellow": "#fde047"}
        app.highlight_color_var = tk.StringVar(self.root, value="Yellow")
        app.chapter_title_var = tk.StringVar(self.root, value="No book open")
        app._reader_body = None
        app._reader_right_pane = None
        app._reader_sash_after_id = None
        app._reader_sash_after_host = None
        app._reader_sash_bound_body = None
        app._reader_sashes_placed = False
        app._notes_save_after_id = None
        app._mic_target = None
        app._study_win = None
        app._study_tab_frames = {}
        app._study_tab_buttons = {}
        app._study_tab_labels = {}
        app._study_active_tab = None
        app._ftb_is_docked = False
        app._eisenhower_widgets = {}
        app._study_notes_widget = None
        app._journal_current_id = None
        app.set_status = lambda _msg: None
        # Bound in __init__ at :1480 as a closure over the dashboard canvas,
        # which this shell never builds. It is stubbed HERE, not given a
        # class-level default, on purpose: a no-op on the class would turn a
        # loud AttributeError into a silent non-refresh for every future
        # caller, and silent non-action is the invisible-state red-plum class.
        # The shell owes every attribute the methods it drives expect.
        app._refresh_dash_scroll = lambda *_a, **_k: None
        return app

    def _make_study_window(self, withdrawn: bool = True, geometry: str = "900x600") -> "tk.Toplevel":
        win = tk.Toplevel(self.root)
        win.geometry(geometry)
        if withdrawn:
            win.withdraw()
        self._windows.append(win)
        return win

    def test_destroy_with_pending_callback_emits_no_bgerror(self):
        """Destroying Study before 150 ms while root survives must cancel cleanly."""
        app = self._make_reader_shell()
        study = self._make_study_window(withdrawn=True)
        hidden_frame = tk.Frame(study)
        # Keep hidden_frame unpacked, matching open_study_workspace.

        errors: list[str] = []
        self.root.tk.createcommand("bgerror", errors.append)
        try:
            app._build_tab_reader(hidden_frame)
            study.destroy()
            _pump_events(self.root, 0.22)
        finally:
            try:
                self.root.tk.deletecommand("bgerror")
            except tk.TclError:
                pass

        self.assertEqual(
            errors, [],
            f"Unexpected Tcl background error(s) after destroying Study: {errors}",
        )

    def test_minimal_panedwindow_destroy_before_150ms_emits_no_bgerror(self):
        """Minimal withdrawn Study + PanedWindow repro emits no Tcl bgerror on destroy."""
        study = self._make_study_window(withdrawn=True)
        body = tk.PanedWindow(study, orient=tk.HORIZONTAL)
        rp = tk.PanedWindow(study, orient=tk.VERTICAL)
        dummy = type("DummyReader", (), {
            "_reader_body": body,
            "_reader_right_pane": rp,
        })()
        dummy._place_reader_sashes = spd.BookReader._place_reader_sashes.__get__(dummy)

        errors: list[str] = []
        self.root.tk.createcommand("bgerror", errors.append)
        try:
            spd.BookReader._place_reader_sashes(dummy)
            study.destroy()
            _pump_events(self.root, 0.22)
        finally:
            try:
                self.root.tk.deletecommand("bgerror")
            except tk.TclError:
                pass

        self.assertEqual(errors, [])

    def test_repeated_setup_does_not_accumulate_callbacks(self):
        """Repeated layout requests on a hidden or tiny pane queue at most one timer."""
        app = self._make_reader_shell()
        study = self._make_study_window(withdrawn=True)
        frame = tk.Frame(study)
        frame.pack(fill=tk.BOTH, expand=True)

        before_ids = set(_after_ids(self.root))
        app._build_tab_reader(frame)
        for _ in range(4):
            app._place_reader_sashes()
        after_ids = set(_after_ids(self.root)) - before_ids

        self.assertLessEqual(
            len(after_ids), 1,
            f"Expected at most 1 queued sash timer, found {len(after_ids)}: {after_ids}",
        )

    def test_hidden_or_tiny_pane_skips_sash_place_and_stops_polling(self):
        """Hidden or <60px panes must not place sashes or spin an infinite timer loop."""
        app = self._make_reader_shell()
        study = self._make_study_window(withdrawn=False, geometry="40x40")
        frame = tk.Frame(study)
        frame.pack(fill=tk.BOTH, expand=True)
        study.update()

        before_ids = set(_after_ids(self.root))
        with mock.patch.object(tk.PanedWindow, "sash_place", autospec=True) as mock_sash:
            app._build_tab_reader(frame)
            self.assertEqual(mock_sash.call_count, 0)
            _pump_events(self.root, 0.55)
            self.assertEqual(mock_sash.call_count, 0)

        leftover_ids = set(_after_ids(self.root)) - before_ids
        self.assertEqual(
            leftover_ids, set(),
            f"Tiny pane should stop polling after bounded retries, left: {leftover_ids}",
        )

    def test_mapped_reader_places_usable_sash_defaults(self):
        """A mapped Reader frame receives the ~62% horizontal and >=160/30% vertical split."""
        app = self._make_reader_shell()
        study = self._make_study_window(withdrawn=False, geometry="900x600")
        frame = tk.Frame(study)
        frame.pack(fill=tk.BOTH, expand=True)

        app._build_tab_reader(frame)
        study.update()
        _pump_events(self.root, 0.05)

        w = app._reader_body.winfo_width()
        h = app._reader_body.winfo_height()
        self.assertGreaterEqual(w, 60)
        self.assertGreaterEqual(h, 60)
        self.assertAlmostEqual(app._reader_body.sash_coord(0)[0], int(w * 0.62), delta=2)
        self.assertAlmostEqual(
            app._reader_right_pane.sash_coord(0)[1], max(160, int(h * 0.30)), delta=2
        )

    def test_reopen_after_withdrawn_build_places_usable_sash_defaults(self):
        """Reader built while withdrawn places usable defaults once reopened/mapped."""
        app = self._make_reader_shell()
        study = self._make_study_window(withdrawn=True, geometry="900x600")
        frame = tk.Frame(study)
        frame.pack(fill=tk.BOTH, expand=True)

        before_ids = set(_after_ids(self.root))
        app._build_tab_reader(frame)
        # Wait past the initial 150 ms window while still withdrawn.
        _pump_events(self.root, 0.22)
        self.assertFalse(bool(app._reader_body.winfo_ismapped()))
        self.assertEqual(set(_after_ids(self.root)) - before_ids, set())

        # Reopen the Study window; Map/Configure places defaults immediately.
        study.deiconify()
        study.update()

        w = app._reader_body.winfo_width()
        h = app._reader_body.winfo_height()
        self.assertTrue(bool(app._reader_body.winfo_ismapped()))
        self.assertAlmostEqual(app._reader_body.sash_coord(0)[0], int(w * 0.62), delta=2)
        self.assertAlmostEqual(
            app._reader_right_pane.sash_coord(0)[1], max(160, int(h * 0.30)), delta=2
        )

    def test_reopen_after_destroy_places_sashes_without_stale_timer(self):
        """Destroying Study and rebuilding via _build_tab_reader works cleanly on reopen."""
        app = self._make_reader_shell()
        study1 = self._make_study_window(withdrawn=True, geometry="900x600")
        frame1 = tk.Frame(study1)
        app._build_tab_reader(frame1)
        study1.destroy()

        study2 = self._make_study_window(withdrawn=False, geometry="920x620")
        frame2 = tk.Frame(study2)
        frame2.pack(fill=tk.BOTH, expand=True)

        errors: list[str] = []
        self.root.tk.createcommand("bgerror", errors.append)
        try:
            app._build_tab_reader(frame2)
            study2.update()
            _pump_events(self.root, 0.22)
        finally:
            try:
                self.root.tk.deletecommand("bgerror")
            except tk.TclError:
                pass

        self.assertEqual(errors, [])
        w = app._reader_body.winfo_width()
        h = app._reader_body.winfo_height()
        self.assertAlmostEqual(app._reader_body.sash_coord(0)[0], int(w * 0.62), delta=2)
        self.assertAlmostEqual(
            app._reader_right_pane.sash_coord(0)[1], max(160, int(h * 0.30)), delta=2
        )

    def test_show_study_tab_reader_entry_and_open_study_workspace_compat(self):
        """Preserves _show_study_tab('reader') entry and unpacked compatibility Reader."""
        app = self._make_reader_shell()
        # Stub only the non-Reader tab builders and legibility/badge hooks so
        # open_study_workspace exercises the real Study shell + Reader build.
        for attr in (
            "_build_tab_study_notes", "_build_tab_ai_chat", "_build_tab_topics",
            "_build_tab_glossary", "_build_tab_commentary", "_build_tab_journal",
            "_build_tab_eisenhower", "_build_tab_planner", "_build_tab_grid",
        ):
            setattr(app, attr, lambda _parent: None)
        app._draw_room_sign = lambda _parent, _key: None
        app._apply_study_legibility = lambda: None
        app._srs_update_review_badge = lambda: None
        app._refresh_tab_study_notes = lambda: None

        errors: list[str] = []
        self.root.tk.createcommand("bgerror", errors.append)
        try:
            before_ids = set(_after_ids(self.root))
            app.open_study_workspace()
            self._windows.append(app._study_win)
            self.root.update()

            # Compatibility Reader frame stays unpacked in open_study_workspace.
            compat_frame = app._reader_body.master
            self.assertEqual(compat_frame.winfo_manager(), "")
            self.assertNotIn("reader", app._study_tab_frames)

            # Destroy Study while callback pending, surviving root must emit no bgerror.
            app._study_win.destroy()
            _pump_events(self.root, 0.22)
            # Cancel the 3000ms _srs_update_review_badge timer if scheduled.
            for aid in set(_after_ids(self.root)) - before_ids:
                try:
                    self.root.after_cancel(aid)
                except tk.TclError:
                    pass
        finally:
            try:
                self.root.tk.deletecommand("bgerror")
            except tk.TclError:
                pass

        self.assertEqual(errors, [])

        # Also verify _show_study_tab("reader") behavior when a mapped reader tab exists.
        study = self._make_study_window(withdrawn=False, geometry="900x600")
        tab_frame = tk.Frame(study)
        tab_btn = tk.Button(study, text="Reader")
        app._study_tab_frames = {"reader": tab_frame}
        app._study_tab_buttons = {"reader": tab_btn}
        app._study_tab_labels = {"reader": "Reader"}
        app._build_tab_reader(tab_frame)
        app._show_study_tab("reader")
        study.update()
        _pump_events(self.root, 0.05)

        w = app._reader_body.winfo_width()
        h = app._reader_body.winfo_height()
        self.assertAlmostEqual(app._reader_body.sash_coord(0)[0], int(w * 0.62), delta=2)
        self.assertAlmostEqual(
            app._reader_right_pane.sash_coord(0)[1], max(160, int(h * 0.30)), delta=2
        )


if __name__ == "__main__":
    unittest.main()
