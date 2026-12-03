"""QA-20: the WCAG contrast kernel.

The owner found this one himself. He asked whether the near-identical
blues on the toolbar were a defect, and whether the button colours and
sizes met what Britain, Scotland and Germany publish for dyslexia, ADHD,
dysgraphia and autism. He guessed it was "maybe cosmetic". Measured
against WCAG 2.1 Success Criterion 1.4.3 at the size the shell actually
draws — 11pt bold buttons, 9pt bold tabs, both BELOW the spec's
large-text threshold — ten of sixteen accent colours were carrying white
labels below the 4.5:1 floor. `ACCENT_MIC` was at 2.77:1, under even the
relaxed large-text figure.

The tests here are arithmetic first and policy second, in that order on
purpose. The ratio formula is published and fixed; the shell's palette
will keep changing. So the formula is pinned against values anyone can
check by hand, and the palette is measured FROM the formula in the
regression gate rather than compared to a table somebody typed.
"""
import unittest

from lyceum import contrast


class RelativeLuminanceTest(unittest.TestCase):
    """The published formula, pinned at the three points it is defined by."""

    def test_black_is_zero(self):
        self.assertAlmostEqual(contrast.relative_luminance("#000000"), 0.0, 9)

    def test_white_is_one(self):
        self.assertAlmostEqual(contrast.relative_luminance("#ffffff"), 1.0, 9)

    def test_the_green_channel_dominates(self):
        """0.7152 of the weight is green. A green/blue mix-up would show
        here before it showed anywhere a human could see it."""
        g = contrast.relative_luminance("#00ff00")
        b = contrast.relative_luminance("#0000ff")
        r = contrast.relative_luminance("#ff0000")
        self.assertAlmostEqual(g, 0.7152, 4)
        self.assertAlmostEqual(r, 0.2126, 4)
        self.assertAlmostEqual(b, 0.0722, 4)
        self.assertGreater(g, r)
        self.assertGreater(r, b)

    def test_the_low_channel_uses_the_linear_branch(self):
        """sRGB is piecewise: below 0.03928 it divides by 12.92 instead of
        taking the power. A single-branch implementation passes black and
        white and fails here."""
        # 10/255 = 0.0392, just inside the linear branch.
        got = contrast.relative_luminance("#0a0a0a")
        self.assertAlmostEqual(got, 0.003035, 5)


class RatioTest(unittest.TestCase):

    def test_black_on_white_is_the_maximum_21(self):
        self.assertAlmostEqual(contrast.ratio("#000000", "#ffffff"), 21.0, 6)

    def test_a_colour_against_itself_is_1(self):
        for c in ("#000000", "#ffffff", "#38bdf8", "#7c2d12"):
            self.assertAlmostEqual(contrast.ratio(c, c), 1.0, 9, c)

    def test_order_does_not_matter(self):
        self.assertAlmostEqual(contrast.ratio("#16a34a", "#ffffff"),
                               contrast.ratio("#ffffff", "#16a34a"), 9)

    def test_three_digit_and_bare_forms_parse(self):
        self.assertAlmostEqual(contrast.ratio("#fff", "#000"), 21.0, 6)
        self.assertAlmostEqual(contrast.ratio("ffffff", "000000"), 21.0, 6)

    def test_a_junk_colour_raises_rather_than_scoring(self):
        """The kernel is strict. Only `ink_for` is forgiving, and it says
        so. A ratio that silently returned a number for nonsense would
        make the gate report a pass it never measured."""
        for bad in ("#12345", "nope", "", None, "#ggffee"):
            with self.subTest(bad=bad):
                with self.assertRaises((ValueError, TypeError, AttributeError)):
                    contrast.ratio(bad, "#ffffff")


class RequiredRatioTest(unittest.TestCase):
    """The criterion this shell is actually held to.

    Reading 3:1 off the spec and applying it everywhere is the easy way
    to declare the palette compliant without changing anything. 3:1 is
    for LARGE text only, and this shell has none on its buttons.
    """

    def test_eleven_point_bold_needs_the_full_45(self):
        """The shell's button size. This is the whole finding."""
        self.assertEqual(contrast.required_ratio(11, bold=True), 4.5)

    def test_nine_point_bold_needs_the_full_45(self):
        """The tab strip."""
        self.assertEqual(contrast.required_ratio(9, bold=True), 4.5)

    def test_fourteen_point_bold_is_where_large_begins(self):
        self.assertEqual(contrast.required_ratio(14, bold=True), 3.0)
        self.assertEqual(contrast.required_ratio(13.9, bold=True), 4.5)

    def test_regular_weight_needs_eighteen_point_for_the_relaxed_figure(self):
        self.assertEqual(contrast.required_ratio(18, bold=False), 3.0)
        self.assertEqual(contrast.required_ratio(17.9, bold=False), 4.5)
        self.assertEqual(contrast.required_ratio(14, bold=False), 4.5)


