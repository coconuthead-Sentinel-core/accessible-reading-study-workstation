"""QA-19: the cognitive-load tier vocabulary.

GREEN used to mean the HARDEST material (load 7-10) while the Priority
Matrix, two tabs away, uses GREEN for "Do Now" and RED for "Delegate".
Green meant "go" in one place and "hardest" in another. The repair was to
stop sharing the vocabulary — tiers are LIGHT / MEDIUM / HEAVY — not to
swap the colours, because aligning two palettes leaves two unrelated
systems speaking one language and waiting to drift again.

The highest-value tests here are the legacy ones. Sidecar `.meta.json`
files sit next to books on disk and will say `GREEN` for years; a tier
the app cannot read is a book it cannot file.
"""
import unittest

from lyceum import zones


class ForLoadTest(unittest.TestCase):

    def test_the_heaviest_band_is_heavy(self):
        """The one line that caused the collision.

        This used to return GREEN. If it ever returns a colour word
        again, the two tabs are back to disagreeing.
        """
        for load in (7, 8, 9, 10):
            self.assertEqual(zones.for_load(load), "HEAVY", load)

    def test_the_middle_band_is_medium(self):
        for load in (4, 5, 6):
            self.assertEqual(zones.for_load(load), "MEDIUM", load)

    def test_the_lightest_band_is_light(self):
        for load in (1, 2, 3):
            self.assertEqual(zones.for_load(load), "LIGHT", load)

    def test_the_bands_cover_one_to_ten_with_no_gap_or_overlap(self):
        seen = [zones.for_load(n) for n in range(1, 11)]
        self.assertEqual(seen.count("LIGHT"), 3)
        self.assertEqual(seen.count("MEDIUM"), 3)
        self.assertEqual(seen.count("HEAVY"), 4)
        self.assertEqual(set(seen), set(zones.TIERS))

    def test_ranges_table_agrees_with_the_function(self):
        """Two sources of one truth is one too many.

        RANGES is what the UI shows the user; for_load is what files a
        card. If they disagree the app tells him one thing and does
        another.
        """
        for tier, (lo, hi) in zones.RANGES.items():
            for n in range(lo, hi + 1):
                self.assertEqual(zones.for_load(n), tier, (tier, n))

    def test_junk_input_returns_the_default_rather_than_raising(self):
        for bad in (None, "", "eight", object(), [], {}):
            self.assertEqual(zones.for_load(bad), zones.DEFAULT)

    def test_out_of_range_numbers_still_tier(self):
        """A stored load outside 1-10 must not crash a list draw."""
        self.assertEqual(zones.for_load(99), "HEAVY")
        self.assertEqual(zones.for_load(0), "LIGHT")
        self.assertEqual(zones.for_load(-5), "LIGHT")


class NormalizeLegacyTest(unittest.TestCase):

    def test_green_was_the_hardest_tier_and_becomes_heavy(self):
        """The direction of the mapping IS the finding.

        Mapping GREEN to LIGHT because green "feels easy" would silently
        re-tier every card he has. His A1 card is the Riemann
        hypothesis, filed green, and it is not light reading.
        """
        self.assertEqual(zones.normalize("GREEN"), "HEAVY")

    def test_red_was_the_easiest_tier_and_becomes_light(self):
        self.assertEqual(zones.normalize("RED"), "LIGHT")

    def test_yellow_becomes_medium(self):
        self.assertEqual(zones.normalize("YELLOW"), "MEDIUM")

    def test_canonical_names_pass_through(self):
        for t in zones.TIERS:
            self.assertEqual(zones.normalize(t), t)

    def test_case_and_whitespace_are_forgiven(self):
        """Sidecars are JSON files a user can edit by hand."""
        self.assertEqual(zones.normalize("  green "), "HEAVY")
        self.assertEqual(zones.normalize("Heavy"), "HEAVY")
        self.assertEqual(zones.normalize("mEdIuM"), "MEDIUM")

    def test_unknown_values_fall_back_without_raising(self):
        self.assertEqual(zones.normalize("PURPLE"), zones.DEFAULT)
        self.assertEqual(zones.normalize(None), zones.DEFAULT)
        self.assertEqual(zones.normalize("PURPLE", default="LIGHT"), "LIGHT")

    def test_is_legacy_identifies_exactly_the_old_names(self):
        for old in ("GREEN", "YELLOW", "RED", "green"):
            self.assertTrue(zones.is_legacy(old), old)
        for new in zones.TIERS:
            self.assertFalse(zones.is_legacy(new), new)
        self.assertFalse(zones.is_legacy(None))

    def test_round_trip_every_legacy_name_lands_on_a_real_tier(self):
        for old in zones.LEGACY:
            self.assertIn(zones.normalize(old), zones.TIERS)


