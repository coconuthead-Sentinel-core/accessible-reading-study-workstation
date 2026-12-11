"""Regression gates for the 2026-12-04 Gates sweep fix batch.

Static analysis against the live shell file -- no GUI, no database.

**These gates PARSE. They do not scan text.** Four times in the previous
batch a text scan matched the fix's own explanatory comment and passed
while the code underneath had been reverted. The rule that settled it:

    a gate asking "does this code CALL x" or "in what ORDER" must parse
    the file; only a gate asking "does this literal appear anywhere" may
    scan text.

Every fix here carries a comment quoting the pattern it replaced, so a
text scan would match that comment and never bite.
"""
import ast
import functools
import os
import unittest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_APP = os.path.join(_REPO, "sentinel_personal_development.py")


@functools.lru_cache(maxsize=1)
def _tree() -> ast.AST:
    with open(_APP, encoding="utf-8") as fh:
        return ast.parse(fh.read())


def _function(name: str):
    """The named function/method anywhere in the shell, or None."""
    for node in ast.walk(_tree()):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                and node.name == name:
            return node
    return None


def _calls(node) -> list:
    """Dotted call names inside `node`, in SOURCE ORDER.

    Order is the point for GATE-12: measuring before the layout has
    settled is exactly the bug, and a set would not see it.
    """
    out = []
    for sub in ast.walk(node):
        if not isinstance(sub, ast.Call):
            continue
        f = sub.func
        parts = []
        while isinstance(f, ast.Attribute):
            parts.append(f.attr)
            f = f.value
        if isinstance(f, ast.Name):
            parts.append(f.id)
        if parts:
            out.append((getattr(sub, "lineno", 0), ".".join(reversed(parts))))
    return [name for _, name in sorted(out)]


class GATE12ScrollRegionTest(unittest.TestCase):
    """The lower gates were clipped and the scrollbar could not reach
    them: 955 px of content inside a 598 px region, 357 px unreachable.
    """

    def test_the_recompute_helper_exists(self):
        self.assertIsNotNone(
            _function("_apply_dash_scroll"),
            "the dashboard scrollregion recompute is gone -- GATE-12 "
            "returns the moment the window item is pinned again")

    def test_layout_is_settled_BEFORE_the_height_is_measured(self):
        """Half the defect. Tk defers layout, so winfo_reqheight() read
        before an update_idletasks() returns the PREVIOUS layout's
        answer -- which left the first attempt permanently one step
        behind and still clipping."""
        fn = _function("_apply_dash_scroll")
        self.assertIsNotNone(fn)
        names = _calls(fn)
        self.assertIn("dash.update_idletasks", names)
        self.assertIn("dash.winfo_reqheight", names)
        self.assertLess(
            names.index("dash.update_idletasks"),
            names.index("dash.winfo_reqheight"),
            "geometry must be settled BEFORE it is measured; this exact "
            "ordering mistake made the first fix attempt a no-op")

    def test_the_height_decision_is_the_tested_kernel_not_an_inline_guess(self):
        """The decision is unit-tested in lyceum/scrollfit.py across the
        whole range. An inline `if` here would be untested again."""
        fn = _function("_apply_dash_scroll")
        names = _calls(fn)
        self.assertIn("_scrollfit.pin_height", names)
        self.assertIn("_scrollfit.needs_update", names)

    def test_the_item_height_is_never_set_from_a_raw_measurement(self):
        """The original line was:

            dash_canvas.itemconfig(dash_window_id, height=event.height)

        Pinning any measured number freezes the frame so it can never
        grow to its children. Only the kernel's answer may be pinned.
        """
        fn = _function("_apply_dash_scroll")
        self.assertIsNotNone(fn)
        for call in [n for n in ast.walk(fn) if isinstance(n, ast.Call)]:
            for kw in call.keywords:
                if kw.arg != "height":
                    continue
                self.assertIsInstance(
                    kw.value, ast.Name,
                    "height= must be the variable holding pin_height()'s "
                    "result, never a measurement or literal")

    def test_the_recompute_is_coalesced_to_idle(self):
        """It is called from <Configure>, which fires in storms. Without
        after_idle a window drag recomputes the whole tree per pixel."""
        fn = _function("_refresh_dash_scroll")
        self.assertIsNotNone(fn)
        self.assertIn("dash_canvas.after_idle", _calls(fn))

    def test_switching_rooms_announces_its_own_growth(self):
        """The Wheel room asks ~798 px against the Start room's handful.
        A pinned frame does not resize, so no <Configure> fires and the
        scrollregion would keep the OLD room's height. This is what made
        the gates unreachable specifically on the board."""
        fn = _function("_show_ss")
        self.assertIsNotNone(fn)
        src = ast.dump(fn)
        self.assertIn("_refresh_dash_scroll", src,
                      "_show_ss must tell the canvas the room changed")

    def test_the_configure_handlers_delegate_rather_than_pin_directly(self):
        """Either handler setting a height itself puts the freeze back."""
        for name in ("_on_dash_canvas_configure", "_on_dash_inner_configure"):
            fn = _function(name)
            self.assertIsNotNone(fn, f"{name} is missing")
            with self.subTest(handler=name):
                self.assertIn("_refresh_dash_scroll", _calls(fn))
                for call in [n for n in ast.walk(fn)
                             if isinstance(n, ast.Call)]:
                    for kw in call.keywords:
                        self.assertNotEqual(
                            kw.arg, "height",
                            f"{name} must not pin a height itself")


