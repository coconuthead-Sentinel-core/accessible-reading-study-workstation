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

    # Key renamed `eliminate` -> `later` on 2026-12-03 (Assistant-Notes
    # §5, option (a), the owner's decision). QA-17 was always about the
    # SUBTITLE, not the key, so the requirement is unchanged -- only the
    # key this gate looks the subtitle up by.
    EXPECTED = {
        "do":        "Urgent",
        "later":     "Not Urgent, Not Important",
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


class QA01InlinePromptContractTest(unittest.TestCase):
    """QA-01: a box that discarded typing and never said so.

    The New-topic box showed a label and a field. Its contract -- ENTER
    commits, ESC cancels, the toolbar's 💾 also commits -- existed only in
    the docstring. The owner typed "Paying rent on time", found no
    button, closed the window, and the text was gone; the database has no
    such topic.

    Worse than the silent decline of shop law 3: a decline at least
    speaks. This discarded in silence. Two gates, because the fix has two
    halves -- tell him the contract BEFORE he types, and tell him what
    happened if he leaves without saving.
    """

    def test_the_contract_is_on_screen_not_only_in_the_docstring(self):
        fn = _find_function("_prompt_inline")
        shown = [n.value for n in ast.walk(fn)
                 if isinstance(n, ast.Constant)
                 and isinstance(n.value, str)]
        joined = " ".join(shown)
        self.assertIn("Enter saves", joined,
                      "the box must state its own contract; a user "
                      "cannot read a docstring")
        self.assertIn("Esc cancels", joined)

    def test_the_hint_leads_with_the_word_that_must_not_clip(self):
        """Per b24d9d3: the FRONT of a label survives every width."""
        fn = _find_function("_prompt_inline")
        hint = [n.value for n in ast.walk(fn)
                if isinstance(n, ast.Constant)
                and isinstance(n.value, str)
                and "Enter saves" in n.value]
        self.assertTrue(hint, "hint string not found")
        self.assertTrue(
            hint[0].startswith("Enter saves"),
            "the hint must START with the save key; a narrow window "
            "clips the tail, never the head")

    def test_leaving_with_typed_text_says_what_was_dropped(self):
        fn = _find_function("_prompt_inline")
        said = [n.value for n in ast.walk(fn)
                if isinstance(n, ast.Constant)
                and isinstance(n.value, str)]
        joined = " ".join(said)
        self.assertIn("Discarded", joined,
                      "a discard must speak -- that is the whole "
                      "finding")
        self.assertIn("set_status", _self_calls(fn),
                      "_prompt_inline has to be able to report; it "
                      "could not before")

    def test_empty_commit_is_not_silent_either(self):
        fn = _find_function("_prompt_inline")
        joined = " ".join(n.value for n in ast.walk(fn)
                          if isinstance(n, ast.Constant)
                          and isinstance(n.value, str))
        self.assertIn("Nothing typed", joined,
                      "pressing Enter on an empty field closed the box "
                      "and called nothing at all")


class QA13CoachFollowsProgrammaticEditsTest(unittest.TestCase):
    """QA-13: the app said something it no longer knew.

    The prompt-quality line was bound to `<KeyRelease>` only. Send clears
    the input with `delete("1.0", tk.END)`, which fires no key event, so
    the score for the message just sent stayed on screen above an empty
    box -- the owner's screenshot reads "Prompt quality: 100/100 ·
    Excellent" over nothing.

    `_ai_update_coach` already blanked the line for empty text. The logic
    was right; it was never asked. Binding `<<Modified>>` fixes the class
    rather than the call site: the next code that clears or prefills that
    box is covered without anyone remembering to be covered.
    """

    def test_coach_is_bound_to_programmatic_edits(self):
        src = _app_source()
        self.assertIn('chat_input.bind("<<Modified>>"', src,
                      "a programmatic clear fires no key event; only "
                      "<<Modified>> sees it")

    def test_keyrelease_binding_is_kept(self):
        """Belt and braces, deliberately.

        `_ai_update_coach` is read-only, cheap and idempotent, so being
        asked twice costs nothing -- and keeping the binding that already
        worked means this fix cannot make live typing worse.
        """
        src = _app_source()
        self.assertIn('chat_input.bind("<KeyRelease>"', src)

    def test_handler_resets_the_flag_like_its_three_neighbours(self):
        """<<Modified>> fires on the flag CHANGING, both ways.

        Without the guard-and-reset the handler re-enters itself. The
        shell already had this idiom in three places; this one matches
        rather than inventing a fourth shape.
        """
        src = _app_source()
        start = src.index("def _coach_on_modified")
        body = src[start:start + 400]
        self.assertIn("if not chat_input.edit_modified():", body)
        self.assertIn("chat_input.edit_modified(False)", body)

    def test_the_coach_still_blanks_itself_for_empty_text(self):
        """The half that was never broken, pinned anyway.

        The fix only makes the coach get ASKED. If this behaviour ever
        goes, asking it more often makes the defect worse, not better.
        """
        fn = _find_function("_ai_update_coach")
        self.assertIn(
            'var.set("")',
            ast.unparse(fn).replace("'", '"'),
            "empty input must blank the score line")


def _relative_luminance(hex_color: str) -> float:
    """WCAG 2.1 relative luminance of an sRGB colour."""
    h = hex_color.lstrip("#")
    parts = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        parts.append(c / 12.92 if c <= 0.03928
                     else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = parts
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a: str, b: str) -> float:
    la, lb = _relative_luminance(a), _relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _module_constant(name: str) -> str:
    for node in ast.walk(_app_tree()):
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == name
                for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError("constant %r not found" % name)


class QA09ReadAloudStaysOnScreenTest(unittest.TestCase):
    """QA-09: the voice read words the screen had scrolled past.

    `.see()` brings ONE index into view. The follow-along highlight
    called `see(start_idx)` only, so the spoken range's tail could leave
    the frame while the voice kept reading. The owner reported it
    plainly: *"even whenever you click on the read button and it reads it
    for you, it's still out of frame."*

    SCOPE.md §1 lists the neurodivergent-first laws as binding
    requirements. Read-aloud with follow-along highlighting IS the
    dyslexia accommodation; text that leaves the frame while being read
    does not degrade it, it cancels it.

    The board expected QA-05's wrap fix to cover this and said the second
    symptom must be re-confirmed rather than assumed. Re-reading the
    function found the wrap fix closes the HORIZONTAL escape only: a
    range spanning several wrapped lines still has its tail below the
    fold. That vertical case is what these gates hold.
    """

    @staticmethod
    def _see_calls() -> list[str]:
        """The argument of each `.see(...)` call, in source order.

        Read from the parse tree, not the text. This fix's own comment
        quotes `target.see(start_idx)` as the thing it replaced, so a
        text scan finds the explanation before the code -- the third time
        that trap has fired in this batch.
        """
        fn = _find_function("_ftb_paint_read_highlight")
        calls = []
        for node in ast.walk(fn):
            if (isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "see"
                    and node.args):
                calls.append((node.lineno, ast.unparse(node.args[0])))
        return [arg for _ln, arg in sorted(calls)]

    def test_both_ends_of_the_spoken_range_are_scrolled_into_view(self):
        seen = self._see_calls()
        self.assertIn("end_idx", seen,
                      "seeing only the start lets the tail of the "
                      "spoken range sit off-screen")
        self.assertIn("start_idx", seen)

    def test_the_start_is_seen_last(self):
        """Order is the whole fix.

        Reading runs forward from the start, so when the range is taller
        than the pane it is the START that must be on screen. Seeing the
        end last would scroll the start away again.
        """
        seen = self._see_calls()
        self.assertEqual(
            seen, ["end_idx", "start_idx"],
            "see(end) must come first so see(start) has the final say; "
            "found %r" % (seen,))


class QA22ActiveTabIsNotColourAloneTest(unittest.TestCase):
    """QA-22: colour was the entire "you are here" signal.

    `_show_study_tab` set `bg=ACCENT_CYAN, fg="white"` and nothing else.
    That is WCAG 1.4.1 Use of Color at **Level A** -- the floor, not the
    AA target. Worse, ACCENT_CYAN was simultaneously the 📂 Open button's
    permanent identity colour, with the same white 9pt bold label and the
    same padding; Card Grid is the last tab, so when it was active the
    two cyans sat touching and read as one shape. That is the screenshot
    the owner sent when he asked how many blues the bar was carrying.

    The board was explicit that a repaint alone is not a fix: *"The
    active tab needs a NON-COLOUR indicator … and Open needs a constant
    that is not the active colour. Both halves, or neither."* These gates
    hold both halves, plus the contrast arithmetic, so a later palette
    pass cannot quietly undo either.
    """

    def test_open_no_longer_wears_the_active_tab_colour(self):
        self.assertNotEqual(
            _module_constant("ACCENT_FILE"),
            _module_constant("ACCENT_CYAN"),
            "the state signal and a control's identity cannot be the "
            "same colour")

    def test_open_is_not_another_blue(self):
        """He asked how many blues there were. The answer must not grow.

        A warm hue is the point, not an accident: red channel dominant,
        blue channel lowest.
        """
        h = _module_constant("ACCENT_FILE").lstrip("#")
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        self.assertGreater(r, b, "ACCENT_FILE must not read as a blue")
        self.assertGreater(r, g)

    def test_open_passes_wcag_aa_for_its_own_label(self):
        """9pt bold white is below the large-text exemption.

        ACCENT_CYAN managed only 3.68:1, so inheriting it also inherited
        a 1.4.3 failure. The replacement has to clear 4.5:1 on its own.
        """
        ratio = _contrast(_module_constant("ACCENT_FILE"), "#ffffff")
        self.assertGreaterEqual(
            ratio, 4.5,
            "white 9pt bold on ACCENT_FILE is %.2f:1; WCAG 1.4.3 AA "
            "needs 4.5:1 below 14pt bold" % ratio)

    def test_active_tab_carries_a_non_colour_indicator(self):
        src = _app_source()
        start = src.index("def _show_study_tab")
        end = src.index("\n    def ", start + 1)
        body = src[start:end]
        self.assertIn('text="▸ " + _labels.get(key', body,
                      "a marker glyph is the signal that survives "
                      "greyscale, colour-blindness and a screen reader")
        self.assertIn('"underline"', body,
                      "the underlined label is the second non-colour "
                      "signal; a glyph can be missing from a font")

    def test_the_plain_label_is_restored_when_a_tab_goes_inactive(self):
        """Otherwise the markers accumulate: '▸ ▸ ▸ Card Grid'."""
        src = _app_source()
        start = src.index("def _show_study_tab")
        end = src.index("\n    def ", start + 1)
        body = src[start:end]
        self.assertIn("_labels.get(k,", body,
                      "inactive tabs must be reset to the stored plain "
                      "label, not to whatever text they currently show")

    def test_the_plain_labels_are_stored_at_build_time(self):
        src = _app_source()
        self.assertIn("self._study_tab_labels[key] = label", src,
                      "the marker has to be rebuilt from a clean label")


class QA19OneVocabularyPerSystemTest(unittest.TestCase):
    """QA-19: green meant "go" on one tab and "hardest" on another.

    `zone_for_load` returned GREEN for load 7-10 — the HARDEST material —
    while the Priority Matrix uses GREEN for *Do Now* and RED for
    *Delegate*. The owner's A1 card, "Riemann hypothesis, most famous
    problem in all of math", was filed `green`.

    It was found because he asked whether the Card Grid should have a
    SCHEDULE zone. Answering that required reading the mapping.

    The repair is to stop SHARING the vocabulary rather than to align the
    two palettes, because aligned palettes leave two unrelated systems
    speaking one language and waiting to drift again. These gates hold
    the separation, not a particular colour.
    """

    def test_the_load_tiers_are_not_colour_words(self):
        from lyceum import zones
        banned = {"GREEN", "YELLOW", "RED", "AMBER", "ORANGE", "BLUE"}
        self.assertEqual(
            set(zones.TIERS) & banned, set(),
            "a colour name in the load vocabulary recreates the exact "
            "collision this finding is about")

    def test_the_shell_imports_the_tiers_and_does_not_retype_them(self):
        """A second copy of a vocabulary is the copy that drifts.

        The shell, grid_cards and srs each used to carry their own
        hard-coded triple. Three copies meant three chances to disagree.
        """
        src = _app_source()
        self.assertIn("LIBRARY_ZONES        = _zones.TIERS", src)
        self.assertNotIn('LIBRARY_ZONES     = ("GREEN", "YELLOW", "RED")',
                         src)

    def test_the_matrix_may_still_use_colour_names(self):
        """The other half of the collision is NOT a defect.

        The Priority Matrix's quadrant accents are genuinely colours and
        mean what colours mean there. Only one of the two systems had to
        move, and the load tiers are the one that was lying about what it
        measured.
        """
        src = _app_source()
        self.assertIn('"YELLOW"', src,
                      "the Matrix's own colour accents are legitimate "
                      "and should not have been swept up in the rename")

    def test_legacy_tokens_are_still_readable(self):
        """Sidecar .meta.json files on disk will say GREEN for years.

        A tier the app cannot read is a book it cannot file, so the old
        names are accepted forever — and they map by MEANING, not by how
        the colour feels.
        """
        from lyceum import zones
        self.assertEqual(zones.normalize("GREEN"), "HEAVY")
        self.assertEqual(zones.normalize("RED"), "LIGHT")

    def test_the_sidecar_reader_normalizes_instead_of_defaulting(self):
        """The quieter bug underneath the rename.

        `_load_meta` used to coerce any unrecognised zone to the
        DEFAULT — which is the heaviest tier. So a sidecar reading 'RED'
        (the EASIEST tier) would have been silently re-tiered to the
        hardest. Normalizing maps it to LIGHT, which is what the file
        actually said.
        """
        src = _app_source()
        start = src.index("def _load_meta")
        end = src.index("\n    def ", start + 1)
        self.assertIn("_zones.normalize", src[start:end],
                      "sidecars are read in exactly one place; the "
                      "legacy translation belongs there")
        self.assertNotIn('data.get("zone") not in LIBRARY_ZONES',
                         src[start:end])

    def test_the_migration_mapping_has_a_single_source(self):
        from lyceum import zones
        self.assertIn("sql_case", _app_tree_source_of("lyceum/db/study_db.py"),
                      "the migration must take its mapping from "
                      "lyceum.zones, not retype it in SQL")
        self.assertEqual(
            zones.LEGACY,
            {"GREEN": "HEAVY", "YELLOW": "MEDIUM", "RED": "LIGHT"},
            "the DIRECTION of this mapping is the finding: GREEN was "
            "the hardest tier, not the easiest")

    def test_the_migration_is_guarded_so_it_cannot_run_twice(self):
        body = _app_tree_source_of("lyceum/db/study_db.py")
        self.assertIn("def _migrate_zone_vocabulary", body)
        # The guard must key off the OLD vocabulary still being in the
        # stored CREATE statement -- that is what makes the rebuild a
        # no-op on the second launch. Checked by reading the guard
        # function's own body, which avoids asserting on a quoted SQL
        # literal (nested quotes are how this very line got mangled
        # once already).
        guard = body.split("def needs_rebuild", 1)[1][:500]
        self.assertIn("sqlite_master", guard)
        self.assertIn("GREEN", guard,
                      "the rebuild must be gated on the OLD check text "
                      "still being present, which is what makes it "
                      "idempotent")

    def test_the_rebuild_verifies_the_row_count_before_dropping(self):
        """A table rebuild that drops first and hopes is not a migration."""
        body = _app_tree_source_of("lyceum/db/study_db.py")
        i_assert = body.index("if after != before:")
        i_drop = body.index("DROP TABLE {table}")
        self.assertLess(
            i_assert, i_drop,
            "the row-count check must happen BEFORE the original table "
            "is dropped, so a short copy rolls back instead of losing "
            "rows")


def _accent_constants() -> dict:
    """Every ACCENT_* colour the shell defines, read from the source.

    Harvested rather than listed, so a colour added next year is measured
    by this gate on the run it lands, without anyone remembering to come
    back here. That is the point of the whole fix: the rule is computed,
    not transcribed.
    """
    out = {}
    for node in ast.walk(_app_tree()):
        if not isinstance(node, ast.Assign):
            continue
        for t in node.targets:
            if (isinstance(t, ast.Name) and t.id.startswith("ACCENT_")
                    and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)
                    and node.value.value.startswith("#")):
                out[t.id] = node.value.value
    return out


