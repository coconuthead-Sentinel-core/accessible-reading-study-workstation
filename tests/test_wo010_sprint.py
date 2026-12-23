"""WO-010 sprint — result gates for W-02, W-03, W-04, W-05, W-08, W-11.

Every assertion here reads an OUTCOME: a status line the owner would
see, a row count in SQLite, a returned value. None of them reads the
source for the presence of an identifier.

That rule is not stylistic. Codex's WO-009 audit inserted one fault per
test into the 28 gates written on 2026-12-10; nineteen caught it and
**nine stayed green**, and every one of the nine asserted that code
existed rather than that behaviour was correct. Two more written during
this sprint were caught the same way, by inserting the fault and
watching the gate pass.
"""

import io
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import date

try:
    import tkinter as tk
except Exception:                                    # pragma: no cover
    tk = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
_TESTS = os.path.dirname(os.path.abspath(__file__))
if _TESTS not in sys.path:          # gui_base lives beside this file
    sys.path.insert(0, _TESTS)

from lyceum.db import db_location, study_db

# See NoOwnerUsernameInCommittedDocsTest. Assembled at import time so the
# literal never appears in this file.
_NEEDLE = "sbr" + "ya"


def _display_available():
    if tk is None:
        return False
    try:
        import gui_base
        gui_base._shared_root()
        return True
    except Exception:
        return False


# ONE root and ONE application for this whole module, taken from the
# house harness.
#
# This file originally gave every test class its own `tk.Tk()` and
# destroyed it in tearDownClass, copying `test_batch3_real_render.py`.
# All thirteen tests passed that way -- alone, and under `unittest`
# alone. In the FULL suite, three of them FAILED: the calendar-box
# trace never fired and the save path did not complete, because by then
# another module had already created a root and these were second Tcl
# interpreters.
#
# `tests/gui_base.py` says so in its own header: a second root raises
# `invalid command name "tcl_findLibrary"` and turns green tests into
# skips, "a wobbling suite count". The lesson is the session's own
# lesson one layer up -- a test that passes in isolation has proved
# something about isolation, not about the suite. The gate is the
# instrument, not a file-scoped pytest run.
_SHARED = {}


def _shared_app():
    if "app" in _SHARED:
        return _SHARED
    import gui_base
    root = gui_base._shared_root()
    import sentinel_personal_development as app_mod
    _SHARED["root"] = root
    _SHARED["app_mod"] = app_mod
    _SHARED["app"] = app_mod.BookReader(root)
    root.update()
    return _SHARED


class _GuiBase(unittest.TestCase):
    """Temp DB, redirected handoff file, the SHARED root and app."""

    @classmethod
    def setUpClass(cls):
        if not _display_available():
            raise unittest.SkipTest("no display available")
        cls._dir = tempfile.mkdtemp(prefix="sf_wo010_")
        cls._saved_db = study_db.STUDY_DB
        study_db.STUDY_DB = os.path.join(cls._dir, "study.db")
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.init_study_db()

        shared = _shared_app()
        cls.root = shared["root"]
        cls.app_mod = shared["app_mod"]
        cls.app = shared["app"]
        cls._saved_handoff = cls.app_mod.HANDOFF_STATE_PATH
        cls.app_mod.HANDOFF_STATE_PATH = os.path.join(cls._dir,
                                                      "HANDOFF.json")
        cls.root.update()

    @classmethod
    def tearDownClass(cls):
        # The root is NOT destroyed -- it belongs to the house harness and
        # other modules are still using it.
        study_db.STUDY_DB = cls._saved_db
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff

    def _walk(self, w, kind):
        out = []
        for c in w.winfo_children():
            if c.winfo_class() == kind:
                out.append(c)
            out += self._walk(c, kind)
        return out

    def _panel(self):
        frame = tk.Frame(self.root)
        # PACKED deliberately. Tk does not dispatch events to a widget
        # that is not viewable, so an unpacked frame silently swallows
        # every event_generate -- a test driving it would exercise
        # nothing and pass. That is how the first version of the W-02
        # gate came to be green against unfixed code.
        frame.pack(fill=tk.BOTH, expand=True)
        self.app._build_goals_panel(frame)
        self.root.update()
        self.root.update_idletasks()
        return frame

    def _button(self, frame, label):
        hits = [b for b in self._walk(frame, "Button")
                if label in b.cget("text")]
        if not hits and label in ("New", "Save", "Delete"):
            # Batch 16 (Q61/Q62): Goals routes Add / Save / Delete through
            # the Floating Toolbar Traffic Light instead of duplicate inline buttons.
            verb = {"New": "add", "Save": "save", "Delete": "delete"}[label]
            hooks = getattr(self.app, "_goals_hooks", None) or {}
            if verb in hooks:
                class _TrafficLightProxy:
                    def __init__(self, fn):
                        self._fn = fn
                    def invoke(self):
                        return self._fn()
                return _TrafficLightProxy(hooks[verb])
        self.assertEqual(len(hits), 1,
                         "expected one %r button, found %d"
                         % (label, len(hits)))
        return hits[0]

    def _calendar_box(self, frame):
        """The box prefilled with today (:27975) -- not the target date."""
        iso = date.today().strftime("%Y-%m-%d")
        hits = [e for e in self._walk(frame, "Entry") if e.get().strip() == iso]
        self.assertTrue(hits, "could not find the prefilled calendar box")
        return hits[0]

    def _type_into(self, entry, text):
        """Type as the OWNER types, so _user_typed is set the way the
        application actually sets it. Grok's correction: a malformed date
        only reaches the refusal when the flag is set, and until W-03
        lands the flag is only set by KeyRelease -- so a test that
        'pastes' would pass without exercising the fix at all."""
        entry.delete(0, tk.END)
        entry.insert(0, text)
        entry.event_generate("<KeyRelease>")
        self.root.update()