class TheScrollContractTest(unittest.TestCase):
    """GATE-12 shipped TWICE before it was understood -- the Money hub on
    2026-08-03, then the City Gates board on 2026-12-04 -- and a contract
    gate written during the second fix immediately found it in five more
    panels that a completed QA sweep had already walked.

    The law says a heuristic that misses twice becomes a contract. So
    this gate does not count canvases; it looks for the DEFECT, anywhere
    in the shell, forever.

    The signature: an explicit height pinned onto a canvas window item
    from a live measurement. A frame given one can never grow to its
    children again, so its content is clipped and unreachable.
    """

    @staticmethod
    def _is_measurement(expr) -> bool:
        """True if the expression reads a live widget dimension."""
        for sub in ast.walk(expr):
            if isinstance(sub, ast.Attribute) and (
                    sub.attr == "height" or sub.attr.startswith("winfo_")):
                return True
        return False

    def _pinned_heights(self):
        """[(line, enclosing function, source)] for every itemconfig
        call that sets an explicit height."""
        owner = {}
        for node in ast.walk(_tree()):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for sub in ast.walk(node):
                    ln = getattr(sub, "lineno", None)
                    if ln and (ln not in owner
                               or node.lineno > owner[ln][1]):
                        owner[ln] = (node.name, node.lineno)
        out = []
        for node in ast.walk(_tree()):
            if not (isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "itemconfig"):
                continue
            for kw in node.keywords:
                if kw.arg == "height":
                    out.append((node.lineno,
                                owner.get(node.lineno, ("<module>", 0))[0],
                                ast.unparse(kw.value)))
        return out

    def test_no_canvas_window_item_is_pinned_from_a_measurement(self):
        """THE contract. Every height pinned on a window item must come
        from `scrollfit.pin_height`, which returns 0 -- 'use your own
        requested size' -- whenever the content is the taller one.

        A direct measurement is the freeze. These are the two forms that
        have actually shipped:

            height=event.height                  (dashboard, GATE-12)
            height=max(720, event.height)        (5 Study panels)
        """
        offenders = [(ln, fn, src) for ln, fn, src in self._pinned_heights()
                     if self._is_measurement(ast.parse(src, mode="eval"))]
        self.assertEqual(
            offenders, [],
            "a canvas window item is pinned from a live measurement, "
            "which freezes the frame and clips its content:\n"
            + "\n".join(f"    line {ln} in {fn}(): height={src}"
                         for ln, fn, src in offenders)
            + "\n  Use lyceum.scrollfit.pin_height(view, content, "
              "min_height=…) instead.")

    def test_every_pinned_height_is_the_kernels_answer(self):
        """Stronger than the above: not merely 'not a measurement', but
        positively the value the tested kernel returned. A literal would
        pass the first check and still clip."""
        for ln, fn, src in self._pinned_heights():
            with self.subTest(line=ln, function=fn):
                self.assertRegex(
                    src, r"^(want|_want|height)$",
                    f"line {ln} in {fn}() pins height={src}; it must be "
                    "the variable holding pin_height()'s result")

    def test_the_five_study_panels_still_ask_the_kernel(self):
        """Topics, Glossary, Journal, Commentary, Study Notes. They were
        repaired together and share one helper, so one revert silently
        takes back all five."""
        fn = _function("_fit_panel_height")
        self.assertIsNotNone(
            fn, "_fit_panel_height is gone -- the five Study panels are "
                "clipping again")
        names = _calls(fn)
        self.assertIn("_scrollfit.pin_height", names)
        self.assertIn("panel.update_idletasks", names)
        self.assertLess(names.index("panel.update_idletasks"),
                        names.index("panel.winfo_reqheight"),
                        "measure only after the layout has settled")

    def test_the_720_floor_survived_the_repair(self):
        """The old expression was not wholly wrong -- the FLOOR was
        right and only the ceiling was the defect. Dropping it would
        collapse these panels on a short window."""
        fn = _function("_fit_panel_height")
        self.assertIsNotNone(fn)
        floors = [kw.value.value
                  for node in ast.walk(fn) if isinstance(node, ast.Call)
                  for kw in node.keywords
                  if kw.arg == "min_height"
                  and isinstance(kw.value, ast.Constant)]
        self.assertEqual(floors, [720],
                         "the 720 px minimum height is missing or changed")


