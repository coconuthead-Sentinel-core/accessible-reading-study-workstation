"""GATE-28 P1/P2 — the meter must model the attack that actually happens.

The old module computed two character-level entropy estimates and took the
minimum, calling that "attacker-favorable". Both model the same attacker: one
guessing character by character. Neither models a dictionary or phrase attack,
which is the attack that breaks human-chosen passwords. Measured output from
the sweep, all from the shipped code:

    186.1 bits  "Very strong"  "centuries+"  qwertyuiopasdfghjklzxcvbnm1234567890
     70.0 bits  "Strong"       "centuries+"  <the owner's own name> 1234
     19.7 bits  "Very weak"    but common=False for 1234567

The first is the keyboard read top to bottom and is in every cracking wordlist
on earth. The second is a person's name and four sequential digits. A security
tool that reassures the user about those is worse than no tool, because acting
on its advice makes him less safe than ignoring it.

These tests pin the behaviour that matters: patterns a real cracker enumerates
must collapse the score, and genuinely unpredictable strings must not be
punished for it.
"""
import unittest

from lyceum.password_strength import strength, band_for


def bits(s, **kw):
    return strength(s, **kw)["bits"]


class KeyboardWalkTest(unittest.TestCase):
    """The headline defect: the keyboard scored 186 bits."""

    def test_full_keyboard_walk_is_not_strong(self):
        r = strength("qwertyuiopasdfghjklzxcvbnm1234567890")
        self.assertIn(r["band"], ("Very weak", "Weak"),
                      "the keyboard is in every wordlist; got %r" % (r,))

    def test_single_row_is_weak(self):
        self.assertIn(strength("qwertyuiop")["band"], ("Very weak", "Weak"))

    def test_home_row_is_weak(self):
        self.assertIn(strength("asdfghjkl")["band"], ("Very weak", "Weak"))

    def test_keyboard_walk_scores_below_a_random_string_of_equal_length(self):
        self.assertLess(bits("qwertyuiopasdfghjkl"),
                        bits("x7#mQ!9vLp2@wR4$kZ8"))


class SequenceTest(unittest.TestCase):
    def test_digit_run_is_very_weak(self):
        self.assertIn(strength("1234567")["band"], ("Very weak",))

    def test_alphabet_run_is_weak(self):
        self.assertIn(strength("abcdefghij")["band"], ("Very weak", "Weak"))

    def test_reversed_sequence_is_also_weak(self):
        self.assertIn(strength("987654321")["band"], ("Very weak", "Weak"))


class CommonCorpusTest(unittest.TestCase):
    """P2 — membership was exact-match against 21 entries."""

    def test_1234567_is_recognised_as_common(self):
        """It sat between 123456 and 12345678 in the old 21-entry list."""
        self.assertTrue(strength("1234567")["common"])

    def test_a_common_password_inside_a_longer_string_still_counts(self):
        """Exact-match missed every password with anything appended."""
        self.assertLess(bits("password123"), 30)

    def test_capitalised_common_password_is_caught(self):
        self.assertLess(bits("Password"), 20)

    def test_leetspeak_common_password_is_caught(self):
        self.assertLess(bits("p4ssw0rd"), 30)


class PhraseTest(unittest.TestCase):
    def test_english_sentence_is_not_very_strong(self):
        r = strength("This is the test 1234567 is my password")
        self.assertNotIn(r["band"], ("Very strong",))

    def test_my_password_is_password(self):
        self.assertLess(bits("my password is password"), 45)

    def test_four_random_words_remain_respectable(self):
        """A real passphrase must not be punished for being words."""
        self.assertGreaterEqual(bits("correct horse battery staple"), 36)


class PersonalTokenTest(unittest.TestCase):
    """A name the attacker knows is worth almost nothing."""

    def test_user_token_collapses_the_score(self):
        plain = strength("Brannigan Kelsoe 1234")
        known = strength("Brannigan Kelsoe 1234",
                         user_tokens=("Brannigan", "Kelsoe"))
        self.assertLess(known["bits"], plain["bits"])
        # Assert the VERDICT, not a magic number. The shipped meter called a
        # real name plus 1234 "Strong" at 70 bits; anything in the weak half
        # is the collapse this test exists to pin. An exact figure would just
        # be pinning today's constants.
        self.assertIn(known["band"], ("Very weak", "Weak"))

    def test_user_tokens_are_case_insensitive(self):
        self.assertLess(bits("brannigan99", user_tokens=("Brannigan",)), 25)

    def test_absent_tokens_change_nothing(self):
        self.assertEqual(bits("x7#mQ!9vLp2@"),
                         bits("x7#mQ!9vLp2@", user_tokens=("Zarquon",)))


class NoFalseNegativeTest(unittest.TestCase):
    """The fix must not make the meter useless by condemning everything."""

    def test_random_mixed_string_stays_strong(self):
        self.assertIn(strength("x7#mQ!9vLp2@wR4$kZ8")["band"],
                      ("Strong", "Very strong"))

    def test_the_existing_long_mixed_case_still_passes(self):
        self.assertIn(strength("Tr0ub4dor&3xplore!Now")["band"],
                      ("Strong", "Very strong"))

    def test_longer_random_scores_higher_than_shorter_random(self):
        self.assertGreater(bits("x7#mQ!9vLp2@wR4$kZ8"), bits("x7#mQ!9v"))


class ContractTest(unittest.TestCase):
    def test_still_pure_and_deterministic(self):
        self.assertEqual(strength("Hello123!"), strength("Hello123!"))

    def test_empty_is_safe(self):
        self.assertEqual(strength("")["bits"], 0.0)

    def test_band_boundaries_unchanged(self):
        self.assertEqual(band_for(27.9), "Very weak")
        self.assertEqual(band_for(28), "Weak")
        self.assertEqual(band_for(60), "Strong")

    def test_tips_name_the_reason_when_a_pattern_is_found(self):
        tips = " ".join(strength("qwertyuiop")["tips"]).lower()
        self.assertIn("keyboard", tips)


if __name__ == "__main__":
    unittest.main()
