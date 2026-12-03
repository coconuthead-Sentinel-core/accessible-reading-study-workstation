"""QA-06: the Topics hierarchy rules.

Pure kernel, no display, no database. The owner described the list as
"the main topic and a subtopic"; the table had no parent and every row
was a sibling. He ruled on 2026-12-03 that topics nest one level.

These tests exist because the display rules are where a hierarchy goes
wrong in ways a user cannot diagnose: a row that does not appear, a list
that hangs, an indent that lies about containment.
"""
import unittest

from lyceum.topic_tree import (MAX_DEPTH, eligible_parents, indent_label,
                               order_for_display, would_orphan_children)


class OrderForDisplayTest(unittest.TestCase):

    def test_flat_list_is_alphabetical_and_all_top_level(self):
        rows = [(1, "Zebra", 0, None), (2, "apple", 3, None),
                (3, "Mango", 1, None)]
        got = order_for_display(rows)
        self.assertEqual([(t, d) for _i, t, _c, d in got],
                         [("apple", 0), ("Mango", 0), ("Zebra", 0)])

    def test_a_child_follows_its_parent_and_is_indented(self):
        rows = [(1, "Finance", 0, None), (2, "Budget", 2, 1),
                (3, "Health", 1, None)]
        got = order_for_display(rows)
        self.assertEqual([(t, d) for _i, t, _c, d in got],
                         [("Finance", 0), ("Budget", 1), ("Health", 0)])

    def test_children_are_alphabetical_within_their_parent(self):
        rows = [(1, "Finance", 0, None), (2, "Taxes", 0, 1),
                (3, "Budget", 0, 1), (4, "Rent", 0, 1)]
        got = order_for_display(rows)
        self.assertEqual([t for _i, t, _c, _d in got],
                         ["Finance", "Budget", "Rent", "Taxes"])

    def test_entry_counts_survive_the_walk(self):
        rows = [(1, "Finance", 7, None), (2, "Budget", 3, 1)]
        got = order_for_display(rows)
        self.assertEqual([(t, c) for _i, t, c, _d in got],
                         [("Finance", 7), ("Budget", 3)])

    def test_every_row_given_is_a_row_returned(self):
        """The invariant that matters most.

        A hierarchy bug that DROPS a topic is the expensive kind: he
        cannot see it to fix it, and he has no reason to suspect the
        list rather than his own memory.
        """
        rows = [(1, "A", 0, None), (2, "B", 0, 1), (3, "C", 0, 99),
                (4, "D", 0, 4), (5, "E", 0, 6), (6, "F", 0, 5)]
        got = order_for_display(rows)
        self.assertEqual(len(got), len(rows))
        self.assertEqual({i for i, _t, _c, _d in got},
                         {r[0] for r in rows})


class HierarchyEdgeCaseTest(unittest.TestCase):

    def test_orphan_is_shown_at_top_level_not_hidden(self):
        """parent_id pointing at a topic that is gone.

        ON DELETE SET NULL should prevent this, so if it happens
        something else is already wrong -- and the list must not be the
        thing that conceals it.
        """
        rows = [(1, "Stray", 2, 404)]
        self.assertEqual(order_for_display(rows), [(1, "Stray", 2, 0)])

    def test_self_parent_is_treated_as_top_level(self):
        rows = [(1, "Loop", 0, 1)]
        self.assertEqual(order_for_display(rows), [(1, "Loop", 0, 0)])

    def test_two_row_cycle_does_not_hang_and_loses_nothing(self):
        rows = [(1, "A", 0, 2), (2, "B", 0, 1)]
        got = order_for_display(rows)
        self.assertEqual(len(got), 2)
        self.assertEqual({i for i, _t, _c, _d in got}, {1, 2})

    def test_grandchild_is_clamped_not_dropped(self):
        rows = [(1, "Top", 0, None), (2, "Mid", 0, 1), (3, "Deep", 0, 2)]
        got = order_for_display(rows)
        self.assertEqual(len(got), 3)
        self.assertLessEqual(max(d for _i, _t, _c, d in got), MAX_DEPTH)

    def test_titles_are_whitespace_normalised(self):
        rows = [(1, "  Two   words \n", 0, None)]
        self.assertEqual(order_for_display(rows)[0][1], "Two words")

    def test_empty_input_is_an_empty_list_not_an_error(self):
        self.assertEqual(order_for_display([]), [])


class IndentLabelTest(unittest.TestCase):

    def test_a_child_carries_a_text_marker_not_only_indentation(self):
        """Indentation alone conveys structure by position.

        That is the same mistake as conveying state by colour alone
        (QA-22): it does not survive a screen reader, and it does not
        survive a pane narrow enough to lose the leading spaces. The `└`
        is readable text.
        """
        self.assertIn("└", indent_label("Budget", 2, 1))
        self.assertNotIn("└", indent_label("Finance", 2, 0))

    def test_both_levels_show_the_entry_count(self):
        self.assertIn("(4)", indent_label("Finance", 4, 0))
        self.assertIn("(4)", indent_label("Budget", 4, 1))


class EligibleParentsTest(unittest.TestCase):

    def test_a_topic_cannot_be_its_own_parent(self):
        rows = [(1, "A", 0, None), (2, "B", 0, None)]
        self.assertEqual([i for i, _t in eligible_parents(rows, 1)], [2])

    def test_a_topic_that_is_already_a_child_is_not_offered(self):
        """One level deep, so a child cannot also be a parent.

        Offering it would let the user ask for something the display
        then quietly clamps -- a choice the app does not honour is worse
        than a choice it does not offer.
        """
        rows = [(1, "Top", 0, None), (2, "Child", 0, 1), (3, "Other", 0, None)]
        self.assertEqual([t for _i, t in eligible_parents(rows, 3)], ["Top"])

    def test_sorted_alphabetically_case_insensitively(self):
        rows = [(1, "zeta", 0, None), (2, "Alpha", 0, None),
                (3, "me", 0, None)]
        self.assertEqual([t for _i, t in eligible_parents(rows, 3)],
                         ["Alpha", "zeta"])


class WouldOrphanChildrenTest(unittest.TestCase):

    def test_children_are_named_so_a_delete_can_speak(self):
        rows = [(1, "Finance", 0, None), (2, "Budget", 0, 1),
                (3, "Rent", 0, 1), (4, "Health", 0, None)]
        self.assertEqual([t for _i, t in would_orphan_children(rows, 1)],
                         ["Budget", "Rent"])

    def test_no_children_is_an_empty_list(self):
        rows = [(1, "Finance", 0, None)]
        self.assertEqual(would_orphan_children(rows, 1), [])

    def test_a_self_parent_is_not_its_own_child(self):
        rows = [(1, "Loop", 0, 1)]
        self.assertEqual(would_orphan_children(rows, 1), [])


if __name__ == "__main__":
    unittest.main()
