"""Block 8: the label-fitting kernel — QA-03, QA-11, QA-16.

Six findings on the December board are one defect in six places: *the
interface says more than it can show, or more than it means.* The board's
instruction was to fix them as one convention rather than six patches, so
the convention lives here and is tested once:

    A label is shown at a width it can be READ at, a cut is shown as a
    cut, and a separator is drawn only when both of its sides exist.

The important tests in this file are the ones that pin the exact
screenshots the owner sent — `Voice not`, the hanging dash, and the
four-character preview. A test named after the defect it prevents is
worth more than a test named after the function it calls.
"""
import unittest

from lyceum import labels


class FitTest(unittest.TestCase):

    def test_a_string_that_fits_is_returned_untouched(self):
        self.assertEqual(labels.fit("Voice note", 20), "Voice note")

    def test_a_string_exactly_at_the_width_is_not_cut(self):
        """Off-by-one here would ellipsize something that fits."""
        self.assertEqual(labels.fit("abcde", 5), "abcde")

    def test_the_result_never_exceeds_the_width_it_was_given(self):
        """The whole point. The ellipsis is counted INSIDE the budget, so
        a control sized for 20 characters is never handed 21."""
        for width in range(1, 40):
            got = labels.fit("the quick brown fox jumps over the lazy dog",
                             width)
            with self.subTest(width=width):
                self.assertLessEqual(len(got), width)

    def test_a_cut_is_marked_so_it_reads_as_a_cut(self):
        """QA-16's actual symptom: a preview that merely stops is
        indistinguishable from an entry that is genuinely that short."""
        got = labels.fit("Just a thought about the chapter", 10)
        self.assertTrue(got.endswith(labels.ELLIPSIS), got)

    def test_trailing_space_before_the_mark_is_tidied(self):
        """'Just …' rather than 'Just  …'."""
        got = labels.fit("Just a thought", 7)
        self.assertNotIn(" " + labels.ELLIPSIS, got)

    def test_a_width_too_small_for_the_mark_still_returns_letters(self):
        """A bare ellipsis says less than one letter does."""
        self.assertEqual(labels.fit("abcdef", 1), "a")

    def test_zero_or_negative_width_yields_nothing_rather_than_raising(self):
        for w in (0, -1, None):
            self.assertEqual(labels.fit("abc", w), "")

    def test_none_is_treated_as_empty(self):
        self.assertEqual(labels.fit(None, 10), "")


class WidestTest(unittest.TestCase):

    def test_it_reports_the_longest_label(self):
        self.assertEqual(labels.widest(("ab", "abcd", "abc")), 4)

    def test_the_mic_buttons_states_measure_to_its_longest(self):
        """QA-03's mechanism, pinned.

        The button was CREATED saying "🎤  Voice" and reconfigured to
        "🎤  Voice note" after the first dictation. In a PanedWindow the
        pane keeps the width it was given, so the owner's screenshot read
        `Voice not`. Sizing from every state is what prevents it.
        """
        states = ("🎤  Voice note", "■  Stop mic")
        self.assertEqual(labels.widest(states), len("🎤  Voice note"))
        # And the shorter label the button used to be born with would
        # NOT have reserved enough room:
        self.assertLess(len("🎤  Voice"), labels.widest(states))

    def test_an_empty_set_is_zero_rather_than_an_error(self):
        self.assertEqual(labels.widest(()), 0)

    def test_none_entries_are_ignored(self):
        self.assertEqual(labels.widest(("abc", None)), 3)


class WrapTest(unittest.TestCase):
    """GATE-06: the goals pane read "No goals behind the 💰 Financ"."""

    def test_the_owners_clipped_sentence_now_fits_in_its_box(self):
        msg = ("No goals behind the 💰 Financial gate yet. "
               "Name one above, then Save.")
        lines = labels.wrap(msg, 26)
        for line in lines:
            self.assertLessEqual(len(line), 26, line)
        self.assertEqual(" ".join(lines), " ".join(msg.split()))

    def test_no_line_ever_exceeds_the_width(self):
        text = "the quick brown fox jumps over the lazy dog"
        for width in range(1, 40):
            with self.subTest(width=width):
                for line in labels.wrap(text, width):
                    self.assertLessEqual(len(line), width)

    def test_nothing_is_lost_or_duplicated(self):
        """A wrap that drops a word is worse than a cut, because the
        sentence still reads as complete.

        Compared with whitespace removed: at a width narrower than the
        longest word the wrap must BREAK that word, so rejoining with
        spaces cannot be the property -- every character surviving, in
        order, is.
        """
        text = "Name one above, then Save."
        want = "".join(text.split())
        for width in range(4, 30):
            with self.subTest(width=width):
                got = "".join("".join(labels.wrap(text, width)).split())
                self.assertEqual(got, want)

    def test_words_are_kept_whole_whenever_they_fit(self):
        """Breaking a word that had room is a different defect."""
        text = "Name one above, then Save."
        for width in (6, 10, 14, 26, 40):
            with self.subTest(width=width):
                self.assertEqual(" ".join(labels.wrap(text, width)),
                                 " ".join(text.split()))

    def test_a_word_longer_than_the_box_is_split_not_overflowed(self):
        lines = labels.wrap("supercalifragilistic", 8)
        self.assertTrue(all(len(x) <= 8 for x in lines), lines)
        self.assertEqual("".join(lines), "supercalifragilistic")

    def test_empty_and_zero_width_are_safe(self):
        self.assertEqual(labels.wrap("", 10), [])
        self.assertEqual(labels.wrap(None, 10), [])
        self.assertEqual(labels.wrap("abc", 0), [])