class UnreadableDateTest(_GuiBase):
    """W-02 — the refusal must STOP the save path, not just narrate it."""

    def test_a_malformed_date_leaves_no_planner_row_and_says_no_None(self):
        frame = self._panel()
        try:
            boxes = self._walk(frame, "Text")
            boxes[0].delete("1.0", tk.END)
            boxes[0].insert("1.0", "W02 unreadable date probe")
            # A plan-of-action, so there is something to carry at all.
            if len(boxes) > 1:
                boxes[-1].delete("1.0", tk.END)
                boxes[-1].insert("1.0", "first step of the probe")
            self._type_into(self._calendar_box(frame), "13/40/2026")

            self._button(frame, "Save").invoke()
            self.root.update()

            said = self.app.status_var.get()

            # THE assertion. A row count proves nothing here:
            # planner_tasks.day is TEXT NOT NULL (study_db.py:242), so
            # passing None RAISES, the bare except swallows it, and the
            # count is zero with or without the fix. My own acceptance
            # check for this said "assert zero rows" and could not have
            # failed. The observable difference is the STATUS.
            self.assertNotIn(
                "None", said,
                "the status shows 'None' as a date -- the refusal branch "
                "did not stop the path and the planner day leaked into "
                "the sentence. It said: %r" % said)
            self.assertIn(
                "not understood", said,
                "the owner is not told his date was unreadable: %r" % said)
            self.assertIn(
                self.app._WHEEL_AREAS[0][1], said,
                "the refusal dropped the composed head, so the goal's "
                "area is missing from it: %r" % said)

            # And the goal itself MUST be saved -- that is the half of
            # W-02 that reported a successful write as a failure.
            con = sqlite3.connect(study_db.STUDY_DB)
            n = con.execute(
                "SELECT COUNT(*) FROM goals WHERE title LIKE "
                "'%W02 unreadable%'").fetchone()[0]
            con.close()
            self.assertEqual(
                n, 1, "the goal row is missing -- an unreadable CALENDAR "
                      "date must not prevent the GOAL from saving")
        finally:
            frame.destroy()
            self.root.update()