class GATE07SchemaTest(unittest.TestCase):
    """A new goal inherited a deleted goal's history. These gates guard
    the schema that stops it -- in the DB module, not the shell."""

    @staticmethod
    def _db_source() -> str:
        path = os.path.join(_REPO, "lyceum", "db", "study_db.py")
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def test_the_cascade_is_declared(self):
        """Without it, deleting a goal leaves its check-ins behind and
        the next goal to take that rowid adopts them."""
        self.assertIn("ON DELETE CASCADE", self._db_source())
        self.assertIn("REFERENCES goals(id)", self._db_source())

    def test_the_pragma_that_ENFORCES_it_is_still_set_on_every_connection(self):
        """SQLite defaults foreign_keys OFF. A declared key that is not
        enforced is worse than none: it reads as protection in the
        schema while the cascade silently never fires.

        Parsed, not scanned -- the schema comment above the table says
        'PRAGMA foreign_keys=ON' in prose and a text search matches it.
        """
        import ast as _ast
        tree = _ast.parse(self._db_source())
        fn = None
        for node in _ast.walk(tree):
            if isinstance(node, _ast.FunctionDef) and node.name == "connect":
                fn = node
        self.assertIsNotNone(fn, "study_db.connect() is gone")
        pragmas = [a.value for c in _ast.walk(fn)
                   if isinstance(c, _ast.Call)
                   for a in c.args if isinstance(a, _ast.Constant)
                   and isinstance(a.value, str)]
        self.assertTrue(
            any("foreign_keys" in p and "ON" in p.upper() for p in pragmas),
            "connect() no longer turns foreign keys on; the cascade "
            "stops firing and GATE-07 returns silently")

    def test_rowid_reuse_is_blocked_too(self):
        """Belt and braces. If the pragma is ever lost, AUTOINCREMENT
        still stops a freed id reaching a new goal."""
        self.assertIn("AUTOINCREMENT", self._db_source())

    def test_the_migration_exports_before_it_deletes(self):
        """Shop law: the removal names what goes. Order is the point --
        a delete that runs before a failed write loses the rows."""
        import ast as _ast
        tree = _ast.parse(self._db_source())
        fn = None
        for node in _ast.walk(tree):
            if isinstance(node, _ast.FunctionDef)                     and node.name == "_migrate_goal_checkin_integrity":
                fn = node
        self.assertIsNotNone(fn, "the GATE-07 migration is gone")
        names = _calls(fn)
        self.assertIn("goal_history.export_lines", names)
        self.assertIn("con.executemany", names)
        self.assertLess(names.index("goal_history.export_lines"),
                        names.index("con.executemany"),
                        "the export must be written BEFORE the delete")


