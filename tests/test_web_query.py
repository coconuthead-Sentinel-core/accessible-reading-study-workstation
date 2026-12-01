"""Unit tests for the search-query extractor (lyceum.web_query).

Written against the owner's two real QA runs on 2026-12-01, both of
which returned nothing because the whole message was sent to DuckDuckGo
as the query. The first case below is his actual prompt.

Pure logic, no network. Run from the repo root:
    python -m unittest discover -s tests
"""
import unittest

from lyceum import web_query


class TheOwnersActualPromptTest(unittest.TestCase):
    """The regression. This exact message searched for ~90 words."""

    PROMPT = (
        "Act as a knowledgeable tutor. Search the web for: Riemann "
        "Hypothesis proof Anthropic Claude 2026\n"
        "\n"
        "Report only what the search results say. For each line,\n"
        "give the fact and the source it came from.\n"
        "1. WHO proved it (full name, employer)\n"
        "2. WHEN it was announced (exact date)\n"
        "If the search returns nothing at all, reply exactly:\n"
        "No search results.\n"
        "Do not answer from memory. Do not fill gaps."
    )

    def test_only_the_topic_is_searched(self):
        q = web_query.extract(self.PROMPT)
        self.assertEqual(q, "Riemann Hypothesis proof Anthropic Claude 2026")

    def test_the_instructions_are_not_in_the_query(self):
        q = web_query.extract(self.PROMPT).lower()
        for leaked in ("tutor", "report only", "not found", "memory",
                       "bullet", "exactly", "employer"):
            with self.subTest(word=leaked):
                self.assertNotIn(leaked, q)

    def test_the_query_is_short_enough_to_match(self):
        # A query is a handful of distinctive terms. Past that, extra
        # words only narrow the result set toward nothing.
        self.assertLessEqual(len(web_query.extract(self.PROMPT).split()), 12)


class ExtractTest(unittest.TestCase):
    def test_a_plain_request(self):
        self.assertEqual(
            web_query.extract("search the web for car insurance rates"),
            "car insurance rates")

    def test_every_trigger_phrase_is_stripped(self):
        for phrase in web_query.TRIGGERS:
            with self.subTest(phrase=phrase):
                q = web_query.extract(f"Please {phrase} tenant rights Texas")
                self.assertNotIn("please", q.lower())
                self.assertIn("tenant", q.lower())

    def test_lead_noise_after_the_trigger_is_dropped(self):
        for lead in ("for ", "about ", "on ", "regarding ", "for: ", ": "):
            with self.subTest(lead=lead):
                q = web_query.extract(f"search the web {lead}rent assistance")
                self.assertEqual(q, "rent assistance")

    def test_it_stops_at_the_first_sentence(self):
        q = web_query.extract(
            "Search online for cheap car insurance. Give me five options "
            "and tell me which is best.")
        self.assertEqual(q, "cheap car insurance")

    def test_it_stops_at_the_first_line_break(self):
        q = web_query.extract("web search for rent help\nmake it a table")
        self.assertEqual(q, "rent help")

    def test_the_slash_command_still_wins(self):
        self.assertEqual(
            web_query.extract("/web Riemann hypothesis 2026"),
            "Riemann hypothesis 2026")

    def test_a_message_with_no_trigger_uses_its_first_line(self):
        # The chat may force a search with the checkbox, with no trigger
        # phrase anywhere. The subject is still the first line, not the
        # whole message.
        q = web_query.extract("car insurance for a 2012 Corolla\n"
                              "I need the cheapest option in Texas.")
        self.assertEqual(q, "car insurance for a 2012 Corolla")

    def test_a_long_query_is_capped(self):
        long = "search the web for " + " ".join(f"word{i}" for i in range(40))
        self.assertEqual(len(web_query.extract(long).split()), 12)

    def test_an_empty_message_yields_nothing(self):
        for bad in ("", "   ", None, "\n\n"):
            with self.subTest(text=repr(bad)):
                self.assertEqual(web_query.extract(bad), "")

    def test_a_bare_trigger_with_no_topic_yields_nothing(self):
        # "search the web" and nothing else is not a query. Better to
        # decline out loud than to search for an empty string.
        self.assertEqual(web_query.extract("search the web"), "")
        self.assertEqual(web_query.extract("search the web for"), "")

    def test_the_trigger_list_is_shared_with_the_shell(self):
        """One list, not two.

        The phrases that FIRE a search and the phrases STRIPPED from the
        query must be the same list, or a phrase added to one will leak
        into queries built by the other.
        """
        self.assertIn("search the web", web_query.TRIGGERS)
        self.assertIn("web search", web_query.TRIGGERS)
        for phrase in web_query.TRIGGERS:
            self.assertEqual(phrase, phrase.lower())


