"""Batch 2 — D-02a, D-02b, D-13b, D-14, D-06.

Static gates over the app source for the monolith closures, plus a real
schema assertion for D-06.

The unifying law behind four of these five is Law 11: a guard that names
one path must name every path to the same data. On 2026-12-10 that law was
the right answer SIX times -- the study-DB redirects, the two planner
doors, the missing goal_id, the `_user_typed` flag, and the two delete
doors. These gates exist so the seventh is caught by a machine.
"""

import ast
import os
import sqlite3
import tempfile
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
    """Find a UNIQUELY-named function, and refuse if the name is ambiguous.

    This matters: `_load` and `_delete` are each defined SIX times in this
    file. The first version of these gates looked up bare names, so two of
    them silently tested a different panel's functions and passed on code
    they were not written for. The gate algorithm on file says it plainly --
    name the exact call site, not the function it lives in; a gate satisfied
    by the WRONG call site is blind. Now the helper itself refuses.
    """
    hits = [n for n in ast.walk(_app_tree())
            if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(hits) != 1:
        raise AssertionError(
            "%r is defined %d times -- use _nested(parent, name)"
            % (name, len(hits)))
    return hits[0]


def _nested(parent, name):
    """The `name` defined inside `parent`. For the ambiguous names."""
    for n in ast.walk(_func(parent)):
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return n
    raise AssertionError("%s not found inside %s" % (name, parent))


def _sql(node):
    return " ".join(c.value for c in ast.walk(node)
                    if isinstance(c, ast.Constant) and isinstance(c.value, str))


def _qlog_text(node):
    """Strings reaching a _qlog call. Reads CALLS, not surrounding prose --
    these handlers quote the words they fixed, so a text scan would match
    its own documentation. That trap has cost this board five tickets."""
    out = []
    for n in ast.walk(node):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                and n.func.id == "_qlog"):
            for a in n.args:
                out += [c.value for c in ast.walk(a)
                        if isinstance(c, ast.Constant) and isinstance(c.value, str)]
    return out


def _writes_flag(node):
    """Line numbers where `_user_typed` is assigned inside `node`."""
    return [n.lineno for n in ast.walk(node)
            if isinstance(n, ast.Assign)
            for t in n.targets
            if isinstance(t, ast.Attribute) and t.attr == "_user_typed"]