def _runtime_colour_tables() -> dict:
    """The colour tables the shell paints buttons from at run time.

    These are the ones the first pass missed. They are not in the accent
    palette — they live in data tables (time-audit categories, asset
    buckets, wheel areas, the three door colours) and reach a button as a
    loop variable. Six of them were below the floor with a white label,
    which is exactly as much of a defect as an accent being below it.
    """
    out = {}
    tree = _app_tree()
    wanted = ("TIME_AUDIT_CATEGORIES", "ASSET_BUCKETS", "_WHEEL_AREA_COLORS",
              "_WHEEL_TAB_COLOR", "_TRACK_TAB_COLOR", "_STUDY_TAB_COLOR")
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        for t in node.targets:
            name = getattr(t, "id", None) or getattr(t, "attr", None)
            if name not in wanted:
                continue
            try:
                value = ast.literal_eval(node.value)
            except (ValueError, SyntaxError):
                continue
            _collect_hexes(out, name, value)
    return out


def _collect_hexes(out: dict, name, value) -> None:
    """Pull every '#rrggbb' out of a nested literal, however it is shaped."""
    if isinstance(value, str):
        if value.startswith("#") and len(value) == 7:
            out["%s[%d]" % (name, len(out))] = value
        return
    if isinstance(value, dict):
        for k, v in value.items():
            _collect_hexes(out, "%s.%s" % (name, k), v)
        return
    if isinstance(value, (list, tuple)):
        for v in value:
            _collect_hexes(out, name, v)


