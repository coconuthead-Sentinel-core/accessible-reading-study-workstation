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
metadata, QA log) are pointed at a temp directory. Each test checks
those paths and reads a canary back from the temp QA log. It does not
stamp the checkout ``qa_debug.log``, which other processes append to.
On the original code the failure test goes red because Save opens the
error dialog and never reaches the "carry didn't land" status.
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


def _inside(path, root):
    path = os.path.abspath(path)
    root = os.path.abspath(root)
    return path == root or path.startswith(root + os.sep)


@unittest.skipUnless(_display_available(), "no display available")
class GoalMatrixDeclineTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._db_ctx = study_db.temp_study_db()
        cls._db = cls._db_ctx.__enter__()
        # Registered before any later step. addClassCleanup still runs
        # when setUpClass fails; tearDownClass does not.
        cls.addClassCleanup(cls._close_db)
        db_location.assert_not_live_db(cls._db)

        cls._side = tempfile.mkdtemp(prefix="sf_goal_carry_")
        cls.addClassCleanup(shutil.rmtree, cls._side, True)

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
        cls.addClassCleanup(cls._restore_globals)
        app_mod.HANDOFF_STATE_PATH = os.path.join(cls._side, "HANDOFF_STATE.json")
        app_mod.SESSION_STATE_PATH = os.path.join(cls._side, "session.json")
        app_mod._QA_DEBUG_LOG = os.path.join(cls._side, "qa_debug.log")
        app_mod.LIBRARY_DIR = os.path.join(cls._side, "library")
        os.makedirs(app_mod.LIBRARY_DIR)
        app_mod.NOTES_FILE = os.path.join(cls._side, "notes.md")
        app_mod.STUDY_DIR = cls._side
        study_db.STUDY_DIR = cls._side

        # WO-011 (2026-12-11): this fixture builds its OWN root, and the
        # app creates its tk.StringVars internally with no master -- so
        # they attach to `tk._default_root`. Once ANY earlier test in the
        # suite has built a root, that default is the OTHER interpreter,
        # the widgets here show one variable while this file reads
        # another by name, and every value reads back as "". Nothing
        # fails loudly; the assertions just compare against empty
        # strings. Measured: these tests pass alone and failed the
        # moment a new result gate elsewhere created a root first.
        #
        # So the fixture claims the default for as long as it owns a
        # root, and hands it back afterwards.
        cls._saved_default_root = tk._default_root
        cls.root = tk.Tk()
        tk._default_root = cls.root
        cls.addClassCleanup(cls._destroy_root)
        cls.root.withdraw()
        cls.app = app_mod.BookReader(cls.root)
        cls.frame = tk.Frame(cls.root)
        cls.app._build_goals_panel(cls.frame)
        cls.root.update()
        cls._errors = []
        cls._real_showerror = app_mod.messagebox.showerror
        app_mod.messagebox.showerror = cls._record_error
        cls.addClassCleanup(cls._restore_showerror)

    @classmethod
    def _record_error(cls, title, message, **_k):
        cls._errors.append((str(title), str(message)))

    @classmethod
    def _close_db(cls):
        ctx = getattr(cls, "_db_ctx", None)
        if ctx is not None:
            cls._db_ctx = None
            ctx.__exit__(None, None, None)

    @classmethod
    def _restore_globals(cls):
        saved = getattr(cls, "_saved", None)
        app = getattr(cls, "app_mod", None)
        if not saved or app is None:
            return
        app.HANDOFF_STATE_PATH = saved["handoff"]
        app.SESSION_STATE_PATH = saved["session"]
        app._QA_DEBUG_LOG = saved["qa"]
        app.LIBRARY_DIR = saved["library"]
        app.NOTES_FILE = saved["notes"]
        app.STUDY_DIR = saved["study_dir"]
        study_db.STUDY_DIR = saved["study_db_dir"]

    @classmethod
    def _destroy_root(cls):
        root = getattr(cls, "root", None)
        if root is None:
            return
        cls.root = None
        try:
            root.destroy()
        except Exception:
            pass
        import tkinter as _tk
        _tk._default_root = getattr(cls, "_saved_default_root", None)

    @classmethod
    def _restore_showerror(cls):
        real = getattr(cls, "_real_showerror", None)
        app = getattr(cls, "app_mod", None)
        if real is not None and app is not None:
            app.messagebox.showerror = real

    def setUp(self):
        self._errors.clear()
        self._press("＋ New")

    def tearDown(self):
        # Paths and a canary in the temp log. The checkout qa_debug.log
        # is shared with other processes, so its size and mtime are not
        # evidence about this test.
        app = self.app_mod
        named = {
            "handoff": app.HANDOFF_STATE_PATH,
            "session": app.SESSION_STATE_PATH,
            "qa": app._QA_DEBUG_LOG,
            "library": app.LIBRARY_DIR,
            "notes": app.NOTES_FILE,
            "study_dir": app.STUDY_DIR,
            "study_db_dir": study_db.STUDY_DIR,
        }
        for name, path in named.items():
            self.assertTrue(
                _inside(path, self._side),
                "%s is outside the temp sidecar dir: %s" % (name, path))
        self.assertEqual(
            os.path.abspath(study_db.STUDY_DB), os.path.abspath(self._db))
        db_location.assert_not_live_db(study_db.STUDY_DB)
        token = "goal-matrix-isolation %s" % self.id()
        app._qlog(token)
        with open(app._QA_DEBUG_LOG, encoding="utf-8") as handle:
            self.assertIn(token, handle.read())

    def _walk(self, widget, kind):
        found = []
        for child in widget.winfo_children():
            if child.winfo_class() == kind:
                found.append(child)
            found.extend(self._walk(child, kind))
        return found

    def _press(self, label):
        # Batch 16 (Q61/Q62): Goals uses the Floating Toolbar Traffic Light
        # (🟢 Add -> _clear_form, 🟡 Save -> _save_goal, 🔴 Delete -> _delete_goal).
        tl_map = {
            "＋ New": self.app._ftb_action_add,
            "💾 Save": self.app._ftb_action_save,
            "🗑 Delete": self.app._ftb_action_remove,
        }
        if label in tl_map:
            self.app._ftb_dock_target = "main"
            self.app._main_active_page = "goals"
            tl_map[label]()
            self.root.update()
            return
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
