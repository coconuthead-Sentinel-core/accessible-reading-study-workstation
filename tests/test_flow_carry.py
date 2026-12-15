"""Headless tests for the flow-carry kernel (lyceum.flow_carry).

Blueprint §12 Phase B: a saved goal's next action travels into the
Do-Now quadrant. Pure logic, no GUI, no DB.
"""
import unittest

from lyceum.flow_carry import (next_action, planner_task_title,
                               is_duplicate_task, count_do_items,
                               session_briefing, session_needs_handoff,
                               ended_handoff_text, last_session_display)


class SessionHandoffTest(unittest.TestCase):
    def test_launch_and_unsent_setup_have_no_session_to_end(self):
        for state in (None, {}, {"session_primary_task": "Draft task"}):
            with self.subTest(state=state):
                self.assertFalse(session_needs_handoff(state))

    def test_a_started_session_needs_a_handoff_after_restart(self):
        state = {"session_start_iso": "2026-12-09T22:00:00"}
        self.assertTrue(session_needs_handoff(state))

    def test_completed_session_hides_end(self):
        state = {"session_start_iso": "2026-12-09T22:00:00",
                 "session_end_iso": "2026-12-09T22:25:00"}
        self.assertFalse(session_needs_handoff(state))

    def test_equal_times_are_a_finished_session(self):
        state = {"session_start_iso": "2026-12-09T22:00:00",
                 "session_end_iso": "2026-12-09T22:00:00"}
        self.assertFalse(session_needs_handoff(state))

    def test_a_previous_finish_in_a_legacy_record_leaves_the_new_session_open(self):
        state = {"session_start_iso": "2026-12-10T04:30:00",
                 "session_end_iso": "2026-12-09T22:25:00"}
        self.assertTrue(session_needs_handoff(state))

    def test_invalid_or_incomparable_times_do_not_expose_end(self):
        for start, end in (("unknown", None), (17, None),
                           ("2026-12-09T22:00:00", "unknown"),
                           ("2026-12-09T22:00:00", "2026-12-09T22:25:00+00:00")):
            with self.subTest(start=start, end=end):
                state = {"session_start_iso": start, "session_end_iso": end}
                self.assertFalse(session_needs_handoff(state))


class NextActionTest(unittest.TestCase):
    def test_first_plan_line_wins(self):
        text, used = next_action("Refill ADHD meds",
                                 "Call the pharmacy\nThen drive over")
        self.assertEqual(text, "Call the pharmacy")
        self.assertTrue(used)

    def test_bullets_and_blanks_stripped(self):
        text, used = next_action("Goal",
                                 "\n  \n• - [ ] Open the savings account\n")
        self.assertEqual(text, "Open the savings account")
        self.assertTrue(used)

    def test_title_stands_in_without_a_plan(self):
        text, used = next_action("Walk 20 minutes daily", "")
        self.assertEqual(text, "Walk 20 minutes daily")
        self.assertFalse(used)

    def test_whitespace_plan_falls_back_to_title(self):
        text, used = next_action("  Budget the week  ", "   \n  \n")
        self.assertEqual(text, "Budget the week")
        self.assertFalse(used)

    def test_both_blank_declines(self):
        self.assertEqual(next_action("", ""), ("", False))
        self.assertEqual(next_action(None, None), ("", False))


class PlannerTaskTitleTest(unittest.TestCase):
    def test_step_carries_goal_context(self):
        self.assertEqual(
            planner_task_title("Call the pharmacy", "Refill meds", True),
            "🎯 Refill meds: Call the pharmacy")

    def test_title_only_when_no_step(self):
        self.assertEqual(
            planner_task_title("Walk 20 minutes daily",
                               "Walk 20 minutes daily", False),
            "🎯 Walk 20 minutes daily")

    def test_blank_carry_declines(self):
        self.assertEqual(planner_task_title("", "Goal", False), "")
        self.assertEqual(planner_task_title(None, None, True), "")


class IsDuplicateTaskTest(unittest.TestCase):
    def test_exact_match_is_duplicate(self):
        self.assertTrue(is_duplicate_task(
            ["🎯 Refill meds: Call the pharmacy"],
            "🎯 Refill meds: Call the pharmacy"))

    def test_case_and_spacing_insensitive(self):
        self.assertTrue(is_duplicate_task(
            ["🎯  refill MEDS:   call the pharmacy"],
            "🎯 Refill meds: Call the pharmacy"))

    def test_fresh_task_is_not_duplicate(self):
        self.assertFalse(is_duplicate_task(
            ["🎯 Other goal: other step"], "🎯 New: thing"))

    def test_empty_candidate_counts_as_duplicate(self):
        self.assertTrue(is_duplicate_task([], ""))
        self.assertTrue(is_duplicate_task(["x"], "   "))

    def test_empty_day_accepts_anything_real(self):
        self.assertFalse(is_duplicate_task([], "🎯 First of the day"))


class CountDoItemsTest(unittest.TestCase):
    def test_bullets_counted_sources_ignored(self):
        body = ("• Call the pharmacy\n  (🎯 Refill · 💰 — 2026-07-27)\n"
                "• Walk 20 minutes\n  (2026-07-27)\n")
        self.assertEqual(count_do_items(body), 2)

    def test_unchecked_boxes_counted_checked_not(self):
        self.assertEqual(count_do_items("[ ] open one\n[x] done one\n"), 1)

    def test_empty_body_is_zero(self):
        self.assertEqual(count_do_items(""), 0)
        self.assertEqual(count_do_items(None), 0)


class SessionBriefingTest(unittest.TestCase):
    def test_empty_plan_points_to_the_task_field_and_goals(self):
        out = session_briefing([], 0)
        self.assertIn("empty", out)
        self.assertIn("primary task", out)
        self.assertIn("Goals", out)

    def test_lists_tasks_with_marks_and_counts(self):
        out = session_briefing([("🎯 A: step", 0), ("🎯 B", 1)], 3)
        self.assertIn("1 open task (of 2)", out)
        self.assertIn("▫ 🎯 A: step", out)
        self.assertIn("✔ 🎯 B", out)
        self.assertIn("Do Now holds 3 items", out)
        self.assertIn("Begin", out)

    def test_caps_at_six_and_says_so(self):
        tasks = [(f"t{i}", 0) for i in range(9)]
        out = session_briefing(tasks, 0)
        self.assertIn("… and 3 more", out)
        self.assertNotIn("t7", out)

    def test_blank_titles_skipped(self):
        out = session_briefing([("", 0), ("  ", 1), ("real", 0)], 0)
        self.assertIn("1 open task:", out)
        self.assertIn("▫ real", out)


class HandoffTextTest(unittest.TestCase):
    def test_completed_work_leads_over_older_notes(self):
        text = ended_handoff_text({
            "session_notes": "dashboard and make sure that it is fully tested.",
            "tasks_completed": "Opened the first screen and wrote down what failed.",
            "next_session_primary_task": "Check the scoreboard.",
            "blockers": "none",
        })
        self.assertIn("Opened the first screen", text)
        self.assertNotIn("dashboard and make sure", text.split("Next task:")[0])

    def test_saved_handoff_stays_while_new_notes_are_typed(self):
        saved = "Last session: older work.\nNext task: older task.\nBlocker: none"
        shown = last_session_display({
            "handoff_message": saved,
            "session_notes": "brand new notes",
            "session_primary_task": "brand new task",
        })
        self.assertEqual(shown, saved)
        self.assertNotIn("brand new", shown)


if __name__ == "__main__":
    unittest.main()
