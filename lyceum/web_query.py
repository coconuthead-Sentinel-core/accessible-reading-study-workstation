r"""Turn a sentence into a search query — the pure kernel.

**The defect this exists for (2026-12-01).** The AI chat sent the WHOLE
message to DuckDuckGo as the query. A short question worked; a careful,
well-structured prompt did not, because a ninety-word string is not a
search query and no engine returns anything for one.

That inverted the usual rule in the worst way: the better the owner's
prompt, the more certainly the search failed. He then had no way to tell
a broken pipe from a bad model — his two QA runs both returned nothing,
and only the second one admitted it.

**What a query is.** Search engines match a handful of distinctive
terms. The sentence around those terms — "act as a knowledgeable tutor",
"report only what the results say", "do not fill gaps" — is instruction
for the MODEL, not vocabulary for the INDEX. This module keeps the terms
and drops the instructions.

**The rule, in one line:** take what follows the trigger phrase, stop at
the first sentence end or line break, and cap it.

Pure: no network, no widgets. The shell fetches; this only decides what
to fetch for.
"""
from __future__ import annotations

import re

#: Phrases that mean "go and look this up". Kept here beside the
#: extractor so the list that FIRES a search and the list that is
#: STRIPPED from the query can never drift apart — they are the same
#: list, which is the whole point of putting it here.
TRIGGERS = (
    "search the web for",
    "search the internet for",
    "search online for",
    "search the web",
    "search the internet",
    "search online",
    "web search for",
    "web search",
    "look online for",
    "look it up online",
    "look this up",
    "look up online",
    "look online",
    "check the internet for",
    "check the internet",
    "check online",
    "on the internet",
    # Bare "google" was a trigger until 2026-12-01 and it was far too
    # loose: the owner pasted an article containing "a visiting
    # researcher at Google DeepMind", which fired a web search for
    # "DeepMind, says". A company mentioned inside quoted text is not an
    # instruction. These forms only appear when he means it as one.
    "google it",
    "google for",
    "google:",
)

#: How far into a message a trigger may appear and still count as an
#: INSTRUCTION. Past this, it is almost certainly a mention inside text
#: he pasted -- an instruction comes at the start, a quotation does not.
#: Measured against his real traffic: his own requests put the trigger
#: within the first line; the false fire was 2,700 characters deep.
TRIGGER_WINDOW = 200

#: Filler that follows a trigger and carries no search value.
_LEAD_NOISE = re.compile(r"^(?:for|about|on|regarding|re)\b[:,]?\s*", re.I)

#: A query longer than this is a sentence, not a query. DuckDuckGo
#: matches best on a handful of distinctive terms; past that, extra words
#: only narrow the result set toward nothing.
MAX_WORDS = 12


def extract(message: str, max_words: int = MAX_WORDS) -> str:
    """The search terms hidden in a sentence, or "".

    Stops at the first line break or sentence end after the trigger,
    because in a structured prompt everything after that first line is
    instruction for the model: "Report only what the results say",
    "If a line is not in the results, write: not found".

    Returns "" when there is nothing usable, so the caller can decline
    out loud rather than searching for noise and reporting an empty
    result as if the web had nothing to say.
    """
    text = (message or "").strip()
    if not text:
        return ""

    # An explicit /web command wins: everything after it is the query,
    # already chosen deliberately by the owner.
    if text.lower().startswith("/web "):
        return _trim(text[5:], max_words)

    low = text.lower()
    best = None
    for phrase in TRIGGERS:
        at = low.find(phrase)
        # Only near the START. A trigger buried deep in pasted text is a
        # mention, not a request, and acting on it sends a nonsense query
        # while telling him a search ran.
        if at != -1 and at <= TRIGGER_WINDOW and (best is None or at < best[0]):
            best = (at, phrase)
    if best is None:
        # No trigger: the message itself is the subject. Take its first
        # line so a multi-line prompt does not become the query.
        return _trim(text.splitlines()[0], max_words)

    at, phrase = best
    tail = text[at + len(phrase):]
    return _trim(tail, max_words)


def _trim(tail: str, max_words: int) -> str:
    """The first clause of ``tail``, cleaned and capped.

    Leading punctuation is stripped BEFORE the sentence-end cut, not
    after. A trigger that ends a question -- "can you conduct a web
    search? Riemann hypothesis" -- leaves "?" as the very first
    character, and cutting at the first sentence end then returned the
    empty string. The search never ran, and the owner was told nothing
    in his message looked like a topic when in fact the topic was the
    next word (found 2026-12-01, on his third QA run).
    """
    tail = tail.strip().lstrip(":,-?!.—- ").strip()
    tail = _LEAD_NOISE.sub("", tail.strip().lstrip(":,-").strip())
    # Stop at the first line break: in a structured prompt the topic is
    # on line one and the instructions are below it.
    tail = tail.splitlines()[0] if tail else ""
    # Stop at the first sentence end, for a topic written inline.
    cut = re.search(r"[.?!]", tail)
    if cut:
        tail = tail[:cut.start()]
    words = [w for w in tail.split() if w]
    return " ".join(words[:max_words]).strip()


def describe(query: str, found: int) -> str:
    """The provenance line shown to the owner after a search.

    He must never again have to guess whether a search ran. Printing the
    query ALSO shows him what was actually asked, which is how this
    defect would have been caught in minutes instead of two QA rounds.
    """
    if not query:
        # Actionable, not just honest: tell him the one thing that always
        # works. "Nothing looked like a topic" alone leaves him guessing
        # what to change.
        return ("🌐 No search ran — I could not tell what to look "
                "up. Put the topic on its own, or start the message with "
                "/web followed by the topic.")
    if found <= 0:
        return f"🌐 Searched the web for: {query} — no results came back."
    return (f"🌐 Searched the web for: {query} — "
            f"{found} result{'s' if found != 1 else ''}.")
