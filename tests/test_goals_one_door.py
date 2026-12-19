"""Checks for Goals navigation and the worksheet entry contract."""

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


def _strings(node):
    return {n.value for n in ast.walk(node)
            if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def _attrs(node):
    return {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}


class OneDoorTest(unittest.TestCase):
    def test_session_setup_opens_first_and_goals_follows_wheel_in_navigation(self):
        session = _func("_build_session_start_panel")
        texts = []
        for call in sorted((n for n in ast.walk(session) if isinstance(n, ast.Call)),
                           key=lambda node: (node.lineno, node.col_offset)):
            if (isinstance(call.func, ast.Attribute) and call.func.attr == "Button"
                    and call.args and isinstance(call.args[0], ast.Name)
                    and call.args[0].id == "tabbar"):
                texts.extend(kw.value.value for kw in call.keywords
                             if kw.arg == "text" and isinstance(kw.value, ast.Constant))
        self.assertEqual(texts[:4], ["🤖 AI Chat", "Check-In", "🏰 City Gates", "🎯 Goals"])
        initial_page_calls = [
            node.value for node in session.body
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name) and node.value.func.id == "_show_ss"
        ]
        self.assertEqual([ast.literal_eval(call.args[0]) for call in initial_page_calls],
                         ["start"])

    def test_goals_navigation_uses_the_callback_from_its_own_worksheet(self):
        panel = _func("_build_goals_panel")
        self.assertTrue(any(isinstance(node, ast.Return)
                            and isinstance(node.value, ast.Name)
                            and node.value.id == "_enter_goals_room"
                            for node in panel.body))
        self.assertNotIn("_zz_enter_goals_room", _attrs(panel))
        self.assertIn("enter_goals_room()", ast.unparse(_func("_show_goals")))

    def test_snapshot_footer_keeps_navigation_out_of_the_ratings_page(self):
        wheel = _func("_build_wheel_panel")
        self.assertTrue({"goto_goals", "goto_start"}.isdisjoint(
            arg.arg for arg in wheel.args.args))
        self.assertTrue({"🎯 Set goals on weak areas", "▶ Start session"}.isdisjoint(
            _strings(wheel)))

    def test_goals_entry_reports_declines(self):
        entry = _func("_enter_goals_room")
        self.assertTrue(any("goals-enter: DECLINED" in s for s in _strings(entry)))
        self.assertIn("set_status", _attrs(entry))


class ListboxSelectionTest(unittest.TestCase):
    """Law 6 item 1 — a CRUD listbox must not export its selection."""

    def test_goals_listbox_does_not_export_its_selection(self):
        panel = _func("_build_goals_panel")
        for node in ast.walk(panel):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if isinstance(func, ast.Attribute) and func.attr == "Listbox":
                for kw in node.keywords:
                    if kw.arg == "exportselection":
                        self.assertIs(kw.value.value, False,
                                      "exportselection must be False")
                        return
                self.fail("the goals Listbox has no exportselection=False — "
                          "Tk's default lets a neighbouring widget steal the "
                          "selection while the form still holds a goal id")
        self.fail("no Listbox found in _build_goals_panel")


if __name__ == "__main__":
    unittest.main()