def _best_ink(background: str) -> tuple:
    """(ink, ratio) for whichever of the shell's two inks reads better.

    The shell's light ink is Tk's name "white"; measured as #ffffff. Its
    dark ink is BG_DARK, the page colour, so a dark label still belongs
    to the palette rather than looking like a hole in the button.
    """
    dark = _module_constant("BG_DARK")
    w = _contrast(background, "#ffffff")
    d = _contrast(background, dark)
    return ("white", w) if w >= d else (dark, d)


class QA20ButtonContrastTest(unittest.TestCase):
    """QA-20: label colour is measured, not assumed.

    The owner raised this one: were the near-identical blues a defect,
    and did the button colours and sizes meet what Britain, Scotland and
    Germany publish for dyslexia, ADHD, dysgraphia and autism? He
    guessed "maybe cosmetic". Measured against WCAG 2.1 SC 1.4.3 at the
    size the shell draws, ten of sixteen accents carried white labels
    below 4.5:1, and ACCENT_MIC was at 2.77:1 -- under even the relaxed
    large-text figure it does not qualify for.

    Every assertion in this class recomputes the ratio from the published
    formula using this file's own implementation. Nothing trusts
    lyceum.contrast, or a table, or this docstring: two independent
    implementations have to agree, or the gate fails.

    SC 1.4.3 is a real external standard with a real floor. The three
    national guidance documents the owner asked about are guidance, not
    law, and no law binds a personal desktop tool at all -- so the claim
    this gate defends is the narrow, true one: 4.5:1 at the shipped size.
    """

    #: 11pt bold buttons, 9pt bold tabs. Both are BELOW the spec's
    #: large-text threshold (>=14pt bold / >=18pt regular), so 3:1 is not
    #: available here and 4.5:1 is the figure that applies.
    FLOOR = 4.5

    #: SC 1.4.11 Non-text Contrast: the control's own edge against the page.
    NON_TEXT_FLOOR = 3.0

    def test_every_accent_clears_45_to_1_with_the_ink_it_is_given(self):
        """The finding, inverted into a standing requirement."""
        failures = []
        for name, hexv in sorted(_accent_constants().items()):
            ink, ratio = _best_ink(hexv)
            if ratio < self.FLOOR:
                failures.append("%s (%s) is %.2f:1 with its best ink (%s)"
                                % (name, hexv, ratio, ink))
        self.assertEqual(
            failures, [],
            "WCAG 2.1 SC 1.4.3 AA needs %.1f:1 at 11pt bold:\n  %s"
            % (self.FLOOR, "\n  ".join(failures)))

    def test_every_runtime_colour_table_clears_the_same_floor(self):
        """The half the first pass missed.

        A button painted from a data table is still a button. Six colours
        in these tables were under the floor with a white label, and the
        mechanical rewrite skipped them because the colour arrives as a
        loop variable rather than a constant on the same line.
        """
        tables = _runtime_colour_tables()
        self.assertGreater(len(tables), 15,
                           "the colour tables stopped being found -- the "
                           "gate is now measuring almost nothing")
        failures = []
        for name, hexv in sorted(tables.items()):
            ink, ratio = _best_ink(hexv)
            if ratio < self.FLOOR:
                failures.append("%s (%s) is %.2f:1 with its best ink (%s)"
                                % (name, hexv, ratio, ink))
        self.assertEqual(failures, [], "below %.1f:1:\n  %s"
                         % (self.FLOOR, "\n  ".join(failures)))

    def test_no_accent_needs_a_hue_change_to_pass(self):
        """The fix is the ink. This asserts it STAYS the ink.

        If a colour is ever added that fails with white AND with the dark
        page colour, no choice of label saves it and the hue itself has
        to move. That is a design decision for the owner, not something
        to settle by darkening a fill -- which is how 1.4.11 gets broken.
        """
        for name, hexv in sorted(_accent_constants().items()):
            ink, ratio = _best_ink(hexv)
            with self.subTest(accent=name):
                self.assertGreaterEqual(
                    ratio, self.FLOOR,
                    "%s (%s) cannot be fixed by ink alone -- it is %.2f:1 "
                    "at best. The HUE has to change, and that is the "
                    "owner's call." % (name, hexv, ratio))

    def test_a_dark_inked_button_still_has_an_edge_against_the_page(self):
        """The trap, as a standing check.

        Darkening a fill until a white label passes 1.4.3 pushes the
        button toward failing 1.4.11 against a near-black page. The ink
        fix has to satisfy both at once, so both are measured here.
        """
        panel = _module_constant("BG_PANEL")
        dark_ink = _module_constant("BG_DARK")
        weak = []
        for name, hexv in sorted(_accent_constants().items()):
            ink, _ = _best_ink(hexv)
            if ink != dark_ink:
                continue           # white-inked buttons are the dark ones
            edge = _contrast(hexv, panel)
            if edge < self.NON_TEXT_FLOOR:
                weak.append("%s (%s) is %.2f:1 against the panel"
                            % (name, hexv, edge))
        self.assertEqual(
            weak, [],
            "SC 1.4.11 needs %.1f:1 for a control's own boundary:\n  %s"
            % (self.NON_TEXT_FLOOR, "\n  ".join(weak)))

    def test_not_one_white_label_literal_survives_in_the_shell(self):
        """The mechanical half.

        A rule applied by hand at 263 sites is 263 chances to get it
        wrong. The literal is gone, so the only way to colour a label is
        to ask for it to be measured.
        """
        offenders = [n for n, line in _code_lines() if 'fg="white"' in line]
        self.assertEqual(
            offenders, [],
            "a hard-coded white label is back at line(s) %s -- use "
            "_ink(background) so the ink is measured" % offenders)

    def test_the_ink_helper_delegates_to_the_tested_kernel(self):
        """No second copy of the formula inside the 28,000-line shell."""
        fn = _find_function("_ink")
        src = ast.unparse(fn)
        self.assertIn("_contrast.ink_for", src,
                      "_ink must call the kernel, not reimplement the "
                      "WCAG arithmetic in the shell")
        self.assertNotIn("0.2126", src)
        self.assertNotIn("12.92", src)

    def test_the_shell_imports_the_kernel_rather_than_copying_it(self):
        body = _app_source()
        self.assertIn("from lyceum import contrast", body)
        # The formula appears exactly once in the project: in the kernel.
        self.assertNotIn("0.7152", body,
                         "the luminance weights are in the shell again -- "
                         "they belong in lyceum/contrast.py alone")

    def test_a_runtime_painted_badge_repaints_its_ink_with_its_fill(self):
        """The one site a same-line rewrite could not reach.

        The life-area badge takes its background from whichever of seven
        area colours is selected, applied by a later .configure(). An ink
        fixed in the constructor would be measured against whichever area
        happened to be selected first and wrong for the other six.
        """
        fn = _find_function("_paint_area_badge")
        src = ast.unparse(fn)
        self.assertIn("bg=", src)
        self.assertIn("fg=_ink(", src,
                      "_paint_area_badge sets the fill but not the ink, so "
                      "six of the seven areas get an unmeasured label")


def _app_tree_source_of(relpath: str) -> str:
    with open(os.path.join(_REPO, relpath), encoding="utf-8") as fh:
        return fh.read()


if __name__ == "__main__":
    unittest.main()