class CalendarBoxProvenanceTest(_GuiBase):
    """W-03 — the flag must track the VALUE, not one input device."""

    def test_a_paste_with_no_keystroke_still_counts_as_his_choice(self):
        frame = self._panel()
        try:
            box = self._calendar_box(frame)
            # NO event_generate. This is the case the <KeyRelease> binding
            # could not see: a paste by mouse or context menu changes the
            # value without a key ever being released. The probe that
            # found this drove event_generate("<KeyRelease>") directly and
            # the flag STAYED FALSE, so even the keyboard path was not
            # reliably observable.
            box.delete(0, tk.END)
            box.insert(0, "2027-03-09")
            self.root.update()
            self.assertTrue(
                getattr(box, "_user_typed", False),
                "a date that appeared in the box WITHOUT a keystroke is "
                "not registered as the owner's choice, so Save will "
                "silently schedule for a different day than the one on "
                "screen")
        finally:
            frame.destroy()
            self.root.update()

    def test_new_resets_both_the_box_and_the_preview(self):
        frame = self._panel()
        try:
            box = self._calendar_box(frame)
            box.delete(0, tk.END)
            box.insert(0, "2027-03-09")
            self.root.update()
            self._button(frame, "New").invoke()
            self.root.update()
            self.assertEqual(
                box.get().strip(), date.today().strftime("%Y-%m-%d"),
                "＋ New did not reset the calendar box")
            self.assertFalse(
                getattr(box, "_user_typed", True),
                "＋ New reset the VALUE but left the flag set, so the "
                "machine's own prefill now reads as a date the owner "
                "chose -- which pins the box and makes the target-date "
                "rule unreachable")
            echoes = [l for l in self._walk(frame, "Label")
                      if "2027-03-09" in l.cget("text")]
            self.assertFalse(
                echoes, "the preview still shows the discarded date: %r"
                        % [l.cget("text") for l in echoes])
        finally:
            frame.destroy()
            self.root.update()


class ScoreboardAtomicityTest(_GuiBase):
    """W-04 — one logical save is one transaction, or nothing at all."""

    def test_a_failure_partway_through_changes_nothing(self):
        import contextlib
        import sqlite3 as _sq
        con = _sq.connect(study_db.STUDY_DB)
        for i in range(3):
            con.execute("INSERT INTO lead_measures (text,sort_order,active,"
                        "created_at,updated_at) VALUES (?,?,1,'t','t')",
                        (f"original {i}", i))
        con.commit(); con.close()

        self.app._open_scoreboard_editor()
        self.root.update()
        win = [w for w in self.root.winfo_children()
               if isinstance(w, tk.Toplevel)][-1]
        try:
            boxes = [e for e in self._walk(win, "Entry")]
            self.assertGreaterEqual(len(boxes), 3)
            for i in range(3):
                boxes[i].delete(0, tk.END)
                boxes[i].insert(0, f"EDITED {i}")
            self.root.update()

            # Fail the SECOND statement, which is what Codex did: with
            # per-statement commits the first edit stayed on disk while
            # the owner was told the save had failed.
            real = self.app_mod._db_transaction
            calls = {"n": 0}

            class _Boom(Exception):
                pass

            @contextlib.contextmanager
            def _failing():
                with real() as con:
                    class _Proxy:
                        def execute(_s, *a, **k):
                            calls["n"] += 1
                            if calls["n"] == 2:
                                raise _Boom("injected failure")
                            return con.execute(*a, **k)
                    yield _Proxy()

            self.app_mod._db_transaction = _failing
            try:
                errors = []
                real_err = self.app_mod.messagebox.showerror
                self.app_mod.messagebox.showerror = \
                    lambda *a, **k: errors.append(a)
                try:
                    self._button(win, "Save").invoke()
                    self.root.update()
                finally:
                    self.app_mod.messagebox.showerror = real_err
            finally:
                self.app_mod._db_transaction = real

            self.assertTrue(errors, "the failure was not reported at all")
            con = _sq.connect(study_db.STUDY_DB)
            left = [r[0] for r in con.execute(
                "SELECT text FROM lead_measures WHERE text LIKE 'EDITED%'")]
            con.close()
            self.assertEqual(
                left, [],
                "the save was reported as FAILED but %d edit(s) are on "
                "disk -- the transaction did not roll back: %r"
                % (len(left), left))
            self.assertTrue(
                win.winfo_exists(),
                "the dialog closed after a failed save, so everything he "
                "typed is gone and he must retype it")
        finally:
            if win.winfo_exists():
                win.destroy()
            self.root.update()