class VocabularyShapeTest(unittest.TestCase):

    def test_no_tier_is_a_colour_word(self):
        """The whole point. A colour name here recreates the collision."""
        banned = {"GREEN", "YELLOW", "RED", "AMBER", "ORANGE", "BLUE"}
        self.assertEqual(set(zones.TIERS) & banned, set())

    def test_every_tier_has_a_label_range_colour_glyph_and_default_load(self):
        for t in zones.TIERS:
            with self.subTest(tier=t):
                self.assertIn(t, zones.LABEL)
                self.assertIn(t, zones.RANGES)
                self.assertIn(t, zones.COLOR)
                self.assertIn(t, zones.EMOJI)
                self.assertIn(t, zones.DEFAULT_LOAD)

    def test_every_label_states_its_load_band(self):
        """So the meaning does not depend on remembering a scale."""
        for t in zones.TIERS:
            lo, hi = zones.RANGES[t]
            self.assertIn(f"{lo}-{hi}", zones.LABEL[t], t)

    def test_each_default_load_sits_inside_its_own_band(self):
        for t in zones.TIERS:
            lo, hi = zones.RANGES[t]
            self.assertTrue(lo <= zones.DEFAULT_LOAD[t] <= hi, t)

    def test_label_accepts_legacy_spellings(self):
        self.assertEqual(zones.label("GREEN"), zones.LABEL["HEAVY"])

    def test_tier_colours_clear_wcag_aa_against_white(self):
        """QA-20's standard, applied to colours added after it was found.

        A new palette introduced during a sweep that FOUND ten failing
        colours should not add an eleventh.
        """
        def lum(hex_color):
            h = hex_color.lstrip("#")
            parts = []
            for i in (0, 2, 4):
                c = int(h[i:i + 2], 16) / 255.0
                parts.append(c / 12.92 if c <= 0.03928
                             else ((c + 0.055) / 1.055) ** 2.4)
            r, g, b = parts
            return 0.2126 * r + 0.7152 * g + 0.0722 * b

        for t, hexv in zones.COLOR.items():
            ratio = (max(lum(hexv), lum("#ffffff")) + 0.05) / \
                    (min(lum(hexv), lum("#ffffff")) + 0.05)
            with self.subTest(tier=t):
                self.assertGreaterEqual(
                    ratio, 4.5,
                    "%s (%s) is %.2f:1 on white; AA needs 4.5:1"
                    % (t, hexv, ratio))

    def test_glyphs_are_not_coloured_dots(self):
        """A tier must survive greyscale and a screen reader.

        The old vocabulary used 🟢🟡🔴 — the tier WAS the colour. That is
        the mistake QA-22 found in the tab bar, and it is not repeated
        here.
        """
        for t, glyph in zones.EMOJI.items():
            with self.subTest(tier=t):
                self.assertNotIn(glyph, ("🟢", "🟡", "🔴"))


class SqlCaseTest(unittest.TestCase):
    """The migration's mapping and the Python read path share a source."""

    def _run(self, value):
        import sqlite3
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE t (zone TEXT)")
        con.execute("INSERT INTO t (zone) VALUES (?)", (value,))
        got = con.execute(
            "SELECT %s FROM t" % zones.sql_case("zone")).fetchone()[0]
        con.close()
        return got

    def test_sql_mapping_matches_python_normalize(self):
        for value in list(zones.LEGACY) + list(zones.TIERS) + ["  green ",
                                                               "PURPLE"]:
            with self.subTest(value=value):
                self.assertEqual(self._run(value), zones.normalize(value))

    def test_sql_mapping_never_produces_a_value_the_check_rejects(self):
        for value in ("GREEN", "RED", "YELLOW", "nonsense", "HEAVY"):
            self.assertIn(self._run(value), zones.TIERS, value)


if __name__ == "__main__":
    unittest.main()
