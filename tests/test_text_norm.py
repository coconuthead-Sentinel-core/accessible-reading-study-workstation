"""Unit tests for the read-aloud text normalizer (lyceum.text_norm).

Pure string→string; no TTS engine or GUI involved. This is what lets the
feature be verified without playing audio.
"""
import unittest

from lyceum.text_norm import normalize_for_speech


class NormalizeForSpeechTest(unittest.TestCase):
    def test_currency_plain(self):
        self.assertEqual(normalize_for_speech("$32"), "thirty-two dollars")

    def test_currency_singular_dollar(self):
        self.assertEqual(normalize_for_speech("$1"), "one dollar")

    def test_currency_with_cents(self):
        self.assertEqual(
            normalize_for_speech("$1,234.50"),
            "one thousand two hundred thirty-four dollars and fifty cents")

    def test_percent(self):
        self.assertEqual(normalize_for_speech("50%"), "fifty percent")

    def test_ordinals(self):
        self.assertEqual(normalize_for_speech("1st"), "first")
        self.assertEqual(normalize_for_speech("2nd"), "second")
        self.assertEqual(normalize_for_speech("3rd"), "third")
        self.assertEqual(normalize_for_speech("21st"), "twenty-first")

    def test_abbreviations(self):
        self.assertEqual(normalize_for_speech("Dr. Smith"), "Doctor Smith")

    def test_decimal(self):
        self.assertEqual(normalize_for_speech("3.5"), "three point five")

    def test_plain_sentence_unchanged(self):
        s = "The cat sat on the mat."
        self.assertEqual(normalize_for_speech(s), s)

    def test_empty_and_none_are_safe(self):
        self.assertEqual(normalize_for_speech(""), "")
        self.assertEqual(normalize_for_speech(None), "")


class YearReadingTest(unittest.TestCase):
    def test_1900s_year(self):
        self.assertEqual(normalize_for_speech("1999"), "nineteen ninety-nine")

    def test_two_thousands(self):
        self.assertEqual(normalize_for_speech("2007"), "two thousand seven")
        self.assertEqual(normalize_for_speech("2000"), "two thousand")

    def test_twenty_tens(self):
        self.assertEqual(normalize_for_speech("2015"), "twenty fifteen")

    def test_oh_years_and_centuries(self):
        self.assertEqual(normalize_for_speech("1905"), "nineteen oh five")
        self.assertEqual(normalize_for_speech("1900"), "nineteen hundred")

    def test_year_in_a_sentence(self):
        self.assertEqual(normalize_for_speech("Born in 1984."),
                         "Born in nineteen eighty-four.")

    def test_money_year_not_confused(self):
        # Currency is handled before the year rule, so $2000 stays dollars.
        self.assertEqual(normalize_for_speech("$2000"), "two thousand dollars")


class CodeSpanTest(unittest.TestCase):
    """Backtick code spans are atomic: exempt from English normalization,
    spoken with the minimal code-reading form (underscore/slash named)."""

    def test_number_inside_code_not_year_expanded(self):
        # Without protection, 1024 reads as the year "ten twenty-four".
        self.assertEqual(normalize_for_speech("`1024`"), "1024")

    def test_path_gets_separator_names_only(self):
        self.assertEqual(normalize_for_speech("`lyceum/text_norm.py`"),
                         "lyceum slash text underscore norm.py")

    def test_abbrev_not_expanded_inside_code(self):
        # 'St.' is an abbreviation in prose, a literal token in code.
        self.assertEqual(normalize_for_speech("`St.py`"), "St.py")

    def test_prose_around_code_still_normalizes(self):
        self.assertEqual(
            normalize_for_speech("Dr. Smith wrote `run_all()` in 1999."),
            "Doctor Smith wrote run underscore all() in nineteen "
            "ninety-nine.")

    def test_multiple_spans(self):
        self.assertEqual(normalize_for_speech("`a_b` and `c/d`"),
                         "a underscore b and c slash d")

    def test_unpaired_backtick_left_alone(self):
        # An odd backtick is not a span; prose rules apply as before.
        self.assertEqual(normalize_for_speech("a ` 2nd try"),
                         "a ` second try")


