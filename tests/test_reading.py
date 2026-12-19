"""Unit tests for the pure read-aloud span computation (lyceum.reading),
extracted from the CC-58 _ftb_read_toggle engine. This is the piece where the
'stops after one chunk' bugs historically lived, so it gets explicit coverage."""
import unittest

from lyceum.reading import piper_utterances, read_spans


def _texts(text, unit):
    return [text[s:e] for s, e in read_spans(text, unit)]


class ReadSpansTest(unittest.TestCase):
    def test_words(self):
        self.assertEqual(_texts("hello  world\tthere", "Word"),
                         ["hello", "world", "there"])

    def test_sentences(self):
        text = "First sentence. Second one! Third?"
        self.assertEqual(_texts(text, "Sentence"),
                         ["First sentence.", "Second one!", "Third?"])

    def test_sentence_with_quote(self):
        text = 'He said "stop." Then left.'
        out = _texts(text, "Sentence")
        self.assertEqual(len(out), 2)
        self.assertTrue(out[0].endswith('."'))

    def test_paragraphs(self):
        text = "Para one line.\nstill para one.\n\nPara two."
        out = read_spans(text, "Paragraph")
        self.assertEqual(len(out), 2)        # blank line splits paragraphs

    def test_multiple_sentences_not_truncated(self):
        # regression guard: every sentence is returned, not just the first
        text = "A. B. C. D. E."
        self.assertEqual(len(read_spans(text, "Sentence")), 5)

    def test_empty_and_whitespace(self):
        self.assertEqual(read_spans("", "Word"), [])
        self.assertEqual(read_spans("   \n  ", "Sentence"), [])


class PiperUtterancesTest(unittest.TestCase):
    """Q32 (2026-12-18): split large paragraphs and bullet blocks into short
    Piper-safe utterances so VITS never collapses into 'running water'."""

    def test_splits_paragraph_into_individual_sentences(self):
        para = (
            "First sentence about Sentinel. "
            "Second sentence keeps a calm pace! "
            "Third question?"
        )
        self.assertEqual(
            piper_utterances(para),
            [
                "First sentence about Sentinel.",
                "Second sentence keeps a calm pace!",
                "Third question?",
            ],
        )

    def test_splits_multiline_bullets_and_skips_symbol_only_lines(self):
        block = "---\nLine one without period\nLine two. Line three.\n   \n..."
        self.assertEqual(
            piper_utterances(block),
            ["Line one without period", "Line two.", "Line three."],
        )

    def test_splits_overlong_run_on_sentence_at_clause_boundaries(self):
        long_sent = (
            "You are remembering something real from the GPS era, "
            "like Garmin's famous Australian voice, Karen Jacobsen, "
            "who later became Australian Siri, and TomTom's voice packs, "
            "and from voice UX research: humans have a very low tolerance "
            "for an annoying or robotic voice in daily tools."
        )
        parts = piper_utterances(long_sent, max_chars=140)
        self.assertGreaterEqual(len(parts), 2)
        for p in parts:
            self.assertLessEqual(len(p), 145)
        self.assertIn("Karen Jacobsen", " ".join(parts))
        self.assertIn("robotic voice", " ".join(parts))


if __name__ == "__main__":
    unittest.main()
