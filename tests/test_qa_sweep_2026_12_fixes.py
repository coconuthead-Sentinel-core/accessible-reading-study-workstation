"""Regression gates for the 2026-12 QA sweep fix batch.

Pure static analysis against the live shell file -- no GUI, no database.
Each test names the finding it guards and why that finding could survive
in the first place. A fix without a guard against its own return is not
finished (`shop-defect-laws`).

Run from the repo root:   python -m pytest tests/ -q
"""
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


if __name__ == "__main__":
    unittest.main()