class GoalFormTest(unittest.TestCase):
    """GATE-05, 06, 08, 09, 10 -- five findings, one panel."""

    @staticmethod
    def _goal_panel():
        fn = _function("_build_goals_panel")
        assert fn is not None, "_build_goals_panel is gone"
        return fn

    # ---- GATE-05: the goal you typed could not be read back ----------
    def test_the_goal_field_is_a_wrapping_text_not_an_entry(self):
        """A tk.Entry is single-line and has NO `wrap` option, so the
        QA-05 repair (removing wrap=tk.NONE) cannot transfer here. The
        widget itself was the defect."""
        fn = self._goal_panel()
        for node in ast.walk(fn):
            if not (isinstance(node, ast.Assign) and isinstance(
                    node.value, ast.Call)):
                continue
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            if "title_e" not in names:
                continue
            call = node.value
            self.assertEqual(
                getattr(call.func, "attr", None), "Text",
                "the goal field is a tk.Entry again -- a long goal "
                "scrolls off the left edge and cannot be read back")
            kw = {k.arg: k.value for k in call.keywords}
            self.assertIn("wrap", kw, "the goal field must wrap")
            self.assertEqual(getattr(kw["wrap"], "attr", None), "WORD")
            return
        self.fail("title_e is not assigned in _build_goals_panel")

    def test_nothing_still_treats_the_goal_field_as_an_entry(self):
        """`.get()` on a Text needs an index; `.delete(0, END)` raises.
        A missed call site is a crash, not a cosmetic slip."""
        fn = self._goal_panel()
        for node in ast.walk(fn):
            if not (isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "title_e"):
                continue
            if node.func.attr in ("delete", "insert"):
                first = node.args[0] if node.args else None
                self.assertFalse(
                    isinstance(first, ast.Constant)
                    and first.value == 0,
                    f"title_e.{node.func.attr}(0, …) is Entry syntax")
            if node.func.attr == "get":
                self.assertTrue(
                    node.args,
                    "title_e.get() with no index is Entry syntax")

    # ---- GATE-08/09/10: the dates --------------------------------------
    def test_the_target_date_is_normalised_before_it_is_stored(self):
        """He typed 12/10/2026, it was stored verbatim, and every
        accountability feature read it as NO DATE SET."""
        fn = self._goal_panel()
        self.assertIn("_dates.normalise", _calls(fn))
        # Look at the `fields` tuple that goes to the database, not at
        # every mention of target_e: reading it to decide whether the
        # box is EMPTY is legitimate and must not be flagged.
        checked = False
        for node in ast.walk(fn):
            if not (isinstance(node, ast.Assign)
                    and any(getattr(t, "id", "") == "fields"
                            for t in node.targets)
                    and isinstance(node.value, ast.Tuple)):
                continue
            checked = True
            dumped = [ast.dump(e) for e in node.value.elts]
            target_elts = [d for d in dumped if "target_e" in d]
            self.assertTrue(target_elts,
                            "the target date is no longer saved at all")
            for d in target_elts:
                self.assertIn(
                    "normalise", d,
                    "the target date is stored RAW again -- he typed "
                    "12/10/2026 and every accountability feature read "
                    "it as NO DATE SET")
        self.assertTrue(checked, "the goal save tuple could not be found")

    def test_what_the_user_typed_is_echoed_back(self):
        """The echo is what makes a generous parser safe: 12/10/2026 is
        December 10th in the US and October 12th in Europe."""
        fn = self._goal_panel()
        self.assertIn("_dates.explain", _calls(fn))

    def test_the_calendar_field_follows_the_goals_target_date(self):
        """It was prefilled with today and never read the goal, so a
        goal dated the 10th filed its step on the 4th."""
        fn = _function("_sync_calendar_day")
        self.assertIsNotNone(
            fn, "_sync_calendar_day is gone -- the calendar is back on "
                "today regardless of the goal")
        self.assertIn("_dates.normalise", _calls(fn))

        # Existing is not enough. The first version of this gate passed
        # with the helper DEFINED and never CALLED -- found only by
        # deleting the call on purpose. A helper nothing invokes is
        # exactly the shape the previous batch's one blind gate had.
        loader = None
        for node in ast.walk(self._goal_panel()):
            if isinstance(node, ast.FunctionDef) and node.name == "_load":
                loader = node
        self.assertIsNotNone(loader, "the goal _load function is gone")
        self.assertIn(
            "_sync_calendar_day", _calls(loader),
            "loading a goal no longer moves the calendar to its target "
            "date -- a goal dated the 10th files its step on today")

    def test_the_bad_date_dialog_says_what_was_expected(self):
        """The message the owner is SHOWN for one concrete bad date.

        W-09b/§5b (2026-12-11): this gate used to walk the AST and assert
        the refusal's second argument was NOT an `ast.Constant`. That
        accepts ANY non-constant -- any variable at all, holding anything
        -- so a refusal that showed an empty string, or the wrong
        variable, satisfied it. Grok named it in review.

        It now types a date nothing can read into the real calendar box,
        presses the real button, and reads the dialog. "Bad date" tells
        the owner he is wrong without telling him how to be right; the
        replacement asserts the guidance is actually in front of him.
        """
        import sqlite3, sys, tempfile, tkinter as tk
        from tkinter import messagebox
        _repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        sys.path.insert(0, _repo)
        sys.path.insert(0, os.path.join(_repo, "tests"))
        from lyceum.db import db_location
        import lyceum.db.study_db as sdb
        import gui_base

        d = tempfile.mkdtemp(prefix="baddate_")
        sdb.STUDY_DB = os.path.join(d, "study.db")
        db_location.assert_not_live_db(sdb.STUDY_DB)
        sdb.init_study_db()
        con = sqlite3.connect(sdb.STUDY_DB)
        con.execute("INSERT INTO goals (title,life_area,action_plan,status,"
                    "created_at,updated_at) VALUES ('DATED','mental',"
                    "'first step','active','t','t')")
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

        def walk(w, kind):
            out = []
            for c in w.winfo_children():
                if c.winfo_class() == kind:
                    out.append(c)
                out += walk(c, kind)
            return out
        try:
            lb = walk(frame, "Listbox")[0]
            _real_ask = messagebox.askyesno
            messagebox.askyesno = lambda *a, **k: True
            was = lb.cget("exportselection")
            try:
                lb.configure(exportselection=True)
                lb.selection_set(0)
                lb.event_generate("<<ListboxSelect>>")
                root.update()
            finally:
                lb.configure(exportselection=was)
                messagebox.askyesno = _real_ask

            day = [e for e in walk(frame, "Entry")
                   if len(e.get()) == 10 and e.get()[4:5] == "-"]
            self.assertTrue(day, "the calendar box should hold a date")
            box = day[0]
            box.delete(0, tk.END)
            box.insert(0, "the week after next")
            box._user_typed = True
            root.update()

            shown = []
            _real_err = messagebox.showerror
            messagebox.showerror = lambda *a, **k: shown.append(
                " ".join(str(x) for x in a) + " " + str(k.get("message", "")))
            try:
                btn = [b for b in walk(frame, "Button")
                       if "calendar" in (b.cget("text") or "").lower()]
                self.assertTrue(btn, "the Add to calendar button is gone")
                btn[0].invoke()
                root.update()
            finally:
                messagebox.showerror = _real_err

            self.assertTrue(
                shown,
                "a date nothing can read must be REFUSED with a dialog, "
                "not filed on some arbitrary day")
            said = " ".join(shown)
            self.assertNotIn(
                "Use the format YYYY-MM-DD", said,
                "that wording is what this gate exists to prevent")
            # The guidance itself, from lyceum.dates.explain().
            self.assertTrue(
                any(hint in said for hint in
                    ("2026-12-10", "12/10/2026", "Dec 10 2026")),
                "the refusal must show an EXAMPLE of a date that works; "
                "what the owner was shown was: %r" % said)
        finally:
            try:
                frame.destroy()
            except tk.TclError:
                pass

    # ---- GATE-06: the clipped instruction ------------------------------
    def test_the_empty_state_message_is_wrapped_not_clipped(self):
        """A 70-character sentence in a 26-wide Listbox read 'No goals
        behind the 💰 Financ'. A cut INSTRUCTION is useless, so it wraps
        rather than being shortened."""
        fn = self._goal_panel()
        self.assertIn("_labels.wrap", _calls(fn))