class CleanTitleTest(unittest.TestCase):

    def test_the_owners_dangling_dash_is_gone(self):
        """QA-11, straight from the database behind his screenshot:

            title = 'Mon Nov 16, 2026 · 21:23 —'
        """
        self.assertEqual(
            labels.clean_title("Mon Nov 16, 2026 · 21:23 — "),
            "Mon Nov 16, 2026 · 21:23")

    def test_a_title_the_user_actually_typed_keeps_its_separator(self):
        """The separator did its job, so it stays. Stripping it here
        would be a new defect dressed as the fix for the old one."""
        self.assertEqual(
            labels.clean_title("Mon Nov 16, 2026 · 21:23 — Chapter 4 notes"),
            "Mon Nov 16, 2026 · 21:23 — Chapter 4 notes")

    def test_several_dangling_separators_all_come_off(self):
        self.assertEqual(labels.clean_title("Notes — · "), "Notes")

    def test_a_leading_separator_is_left_alone(self):
        """A title he chose to begin with a dash is his business."""
        self.assertEqual(labels.clean_title("— draft"), "— draft")

    def test_internal_whitespace_is_collapsed_not_stripped(self):
        self.assertEqual(labels.clean_title("  a   b  "), "a b")

    def test_a_title_that_is_only_a_separator_becomes_empty(self):
        """So the caller's `if not title` branch fires and derives a
        title from the body, instead of saving a note named '—'."""
        self.assertEqual(labels.clean_title(" — "), "")

    def test_none_and_empty_are_safe(self):
        self.assertEqual(labels.clean_title(None), "")
        self.assertEqual(labels.clean_title(""), "")

    def test_a_date_is_not_mistaken_for_a_separator(self):
        """'2026-12-01' ends in a digit, but it contains hyphens. Only a
        TRAILING separator is removed."""
        self.assertEqual(labels.clean_title("2026-12-01"), "2026-12-01")


class PreviewTest(unittest.TestCase):

    def test_the_journal_preview_is_fitted_not_truncated_at_36(self):
        """QA-16: the app computed 36 characters into a pane that drew
        about twenty."""
        body = "Just a thought about the chapter I read tonight"
        got = labels.preview(body, 18)
        self.assertLessEqual(len(got), 18)
        self.assertTrue(got.endswith(labels.ELLIPSIS))

    def test_newlines_collapse_so_a_note_previews_its_first_real_words(self):
        """A body beginning with a blank line used to preview as nothing
        at all, which is worse than previewing too little."""
        self.assertEqual(labels.preview("\n\n  Hello  there\n", 20),
                         "Hello there")

    def test_an_empty_body_previews_as_empty(self):
        for body in ("", None, "   \n  "):
            self.assertEqual(labels.preview(body, 20), "")

    def test_a_short_body_is_shown_whole_with_no_mark(self):
        got = labels.preview("Short", 20)
        self.assertEqual(got, "Short")
        self.assertNotIn(labels.ELLIPSIS, got)


class TheConventionTest(unittest.TestCase):
    """One property, stated once, that all six findings reduce to."""

    def test_nothing_this_module_returns_is_wider_than_its_budget(self):
        bodies = ["", "a", "a b c", "x" * 200,
                  "Mon Nov 16, 2026 · 21:23 — Chapter 4 notes"]
        for body in bodies:
            for width in (1, 4, 12, 18, 36, 80):
                with self.subTest(body=body[:12], width=width):
                    self.assertLessEqual(len(labels.fit(body, width)), width)
                    self.assertLessEqual(len(labels.preview(body, width)),
                                         width)


if __name__ == "__main__":
    unittest.main()
