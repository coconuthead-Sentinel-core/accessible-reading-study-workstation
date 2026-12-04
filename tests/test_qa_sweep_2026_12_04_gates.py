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


if __name__ == "__main__":
    unittest.main()