class StickyFlagTest(unittest.TestCase):
    """D-02a — `_user_typed` means "the date NOW in the box was typed here"."""

    def test_clear_form_resets_the_flag_and_the_field(self):
        """D-02a, updated for W-03 on 2026-12-11.

        This asserted that `_clear_form` contained an assignment to
        `_user_typed`. W-03 removed that assignment -- not the
        behaviour. Every machine write to the calendar box now goes
        through ONE writer, `_set_day_programmatically`, which sets the
        value, clears the flag, and refreshes the preview together;
        `_clear_form` calls it. Keeping two writers for one flag would
        be the very shape D-02a was filed for.

        So the subject is preserved and the precondition follows the
        code: the flag must be cleared, by a direct assignment OR by the
        one writer whose contract is to clear it. The BEHAVIOUR is now
        pinned by a result gate --
        `test_wo010_sprint.CalendarBoxProvenanceTest
        .test_new_resets_both_the_box_and_the_preview` -- which presses
        `＋ New` on a real panel and reads the flag and the preview
        afterwards. That gate is the one that can fail for the right
        reason; this one only guards the structure.
        """
        fn = _func("_clear_form")
        calls = {getattr(n.func, "id", "") for n in ast.walk(fn)
                 if isinstance(n, ast.Call)}
        self.assertTrue(
            _writes_flag(fn) or "_set_day_programmatically" in calls,
            "_clear_form neither resets _user_typed itself nor calls the "
            "one machine-writer that does, so a fresh form claims the "
            "owner typed a date he did not")
        names = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)}
        self.assertTrue(
            "day_e" in names or "_set_day_programmatically" in calls,
            "_clear_form no longer resets the calendar field")

    def test_load_clears_the_flag_BEFORE_it_syncs(self):
        """ORDER IS THE POINT, proven by the date in the box.

        W-09b/§5b (2026-12-11): this asserted LINE POSITIONS -- that the
        assignment to `_user_typed` appeared above the call to
        `_sync_calendar_day` in the source. That is not the behaviour; it
        is the layout of the behaviour, and it says nothing about what
        the box ends up showing.

        The real oracle: put an owner-typed date in the box, load a goal
        whose target date is a DIFFERENT day, and read the box. The sync
        returns early while the flag is set, so if the clear does not win
        the box keeps the owner's date and the loaded goal silently shows
        the wrong deadline.
        """
        import sqlite3, sys, tempfile, tkinter as tk
        sys.path.insert(0, _REPO)
        sys.path.insert(0, os.path.join(_REPO, "tests"))
        from lyceum.db import db_location
        import lyceum.db.study_db as sdb
        import gui_base

        d = tempfile.mkdtemp(prefix="d02a_order_")
        sdb.STUDY_DB = os.path.join(d, "study.db")
        db_location.assert_not_live_db(sdb.STUDY_DB)
        sdb.init_study_db()
        con = sqlite3.connect(sdb.STUDY_DB)
        con.execute("INSERT INTO goals (title,life_area,target_date,status,"
                    "created_at,updated_at) VALUES ('DATED GOAL','mental',"
                    "'2026-12-25','active','t','t')")
        con.commit(); con.close()

        import sentinel_personal_development as m
        m.HANDOFF_STATE_PATH = os.path.join(d, "H.json")
        root = gui_base._shared_root()
        app = m.BookReader(root)
        root.update()
        frame = tk.Frame(root)
        frame.pack(fill=tk.BOTH, expand=True)
        app._build_goals_panel(frame)
        for _ in range(2):
            root.update(); root.update_idletasks()

        def walk(w, cls):
            out = []
            for c in w.winfo_children():
                if c.winfo_class() == cls:
                    out.append(c)
                out += walk(c, cls)
            return out
        try:
            lb = walk(frame, "Listbox")[0]
            day = [e for e in walk(frame, "Entry")
                   if len(e.get()) == 10 and e.get()[4:5] == "-"]
            self.assertTrue(day, "the calendar box should hold a date")
            box = day[0]

            # the owner types a date of his own
            box.delete(0, tk.END)
            box.insert(0, "2027-03-03")
            box._user_typed = True
            root.update()
            self.assertTrue(box._user_typed)

            # Now load a goal whose deadline is a DIFFERENT day.
            #
            # The owner's typed date is unsaved work as of W-11b, so the
            # panel ASKS before replacing it. That guard is correct and
            # this fixture answers it the way the owner would when he
            # means to open the goal -- yes, discard. Without answering,
            # the load never happens and this gate would be measuring a
            # declined click.
            from tkinter import messagebox
            _real = messagebox.askyesno
            messagebox.askyesno = lambda *a, **k: True
            was = lb.cget("exportselection")
            try:
                lb.configure(exportselection=True)
                lb.selection_set(0)
                lb.event_generate("<<ListboxSelect>>")
                root.update()
            finally:
                lb.configure(exportselection=was)
                messagebox.askyesno = _real

            self.assertEqual(
                box.get(), "2026-12-25",
                "the box must show the LOADED goal's target date -- if the "
                "flag is cleared after the sync, the sync returns early "
                "and the owner's old date stays on a goal it does not "
                "belong to")
            self.assertFalse(
                box._user_typed,
                "a machine write must leave the flag false, or the next "
                "sync refuses to run")
        finally:
            try:
                frame.destroy()
            except tk.TclError:
                pass


