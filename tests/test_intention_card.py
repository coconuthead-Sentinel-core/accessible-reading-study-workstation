"""Headless tests for the Intention card (lyceum.intention_card). No GUI."""
import unittest
from datetime import datetime

from lyceum.ideas import schedule_button
from lyceum.intention_card import (
    CALENDAR_LABEL, DEFAULT_TIME, FORM_NOTE, PAST_NOTICE, TIME_LABEL,
    WINDOW_NAME,
    card_sentence, planner_day, reminder_notice, starting_what,
    warehouse_fields, week_start,
)
from lyceum.session_front import loaded_primary_task


class IntentionCardTest(unittest.TestCase):
    def test_preview_and_planner_are_one_sentence(self):
        sentence, hhmm = card_sentence(
            "create the packet", "2026-12-14", "09:00", "Chat GPT", "home")
        self.assertEqual(hhmm, "09:00")
        self.assertEqual(
            sentence,
            "I will create the packet, with Chat GPT, at home, "
            "on 2026-12-14 at 09:00.")
        preview = f"“{sentence}”"
        self.assertIn(sentence, preview)
        self.assertIn("09:00", sentence)

    def test_one_clock_style(self):
        from_12h, _ = card_sentence("read", "2026-12-16", "2:30 PM")
        from_24h, hhmm = card_sentence("read", "2026-12-16", "14:30")
        self.assertEqual(from_12h, from_24h)
        self.assertEqual(hhmm, "14:30")
        self.assertNotIn("PM", from_24h)
        self.assertEqual(DEFAULT_TIME, "09:00")
        self.assertEqual(TIME_LABEL, "Time (09:00)")
        self.assertNotIn("PM", TIME_LABEL)

    def test_a_past_time_says_no_reminder(self):
        late = datetime(2026, 12, 14, 20, 33)
        self.assertEqual(
            reminder_notice("2026-12-14", "09:00", late), PAST_NOTICE)
        early = datetime(2026, 12, 14, 8, 0)
        self.assertEqual(reminder_notice("2026-12-14", "09:00", early), "")

    def test_the_form_starts_from_the_saved_task(self):
        self.assertEqual(
            starting_what("  Show the march count  "),
            "Show the march count")
        self.assertEqual(starting_what(""), "")
        self.assertEqual(WINDOW_NAME, "Intention")
        self.assertNotIn("New appointment", WINDOW_NAME)
        self.assertEqual(CALENDAR_LABEL, "Calendar appointment")
        self.assertNotIn("likely", FORM_NOTE.lower())

    def test_the_warehouse_lists_the_saved_sentence_and_its_day(self):
        sentence, _ = card_sentence("read the plan", "2026-12-16", "09:00")
        text, day, status = warehouse_fields(sentence, "2026-12-16")
        self.assertEqual(text, sentence)
        self.assertEqual(day, "2026-12-16")
        self.assertEqual(status, "scheduled")
        self.assertEqual(schedule_button(status, day), "Scheduled 2026-12-16")

    def test_a_later_day_and_next_week_keep_their_own_columns(self):
        self.assertEqual(planner_day("2026-12-16"), "2026-12-16")
        self.assertEqual(week_start("2026-12-14"), week_start("2026-12-16"))
        self.assertEqual(week_start("2026-12-16"), "2026-12-14")
        self.assertEqual(week_start("2026-12-21"), "2026-12-21")
        self.assertNotEqual(week_start("2026-12-16"), week_start("2026-12-21"))


class IntentionPrimaryTest(unittest.TestCase):
    """The What box starts as this sitting's saved primary task.

    The dialog builds it with starting_what(loaded_primary_task(state));
    no GUI.
    """

    def test_what_box_starts_as_saved_primary_task(self):
        state = {"session_primary_task": "  QA test one screen at a time  "}
        self.assertEqual(
            starting_what(loaded_primary_task(state)),
            "QA test one screen at a time")

    def test_what_box_falls_back_to_next_session_task(self):
        state = {"next_session_primary_task": "Plan tomorrow"}
        self.assertEqual(
            starting_what(loaded_primary_task(state)), "Plan tomorrow")

    def test_what_box_is_empty_when_no_task_is_saved(self):
        self.assertEqual(starting_what(loaded_primary_task({})), "")
        self.assertEqual(starting_what(loaded_primary_task(None)), "")