class MarkdownAndEmojiSpeechTest(unittest.TestCase):
    """Q32 (2026-12-18): strip markdown stars, emojis, arrows, and pipes in
    speech prose so Piper never says 'asterisk-asterisk' / 'headphone' or loses
    sentence periods glued to **."""

    def test_bold_and_italic_stripped_and_period_exposed(self):
        raw = "Research: **low tolerance for robotic voice.** Even *then* it works."
        got = normalize_for_speech(raw)
        self.assertNotIn("*", got)
        self.assertIn("robotic voice. Even then it works.", got)

    def test_emojis_bullets_arrows_and_emdash_cleaned(self):
        raw = "- 🎧 **Sentinel** — your calm companion → check items 2–5!"
        got = normalize_for_speech(raw)
        self.assertNotIn("🎧", got)
        self.assertNotIn("*", got)
        self.assertNotIn("→", got)
        self.assertNotIn("—", got)
        self.assertEqual(
            got,
            "Sentinel, your calm companion, check items two to five!")

    def test_headings_pipes_and_stray_partial_bold_cleaned(self):
        raw = "### 🏰 City Gates | 🎯 Goals\n- ⏱️ **Speed vs."
        got = normalize_for_speech(raw)
        self.assertEqual(got, "City Gates, Goals\nSpeed versus")

    def test_hyphenated_words_not_stripped(self):
        self.assertEqual(
            normalize_for_speech("Check-In and twenty-first"),
            "Check-In and twenty-first")

    def test_q34_markdown_file_link_with_uuid_reads_cleanly(self):
        raw = (
            "I logged **`Q35`** in "
            "[qa_walk_2026-12-18.md](file:///C:/Users/example/.gemini/antigravity/"
            "brain/718c1302-a824-412c-9b12-6ac5af2ad811/qa_walk_2026-12-18.md) "
            "alongside `Q34` so we widen that Speed box."
        )
        got = normalize_for_speech(raw)
        self.assertNotIn("file://", got)
        self.assertNotIn("718c1302", got)
        self.assertNotIn("[", got)
        self.assertIn("qa walk twenty twenty-six twelve eighteen", got)
        self.assertIn("Q35", got)
        self.assertIn("Q34", got)

    def test_q34_bare_urls_windows_paths_and_uuids_shortened(self):
        raw = (
            "Open https://github.com/org/repo/pull/new/branch-name. "
            "Also check file:///C:/docs/notes.md, C:\\Temp\\demo.txt, "
            "and session 718c1302-a824-412c-9b12-6ac5af2ad811!"
        )
        got = normalize_for_speech(raw)
        self.assertEqual(
            got,
            "Open web link. Also check file link, file path, and session id!",
        )

    def test_q34_human_markdown_link_preserves_readable_label(self):
        raw = "See [Engineering Index](docs/wiki/Engineering-Index.md) or [GitHub](https://example.com)."
        self.assertEqual(
            normalize_for_speech(raw),
            "See Engineering Index or GitHub.",
        )

    def test_q37_backtick_emojis_stripped_without_expanding_numbers(self):
        raw = "Screenshots showing `🐢 Slowest` and `🐇 Faster` plus `1024` and `🎯` cleanly."
        got = normalize_for_speech(raw)
        self.assertNotIn("🐢", got)
        self.assertNotIn("🐇", got)
        self.assertNotIn("🎯", got)
        self.assertEqual(
            got,
            "Screenshots showing Slowest and Faster plus 1024 and cleanly.",
        )

    def test_q42_commas_between_backtick_spans_are_preserved_and_cross_reads_by(self):
        raw = (
            "All permanent docs (`Sentinel-Fix-Log.md`, `FOREMAN_LOG.md`, "
            "`CHANGELOG.md`) are updated; matched `75×30 px` and 75×30 pixels."
        )
        got = normalize_for_speech(raw)
        self.assertIn("Sentinel-Fix-Log.md, FOREMAN underscore LOG.md, CHANGELOG.md", got)
        self.assertNotIn(".mdFOREMAN", got)
        self.assertIn("75 by 30 px", got)
        self.assertIn("seventy-five by thirty pixels", got)


if __name__ == "__main__":
    unittest.main()
