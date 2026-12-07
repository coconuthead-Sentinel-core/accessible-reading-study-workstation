"""GATE-22 V2 — "offline" documents were being written into cloud-synced
storage, and the feature never said so.

Decided 2026-12-05: personal material writes to %LOCALAPPDATA% and never
syncs. The test that matters most is the default direction — an unrecognised
kind must land in the private lane, because wrongly keeping a shareable file
local costs one copy-paste and wrongly uploading a private one cannot be
undone.
"""

import os
import unittest

from lyceum import doc_storage as st


LOCAL = r"C:\Users\x\AppData\Local"
ONEDRIVE_DESKTOP = r"C:\Users\x\OneDrive\Desktop"


class TestClassify(unittest.TestCase):
    def test_money_is_private(self):
        for kind in ("budget", "July budget", "bank statement",
                     "debt payoff", "expense sheet"):
            self.assertEqual(st.classify(kind), st.PRIVATE, kind)

    def test_health_and_sleep_are_private(self):
        for kind in ("sleep log", "medical summary", "medication list",
                     "symptom diary"):
            self.assertEqual(st.classify(kind), st.PRIVATE, kind)

    def test_reflection_is_private(self):
        for kind in ("journal", "daily reflection", "personal notes"):
            self.assertEqual(st.classify(kind), st.PRIVATE, kind)

    def test_things_written_to_be_sent_are_shareable(self):
        for kind in ("resume", "cover letter", "proposal", "readme",
                     "portfolio piece"):
            self.assertEqual(st.classify(kind), st.SHAREABLE, kind)

    def test_an_unknown_kind_defaults_to_private(self):
        # The important direction. An upload cannot be taken back.
        self.assertEqual(st.classify("something nobody listed"), st.PRIVATE)

    def test_an_empty_kind_defaults_to_private(self):
        self.assertEqual(st.classify(""), st.PRIVATE)
        self.assertEqual(st.classify(None), st.PRIVATE)

    def test_classification_ignores_case(self):
        self.assertEqual(st.classify("BUDGET"), st.PRIVATE)
        self.assertEqual(st.classify("Resume"), st.SHAREABLE)

    def test_shareable_wins_over_private_when_both_appear(self):
        # "cover letter about my budget" is going to someone else.
        self.assertEqual(st.classify("cover letter about my budget"),
                         st.SHAREABLE)


class TestTarget(unittest.TestCase):
    def test_a_private_document_goes_to_localappdata(self):
        t = st.target("budget", LOCAL, ONEDRIVE_DESKTOP)
        self.assertEqual(t.lane, st.PRIVATE)
        self.assertFalse(t.synced)
        self.assertIn("AppData", t.directory)
        self.assertNotIn("OneDrive", t.directory)

    def test_a_shareable_document_may_still_go_to_onedrive(self):
        t = st.target("resume", LOCAL, ONEDRIVE_DESKTOP)
        self.assertEqual(t.lane, st.SHAREABLE)
        self.assertTrue(t.synced)
        self.assertIn("OneDrive", t.directory)

    def test_the_owners_explicit_choice_beats_the_classifier(self):
        t = st.target("budget", LOCAL, ONEDRIVE_DESKTOP,
                      force_lane=st.SHAREABLE)
        self.assertTrue(t.synced)

    def test_the_owner_can_force_a_resume_to_stay_local(self):
        t = st.target("resume", LOCAL, ONEDRIVE_DESKTOP,
                      force_lane=st.PRIVATE)
        self.assertFalse(t.synced)

    def test_a_junk_force_value_falls_back_to_the_classifier(self):
        t = st.target("budget", LOCAL, ONEDRIVE_DESKTOP, force_lane="sideways")
        self.assertEqual(t.lane, st.PRIVATE)

    def test_the_path_joins_under_the_chosen_directory(self):
        t = st.target("budget", LOCAL, ONEDRIVE_DESKTOP)
        p = t.path("july.xlsx")
        self.assertTrue(p.endswith("july.xlsx"))
        self.assertEqual(os.path.dirname(p), t.directory)


class TestSentence(unittest.TestCase):
    def test_a_private_save_states_that_nothing_was_uploaded(self):
        # The rule this module really encodes: a feature that makes a storage
        # choice for the user must SAY which choice it made.
        s = st.target("budget", LOCAL, ONEDRIVE_DESKTOP).sentence("july.xlsx")
        self.assertIn("not synced", s)
        self.assertIn("not uploaded", s)

    def test_a_synced_save_says_it_syncs_to_the_cloud(self):
        s = st.target("resume", LOCAL, ONEDRIVE_DESKTOP).sentence("cv.docx")
        self.assertIn("syncs to the cloud", s)

    def test_the_sentence_always_carries_the_full_path(self):
        for kind in ("budget", "resume"):
            t = st.target(kind, LOCAL, ONEDRIVE_DESKTOP)
            s = t.sentence("file.docx")
            self.assertIn(t.path("file.docx"), s)

    def test_the_sentence_works_without_a_filename(self):
        t = st.target("budget", LOCAL, ONEDRIVE_DESKTOP)
        self.assertIn(t.directory, t.sentence())


class TestDirectories(unittest.TestCase):
    def test_the_private_directory_is_namespaced_to_the_app(self):
        d = st.private_dir(LOCAL)
        self.assertIn("SentinelForge", d)
        self.assertTrue(d.endswith("Documents"))

    def test_the_shareable_directory_keeps_its_historical_name(self):
        # Existing files are NOT moved. Changing this name would orphan the
        # three documents already there.
        self.assertTrue(
            st.shareable_dir(ONEDRIVE_DESKTOP).endswith("Sentinel Documents"))


if __name__ == "__main__":
    unittest.main()
