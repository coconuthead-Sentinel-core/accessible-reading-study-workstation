"""New-goal Save must survive a Matrix handoff that returns False.

The goals row is committed, then ``_save_goal`` carries the next action
into the Matrix and, only when that returns True, into the Planner.
``today`` and ``_subst`` are assigned inside that success branch. The
status text after the branch formatted both names anyway, so a False
return raised UnboundLocalError. The outer handler showed
"Could not save goal" even though the row and its edit id were already
stored.

This drives the real 💾 Save button on a goals panel built against
``temp_study_db()``. Sidecar files (session, handoff, notes, library
metadata, QA log) are pointed at a temp directory. On the original
code the failure test goes red because Save opens the error dialog and
never reaches the "carry didn't land" status.
"""

import os
import shutil
import sqlite3
import sys
import tempfile
import unittest

try:
    import tkinter as tk
except Exception:                                    # pragma: no cover
    tk = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from lyceum.db import db_location, study_db


def _display_available():
    if tk is None:
        return False
    try:
        root = tk.Tk()
        root.withdraw()
        root.destroy()
        return True
    except Exception:
        return False


def _stamp(path):
    if not os.path.exists(path):
        return None
    st = os.stat(path)
    return (st.st_size, st.st_mtime_ns)


@unittest.skipUnless(_display_available(), "no display available")
class GoalMatrixDeclineTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._db_ctx = study_db.temp_study_db()
        cls._db = cls._db_ctx.__enter__()
        db_location.assert_not_live_db(cls._db)

        cls._side = tempfile.mkdtemp(prefix="sf_goal_carry_")
        import sentinel_personal_development as app_mod
        cls.app_mod = app_mod
        cls._saved = {
            "handoff": app_mod.HANDOFF_STATE_PATH,
            "session": app_mod.SESSION_STATE_PATH,
            "qa": app_mod._QA_DEBUG_LOG,
            "library": app_mod.LIBRARY_DIR,
            "notes": app_mod.NOTES_FILE,
            "study_dir": app_mod.STUDY_DIR,
            "study_db_dir": study_db.STUDY_DIR,
        }
        # Live files this test must not rewrite. Captured before the
        # redirects, checked again after the window is destroyed.
        cls._live = {
            "db": _stamp(db_location.live_db_path()),
            "session": _stamp(app_mod.SESSION_STATE_PATH),
            "handoff": _stamp(app_mod.HANDOFF_STATE_PATH),
            "notes": _stamp(app_mod.NOTES_FILE),
            "qa": _stamp(app_mod._QA_DEBUG_LOG),
        }
        app_mod.HANDOFF_STATE_PATH = os.path.join(cls._side, "HANDOFF_STATE.json")
        app_mod.SESSION_STATE_PATH = os.path.join(cls._side, "session.json")
        app_mod._QA_DEBUG_LOG = os.path.join(cls._side, "qa_debug.log")
        app_mod.LIBRARY_DIR = os.path.join(cls._side, "library")
        os.makedirs(app_mod.LIBRARY_DIR)
        app_mod.NOTES_FILE = os.path.join(cls._side, "notes.md")
        app_mod.STUDY_DIR = cls._side
        study_db.STUDY_DIR = cls._side

        cls.root = tk.Tk()
        cls.root.withdraw()
        cls.app = app_mod.BookReader(cls.root)
        cls.frame = tk.Frame(cls.root)
        cls.app._build_goals_panel(cls.frame)
        cls.root.update()
        cls._errors = []
        cls._real_showerror = app_mod.messagebox.showerror
        app_mod.messagebox.showerror = cls._record_error

    @classmethod
    def _record_error(cls, title, message, **_k):
        cls._errors.append((str(title), str(message)))

    @classmethod
    def tearDownClass(cls):
        app = cls.app_mod
        app.messagebox.showerror = cls._real_showerror
        try:
            cls.root.destroy()
        except Exception:
            pass
        app.HANDOFF_STATE_PATH = cls._saved["handoff"]
        app.SESSION_STATE_PATH = cls._saved["session"]
        app._QA_DEBUG_LOG = cls._saved["qa"]
        app.LIBRARY_DIR = cls._saved["library"]
        app.NOTES_FILE = cls._saved["notes"]
        app.STUDY_DIR = cls._saved["study_dir"]
        study_db.STUDY_DIR = cls._saved["study_db_dir"]
        cls._db_ctx.__exit__(None, None, None)
        shutil.rmtree(cls._side, ignore_errors=True)

    def setUp(self):
        self._errors.clear()
        self._press("＋ New")

    def tearDown(self):
        live_now = {
            "db": _stamp(db_location.live_db_path()),
            "session": _stamp(self._saved["session"]),
            "handoff": _stamp(self._saved["handoff"]),
            "notes": _stamp(self._saved["notes"]),
            "qa": _stamp(self._saved["qa"]),
        }
        self.assertEqual(
            live_now, self._live,
            "a live sidecar or the live study database changed")

    def _walk(self, widget, kind):
        found = []
        for child in widget.winfo_children():
            if child.winfo_class() == kind:
                found.append(child)
            found.extend(self._walk(child, kind))
        return found

    def _press(self, label):
        hits = [b for b in self._walk(self.frame, "Button")
                if b.cget("text") == label]
        self.assertEqual(len(hits), 1, "expected one %r button" % label)
        hits[0].invoke()
        self.root.update()

    def _title_box(self):
        boxes = [t for t in self._walk(self.frame, "Text")
                 if int(t.cget("height")) == 3]
        self.assertEqual(len(boxes), 1, "the goal title box was not found")
        return boxes[0]

    def _fill_title(self, title):
        box = self._title_box()
        box.delete("1.0", tk.END)
        box.insert("1.0", title)

    def _mode_text(self):
        for label in self._walk(self.frame, "Label"):
            name = label.cget("textvariable")
            if not name:
                continue
            try:
                text = str(self.root.globalgetvar(name))
            except tk.TclError:
                continue
            if "EDITING goal" in text or text.startswith("✦ NEW"):
                return text
        self.fail("the goals mode line is not on the panel")

    def _goal_row(self, title):
        con = sqlite3.connect(self._db)
        try:
            return con.execute(
                "SELECT id, title FROM goals WHERE title=?", (title,)
            ).fetchall()
        finally:
            con.close()

    def _planner_rows(self, goal_id):
        con = sqlite3.connect(self._db)
        try:
            return con.execute(
                "SELECT id, day, title FROM planner_tasks WHERE goal_id=?",
                (goal_id,)).fetchall()
        finally:
            con.close()

    def _matrix_body(self, quadrant):
        con = sqlite3.connect(self._db)
        try:
            row = con.execute(
                "SELECT body FROM eisenhower WHERE quadrant=?",
                (quadrant,)).fetchone()
        finally:
            con.close()
        return "" if row is None else (row[0] or "")

    def test_matrix_false_keeps_the_goal_and_skips_the_planner(self):
        title = "Carry decline probe"
        self._fill_title(title)
        real = self.app.add_text_to_matrix_quadrant
        calls = {"n": 0}

        def _decline(*_a, **_k):
            calls["n"] += 1
            return False

        self.app.add_text_to_matrix_quadrant = _decline
        try:
            self._press("💾 Save")
        finally:
            self.app.add_text_to_matrix_quadrant = real

        self.assertEqual(calls["n"], 1, "Save never asked the Matrix")
        self.assertEqual(
            self._errors, [],
            "Save reported a failure after the goal was stored: %r"
            % (self._errors,))
        rows = self._goal_row(title)
        self.assertEqual(len(rows), 1, "the saved goal is missing: %r" % (rows,))
        goal_id = rows[0][0]
        self.assertIn("didn't land", self.app.status_var.get())
        self.assertIn("#%s" % goal_id, self.app.status_var.get())
        self.assertIn("EDITING goal #%s" % goal_id, self._mode_text())
        self.assertEqual(
            self._planner_rows(goal_id), [],
            "the Planner was written after the Matrix declined")

        # The edit id is still the save target. A second Save updates
        # the same row instead of inserting another one.
        self._press("💾 Save")
        self.assertEqual(len(self._goal_row(title)), 1)
        self.assertEqual(self._planner_rows(goal_id), [])

    def test_a_landed_matrix_still_writes_the_planner(self):
        title = "Carry success probe"
        step = "Call the office about the lot rent"
        self._fill_title(title)
        plans = [t for t in self._walk(self.frame, "Text")
                 if int(t.cget("height")) == 4]
        self.assertEqual(len(plans), 1, "the plan-of-action box was not found")
        plans[0].delete("1.0", tk.END)
        plans[0].insert("1.0", step)

        self._press("💾 Save")

        self.assertEqual(
            self._errors, [],
            "a successful carry opened an error dialog: %r" % (self._errors,))
        rows = self._goal_row(title)
        self.assertEqual(len(rows), 1)
        goal_id = rows[0][0]
        self.assertIn(step, self._matrix_body("do"))
        planned = self._planner_rows(goal_id)
        self.assertEqual(len(planned), 1, planned)
        self.assertIn(step, planned[0][2])
        self.assertIn("Carried", self.app.status_var.get())
        self.assertIn("EDITING goal #%s" % goal_id, self._mode_text())


if __name__ == "__main__":
    unittest.main()
