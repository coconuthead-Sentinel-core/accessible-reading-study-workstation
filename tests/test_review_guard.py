"""GATE-20 H2 / H3 — the app manufactured the blank reviews, and browsing
the archive rewrote it.

The severity order of these tests matches the severity order of the rules.
`test_a_failed_load_is_never_written_back` is the only test on this board
guarding a path to silent loss of the owner's own writing.
"""

import unittest

from lyceum import review_guard as rg


REAL = rg.Snapshot(did_right="Finished the QA walk",
                   do_differently="Start earlier",
                   rating=4, row_exists=True, load_ok=True)
FRESH = rg.Snapshot(row_exists=False, load_ok=True)
FAILED = rg.Snapshot(row_exists=True, load_ok=False)


class TestLoadFailure(unittest.TestCase):
    def test_a_failed_load_is_never_written_back(self):
        # _review_load() returned ("", "", 0) on ANY exception. Blank boxes
        # plus an unconditional upsert equals losing a real reflection.
        d = rg.decide(FAILED, "", "", 0)
        self.assertFalse(d.write)
        self.assertEqual(d.reason, rg.SKIP_LOAD_FAILED)

    def test_an_explicit_save_does_not_override_a_failed_load(self):
        # Pressing Save does not authorise overwriting a reflection with
        # blanks the app invented.
        d = rg.decide(FAILED, "", "", 0, explicit=True)
        self.assertFalse(d.write)
        self.assertEqual(d.reason, rg.SKIP_LOAD_FAILED)

    def test_a_failed_load_refuses_even_when_the_user_typed_something(self):
        d = rg.decide(FAILED, "new text", "", 0, explicit=True)
        self.assertFalse(d.write)

    def test_the_refusal_explains_itself_on_screen(self):
        d = rg.decide(FAILED, "", "", 0)
        self.assertIsNotNone(d.message)
        self.assertIn("could not be read", d.message)

    def test_the_refusal_says_nothing_was_changed(self):
        # Law 3: a decline the user cannot see is a defect. The owner must
        # know his entry is intact.
        d = rg.decide(FAILED, "", "", 0)
        self.assertIn("Nothing was changed", d.message)


class TestBlankRows(unittest.TestCase):
    def test_opening_the_room_does_not_file_a_blank_review(self):
        # 16 of 23 live rows were this. Row 23's created_at was the second
        # the window opened; he had typed nothing.
        d = rg.decide(FRESH, "", "", 0)
        self.assertFalse(d.write)
        self.assertEqual(d.reason, rg.SKIP_EMPTY_NO_ROW)

    def test_a_rating_alone_is_still_blank(self):
        # A star with no words is what an accidental menu click leaves.
        d = rg.decide(FRESH, "", "", 4)
        self.assertFalse(d.write)

    def test_one_typed_line_is_enough_to_write(self):
        d = rg.decide(FRESH, "Did the walk", "", 0)
        self.assertTrue(d.write)

    def test_text_in_the_second_box_alone_is_enough(self):
        d = rg.decide(FRESH, "", "Start earlier", 0)
        self.assertTrue(d.write)

    def test_whitespace_is_not_content(self):
        d = rg.decide(FRESH, "   \n  ", "\t", 0)
        self.assertFalse(d.write)

    def test_clearing_an_existing_row_IS_allowed(self):
        # Deliberate: the red Delete clears today's draft, and committing
        # that blank must still work. The guard stops rows being CREATED
        # from nothing, not the owner emptying one he wrote.
        d = rg.decide(REAL, "", "", 0, explicit=True)
        self.assertTrue(d.write)


class TestNavigationIsReadOnly(unittest.TestCase):
    def test_clicking_a_date_does_not_rewrite_it(self):
        # Six rows carried an updated_at from the three minutes he spent
        # clicking the list. A July reflection claimed a December edit.
        d = rg.decide(REAL, REAL.did_right, REAL.do_differently, REAL.rating)
        self.assertFalse(d.write)
        self.assertEqual(d.reason, rg.SKIP_UNCHANGED)

    def test_whitespace_round_tripping_does_not_count_as_an_edit(self):
        # Tk's Text widget hands back a trailing newline. Without this the
        # "unchanged" test would never fire and the defect would survive.
        d = rg.decide(REAL, REAL.did_right + "\n",
                      REAL.do_differently + "  ", REAL.rating)
        self.assertFalse(d.write)

    def test_a_real_edit_is_written(self):
        d = rg.decide(REAL, "Finished the QA walk and the batch",
                      REAL.do_differently, REAL.rating)
        self.assertTrue(d.write)

    def test_changing_only_the_rating_is_a_real_edit(self):
        d = rg.decide(REAL, REAL.did_right, REAL.do_differently, 5)
        self.assertTrue(d.write)

    def test_an_explicit_save_writes_even_when_unchanged(self):
        # Pressing Save and being told nothing happened is its own defect.
        d = rg.decide(REAL, REAL.did_right, REAL.do_differently,
                      REAL.rating, explicit=True)
        self.assertTrue(d.write)


class TestMessages(unittest.TestCase):
    def test_the_save_confirmation_names_the_day(self):
        self.assertIn("2026-12-07",
                      rg.saved_message("2026-12-07", is_today=True))

    def test_a_past_day_is_not_called_today(self):
        msg = rg.saved_message("2026-07-20", is_today=False)
        self.assertNotIn("today", msg.lower())

    def test_the_empty_case_tells_the_owner_what_to_do(self):
        msg = rg.nothing_to_save_message(rg.SKIP_EMPTY_NO_ROW)
        self.assertIn("Type a line", msg)

    def test_the_unchanged_case_says_already_saved_not_failed(self):
        msg = rg.nothing_to_save_message(rg.SKIP_UNCHANGED)
        self.assertIn("Already saved", msg)


class TestIsBlank(unittest.TestCase):
    def test_blank_is_about_words_not_ratings(self):
        self.assertTrue(rg.is_blank("", "", 5))
        self.assertFalse(rg.is_blank("x", "", 0))
        self.assertFalse(rg.is_blank("", "x", 0))


if __name__ == "__main__":
    unittest.main()