class ScoreboardViewportTest(_GuiBase):
    """W-07 — an unbounded list must scroll, not grow past the screen."""

    def test_thirty_measures_fit_the_screen_and_stay_full_height(self):
        import sqlite3 as _sq
        con = _sq.connect(study_db.STUDY_DB)
        con.execute("DELETE FROM lead_measures")
        for i in range(30):
            con.execute("INSERT INTO lead_measures (text,sort_order,active,"
                        "created_at,updated_at) VALUES (?,?,1,'t','t')",
                        (f"measure {i+1}", i))
        con.commit(); con.close()

        self.app._open_scoreboard_editor()
        self.root.update()
        win = [w for w in self.root.winfo_children()
               if isinstance(w, tk.Toplevel)][-1]
        try:
            win.update_idletasks()
            # The height REQUESTED, parsed from geometry() -- not
            # winfo_height(), which reports the height the window was
            # GIVEN and so can never reveal an overflow. That mistake made
            # the first D-09 clipping gate unfalsifiable.
            asked = int(win.geometry().split("+")[0].split("x")[1])
            self.assertLessEqual(
                asked, self.root.winfo_screenheight(),
                "the window is %d px tall on a %d px screen -- growing "
                "one row per measure just moves the clipping to the "
                "display" % (asked, self.root.winfo_screenheight()))

            entries = self._walk(win, "Entry")
            self.assertEqual(len(entries), 30,
                             "expected 30 slots, got %d" % len(entries))
            self.assertEqual(
                sum(1 for e in entries if e.winfo_manager() == "pack"), 30,
                "some slots were never packed, so they are not on screen "
                "at any scroll position")
            shortest = min(e.winfo_height() for e in entries)
            self.assertGreaterEqual(
                shortest, 20,
                "the shortest measure box is %d px tall -- Tk starved the "
                "rows to fit them in. Codex measured ONE pixel here."
                % shortest)
            save = self._button(win, "Save")
            self.assertGreaterEqual(
                save.winfo_height(), 20,
                "the Save button is %d px tall. It was 7 px before D-09 "
                "and must never be squeezed again -- it is outside the "
                "scrolled area for exactly this reason."
                % save.winfo_height())
            self.assertEqual(
                len(self._walk(win, "Scrollbar")), 1,
                "the content is taller than the screen and there is no "
                "scrollbar, so the lower measures cannot be reached")
        finally:
            if win.winfo_exists():
                win.destroy()
            self.root.update()


class V2momDeleteOutcomeTest(unittest.TestCase):
    """W-08 — report the row count, not the absence of an exception."""

    @classmethod
    def setUpClass(cls):
        cls._dir = tempfile.mkdtemp(prefix="sf_w08_")
        cls._saved = study_db.STUDY_DB
        study_db.STUDY_DB = os.path.join(cls._dir, "study.db")
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.init_study_db()

    @classmethod
    def tearDownClass(cls):
        study_db.STUDY_DB = cls._saved

    def _app(self):
        import sentinel_personal_development as app_mod
        return app_mod.BookReader.__new__(app_mod.BookReader)

    def test_deleting_a_row_that_is_not_there_reports_missing(self):
        app = self._app()
        self.assertEqual(
            app._v2mom_delete(987654), "missing",
            "deleting a row that does not exist was reported as a "
            "committed delete -- 'I asked' is not 'it happened'")

    def test_deleting_a_real_row_reports_deleted(self):
        import sqlite3 as _sq
        con = _sq.connect(study_db.STUDY_DB)
        cur = con.execute(
            "INSERT INTO v2mom_goals (vision,created_at,updated_at) "
            "VALUES ('W08 probe','t','t')")
        gid = cur.lastrowid
        con.commit(); con.close()
        app = self._app()
        self.assertEqual(
            app._v2mom_delete(gid), "deleted",
            "a REAL delete was not reported as deleted -- this is the "
            "regression that reading rowcount from the wrong place "
            "would have caused, and it is worse than the bug being fixed")
        con = _sq.connect(study_db.STUDY_DB)
        gone = con.execute("SELECT COUNT(*) FROM v2mom_goals WHERE id=?",
                           (gid,)).fetchone()[0]
        con.close()
        self.assertEqual(gone, 0, "the row is still there")


