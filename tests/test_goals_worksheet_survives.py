"""D-01 and D-13 — the worksheet survives re-entry, and both planner doors
file under the goal.

WHAT THESE GATES PROVE, AND WHAT THEY DO NOT.

These are STATIC gates over the app source, the same instrument as
`test_goals_one_door.py`, because the functions under test are closures
built inside `_build_goals_panel` and cannot be imported.

They prove the CODE no longer clears the form on entry and that both
planner doors pass a goal id. They do NOT prove the thirteen controls
survive on the owner's real screen. That is the real-screen walk, and it
is still owed -- a headless probe passing here has coexisted with real
clicks failing before (Law 6, last item).

A note on a trap an independent audit caught before this file existed:
a BEHAVIOURAL version of gate 1 cannot simply press Goals twice.
`_show_goals` (:14983) returns early when the page is already packed, so
re-selection never reaches `_enter_goals_room` and the gate would pass
with the defect restored. A behavioural test has to call
`_enter_goals_room` itself, or leave the page and come back. A static
gate sidesteps that trap, which is why it is the instrument chosen here.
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


def _calls(node):
    """Names of plain functions called anywhere inside `node`."""
    return [n.func.id for n in ast.walk(node)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]


class WorksheetSurvivesEntryTest(unittest.TestCase):
    """D-01 — entering the Goals room must not throw away the worksheet."""

    def test_entry_does_not_clear_the_form(self):
        # THE GATE. Verified by reintroducing the defect: put
        # `_clear_form()` back into `_enter_goals_room` and this reds.
        entry = _func("_enter_goals_room")
        self.assertNotIn(
            "_clear_form", _calls(entry),
            "_enter_goals_room clears the worksheet again -- D-01. Every "
            "return to the Goals page would destroy what the owner typed; "
            "qa_debug.log recorded 67 such clears.")

    def test_entry_does_not_touch_the_loaded_goal_id(self):
        # Nulling the id while the widgets still hold a goal makes the next
        # Save an INSERT of what is on screen. The confusion recorded at
        # :27550 produced three duplicate goals exactly that way.
        entry = _func("_enter_goals_room")
        for node in ast.walk(entry):
            if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store):
                key = getattr(node.slice, "value", None)
                self.assertNotEqual(
                    key, "id",
                    "_enter_goals_room assigns state['id'] -- a later Save "
                    "would INSERT a duplicate instead of updating.")

    def test_entry_still_lists_every_area_and_speaks_its_declines(self):
        # Removing the clear must not cost the two things entry is FOR.
        entry = _func("_enter_goals_room")
        self.assertIn("_refresh_list", _calls(entry))
        strings = {n.value for n in ast.walk(entry)
                   if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        self.assertTrue(any("goals-enter: DECLINED" in s for s in strings),
                        "Law 3: the decline must still speak.")

    def test_the_breadcrumb_no_longer_claims_a_clear_that_does_not_happen(self):
        # Paperwork-drift class: a record that states a current fact must be
        # checkable. The log said form=cleared for 67 entries; after this
        # fix a log saying so would be false.
        # NOTE, and it is the whole lesson of this gate: the first version
        # of this test scanned EVERY string constant in the function and
        # failed -- on the docstring directly above, which explains the
        # defect and therefore contains the words `form=cleared`. That is
        # the "a text scan matches its own documentation" trap, and the
        # pseudocode on file says in capitals to PARSE when the question is
        # about code. It had already cost this board four tickets; this was
        # the fifth, caught by the gate itself before the commit.
        #
        # So: read the _qlog CALL, not the prose around it.
        entry = _func("_enter_goals_room")
        logged = []
        for node in ast.walk(entry):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "_qlog"):
                for arg in node.args:
                    logged += [n.value for n in ast.walk(arg)
                               if isinstance(n, ast.Constant)
                               and isinstance(n.value, str)]
        self.assertTrue(logged, "_enter_goals_room no longer breadcrumbs")
        joined = " ".join(logged)
        self.assertNotIn(
            "form=cleared", joined,
            "the breadcrumb still claims a clear this function no longer "
            "performs -- paperwork drifted from reality, in the log itself.")
        self.assertIn("form=kept", joined)

    def test_the_new_button_is_still_the_blank_form_control(self):
        # With entry no longer clearing, ＋ New is the ONLY way to a blank
        # worksheet. If this binding is ever lost the owner has no route to
        # one, which would be a worse defect than the one being fixed.
        panel = _func("_build_goals_panel")
        found = False
        for node in ast.walk(panel):
            if not isinstance(node, ast.Call):
                continue
            kw = {k.arg: k for k in node.keywords}
            text = kw.get("text")
            cmd = kw.get("command")
            if (text is not None and isinstance(text.value, ast.Constant)
                    and isinstance(text.value.value, str)
                    and "New" in text.value.value
                    and cmd is not None and isinstance(cmd.value, ast.Name)
                    and cmd.value.id == "_clear_form"):
                found = True
        self.assertTrue(found, "the ＋ New button no longer clears the form")


class BothPlannerDoorsFileUnderTheGoalTest(unittest.TestCase):
    """D-13 — the identity dedupe must reach the Save path, not only ＋."""

    def test_the_save_carry_insert_passes_a_goal_id(self):
        # The ＋ button passes goal_id at :28004 (GATE-30 G3). The save
        # carry did not, so it fell to the TITLE check at :26550 -- and the
        # composed title changes with the action field, so ＋ then Save
        # could write two rows for one goal on one day.
        save = _func("_save_goal")
        inserts = [n for n in ast.walk(save)
                   if isinstance(n, ast.Call)
                   and isinstance(n.func, ast.Attribute)
                   and n.func.attr == "_planner_insert_task"]
        self.assertTrue(inserts, "the carry insert vanished from _save_goal")
        for call in inserts:
            self.assertIn(
                "goal_id", {k.arg for k in call.keywords},
                "a _planner_insert_task call in _save_goal omits goal_id -- "
                "it will dedupe by title, which changes with the action "
                "field. Law 11: every path to the same data.")

    def test_the_guard_keys_on_goal_and_day_together(self):
        # Honest scope marker. The guard is (goal_id, day), so the SAME goal
        # on TWO days is two tasks and both rows SHOULD survive. Asserting
        # "one row" unconditionally would be asserting a stricter rule than
        # the code implements -- the mistake an audit caught in the draft.
        insert = _func("_planner_insert_task")
        sql = " ".join(
            n.value for n in ast.walk(insert)
            if isinstance(n, ast.Constant) and isinstance(n.value, str))
        self.assertIn("goal_id=?", sql)
        self.assertIn("day=?", sql)


if __name__ == "__main__":
    unittest.main()
