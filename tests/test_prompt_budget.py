"""GATE-22 V1 — the local model silently reading a truncated prompt.

Ollama does not error on an over-long prompt: it drops the overflow and
answers anyway. Past roughly a thousand words the owner was getting a
confident reply about text the model never saw, on exactly the material
(budgets, balances, logs) where a wrong answer is costly and hard to spot.

The estimate is deliberately pessimistic. A test pins that, because the
failure direction matters: refusing a prompt that would just have fitted is
recoverable; accepting one that gets truncated is not detectable.
"""

import unittest

from lyceum import prompt_budget as pb


SYSTEM = ("You are a careful assistant. Answer plainly and never invent "
          "figures the user did not give you.")


class TestEstimate(unittest.TestCase):
    def test_empty_text_is_zero(self):
        self.assertEqual(pb.estimate_tokens(""), 0)
        self.assertEqual(pb.estimate_tokens(None), 0)

    def test_prose_lands_near_chars_over_four(self):
        text = "the quick brown fox jumps over the lazy dog " * 10
        est = pb.estimate_tokens(text)
        self.assertAlmostEqual(est, len(text) / 4.0, delta=len(text) / 8.0)

    def test_the_estimate_is_never_below_the_word_count(self):
        # Number-heavy and punctuation-heavy text tokenizes WORSE than
        # chars/4. The per-word floor is what catches it.
        text = " ".join(["1"] * 500)
        self.assertGreaterEqual(pb.estimate_tokens(text), 500)

    def test_the_estimate_is_pessimistic_not_optimistic(self):
        # Pinning the direction of the error on purpose.
        for text in ("rent 900, utilities 140, food 250",
                     "a" * 400,
                     " ".join(["word"] * 200)):
            self.assertGreaterEqual(pb.estimate_tokens(text),
                                    len(text.split()))

    def test_one_character_is_at_least_one_token(self):
        self.assertGreaterEqual(pb.estimate_tokens("x"), 1)


class TestBudget(unittest.TestCase):
    def test_the_prompt_budget_subtracts_reply_system_and_overhead(self):
        b = pb.budget(2048, SYSTEM)
        self.assertEqual(
            b.prompt_tokens,
            2048 - pb.DEFAULT_NUM_PREDICT - pb.estimate_tokens(SYSTEM)
            - pb.TEMPLATE_OVERHEAD)

    def test_the_measured_ceiling_is_around_a_thousand_words(self):
        # The sweep measured ~1,096 words of prose on the 2048 window. The
        # owner believed the limit was 200 and had been working at a fifth of
        # capacity. This test exists so that figure stays honest.
        b = pb.budget(2048, SYSTEM)
        self.assertGreater(b.prompt_words, 900)
        self.assertLess(b.prompt_words, 1200)

    def test_a_bigger_window_raises_the_ceiling(self):
        small = pb.budget(2048, SYSTEM).prompt_words
        big = pb.budget(8192, SYSTEM).prompt_words
        self.assertGreater(big, small * 3)

    def test_a_window_smaller_than_the_reply_reserve_does_not_go_negative(self):
        b = pb.budget(256, SYSTEM)
        self.assertEqual(b.prompt_tokens, 0)
        self.assertEqual(b.prompt_words, 0)

    def test_the_stated_word_ceiling_is_rounded_down(self):
        # A ceiling that rounds up is a ceiling that truncates.
        b = pb.budget(2048, SYSTEM)
        self.assertLessEqual(b.prompt_words,
                             b.prompt_tokens * pb.WORDS_PER_TOKEN)


class TestCheck(unittest.TestCase):
    def setUp(self):
        self.b = pb.budget(2048, SYSTEM)

    def test_a_short_request_fits(self):
        c = pb.check("a budget for July: rent 900, food 250", self.b)
        self.assertTrue(c.fits)

    def test_eight_hundred_words_fits(self):
        # The owner's actual question: "could the local model handle seven to
        # 800 words?" The answer measured here is yes.
        c = pb.check(" ".join(["word"] * 800), self.b)
        self.assertTrue(c.fits)

    def test_three_thousand_words_does_not(self):
        c = pb.check(" ".join(["word"] * 3000), self.b)
        self.assertFalse(c.fits)
        self.assertGreater(c.over_by_words, 1000)

    def test_over_by_words_is_zero_when_it_fits(self):
        c = pb.check("short", self.b)
        self.assertEqual(c.over_by_words, 0)


class TestMessages(unittest.TestCase):
    def setUp(self):
        self.b = pb.budget(2048, SYSTEM)

    def test_the_counter_shows_the_ceiling_before_anything_is_typed(self):
        label = pb.counter_label("", self.b)
        self.assertIn("0 /", label)
        self.assertIn(str(self.b.prompt_words), label)

    def test_the_counter_warns_once_the_text_is_too_long(self):
        label = pb.counter_label(" ".join(["word"] * 3000), self.b)
        self.assertIn("too long", label)

    def test_the_counter_does_not_warn_while_it_fits(self):
        self.assertNotIn("too long", pb.counter_label("rent 900", self.b))

    def test_the_refusal_carries_real_numbers_not_just_too_long(self):
        msg = pb.refusal(" ".join(["word"] * 3000), self.b)
        self.assertIn("3000", msg)
        self.assertIn(str(self.b.prompt_words), msg)

    def test_the_refusal_says_what_would_have_happened(self):
        msg = pb.refusal(" ".join(["word"] * 3000), self.b)
        self.assertIn("never saw", msg)

    def test_the_refusal_names_the_knob_as_well_as_trimming(self):
        # This machine's window is small on purpose; the owner is entitled to
        # know the setting exists rather than being told only to cut words.
        msg = pb.refusal(" ".join(["word"] * 3000), self.b)
        self.assertIn("SENTINEL_AI_NUM_CTX", msg)
        self.assertIn("2048", msg)


if __name__ == "__main__":
    unittest.main()