class ListClickGuardTest(unittest.TestCase):
    """W-11 — the third route to the same work loss.

    A STRUCTURAL gate, and it is being filed as one ON PURPOSE with the
    reason stated, which is the opposite of what the nine blind gates
    did.

    The result gate is not reachable from this harness. The goals
    listbox never becomes MAPPED outside the real study workspace -- it
    was checked unpacked, packed, in a 900x700 root, at two sizes that
    fit the 617 px screen, and through `open_study_workspace()` plus
    `_show_study_tab("goals")`, which maps three listboxes and none of
    them this one. Tk does not deliver an event to an unmapped widget,
    so `event_generate("<<ListboxSelect>>")` is swallowed silently and
    `_load` never runs. The same property is why a `<KeyRelease>` probe
    on the calendar box reported a flag that was never set -- see W-03.

    An event that cannot be delivered cannot be asserted on. So this
    reads the structure instead, and -- unlike the nine -- it was
    verified to FAIL when the guard is removed. The owner's click on the
    goals list is on the UAT list, because that is the only instrument
    that reaches this path today.
    """

    def test_the_list_click_is_guarded_before_it_loads(self):
        import ast
        src = io.open(os.path.join(HERE, "sentinel_personal_development.py"),
                      encoding="utf-8").read()
        tree = ast.parse(src)
        panel = [n for n in ast.walk(tree)
                 if isinstance(n, ast.FunctionDef)
                 and n.name == "_build_goals_panel"]
        self.assertEqual(len(panel), 1, "expected one goals panel builder")
        sel = [n for n in ast.walk(panel[0])
               if isinstance(n, ast.FunctionDef) and n.name == "_on_select"]
        self.assertEqual(
            len(sel), 1,
            "_on_select is defined %d times inside the goals panel, so "
            "this gate cannot tell which one it is reading. An ambiguous "
            "name lookup is how two earlier gates came to be testing a "
            "different panel entirely." % len(sel))

        asks, loads = [], []
        for node in ast.walk(sel[0]):
            if isinstance(node, ast.Call):
                name = getattr(node.func, "attr", "") or getattr(
                    node.func, "id", "")
                if name == "askyesno":
                    asks.append(node.lineno)
                elif name == "_load":
                    loads.append(node.lineno)
                elif name == "_draft_in_progress":
                    asks.append(node.lineno)
        self.assertTrue(
            loads, "_on_select no longer loads a goal at all")
        self.assertTrue(
            asks,
            "the goals list click calls _load with NO dirty check, so "
            "clicking a saved goal while a half-typed worksheet is on "
            "screen overwrites every field silently. Same work loss as "
            "D-01 and W-01, by a third route -- and the REVIEW room's "
            "own list click already guards against it.")
        self.assertLess(
            min(asks), min(loads),
            "the check runs AFTER the load, which is too late -- the "
            "fields are already gone by then")

    def test_one_shared_definition_of_a_draft(self):
        """Law 11 applied to the draft check itself.

        W-01's delete guard and W-11's list guard must ask the SAME
        question. Two copies drift -- that is the entire reason Law 11
        is at eight occurrences.
        """
        import ast
        src = io.open(os.path.join(HERE, "sentinel_personal_development.py"),
                      encoding="utf-8").read()
        tree = ast.parse(src)
        panel = [n for n in ast.walk(tree)
                 if isinstance(n, ast.FunctionDef)
                 and n.name == "_build_goals_panel"][0]
        defs = [n for n in ast.walk(panel)
                if isinstance(n, ast.FunctionDef)
                and n.name == "_draft_in_progress"]
        self.assertEqual(
            len(defs), 1,
            "expected exactly ONE definition of _draft_in_progress, "
            "found %d" % len(defs))
        uses = [n.lineno for n in ast.walk(panel)
                if isinstance(n, ast.Call)
                and (getattr(n.func, "id", "")
                     == "_draft_in_progress")]
        self.assertGreaterEqual(
            len(uses), 2,
            "the shared draft check is used %d time(s). Both the delete "
            "guard and the list-click guard must use it, or they will "
            "answer the same question differently." % len(uses))


