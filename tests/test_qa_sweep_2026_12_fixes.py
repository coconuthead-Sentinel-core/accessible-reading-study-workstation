"""Regression gates for the 2026-12 QA sweep fix batch.

Pure static analysis against the live shell file -- no GUI, no database.
Each test names the finding it guards and why that finding could survive
in the first place. A fix without a guard against its own return is not
finished (`shop-defect-laws`).

Run from the repo root:   python -m pytest tests/ -q
"""
import ast
import functools
import os
import re
import unittest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_APP = os.path.join(_REPO, "sentinel_personal_development.py")


def _app_source() -> str:
    with open(_APP, encoding="utf-8") as fh:
        return fh.read()


def _code_lines():
    """Numbered source lines with comment-only lines dropped.

    Every fix in this batch carries an inline comment that QUOTES the
    pattern it replaced, so the defect is explained where it lived. A
    gate scanning raw text therefore matches its own documentation and
    fails forever. Skipping lines whose first character is `#` keeps the
    comments readable and still catches the pattern in real code,
    including on a line with a trailing comment.
    """
    with open(_APP, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if line.lstrip().startswith("#"):
                continue
            yield n, line


@functools.lru_cache(maxsize=1)
def _app_tree() -> ast.Module:
    """The shell parsed, not scanned.

    Grepping source text for a pattern also matches the prose that
    explains it -- comments AND docstrings. `_code_lines` handles
    comments; nothing handles a docstring that quotes a call, and the
    QA-23 fix is documented with the exact call it had to stop making.
    When a gate asks "does this function CALL x", ask the parse tree,
    which cannot see prose at all.
    """
    with open(_APP, encoding="utf-8") as fh:
        return ast.parse(fh.read())


def _find_function(name: str) -> ast.FunctionDef:
    for node in ast.walk(_app_tree()):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise AssertionError("function %r not found in the shell" % name)


def _self_calls(fn: ast.FunctionDef) -> list[str]:
    """Names of `self.<x>(...)` calls made anywhere inside `fn`."""
    out = []
    for node in ast.walk(fn):
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "self"):
            out.append(node.func.attr)
    return out


class QA24HandoffStateAccessTest(unittest.TestCase):
    """QA-24: `getattr` on a dict silently returns the default, forever.

    `_load_handoff_state()` is typed `-> dict | None` and returns
    `json.load(f)`. `getattr(some_dict, "floating_toolbar", {})` looks
    for an ATTRIBUTE, which a dict has not got, so it returned `{}` on
    every call and `.get("host", "main")` then returned `"main"`
    unconditionally. The floating toolbar never remembered which window
    it had been docked to.

    This error is SILENT BY CONSTRUCTION -- no exception, no wrong type,
    no log line, just a constant where a lookup was meant. It survived
    beside NINE correct call sites in the same file. A static gate is
    the only thing that catches the next one.
    """

    def test_no_getattr_on_handoff_state_anywhere(self):
        offenders = [
            (n, line.strip())
            for n, line in _code_lines()
            if re.search(r"getattr\s*\(\s*self\._load_handoff_state\s*\(", line)
        ]
        detail = "\n".join("  line %d: %s" % (n, t) for n, t in offenders)
        self.assertEqual(
            offenders, [],
            "`_load_handoff_state()` returns a dict -- read it with .get(), "
            "never getattr(), which always falls through to the default:\n"
            + detail)

    def test_dock_host_is_read_not_hardcoded(self):
        """The saved host must come from stored state, not a literal."""
        src = _app_source()
        self.assertIn('_state.get("floating_toolbar")', src,
                      "the remembered dock host must be read from the "
                      "handoff state dict")

    def test_getattr_on_a_dict_really_does_fall_through(self):
        """Pin the language behaviour the defect depended on.

        If this ever fails, Python changed and the gate above can go.
        """
        state = {"floating_toolbar": {"host": "study"}}
        self.assertEqual(getattr(state, "floating_toolbar", {}), {})
        self.assertEqual(
            (state.get("floating_toolbar") or {}).get("host"), "study")


class QA17QuadrantSubtitleTest(unittest.TestCase):
    """QA-17: the Do Later subtitle described the Scheduled box.

    Three quadrants stated their coordinate on the urgent/important
    grid. The fourth read "Lower priority / can wait" -- which IS
    Important-Not-Urgent, the box diagonally opposite. Two quadrants
    claimed the same ground and one grid position went unlabelled.

    Found by the owner photographing all four panes at once. Reading
    the database could not have surfaced it; only seeing the four
    subtitles side by side could. The guard therefore checks all four
    together, the way he looked at them.
    """

    EXPECTED = {
        "do":        "Urgent",
        "eliminate": "Not Urgent, Not Important",
        "delegate":  "Urgent, Not Important",
        "schedule":  "Important, Not Urgent",
    }

    def test_every_quadrant_states_its_grid_coordinate(self):
        src = _app_source()
        for key, needle in self.EXPECTED.items():
            with self.subTest(quadrant=key):
                row = re.search(
                    r'\("%s",\s*"[^"]+",\s*"([^"]+)"' % re.escape(key), src)
                self.assertIsNotNone(row, "quadrant %r not found" % key)
                self.assertIn(
                    needle, row.group(1),
                    "quadrant %r subtitle is %r; every quadrant must state "
                    "where it sits on the urgent/important grid"
                    % (key, row.group(1)))

    def test_do_later_no_longer_describes_the_scheduled_box(self):
        offenders = [n for n, line in _code_lines()
                     if "Lower priority / can wait" in line]
        self.assertEqual(
            offenders, [],
            "that phrase defines Important-Not-Urgent, which is the "
            "Scheduled quadrant, not Do Later; found at lines %r"
            % (offenders,))