class GATE04VoiceSilenceTest(unittest.TestCase):
    """The neural voices were absent and the app said nothing. He found
    it by REMEMBERING a feature -- the worst detection mechanism there
    is, because an owner who had forgotten never would."""

    def test_the_has_piper_branch_has_an_else(self):
        """`if HAS_PIPER:` with no else was the whole defect: the app
        KNOWS the voices are gone and passes silently."""
        for node in ast.walk(_tree()):
            if not isinstance(node, ast.If):
                continue
            if isinstance(node.test, ast.Name) and node.test.id == "HAS_PIPER":
                self.assertTrue(
                    node.orelse,
                    "`if HAS_PIPER:` has no else again -- the missing "
                    "voices are silent and a lower-quality voice is "
                    "served without a word")
                return
        self.fail("the HAS_PIPER branch has vanished entirely")

    def test_the_absence_appears_in_the_picker_itself(self):
        """A log he has no reason to open is not telling him.

        PARSED, not scanned. The first version of this gate searched the
        file for "_tts_status.MISSING_ENTRY" and passed with the picker
        entry deleted, because the name still appears in
        _on_voice_change. That is the exact trap this file's docstring
        warns about, and it caught me inside the file that warns about
        it. Only a gate that finds the APPEND CALL can bite.
        """
        appended = False
        for node in ast.walk(_tree()):
            if not (isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "append"):
                continue
            target = node.func.value
            if not (isinstance(target, ast.Attribute)
                    and target.attr == "available_voices"):
                continue
            for arg in node.args:
                if (isinstance(arg, ast.Attribute)
                        and arg.attr == "MISSING_ENTRY"):
                    appended = True
        self.assertTrue(
            appended,
            "the voice picker no longer carries the warning entry -- "
            "the absence is back to being invisible where he looks")

    def test_selecting_the_absence_explains_rather_than_breaks(self):
        """It sits in a list of things that can speak and cannot speak.
        Leaving it selected would mean every later Read fails."""
        fn = _function("_on_voice_change")
        self.assertIsNotNone(fn)
        dumped = ast.dump(fn)
        self.assertIn("MISSING_ENTRY", dumped,
                      "_on_voice_change no longer handles the warning "
                      "entry -- selecting it would leave nothing able "
                      "to speak")
        self.assertIn("self.set_status", _calls(fn),
                      "the explanation must reach the status bar")

    def test_the_decline_is_logged_as_a_decline(self):
        """Shop law: a silent decline is a defect. It is recorded as
        DECLINED so the log can be searched for them."""
        fn_src = open(_APP, encoding="utf-8").read()
        self.assertIn('voices: DECLINED', fn_src)