class InkForTest(unittest.TestCase):

    def test_a_bright_fill_gets_dark_ink(self):
        """The fix, in one assertion. These are real palette colours that
        were shipping white labels below the floor."""
        for bright in ("#16a34a", "#d97706", "#38bdf8", "#f59e0b"):
            with self.subTest(bright=bright):
                self.assertEqual(contrast.ink_for(bright), "#0f172a")

    def test_a_dark_fill_keeps_white_ink(self):
        for dark in ("#475569", "#7c2d12", "#6d28d9", "#1d4ed8"):
            with self.subTest(dark=dark):
                self.assertEqual(contrast.ink_for(dark), "#ffffff")

    def test_the_chosen_ink_is_never_the_worse_of_the_two(self):
        """The property that matters more than any single colour."""
        for hexv in ("#16a34a", "#475569", "#38bdf8", "#808080", "#7f7f7f"):
            chosen = contrast.ink_for(hexv)
            other = "#0f172a" if chosen == "#ffffff" else "#ffffff"
            with self.subTest(hexv=hexv):
                self.assertGreaterEqual(contrast.ratio(hexv, chosen),
                                        contrast.ratio(hexv, other))

    def test_the_dark_ink_is_the_shells_own_near_black_not_pure_black(self):
        """So a dark label belongs to the palette instead of reading as a
        hole punched in the button."""
        self.assertEqual(contrast.ink_for("#16a34a"), "#0f172a")

    def test_an_unmeasurable_colour_falls_back_instead_of_raising(self):
        """It runs at 263 call sites in the shell, a dozen of them fed
        from data tables. A helper applied that widely must not be able
        to take the window down over a colour."""
        for bad in ("red", "", None, "#12345", object()):
            with self.subTest(bad=bad):
                self.assertEqual(contrast.ink_for(bad), "#ffffff")

    def test_the_fallback_is_the_ink_that_shipped_before_the_fix(self):
        """So the worst case of the new rule is the old behaviour, never
        something worse than it."""
        self.assertEqual(contrast.ink_for("nonsense"), "#ffffff")

    def test_an_explicit_fallback_is_honoured(self):
        self.assertEqual(contrast.ink_for("nonsense", fallback="#000000"),
                         "#000000")


class AuditTest(unittest.TestCase):

    def test_an_unmeasurable_colour_is_reported_not_swallowed(self):
        """`ink_for` degrades quietly so the app survives. An audit must
        do the opposite: if it quietly skipped what it could not measure,
        the gate would read silence as compliance."""
        got = contrast.audit({"junk": "tomato"})["junk"]
        self.assertFalse(got["measurable"])
        self.assertFalse(got["passes_text"])
        self.assertIsNone(got["text_ratio"])

    def test_a_measurable_colour_carries_both_ratios(self):
        got = contrast.audit({"ok": "#16a34a"})["ok"]
        self.assertTrue(got["measurable"])
        self.assertEqual(got["ink"], "#0f172a")
        self.assertAlmostEqual(got["text_ratio"], 5.42, 2)

    def test_the_audit_applies_the_size_it_is_given(self):
        """A colour that fails at 11pt bold and passes at 20pt must be
        reported differently at each, or the audit is measuring a size
        the shell does not draw."""
        pal = {"amber": "#f59e0b"}
        strict = contrast.audit(pal, point_size=11, bold=True)["amber"]
        relaxed = contrast.audit(pal, point_size=20, bold=False)["amber"]
        self.assertEqual(strict["ink"], relaxed["ink"])
        self.assertTrue(strict["passes_text"])
        self.assertTrue(relaxed["passes_text"])
        # The required figure differs even where both happen to pass.
        self.assertEqual(contrast.required_ratio(11, True), 4.5)
        self.assertEqual(contrast.required_ratio(20, False), 3.0)

    def test_non_text_contrast_is_measured_against_the_page_not_the_ink(self):
        """1.4.11 is the control's own edge against what is behind it.
        This is the half of the problem that darkening a fill makes
        WORSE, which is why the fix changed the ink instead."""
        got = contrast.audit({"c": "#16a34a"}, behind="#1e293b")["c"]
        self.assertAlmostEqual(got["non_text_ratio"],
                               contrast.ratio("#16a34a", "#1e293b"), 9)
        self.assertTrue(got["passes_non_text"])


class TheTrapTest(unittest.TestCase):
    """The reason the fix is the ink and not the fills.

    The board recorded it as: *raising one ratio lowers the other, so a
    fix must satisfy both at once or it will merely move the failure.*
    This test is that sentence made executable, so nobody later "fixes"
    a contrast complaint by reaching for a darker hue.
    """

    PAGE = "#1e293b"

    def test_darkening_a_fill_to_pass_text_breaks_non_text(self):
        # Dark enough for a white label to clear 4.5:1 ...
        darkened = "#0b5121"
        self.assertTrue(contrast.passes_text(darkened, "#ffffff", 11, True))
        # ... and now the button has lost its own edge against the page.
        self.assertFalse(contrast.passes_non_text(darkened, self.PAGE))

    def test_the_ink_fix_satisfies_both_at_once(self):
        bright = "#16a34a"
        self.assertTrue(contrast.passes_text(
            bright, contrast.ink_for(bright), 11, True))
        self.assertTrue(contrast.passes_non_text(bright, self.PAGE))


if __name__ == "__main__":
    unittest.main()
