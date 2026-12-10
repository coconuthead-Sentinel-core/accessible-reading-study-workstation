"""D-03 — deleting a goal must leave a trace, and name both dependents.

Static gates over the app source: `_delete_goal` is a closure inside
`_build_goals_panel` and cannot be imported.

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

    def test_the_confirm_names_the_goal(self):
        # "Delete this goal?" named nothing. You cannot confirm a
        # destruction you cannot identify.
        fn = _func("_delete_goal")
        for n in ast.walk(fn):
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr == "askyesno"):
                joined = " ".join(
                    c.value for c in ast.walk(n)
                    if isinstance(c, ast.Constant) and isinstance(c.value, str))
                self.assertNotIn(
                    "Delete this goal?", joined,
                    "the confirm still names nothing it is about to destroy")
                return
        self.fail("the delete confirm disappeared from _delete_goal")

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