class GATE0102QuestLineTest(unittest.TestCase):
    """The board could not name his three lowest gates, and the one line
    whose job is to say where to go printed them all in one colour."""

    @staticmethod
    def _recompute():
        """The quest-line recompute inside _build_wheel_panel.

        Eight functions in this file are called `_recompute`; taking the
        first one found tested a completely unrelated panel and failed
        on clean source. Scope to the builder that owns it.
        """
        panel = _function("_build_wheel_panel")
        assert panel is not None, "_build_wheel_panel is gone"
        for node in ast.walk(panel):
            if isinstance(node, ast.FunctionDef) and node.name == "_recompute":
                return node
        return None

    def test_the_shortlist_comes_from_the_tested_kernel(self):
        """`min()` returns the SINGLE lowest value, so a board of
        Financial 3, Physical 4, Social 5 answered 'Financial' where the
        game needs three."""
        fn = self._recompute()
        self.assertIsNotNone(fn, "the quest-line recompute is gone")
        names = _calls(fn)
        self.assertIn("_wheel.weakest", names)
        self.assertNotIn("min", names,
                         "min() is back -- the board names one gate "
                         "where the game needs a shortlist of three")

    def test_each_gate_name_is_drawn_separately(self):
        """One StringVar in one Label is what forced a single colour."""
        fn = self._recompute()
        # The first version of this gate only asked whether a Label call
        # EXISTED in the function. Emptying the loop left the call in
        # unreachable code and the gate stayed green. A Label must be
        # built while iterating the SHORTLIST, or there is one widget
        # for every gate name again -- which is one colour for all.
        built_per_pick = False
        for node in ast.walk(fn):
            if not isinstance(node, ast.For):
                continue
            if "picks" not in ast.dump(node.iter):
                continue
            for sub in ast.walk(node):
                if (isinstance(sub, ast.Call)
                        and getattr(sub.func, "attr", "") == "Label"):
                    built_per_pick = True
        self.assertTrue(
            built_per_pick,
            "the gate names are not drawn one per shortlist entry -- "
            "they cannot carry their own colours, which is how Family, "
            "Financial and Career all came out cyan")

    def test_the_colour_is_MEASURED_not_taken_raw(self):
        """The gate colours are chosen to work as fills. As text on the
        near-black panel all seven failed WCAG 1.4.3, Career worst at
        1.91:1. Using the raw fill here looks right and is unreadable.
        """
        fn = self._recompute()
        self.assertIn("_contrast.readable_on", _calls(fn),
                      "the quest line is painting raw gate colours as "
                      "text again -- every one of them fails 4.5:1 on "
                      "this background")

    def test_a_level_board_is_handled(self):
        fn = self._recompute()
        self.assertIn("_wheel.is_level", _calls(fn))