class StaleDeleteKeepsTheFormTest(_GuiBase):
    """W-12 — the FOURTH route to the same work loss.

    Drivable as a result gate because it goes through the Delete BUTTON,
    and `invoke()` does not require the widget to be mapped the way
    event delivery does.
    """

    def test_deleting_an_already_gone_goal_keeps_what_is_on_screen(self):
        import sqlite3 as _sq
        frame = self._panel()
        try:
            boxes = self._walk(frame, "Text")
            boxes[0].delete("1.0", tk.END)
            boxes[0].insert("1.0", "W12 stale id probe")
            self.root.update()
            self._button(frame, "Save").invoke()
            self.root.update()

            con = _sq.connect(study_db.STUDY_DB)
            gid = con.execute(
                "SELECT id FROM goals WHERE title LIKE '%W12 stale%'"
            ).fetchone()
            self.assertIsNotNone(gid, "the probe goal did not save")
            # Pull the row out from under the form, which is exactly what
            # a second window or a stale selection does.
            con.execute("DELETE FROM goals WHERE id=?", (gid[0],))
            con.commit(); con.close()

            marker = "W12-EDIT-THAT-MUST-SURVIVE"
            boxes[0].delete("1.0", tk.END)
            boxes[0].insert("1.0", marker)
            self.root.update()

            real = self.app_mod.messagebox.askyesno
            self.app_mod.messagebox.askyesno = lambda *a, **k: True
            try:
                self._button(frame, "Delete").invoke()
                self.root.update()
            finally:
                self.app_mod.messagebox.askyesno = real

            self.assertIn(
                marker, boxes[0].get("1.0", tk.END),
                "discovering the goal was ALREADY GONE also threw away "
                "what was on screen. Nothing was deleted -- the row had "
                "left before the click -- and the owner's typing paid "
                "for it anyway.")
            said = self.app.status_var.get()
            self.assertIn(
                "kept", said.lower(),
                "the owner is not told his typing survived, so he has no "
                "reason to believe it did: %r" % said)
        finally:
            frame.destroy()
            self.root.update()


class DeleteConfirmNamesTheGoalTest(_GuiBase):
    """W-09 closing D-03's blind gate.

    D-03's original gate asserted `assertIn("Name", ast.dump(call))` to
    prove the confirm text was not a bare literal. That is TRUE OF
    EVERY CALL -- `ast.dump` of `messagebox.askyesno(...)` contains
    `Name(id='messagebox')`. Proven by putting the hard-coded literal
    back and watching the gate pass.

    This reads the string the dialog is actually HANDED at runtime.
    """

    def test_the_confirm_names_the_goal_being_destroyed(self):
        frame = self._panel()
        try:
            title = "W09 confirm probe goal"
            boxes = self._walk(frame, "Text")
            boxes[0].delete("1.0", tk.END)
            boxes[0].insert("1.0", title)
            self.root.update()
            self._button(frame, "Save").invoke()
            self.root.update()

            seen = []
            real = self.app_mod.messagebox.askyesno

            def _capture(*a, **k):
                seen.append(" ".join(str(x) for x in a))
                return False            # DECLINE: destroy nothing
            self.app_mod.messagebox.askyesno = _capture
            try:
                self._button(frame, "Delete").invoke()
                self.root.update()
            finally:
                self.app_mod.messagebox.askyesno = real

            self.assertTrue(
                seen, "the delete button destroyed a goal with NO confirm")
            self.assertIn(
                title, seen[0],
                "the confirm does not name the goal it is about to "
                "destroy, so the owner is asked to approve an "
                "irreversible delete without being told WHAT: %r"
                % seen[0])
        finally:
            frame.destroy()
            self.root.update()


