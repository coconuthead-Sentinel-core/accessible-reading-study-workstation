"""D-03 — deleting a goal must leave a trace, and name both dependents.

Mostly static gates over the app source, because `_delete_goal` is a
closure inside `_build_goals_panel` and cannot be imported directly.

W-09b/§5b (2026-12-11): the confirm gate used to be static too -- it
walked the AST for an `askyesno` call and asserted the old wording was
absent from it. That proves the source does not contain a string; it
does not prove the owner is shown a useful one. It now builds the real
panel, presses the real Delete button, and reads the message the dialog
was actually handed. A replacement has to replace, so the AST version
was REMOVED rather than left beside the new one -- otherwise the blind
gate stays in the suite, the count goes up, and the weak assertion
still reports green.

WHAT THESE PROVE: the handler reads the row before destroying it, counts
both dependent tables, names the goal in its confirm, and breadcrumbs
every one of its five exits.

WHAT THEY DO NOT PROVE: that the strings are *true* at run time. The
cascade and the stranding are schema facts asserted in
test_gate07_migration.py; the real-screen walk is still owed.

Why both dependents, and why this file says which is which: an
independent audit caught the first draft of this fix naming the WRONG
table. `goal_checkins` is ON DELETE CASCADE, so those rows are DESTROYED
with the goal. `planner_tasks.goal_id` has no foreign key, so those rows
SURVIVE and keep the dead id. The first draft had it backwards and would
have shown a destruction as a survival -- a false reassurance inside a
confirm dialog on a destructive button.
"""

import ast
import os
import unittest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_APP = os.path.join(_REPO, "sentinel_personal_development.py")

_TREE = None


def _app_tree():
    global _TREE
    if _TREE is None:
        with open(_APP, encoding="utf-8") as f:
            _TREE = ast.parse(f.read())
    return _TREE


def _func(name):
    for node in ast.walk(_app_tree()):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise AssertionError("%s not found in the app source" % name)


def _qlog_text(node):
    """Every string that reaches a _qlog call inside `node`.

    Reads the CALLS, not the surrounding prose. The comments in this
    handler necessarily quote the words they fixed, so a plain text scan
    over the function would match its own documentation -- the trap that
    has cost this board five tickets.
    """
    out = []
    for n in ast.walk(node):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                and n.func.id == "_qlog"):
            for arg in n.args:
                out += [c.value for c in ast.walk(arg)
                        if isinstance(c, ast.Constant)
                        and isinstance(c.value, str)]
    return out


class GoalDeleteSpeaksTest(unittest.TestCase):

    def test_every_exit_breadcrumbs(self):
        # Law 3. Five exits: nothing selected, id not in the table,
        # declined, failed, committed. A silent return is the defect.
        text = " ".join(_qlog_text(_func("_delete_goal")))
        for phrase in ("goal-delete: refused, nothing selected",
                       "not in the table",
                       "goal-delete: declined",
                       "goal-delete: FAILED",
                       "goal-delete: committed"):
            self.assertIn(phrase, text,
                          "an exit of _delete_goal no longer breadcrumbs")

    def test_the_row_is_read_before_it_is_destroyed(self):
        # THE ORDERING IS THE FIX. You cannot breadcrumb what you have
        # already deleted. Asserted by line position, not by presence --
        # a handler containing both statements in the wrong order would
        # satisfy a presence check and still be the defect.
        fn = _func("_delete_goal")
        reads, deletes = [], []
        for n in ast.walk(fn):
            if not isinstance(n, ast.Call):
                continue
            sql = " ".join(c.value for c in ast.walk(n)
                           if isinstance(c, ast.Constant)
                           and isinstance(c.value, str))
            if "SELECT title, life_area FROM goals" in sql:
                reads.append(n.lineno)
            if "DELETE FROM goals" in sql:
                deletes.append(n.lineno)
        self.assertTrue(reads, "_delete_goal no longer reads the row first")
        self.assertTrue(deletes, "the DELETE vanished from _delete_goal")
        self.assertLess(min(reads), min(deletes),
                        "the row is read AFTER the delete -- the breadcrumb "
                        "would describe a row that no longer exists")

    def test_both_dependent_tables_are_counted(self):
        # Law 11: a guard that names one path must name every path to the
        # same data. The delete path has TWO dependents and they behave
        # oppositely. Counting only one understates the damage.
        fn = _func("_delete_goal")
        sql = " ".join(c.value for c in ast.walk(fn)
                       if isinstance(c, ast.Constant)
                       and isinstance(c.value, str))
        self.assertIn("FROM goal_checkins WHERE goal_id=?", sql,
                      "the cascade-deleted check-ins are no longer counted")
        self.assertIn("FROM planner_tasks WHERE goal_id=?", sql,
                      "the stranded planner rows are no longer counted")

    def test_the_committed_breadcrumb_reports_both_counts(self):
        text = " ".join(_qlog_text(_func("_delete_goal")))
        self.assertIn("checkins_cascaded=", text)
        self.assertIn("planner_rows_stranded=", text)


    def test_the_cascade_is_not_turned_off_and_the_stranded_rows_are_not_deleted(self):
        # Scope marker, enforced. Turning the cascade off reopens the
        # rowid-reuse hole GATE-07 closed; deleting the stranded planner
        # rows destroys tasks the owner may still mean to do. This fix
        # NAMES them and touches neither.
        fn = _func("_delete_goal")
        sql = " ".join(c.value for c in ast.walk(fn)
                       if isinstance(c, ast.Constant)
                       and isinstance(c.value, str))
        self.assertNotIn("DELETE FROM planner_tasks", sql)
        self.assertNotIn("DELETE FROM goal_checkins", sql)
        self.assertNotIn("foreign_keys = OFF", sql)