class QA05TopicsComposeWrapTest(unittest.TestCase):
    """QA-05: one pane in thirty-four refused to wrap.

    The Topics compose pane was the only `wrap=tk.NONE` text surface in
    the shell. Pasted book text ran off the right edge and the owner
    could not read back what he had written a week earlier. Four
    sibling read panes -- Study Notes, AI Chat, Glossary, Commentary --
    were each observed wrapping live during the sweep, which is what
    turned an opinion into a settled finding.
    """

    def test_shell_has_no_remaining_wrap_none_text_widget(self):
        offenders = [
            (n, line.strip())
            for n, line in _code_lines()
            if re.search(r"wrap\s*=\s*tk\.NONE", line)
        ]
        detail = "\n".join("  line %d: %s" % (n, t) for n, t in offenders)
        self.assertEqual(
            offenders, [],
            "every text surface in this shell wraps; a non-wrapping pane "
            "hides the owner's own writing off the right edge:\n" + detail)

    def test_wrap_word_remains_the_shell_convention(self):
        src = _app_source()
        self.assertGreater(
            len(re.findall(r"wrap\s*=\s*tk\.WORD", src)), 30,
            "wrap=tk.WORD is the shell-wide convention and should stay so")


class QA18PlannerDuplicateGuardTest(unittest.TestCase):
    """QA-18: six insert sites, one duplicate check.

    A double-click on ✚ wrote the same title to the same day twice, two
    seconds apart, and nothing rejected it or said a word. The rows are
    permanent in the owner's planner. The guard is not new -- the flow
    carry path already called `lyceum.flow_carry.is_duplicate_task`,
    a pure kernel with its own tests. Five callers simply did not use it.

    The gate is therefore about REACH, not logic: the insert must exist
    in exactly one place, so a seventh caller cannot be written bare. A
    test that only checked the helper's behaviour would have passed on
    the broken code, because the helper's behaviour was already correct.
    """

    def test_planner_insert_lives_in_exactly_one_place(self):
        offenders = [n for n, line in _code_lines()
                     if "INSERT INTO planner_tasks" in line]
        self.assertEqual(
            len(offenders), 1,
            "every planner write must go through _planner_insert_task, "
            "which is the only thing that checks for a same-day "
            "duplicate; found INSERT at lines %r" % (offenders,))

    def test_the_one_insert_is_inside_the_guarded_helper(self):
        """Finding one INSERT is not enough -- it must be the right one."""
        src = _app_source()
        helper = src.index("def _planner_insert_task")
        insert = src.index("INSERT INTO planner_tasks")
        following_def = src.index("\n    def ", helper + 1)
        self.assertTrue(
            helper < insert < following_def,
            "the single planner INSERT must sit inside "
            "_planner_insert_task, not in some other method")

    def test_helper_consults_the_pure_kernel(self):
        src = _app_source()
        self.assertIn("is_duplicate_task", src,
                      "the duplicate rule belongs to lyceum.flow_carry, "
                      "which is unit-tested without a display; the shell "
                      "must call it rather than reimplement it")

    def test_helper_reports_a_reason_not_a_bool(self):
        """A silent decline is a defect (shop law 3).

        The helper returns a status string so a caller can tell the owner
        WHY nothing was added. A bool would make "already there" and
        "nothing to add" indistinguishable, and the honest message
        differs between them.
        """
        src = _app_source()
        for status in ('"added"', '"duplicate"', '"empty"'):
            with self.subTest(status=status):
                self.assertIn(status, src)


class QA23LibraryFilingNoticeTest(unittest.TestCase):
    """QA-23: Open filed nothing and said nothing.

    LIBRARY_DIR is the Books folder, so every file the picker showed was
    already filed. The function checked, returned early, and emitted
    nothing -- the owner concluded the button was dead and asked whether
    to delete it. It is the only path that imports an EXTERNAL book into
    the Library.

    The board prescribed one `else` with a set_status call. Reading the
    call chain showed that would not work: `_load_book` runs next and
    ends with its own set_status, so a message set during filing is
    overwritten before it can be read. That is also why the existing
    "Added to Library" confirmation on the copy path was never visible.
    The outcome therefore leaves the function as data and is shown after
    the load.
    """

    def test_filing_returns_an_outcome_for_the_caller_to_show(self):
        src = _app_source()
        self.assertIn(
            "def _ensure_book_in_library(self, path: str) -> tuple[str, str]",
            src,
            "filing must hand its outcome back to the caller; it cannot "
            "announce it itself, because the load overwrites the status")

    def test_filing_never_announces_from_inside(self):
        """A set_status inside the filing function is a dead message.

        Asked of the parse tree, because this fix's own docstring quotes
        the call it stopped making.
        """
        calls = _self_calls(_find_function("_ensure_book_in_library"))
        self.assertNotIn(
            "set_status", calls,
            "_load_book's own set_status runs afterwards and wipes it; "
            "return a note for the caller to show instead")

    def test_load_book_accepts_and_shows_the_note(self):
        src = _app_source()
        self.assertIn(
            "def _load_book(self, path: str, filing_note: str = \"\")", src,
            "the note has to be shown after the load, so the loader is "
            "the thing that has to carry it")
        start = src.index("def _load_book")
        end = src.index("def paste_text")
        self.assertIn("filing_note", src[start:end])

    def test_already_filed_path_says_so(self):
        src = _app_source()
        self.assertIn("Already in your Library", src,
                      "the early return is the branch the owner hit; it "
                      "is the one that most needs to speak")


if __name__ == "__main__":
    unittest.main()