class OldDatabaseIsRepairedTest(unittest.TestCase):
    """W-09 closing D-06's real gap.

    D-06's gates proved a FRESH database is correct. The owner does not
    have a fresh database -- he has one built by an older version, and
    the only thing that matters is whether opening the app REPAIRS it.
    That is the direction that was never tested.
    """

    def test_a_database_built_with_the_old_vocabulary_is_migrated(self):
        import sqlite3 as _sq
        d = tempfile.mkdtemp(prefix="sf_d06_")
        db = os.path.join(d, "study.db")
        saved = study_db.STUDY_DB
        study_db.STUDY_DB = db
        db_location.assert_not_live_db(db)
        try:
            # Build the table as the OBSOLETE version did: the real DDL
            # with the vocabulary swapped back. Not a hand-made stub --
            # a four-column stub is what made an earlier attempt at this
            # report a failure that was really an invalid test.
            study_db.init_study_db()
            con = _sq.connect(db)
            ddl = con.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' "
                "AND name='memory_cards'").fetchone()[0]
            # ORDER MATTERS. Replacing 'HEAVY' first rewrites the tier
            # tuple as well, producing DEFAULT 'GREEN' with a CHECK of
            # ('LIGHT','MEDIUM','GREEN') -- a definition that never
            # existed. The first run of this test did exactly that and
            # reported a migration failure that was really a malformed
            # fixture. Same mistake as the four-column stub, one layer up.
            # The REAL historical vocabulary, read out of the migration
            # itself rather than remembered: GREEN/YELLOW/RED. The first
            # version of this fixture wrote AMBER, a tier that never
            # existed, so the migration's replace found nothing and the
            # test reported an app defect that was its own invention.
            # A fixture has to be built from the code's own strings.
            old = (ddl.replace("'LIGHT','MEDIUM','HEAVY'",
                               "'GREEN','YELLOW','RED'")
                      .replace("DEFAULT 'HEAVY'", "DEFAULT 'GREEN'"))
            self.assertIn("DEFAULT 'GREEN'", old,
                          "the fixture's default was not rewritten")
            self.assertIn("'GREEN','YELLOW','RED'", old,
                          "the fixture's tier list was not rewritten")
            self.assertNotIn(
                "'HEAVY'", old,
                "the fixture still mentions the CURRENT vocabulary, so "
                "it is not an old database and this test would prove "
                "nothing: %r" % old)
            con.execute("DROP TABLE memory_cards")
            con.execute(old)
            con.commit()
            before = con.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' "
                "AND name='memory_cards'").fetchone()[0]
            con.close()
            self.assertIn("'GREEN'", before,
                          "the old definition was not installed")

            study_db.init_study_db()        # the repair under test

            con = _sq.connect(db)
            after = con.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' "
                "AND name='memory_cards'").fetchone()[0]
            con.close()
            self.assertNotIn(
                "'GREEN'", after,
                "an EXISTING database still carries the obsolete zone "
                "vocabulary after the app has opened it. Every gate for "
                "D-06 tested a fresh file, which the owner does not "
                "have.")
            from lyceum import zones
            self.assertIn(
                "'%s'" % zones.DEFAULT, after,
                "the migrated table does not carry the current default "
                "zone %r" % zones.DEFAULT)
        finally:
            study_db.STUDY_DB = saved


class NoOwnerUsernameInCommittedDocsTest(unittest.TestCase):
    """W-10 — Law 5: the sweep ends with a gate, or it grows back.

    THIS REPOSITORY IS PUBLIC. W-10 was filed as "fix the WO-002
    absolute path", singular. There were 49 of them across 15 files,
    every one carrying the owner's Windows account name. Fixing one and
    leaving forty-eight is the exact shape of Law 11 -- which is at
    eight occurrences precisely because its siblings keep getting
    missed -- so all of them went.

    Note what this gate does NOT claim: the strings are gone from the
    WORKING TREE, not from git history, and the repository has been
    public throughout. The name is already out. This stops the next
    document from adding another one; it does not undo anything.
    """

    # The three in the application are FUNCTIONAL path defaults, not
    # prose. Changing them changes where the app looks for the owner's
    # books and excerpts, which is a behaviour change and was not on
    # the defect list, so they were deliberately left alone and are
    # allowed here by name. They are filed as a portability item: the
    # app as written cannot run for anybody else.
    ALLOWED = {"sentinel_personal_development.py": 3}

    def test_no_document_carries_the_owner_account_name(self):
        import os as _os
        offenders = []
        for root, dirs, files in _os.walk(HERE):
            dirs[:] = [d for d in dirs
                       if d not in (".git", "__pycache__", ".pytest_cache",
                                    ".venv", "node_modules")]
            for fn in files:
                if not fn.lower().endswith((".md", ".txt", ".py", ".ps1",
                                            ".vbs", ".bat", ".json")):
                    continue
                full = _os.path.join(root, fn)
                try:
                    body = io.open(full, encoding="utf-8",
                                   errors="replace").read()
                except OSError:
                    continue
                # The needle is BUILT, not written. Spelled out, this
                # file would match itself and the gate would fail on its
                # own source -- which it did on the first run.
                n = body.lower().count(_NEEDLE)
                if not n:
                    continue
                rel = _os.path.relpath(full, HERE).replace("\\", "/")
                if self.ALLOWED.get(_os.path.basename(rel)) == n:
                    continue
                offenders.append((rel, n))
        self.assertEqual(
            offenders, [],
            "the owner's Windows account name appears in %d committed "
            "file(s) of a PUBLIC repository: %r. Use %%USERPROFILE%% in "
            "prose. If a new functional default genuinely needs it, add "
            "it to ALLOWED with its count and say why."
            % (len(offenders), offenders))


if __name__ == "__main__":
    unittest.main()
