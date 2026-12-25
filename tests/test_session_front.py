"""Headless tests for Begin Session and the matrix counts. No GUI."""
import unittest

from lyceum.session_front import (
    LIBRARY_BAR_ORDER, LIBRARY_TOOLS, NAV_DOOR_ORDER, NAV_TAB_LABELS,
    PLANNING_NEXT, SESSION_END_BUTTON_ATTRS, STUDY_BAR_ORDER, STUDY_DARK_TABS,
    WINDOW_CTRL_WIDTH, WINDOW_END_LABEL, WINDOW_MIN_LABEL, do_now_count_label,
    ensure_session_started, front_do_now, is_writable_mic_target,
    leftover_line, loaded_primary_task, matrix_ticker, opening_task,
    treasury_is_peer,
)


class SessionFrontTest(unittest.TestCase):
    def test_the_saved_task_is_first_and_not_copied(self):
        body = ("[ ] Continue filling out the remaining work\n"
                "[ ] Continue filling out the remaining work\n"
                "• older dashboard line\n")
        out = front_do_now(body, "Show the march count")
        self.assertTrue(out.startswith("[ ] Show the march count"))
        self.assertEqual(out.count("Show the march count"), 1)
        self.assertEqual(out.count("remaining work"), 1)
        self.assertIn("older dashboard line", out)
        self.assertLess(out.index("Show the march count"),
                        out.index("remaining work"))

    def test_notes_are_not_a_part_of_this_box(self):
        notes = "session notes that belong in the other box"
        out = front_do_now("[ ] older\n", "the one focus")
        self.assertNotIn(notes, out)
        self.assertNotIn("session notes", out)

    def test_an_empty_task_leaves_the_box_unchanged(self):
        body = "[ ] already there\n"
        self.assertEqual(front_do_now(body, "  "), body.rstrip("\n"))

    def test_each_matrix_number_says_what_it_counts(self):
        line = matrix_ticker(0, 0, 26, False)
        self.assertIn("Finished this block: 0", line)
        self.assertIn("Finished today: 0", line)
        self.assertIn("Most finished in one day: 26", line)
        self.assertIn("Not running", line)
        self.assertIn("Planning is next", PLANNING_NEXT)
        self.assertIn("Ideas", PLANNING_NEXT)
        self.assertEqual(opening_task("Show the march count"),
                         "Show the march count")
        self.assertEqual(opening_task("  "), "Name one task for this sitting.")
        self.assertIn("not today's task", leftover_line(0, 16))
        self.assertEqual(leftover_line(0, 0), "")
        self.assertEqual(do_now_count_label(16), "16 lines")
        self.assertEqual(do_now_count_label(1), "1 line")
        self.assertFalse(treasury_is_peer(False))
        self.assertTrue(treasury_is_peer(True))

    def test_loaded_primary_task_prefers_edited_session_task_then_next(self):
        self.assertEqual(loaded_primary_task(None), "")
        self.assertEqual(
            loaded_primary_task({
                "session_primary_task": "Edited today",
                "next_session_primary_task": "Old next task",
            }),
            "Edited today",
        )
        self.assertEqual(
            loaded_primary_task({
                "session_primary_task": "   ",
                "next_session_primary_task": "Handoff task",
            }),
            "Handoff task",
        )

    def test_is_writable_mic_target_rejects_disabled_and_readonly(self):
        self.assertTrue(is_writable_mic_target("normal"))
        self.assertTrue(is_writable_mic_target("active"))
        self.assertTrue(is_writable_mic_target(""))
        self.assertFalse(is_writable_mic_target("disabled"))
        self.assertFalse(is_writable_mic_target("DISABLED"))
        self.assertFalse(is_writable_mic_target("readonly"))

    def test_nav_door_order_follows_turn_sequence(self):
        self.assertEqual(
            NAV_DOOR_ORDER,
            ("ai_chat", "start", "wheel", "goals", "planning",
             "treasury", "track", "study"),
        )
        self.assertEqual(
            NAV_TAB_LABELS,
            ("🤖 AI Chat", "Check-In", "🏰 City Gates", "🎯 Goals", "📋 Plan",
             "💰 Treasury", "📊 Track", "📓 Study"),
        )
        self.assertEqual(STUDY_BAR_ORDER[0], "🤖 AI Chat")
        self.assertEqual(STUDY_BAR_ORDER[1], "📝 Study Notes")
        self.assertNotIn("📂 Open", STUDY_BAR_ORDER)
        self.assertEqual(
            STUDY_BAR_ORDER[-3:],
            ("📚 Library", "🧠 Review", "🗒 Prompts"),
        )
        self.assertEqual(WINDOW_END_LABEL, "⏹ End")
        self.assertEqual(WINDOW_MIN_LABEL, "— Minimize")
        self.assertEqual(WINDOW_CTRL_WIDTH, 9)
        self.assertEqual(
            SESSION_END_BUTTON_ATTRS,
            (
                ("_session_end_button", 3),
                ("_study_session_end_btn", 0),
                ("_library_session_end_btn", 0),
            ),
        )

    def test_library_bar_order_mirrors_study_tabs_then_colored_tools(self):
        self.assertEqual(len(STUDY_DARK_TABS), 7)
        self.assertEqual(STUDY_DARK_TABS[0], ("ai_chat", "🤖 AI Chat"))
        self.assertEqual(STUDY_DARK_TABS[-1], ("grid", "🗂 Card Grid"))
        self.assertEqual(
            tuple(label for _, label in STUDY_DARK_TABS),
            STUDY_BAR_ORDER[:7],
        )
        self.assertEqual(
            LIBRARY_TOOLS,
            (
                ("harvest", "🧠 Harvest terms"),
                ("ambience", "🌧 Ambience"),
            ),
        )
        self.assertNotIn("➕ Add files…", LIBRARY_BAR_ORDER)
        self.assertEqual(LIBRARY_BAR_ORDER[:7], STUDY_BAR_ORDER[:7])
        self.assertEqual(
            LIBRARY_BAR_ORDER[7:],
            ("🧠 Harvest terms", "🌧 Ambience"),
        )

    def test_ensure_session_started_auto_opens_on_task_or_notes(self):
        # Blank draft does not open a session.
        empty = ensure_session_started({}, "2026-12-18T12:00:00", "2026-12-18", "", "")
        self.assertNotIn("session_start_iso", empty)

        # Writing a primary task auto-opens a fresh session and drops old end_iso.
        opened = ensure_session_started(
            {"session_start_iso": "2026-12-17T08:00:00",
             "session_end_iso": "2026-12-17T09:00:00"},
            "2026-12-18T12:00:00", "2026-12-18", "Walk City Gates", "",
        )
        self.assertEqual(opened["session_start_iso"], "2026-12-18T12:00:00")
        self.assertNotIn("session_end_iso", opened)
        self.assertEqual(opened["session_primary_task"], "Walk City Gates")

        # Subsequent edits preserve the original open session_start_iso.
        edited = ensure_session_started(
            opened, "2026-12-18T12:15:00", "2026-12-18", "Walk City Gates", "Added note",
        )
        self.assertEqual(edited["session_start_iso"], "2026-12-18T12:00:00")
        self.assertEqual(edited["session_notes"], "Added note")

    def test_front_do_now_removes_corrupted_repeated_primary_lines(self):
        primary = "QA test Sentinel one screen at a time"
        body = (
            f"[ ] {primary} {primary}\n"
            f"• {primary} — repeated tail\n"
            f"[ ] {primary}{primary}\n"
            "[ ] Pay rent on Friday\n"
            "  (🎯 💼 Career — 2026-12-22 00:30)\n"
        )
        out = front_do_now(body, primary)
        self.assertEqual(
            out,
            f"[ ] {primary}\n"
            "[ ] Pay rent on Friday\n"
            "  (🎯 💼 Career — 2026-12-22 00:30)",
        )

    def test_front_do_now_is_idempotent_across_repeated_opens(self):
        primary = "Pay rent and verify insurance"
        body = (
            f"[ ] {primary} — extra copy\n"
            "[ ] Call doctor office\n"
            "[ ] Call doctor office\n"
        )
        once = front_do_now(body, primary)
        twice = front_do_now(once, primary)
        thrice = front_do_now(twice, primary)
        self.assertEqual(once, twice)
        self.assertEqual(twice, thrice)
        self.assertEqual(once.count(primary), 1)
        self.assertEqual(once.count("Call doctor office"), 1)

    def test_front_do_now_preserves_shorter_tasks_word_boundaries_and_checked_history(self):
        # Shorter distinct task whose text is a substring of primary stays untouched.
        out_short = front_do_now("[ ] march\n[ ] count\n", "Show the march count")
        self.assertIn("[ ] march", out_short)
        self.assertIn("[ ] count", out_short)

        # Short primary must never drop unrelated words sharing substring letters.
        out_boundary = front_do_now(
            "[ ] Bread from the store\n[ ] Ready my resume\n[ ] Read — Read\n",
            "Read",
        )
        self.assertEqual(
            out_boundary,
            "[ ] Read\n[ ] Bread from the store\n[ ] Ready my resume",
        )

        # Checked-off [x] / [X] history lines stay untouched (archive-never-delete law).
        out_hist = front_do_now(
            "[x] Pay rent\n[X] Pay rent Pay rent\n[ ] Pay rent\n",
            "Pay rent",
        )
        self.assertEqual(
            out_hist,
            "[ ] Pay rent\n[x] Pay rent\n[X] Pay rent Pay rent",
        )