class ProvenanceTest(unittest.TestCase):
    """He must never again have to guess whether a search ran."""

    def test_it_names_the_query_that_was_actually_sent(self):
        line = web_query.describe("car insurance rates", 5)
        self.assertIn("car insurance rates", line)
        self.assertIn("5 result", line)

    def test_no_results_is_said_plainly(self):
        line = web_query.describe("riemann hypothesis 2026", 0)
        self.assertIn("no results", line.lower())
        self.assertIn("riemann", line.lower())

    def test_not_searching_at_all_is_distinct_from_finding_nothing(self):
        # These are different answers and must not read the same. "I
        # found nothing" and "I never looked" send the owner down very
        # different paths.
        never = web_query.describe("", 0)
        empty = web_query.describe("something", 0)
        self.assertNotEqual(never, empty)
        self.assertIn("no search ran", never.lower())

    def test_one_result_is_not_called_results(self):
        one = web_query.describe("x", 1)
        self.assertIn("1 result", one)
        self.assertNotIn("1 results", one)


if __name__ == "__main__":
    unittest.main()


class PunctuationAfterTriggerTest(unittest.TestCase):
    """The owner's third QA run, 2026-12-01.

    His message asked "can you conduct a web search?" and the topic
    followed. The trigger matched, but the very next character was "?",
    so the sentence-end cut chopped at position zero and returned "".
    The search never ran, and he was told nothing looked like a topic
    when the topic was the next word.
    """

    def test_a_trigger_that_ends_a_question_still_finds_the_topic(self):
        self.assertEqual(
            web_query.extract(
                "Can you conduct a web search? Riemann hypothesis 2026"),
            "Riemann hypothesis 2026")

    def test_every_sentence_ender_is_survived(self):
        for mark in ("?", ".", "!", ":", ",", " -", " --"):
            with self.subTest(mark=mark):
                q = web_query.extract(f"do a web search{mark} rent assistance")
                self.assertEqual(q, "rent assistance")

    def test_a_trigger_with_genuinely_nothing_after_it_still_yields_nothing(self):
        # Stripping punctuation must not invent a topic out of an empty
        # tail. "No search ran" is the correct answer here.
        self.assertEqual(web_query.extract("can you do a web search?"), "")

    def test_the_no_topic_message_tells_him_what_to_do(self):
        # Honest is not enough; it has to be actionable, or he is left
        # guessing which part of his message to change.
        line = web_query.describe("", 0).lower()
        self.assertIn("/web", line)


class TriggerInPastedTextTest(unittest.TestCase):
    """A company named inside pasted text is not an instruction.

    2026-12-01: the owner pasted a news article containing "a visiting
    researcher at Google DeepMind". Bare "google" was a trigger, so the
    app searched for "DeepMind, says" and told him a search had run.
    An instruction comes at the start of a message; a quotation does not.
    """

    def test_a_company_mentioned_deep_in_a_paste_does_not_fire(self):
        pasted = ("Levent Alpoge, a mathematician at Anthropic, claimed "
                  + "filler " * 400
                  + "a visiting researcher at Google DeepMind, says")
        self.assertNotIn("DeepMind", web_query.extract(pasted))

    def test_bare_google_is_no_longer_a_trigger(self):
        self.assertNotIn("google", web_query.TRIGGERS)
        for real in ("google it", "google for", "google:"):
            self.assertIn(real, web_query.TRIGGERS)

    def test_google_it_still_works_as_an_instruction(self):
        self.assertEqual(web_query.extract("google it: car insurance Austin"),
                         "car insurance Austin")

    def test_a_trigger_past_the_window_is_ignored(self):
        late = "x " * 300 + "search the web for rent help"
        self.assertNotEqual(web_query.extract(late), "rent help")

    def test_a_trigger_at_the_start_still_fires(self):
        self.assertEqual(
            web_query.extract("search the web for rent help"), "rent help")
