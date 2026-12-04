"""GATE-01/02: the board's opening move.

"You set your board and then you go with the lowest one -- my three
lowest ones -- and then you pick one of those three and start with that."
"""
import unittest

from lyceum import contrast, wheel

BOARD = [("mental", "Mental", 7), ("spiritual", "Spiritual", 5),
         ("physical", "Physical", 7), ("family", "Family", 2),
         ("financial", "Financial", 2), ("career", "Career", 8),
         ("social", "Social", 6)]


class WeakestTest(unittest.TestCase):

    def test_the_case_the_old_code_got_WRONG(self):
        """Financial 3, Physical 4, Social 5, rest 8. `min` answered
        "Financial" -- one gate, where the game needs three."""
        board = [("financial", "Financial", 3), ("physical", "Physical", 4),
                 ("social", "Social", 5), ("mental", "Mental", 8),
                 ("family", "Family", 8)]
        got = [lab for _k, lab, _s in wheel.weakest(board)]
        self.assertEqual(got, ["Financial", "Physical", "Social"])

    def test_the_owners_real_board(self):
        got = [lab for _k, lab, _s in wheel.weakest(BOARD)]
        self.assertEqual(got, ["Family", "Financial", "Spiritual"])

    def test_a_tie_at_the_boundary_keeps_BOTH(self):
        """Dropping one of two equal gates means the board silently
        picked between them on no evidence."""
        board = [("a", "A", 1), ("b", "B", 2), ("c", "C", 3),
                 ("d", "D", 3), ("e", "E", 9)]
        got = [lab for _k, lab, _s in wheel.weakest(board)]
        self.assertEqual(got, ["A", "B", "C", "D"])

    def test_a_level_board_returns_everything_and_is_flagged(self):
        flat = [(k, lab, 7) for k, lab, _s in BOARD]
        self.assertEqual(len(wheel.weakest(flat)), 7)
        self.assertTrue(wheel.is_level(flat))

    def test_an_uneven_board_is_not_level(self):
        self.assertFalse(wheel.is_level(BOARD))

    def test_the_result_is_weakest_first(self):
        scores = [s for _k, _l, s in wheel.weakest(BOARD)]
        self.assertEqual(scores, sorted(scores))

    def test_equal_scores_keep_the_boards_own_order_every_time(self):
        """A shortlist that reshuffles between redraws is one he cannot
        trust or remember. Family comes before Financial because the
        board lists it first, not because of its name."""
        for _ in range(5):
            got = [lab for _k, lab, _s in wheel.weakest(BOARD)]
            self.assertEqual(got[:2], ["Family", "Financial"])

    def test_it_returns_keys_so_each_name_can_wear_its_own_colour(self):
        """Returning labels alone is what forced the single-colour
        quest line (GATE-02)."""
        for key, _lab, _s in wheel.weakest(BOARD):
            self.assertIn(key, [k for k, _l, _s2 in BOARD])

    def test_a_short_board_returns_what_it_has(self):
        self.assertEqual(len(wheel.weakest([("a", "A", 1), ("b", "B", 2)])), 2)

    def test_an_empty_or_malformed_board_is_safe(self):
        self.assertEqual(wheel.weakest([]), [])
        self.assertEqual(wheel.weakest([("a",), None, "junk", 5]), [])

    def test_a_non_numeric_score_is_skipped_not_crashed_on(self):
        got = wheel.weakest([("a", "A", "x"), ("b", "B", 2)])
        self.assertEqual([l for _k, l, _s in got], ["B"])


class QuestPrefixTest(unittest.TestCase):

    def test_an_unscored_board_asks_him_to_score_it(self):
        self.assertIn("Score the gates", wheel.quest_prefix([]))

    def test_a_level_board_does_not_pretend_to_have_an_answer(self):
        """Saying 'the quest is at all seven' is noise dressed as
        guidance."""
        flat = [(k, lab, 7) for k, lab, _s in BOARD]
        msg = wheel.quest_prefix(wheel.weakest(flat), level=True)
        self.assertIn("level", msg)

    def test_a_single_lowest_gate_is_named_as_one(self):
        msg = wheel.quest_prefix(wheel.weakest([("a", "A", 1), ("b", "B", 9)],
                                               n=1))
        self.assertIn("lowest gate", msg)

    def test_the_prefix_carries_no_gate_NAMES(self):
        """They are drawn separately so each wears its own colour."""
        msg = wheel.quest_prefix(wheel.weakest(BOARD))
        for _k, label, _s in wheel.weakest(BOARD):
            self.assertNotIn(label, msg)


class ReadableColourTest(unittest.TestCase):
    """GATE-02's second half. The gate colours are chosen to work as
    FILLS; as TEXT on the near-black panel every one of them failed."""

    BG = "#0f172a"
    FILLS = {"mental": "#0e7490", "spiritual": "#6d28d9",
             "physical": "#15803d", "family": "#c2410c",
             "financial": "#a16207", "career": "#7c2d12",
             "social": "#be185d"}

    def test_every_raw_gate_colour_FAILS_as_text_here(self):
        """Pinned so nobody 'simplifies' readable_on away."""
        for key, fill in self.FILLS.items():
            with self.subTest(area=key):
                self.assertLess(contrast.ratio(fill, self.BG),
                                contrast.AA_TEXT)

    def test_every_gate_colour_PASSES_once_made_readable(self):
        for key, fill in self.FILLS.items():
            fixed = contrast.readable_on(fill, self.BG)
            with self.subTest(area=key):
                self.assertGreaterEqual(contrast.ratio(fixed, self.BG),
                                        contrast.AA_TEXT,
                                        f"{key}: {fill} -> {fixed}")

    def test_career_the_worst_one_is_rescued(self):
        """1.91:1 -- close to invisible."""
        fixed = contrast.readable_on(self.FILLS["career"], self.BG)
        self.assertGreaterEqual(contrast.ratio(fixed, self.BG), 4.5)

    def test_the_hue_survives_so_the_colour_code_still_reads(self):
        """A different hue would break the F1 law that an area wears
        ONE colour everywhere it appears."""
        import colorsys
        for key, fill in self.FILLS.items():
            r1, g1, b1 = contrast.rgb(fill)
            r2, g2, b2 = contrast.rgb(contrast.readable_on(fill, self.BG))
            h1 = colorsys.rgb_to_hls(r1 / 255, g1 / 255, b1 / 255)[0]
            h2 = colorsys.rgb_to_hls(r2 / 255, g2 / 255, b2 / 255)[0]
            with self.subTest(area=key):
                self.assertAlmostEqual(h1, h2, places=2)

    def test_a_colour_that_already_passes_is_left_alone(self):
        self.assertGreaterEqual(
            contrast.ratio(contrast.readable_on("#ffffff", self.BG),
                           self.BG), 4.5)

    def test_an_unreadable_colour_name_falls_back_rather_than_raising(self):
        self.assertEqual(contrast.readable_on("not-a-colour", self.BG),
                         "#ffffff")


if __name__ == "__main__":
    unittest.main()