if __name__ == "__main__":
    unittest.main()


class TheConfirmNamesTheGoalAtRuntimeTest(unittest.TestCase):
    """What the owner is SHOWN, not what the source contains."""

    def setUp(self):
        import sqlite3, sys, tempfile, tkinter as tk
        sys.path.insert(0, _REPO)
        sys.path.insert(0, os.path.join(_REPO, "tests"))
        from lyceum.db import db_location
        import lyceum.db.study_db as sdb
        import gui_base
        self.tk = tk
        d = tempfile.mkdtemp(prefix="d03_runtime_")
        sdb.STUDY_DB = os.path.join(d, "study.db")
        db_location.assert_not_live_db(sdb.STUDY_DB)
        sdb.init_study_db()
        con = sqlite3.connect(sdb.STUDY_DB)
        con.execute("INSERT INTO goals (title,life_area,status,created_at,"
                    "updated_at) VALUES ('RUN A HALF MARATHON','physical',"
                    "'active','t','t')")
        con.commit(); con.close()
        import sentinel_personal_development as m
        m.HANDOFF_STATE_PATH = os.path.join(d, "H.json")
        self.root = gui_base._shared_root()
        self.app = m.BookReader(self.root)
        self.root.update()
        self.frame = tk.Frame(self.root)
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.app._build_goals_panel(self.frame)
        for _ in range(2):
            self.root.update(); self.root.update_idletasks()

    def tearDown(self):
        try:
            self.frame.destroy()
        except Exception:
            pass

    def _widgets(self, cls):
        def walk(w):
            out = []
            for c in w.winfo_children():
                if c.winfo_class() == cls:
                    out.append(c)
                out += walk(c)
            return out
        return walk(self.frame)

    def test_the_message_the_dialog_is_handed_names_the_goal(self):
        from tkinter import messagebox
        lb = self._widgets("Listbox")[0]
        # Load the goal the way the panel loads one, then press Delete.
        was = lb.cget("exportselection")
        try:
            lb.configure(exportselection=True)
            lb.selection_set(0)
            lb.event_generate("<<ListboxSelect>>")
            self.root.update()
        finally:
            lb.configure(exportselection=was)

        # Batch 16 (Q61/Q62): Goals routes Delete through the Floating Toolbar
        # Traffic Light (_goals_hooks["delete"]) rather than a duplicate inline button.
        hooks = getattr(self.app, "_goals_hooks", None) or {}
        delete_fn = hooks.get("delete")
        self.assertIsNotNone(delete_fn, "Goals must register Toolbar 🔴 Delete hook")

        seen = []
        real = messagebox.askyesno
        messagebox.askyesno = lambda *a, **k: (
            seen.append(" ".join(str(x) for x in a)
                        + " " + str(k.get("message", ""))), False)[1]
        try:
            delete_fn()
            self.root.update()
        finally:
            messagebox.askyesno = real

        self.assertTrue(
            seen, "pressing Delete on a loaded goal must ask first")
        said = " ".join(seen)
        self.assertIn(
            "RUN A HALF MARATHON", said,
            "the confirm must NAME the goal it is about to destroy -- "
            '"Delete this goal?" identifies nothing')
        self.assertNotIn("Delete this goal?", said)