class GATE0311Test(unittest.TestCase):
    """A6: the split toolbar pair, and the matrix routing."""

    def test_the_font_pair_is_ONE_flow_item(self):
        """GATE-03. A+ was drawn -- at the far LEFT of row 2, while A−
        ended row 1 at the far right. Registered as two separate flow
        items, the wrap could put a row boundary and the full width of
        the bar between two halves of one control, and the only user of
        this application concluded a control did not exist.
        """
        src = open(_APP, encoding="utf-8").read()
        tree = ast.parse(src)
        # Neither button may be handed to body.add() on its own.
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call)
                    and getattr(node.func, "attr", "") == "add"
                    and getattr(getattr(node.func, "value", None), "id", "")
                    == "body"):
                continue
            for arg in node.args:
                self.assertNotIn(
                    getattr(arg, "id", ""), ("dec_btn", "inc_btn"),
                    "A− / A+ are registered as separate flow items "
                    "again -- the wrap can split the pair across rows")

    def test_both_buttons_share_one_parent(self):
        src = open(_APP, encoding="utf-8").read()
        for node in ast.walk(ast.parse(src)):
            if not (isinstance(node, ast.Assign) and isinstance(
                    node.value, ast.Call)):
                continue
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            if not set(names) & {"dec_btn", "inc_btn"}:
                continue
            first = node.value.args[0] if node.value.args else None
            self.assertEqual(
                getattr(first, "id", ""), "_font_pair",
                f"{names} is no longer built inside the pair frame")

    def test_the_matrix_quadrant_is_DECIDED_not_hard_coded(self):
        """GATE-11. Every goal was filed under 'do' regardless of its
        date. His Do Now box holds rent and the oil cap; a goal due next
        week beside those dilutes the one box whose value depends on
        everything in it being genuinely today."""
        for node in ast.walk(_tree()):
            if not (isinstance(node, ast.Call)
                    and getattr(node.func, "attr", "")
                    == "add_text_to_matrix_quadrant"):
                continue
            first = node.args[0] if node.args else None
            self.assertFalse(
                isinstance(first, ast.Constant) and first.value == "do",
                "the matrix quadrant is hard-coded to 'do' again -- "
                "Eisenhower's second quadrant is Important + Not "
                "Urgent -> Schedule")

    def test_the_planner_day_is_not_hard_coded_to_today(self):
        """GATE-10's sibling: the step landed on Fri 12-04 while Thu
        12-10, the date he set, sat empty."""
        panel = _function("_build_goals_panel")
        self.assertIsNotNone(panel)
        self.assertIn("_carry_rules.carry_day", _calls(panel))


if __name__ == "__main__":
    unittest.main()