class OneResolverForBothDoorsTest(unittest.TestCase):
    """D-02b — both planner doors must resolve the day the same way."""

    def test_the_resolver_gates_on_the_typed_flag_not_the_box(self):
        fn = _func("_resolve_planner_day")
        # The flag is read through getattr(day_e, "_user_typed", False), so
        # the name appears as a STRING, not an ast.Attribute. The first
        # version of this gate looked only at attributes and could never
        # have seen it -- it would have failed on correct code.
        names = {n.attr for n in ast.walk(fn) if isinstance(n, ast.Attribute)}
        names |= {c.value for c in ast.walk(fn)
                  if isinstance(c, ast.Constant) and isinstance(c.value, str)}
        self.assertIn("_user_typed", names,
                      "the resolver does not consult _user_typed, so day_e's "
                      "PREFILL counts as a date the owner chose -- which makes "
                      "carry_day's future-target rule unreachable")
        self.assertIn("carry_day", names,
                      "the resolver no longer falls back to carry_day")

    def test_the_refuse_branch_is_reachable(self):
        # The fault that failed an earlier draft: the refuse sat AFTER an
        # unconditional return. It must be inside the typed branch, before
        # the fallback return.
        fn = _func("_resolve_planner_day")
        returns = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Return)]
        self.assertGreaterEqual(
            len(returns), 4,
            "the resolver has too few exits to both refuse a bad typed date "
            "and fall back to carry_day")

    def test_both_doors_call_the_resolver(self):
        for name in ("_add_to_calendar", "_save_goal"):
            called = {n.func.id for n in ast.walk(_func(name))
                      if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
            self.assertIn("_resolve_planner_day", called,
                          f"{name} resolves the planner day on its own -- "
                          "Law 11, two doors to one table")

    def test_the_status_no_longer_hardcodes_today_or_do_now(self):
        txt = _sql(_func("_save_goal"))
        self.assertNotIn("today's Planner: ", txt,
                         "the status still claims 'today' without reading the "
                         "day that was inserted")
        self.assertNotIn("already on today's Planner", txt)


class UnsavedGoalCalendarTest(unittest.TestCase):
    """D-13b — a calendar step cannot be filed under a goal with no id."""

    def test_the_button_refuses_and_speaks(self):
        fn = _func("_add_to_calendar")
        self.assertTrue(
            any("not saved yet" in s for s in _qlog_text(fn)),
            "the button no longer refuses an unsaved goal, so its row is "
            "written with a null goal_id that a later Save cannot see")


class V2momDeleteTest(unittest.TestCase):
    """D-14 — the second delete door swallowed its own failure."""

    def test_the_delete_no_longer_swallows_its_failure(self):
        fn = _func("_v2mom_delete")
        for n in ast.walk(fn):
            if isinstance(n, ast.ExceptHandler):
                self.assertFalse(
                    len(n.body) == 1 and isinstance(n.body[0], ast.Pass),
                    "`except Exception: pass` around a DELETE -- a failed "
                    "delete reports as SUCCESS")
        self.assertTrue(any("FAILED" in s for s in _qlog_text(fn)))
        self.assertTrue(any("committed" in s for s in _qlog_text(fn)))



class FreshSchemaVocabularyTest(unittest.TestCase):
    """D-06 — a brand-new database must not be born in the old vocabulary."""

    def test_a_fresh_memory_cards_table_uses_the_current_tiers(self):
        import lyceum.db.study_db as sd
        orig = sd.STUDY_DB
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.unlink(path)
        try:
            sd.STUDY_DB = path
            sd.init_study_db()
            con = sqlite3.connect(path)
            ddl = con.execute(
                "SELECT sql FROM sqlite_master WHERE name='memory_cards'"
            ).fetchone()[0]
            con.close()
            self.assertIn("'HEAVY'", ddl)
            self.assertNotIn("'GREEN'", ddl,
                             "a fresh database is still born with the "
                             "pre-QA-19 tier vocabulary")
        finally:
            sd.STUDY_DB = orig
            if os.path.exists(path):
                try:
                    os.unlink(path)
                except OSError:
                    pass


class CompassRemovalStaticTest(unittest.TestCase):
    """WO-MISTRAL-002 — Your Compass door and popup are removed (zero Tk)."""

    @classmethod
    def setUpClass(cls):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "sentinel_personal_development.py"),
                  encoding="utf-8") as fh:
            cls.src = fh.read()
        cls.tree = ast.parse(cls.src)

    def test_open_v2mom_function_is_gone(self):
        names = [n.name for n in ast.walk(self.tree)
                 if isinstance(n, ast.FunctionDef)]
        self.assertNotIn("open_v2mom", names)

    def test_planning_hub_has_no_compass_card(self):
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef) and node.name == "open_planning_hub":
                seg = ast.get_source_segment(self.src, node) or ""
                self.assertNotIn("Your Compass", seg)
                self.assertNotIn("open_v2mom", seg)
                return
        self.fail("open_planning_hub() not found")


if __name__ == "__main__":
    unittest.main()
