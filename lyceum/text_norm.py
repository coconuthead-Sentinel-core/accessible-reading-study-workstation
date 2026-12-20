"""Text normalization for speech — the read-aloud "front end".

Pure, UI-free string→string helpers that expand numbers, currency, percents,
ordinals, and common abbreviations into their spoken form BEFORE text is sent
to the TTS engine (Piper). This is the one front-end idea worth taking from
text-to-speech theory (the "text analysis" stage of a TTS pipeline): a voice
engine pronounces "$32" or "Dr." poorly, so we spell them out first.

Design rules that keep this safe to drop into the live read-aloud:
  * Pure: no Tkinter, no I/O — unit-testable in isolation.
  * Defensive: normalize_for_speech() never raises; on any error it returns the
    original text unchanged, so it can never break a reading session.
  * Boundary-only: callers apply it to the *chunk of text handed to the engine*,
    not to the on-screen text, so follow-along highlighting stays in sync.
"""
from __future__ import annotations

import re

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven",
         "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen",
         "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy",
         "eighty", "ninety"]

# Common abbreviations with an unambiguous spoken form. Deliberately small —
# only ones that are nearly always read the same way.
_ABBREV = {
    "Mr.": "Mister", "Mrs.": "Missus", "Ms.": "Miss", "Dr.": "Doctor",
    "Prof.": "Professor", "Jr.": "Junior", "Sr.": "Senior", "St.": "Saint",
    "vs.": "versus", "etc.": "et cetera", "e.g.": "for example",
    "i.e.": "that is", "approx.": "approximately",
}

# Irregular ordinal stems.
_ORDINAL_IRREGULAR = {
    "one": "first", "two": "second", "three": "third", "five": "fifth",
    "eight": "eighth", "nine": "ninth", "twelve": "twelfth",
}


def _int_to_words(n: int) -> str:
    """Whole number -> English words (handles up to the billions)."""
    if n < 0:
        return "negative " + _int_to_words(-n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        word = _TENS[n // 10]
        return word + ("-" + _ONES[n % 10] if n % 10 else "")
    parts = []
    for value, name in ((1_000_000_000, "billion"),
                        (1_000_000, "million"),
                        (1_000, "thousand")):
        if n >= value:
            parts.append(_int_to_words(n // value) + " " + name)
            n %= value
    if n >= 100:
        parts.append(_ONES[n // 100] + " hundred")
        n %= 100
    if n:
        parts.append(_int_to_words(n))
    return " ".join(parts)


def _ordinalize(words: str) -> str:
    """Turn a number's word form into its ordinal ("twenty" -> "twentieth")."""
    head, _, last = words.rpartition("-")        # split a hyphenated tail
    if not last:
        head, last = "", words
    if last in _ORDINAL_IRREGULAR:
        last = _ORDINAL_IRREGULAR[last]
    elif last.endswith("y"):
        last = last[:-1] + "ieth"
    else:
        last = last + "th"
    return (head + "-" + last) if head else last


def _decimal_to_words(token: str) -> str:
    """'3.14' -> 'three point one four'; '12' -> 'twelve'."""
    token = token.replace(",", "")
    if "." in token:
        whole, frac = token.split(".", 1)
        whole_words = _int_to_words(int(whole)) if whole else "zero"
        digits = " ".join(_ONES[int(d)] for d in frac if d.isdigit())
        return f"{whole_words} point {digits}".strip()
    return _int_to_words(int(token))


def _money(match: re.Match) -> str:
    whole = int(match.group(1).replace(",", ""))
    cents_str = match.group(2)
    dollars = f"{_int_to_words(whole)} {'dollar' if whole == 1 else 'dollars'}"
    if cents_str:
        c = int(round(float("0" + cents_str) * 100))
        if c:
            return f"{dollars} and {_int_to_words(c)} {'cent' if c == 1 else 'cents'}"
    return dollars


def _year_to_words(y: int) -> str:
    """Read a 4-digit calendar year naturally: 1999 -> 'nineteen ninety-nine',
    2007 -> 'two thousand seven', 2015 -> 'twenty fifteen', 1900 -> 'nineteen
    hundred', 1905 -> 'nineteen oh five', 2000 -> 'two thousand'."""
    if 2000 <= y <= 2009:
        return "two thousand" if y == 2000 else "two thousand " + _int_to_words(y - 2000)
    hi, lo = y // 100, y % 100
    if lo == 0:
        return _int_to_words(hi) + " hundred"
    if lo < 10:
        return _int_to_words(hi) + " oh " + _ONES[lo]
    return _int_to_words(hi) + " " + _int_to_words(lo)


# Backtick-delimited inline code spans. Code is NOT English prose: running
# the abbreviation/number/year rules over `lyceum/text_norm.py` or `1024`
# garbles it ("ten twenty-four"). Standard TTS text-analysis practice is to
# treat code spans as atomic tokens exempt from linguistic normalization
# (Sproat et al. 2001, "Normalization of non-standard words"; Jurafsky &
# Martin, ch. on speech synthesis front ends).
_CODE_SPAN = re.compile(r"`([^`\n]+)`")


def _normalize_code_span(code: str) -> str:
    """Minimal, stable spoken form for an inline code span: name the two
    separators a listener can't hear, strip non-speech emojis/pictographs
    (Q37 / 2B so `🐢 Slowest` never leaks 'turtle' into espeak-ng), speak
    dimension crosses (`75×30` -> `75 by 30`, Q42), leave code tokens
    verbatim, and skip ALL English expansion."""
    cleaned = _NON_SPEECH_SYMBOLS.sub(" ", code)
    cleaned = _DIM_CROSS.sub(r"\1 by \2", cleaned)
    cleaned = cleaned.replace("_", " underscore ").replace("/", " slash ")
    return _MULTI_SPACES.sub(" ", cleaned).strip()


# Markdown & non-speech ornament cleaners (Q32, 2026-12-18).
# Emojis, markdown bold/italic asterisks, arrows, and pipes are visual cues
# that cause espeak-ng/Piper to say "asterisk-asterisk" / "headphone" and break
# sentence boundaries (e.g. `voice.**` merges two sentences into one oversized
# VITS call that collapses into garbled "running water").
_MD_LINE_PREFIX = re.compile(r"(?m)^([ \t]*)(?:#{1,6}[ \t]+|>[ \t]*|[-*•][ \t]+)")
_MD_BOLD_ITALIC = re.compile(r"\*{3}([^*\n]+?)\*{3}")
_MD_BOLD = re.compile(r"\*{2}([^*\n]+?)\*{2}")
_MD_UNDER_BOLD = re.compile(r"__([^_\n]+?)__")
_MD_ITALIC = re.compile(r"(?<!\w)\*([^\s*\n](?:[^*\n]*?[^\s*\n])?)\*(?!\w)")
_MD_STRAY_STARS = re.compile(r"\*{2,}|_{2,}")
_NUM_RANGE = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*[–—]\s*(\d[\d,]*(?:\.\d+)?)")
_DIM_CROSS = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*×\s*(\d[\d,]*(?:\.\d+)?)")
_SEP_PAUSE = re.compile(r"\s*(?:—|→|←|->|<-|\|)\s*|\s+–\s+")
# Unicode emoji / pictograph / dingbat / presentation-selector / UI symbol range.
_NON_SPEECH_SYMBOLS = re.compile(
    r"[\u200d\ufe0e\ufe0f"
    r"\u2190-\u21ff"     # arrows
    r"\u2300-\u23ff"     # misc technical (⏱, ⏹, etc.)
    r"\u25a0-\u27bf"     # geometric shapes, misc symbols, dingbats (▶, ■, ✓, ⚠, ☸)
    r"\u2b00-\u2bff"     # misc symbols & arrows (⭐, etc.)
    r"\U0001f000-\U0001faff"  # Mahjong through Symbols & Pictographs Extended-A
    r"]+"
)
_DUP_COMMAS = re.compile(r"(?:,\s*){2,}")
_MULTI_SPACES = re.compile(r"[ \t]{2,}")


# Link, URL, Windows path, & UUID cleaners (Q34, 2026-12-19).
# Raw file:/// or https:// links and 36-char UUIDs pasted into Study Notes
# have zero spaces and expand into hundreds of unbroken phonemes inside one
# Piper VITS call, re-triggering Ryan's "running water" duration collapse.
_MD_LINK = re.compile(
    r"\[([^\]\n]+)\]\(\s*"
    r"(?:(?:https?://|file://|www\.|/|\.{1,2}/|#)[^)\s]*"
    r"|[^)\s]+(?:/[^)\s]*|\.(?:md|markdown|html?|py|txt|json|pdf)))"
    r"\s*\)",
    re.IGNORECASE,
)
_LINK_EXT = re.compile(
    r"\.(?:md|markdown|py|txt|json|html?|ps1|bat|log|csv|docx|xlsx|pdf)$",
    re.IGNORECASE,
)
_BARE_FILE_URL = re.compile(r"file://[^\s<>)\]]+", re.IGNORECASE)
_BARE_WEB_URL = re.compile(r"(?:https?://|www\.)[^\s<>)\]]+", re.IGNORECASE)
_WIN_DRIVE_PATH = re.compile(r"\b[A-Za-z]:\\[^\s<>)\]]+")
_UUID_RE = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
_LONG_HEX_RE = re.compile(r"\b(?=[0-9a-fA-F]{12,}\b)(?=.*\d)[0-9a-fA-F]{12,}\b")
_TRAILING_URL_PUNCT = ".,;:!?\"')]"


def _clean_link_label(label: str) -> str:
    """Turn a Markdown link's visible label into natural speech text."""
    text = (label or "").strip()
    if not text:
        return "link"
    if _BARE_FILE_URL.fullmatch(text):
        return "file link"
    if _BARE_WEB_URL.fullmatch(text):
        return "web link"
    if _LINK_EXT.search(text):
        text = _LINK_EXT.sub("", text)
        text = text.replace("_", " ")
        # Replace hyphens between digits (e.g. 2026-12-18 -> 2026 12 18).
        text = re.sub(r"(?<=\d)-(?=\d)", " ", text)
    return text.strip() or "link"


def _replace_url_preserve_punct(replacement: str):
    def _sub(match: re.Match) -> str:
        raw = match.group(0)
        tail = ""
        while raw and raw[-1] in _TRAILING_URL_PUNCT:
            tail = raw[-1] + tail
            raw = raw[:-1]
        return replacement + tail
    return _sub


def _strip_links_and_urls(s: str) -> str:
    """Shorten Markdown links, raw URLs, Windows paths, and UUIDs for speech."""
    s = _MD_LINK.sub(lambda m: _clean_link_label(m.group(1)), s)
    s = _BARE_FILE_URL.sub(_replace_url_preserve_punct("file link"), s)
    s = _BARE_WEB_URL.sub(_replace_url_preserve_punct("web link"), s)
    s = _WIN_DRIVE_PATH.sub(_replace_url_preserve_punct("file path"), s)
    s = _UUID_RE.sub("id", s)
    s = _LONG_HEX_RE.sub("id", s)
    return s


def _strip_markdown_and_symbols(s: str) -> str:
    """Remove visual markdown/emojis/arrows/links from prose for clean speech."""
    s = _strip_links_and_urls(s)
    s = _MD_LINE_PREFIX.sub(r"\1", s)
    s = _MD_BOLD_ITALIC.sub(r"\1", s)
    s = _MD_BOLD.sub(r"\1", s)
    s = _MD_UNDER_BOLD.sub(r"\1", s)
    s = _MD_ITALIC.sub(r"\1", s)
    s = _MD_STRAY_STARS.sub("", s)
    s = _NUM_RANGE.sub(r"\1 to \2", s)
    s = _DIM_CROSS.sub(r"\1 by \2", s)
    s = _SEP_PAUSE.sub(", ", s)
    s = _NON_SPEECH_SYMBOLS.sub(" ", s)
    s = _DUP_COMMAS.sub(", ", s)
    # Clean space immediately before punctuation (", ." / " ,").
    s = re.sub(r"[ \t]+([,.;:!?])", r"\1", s)
    s = _MULTI_SPACES.sub(" ", s)
    return s


def _normalize_prose(s: str) -> str:
    """The English-text pipeline (markdown/emoji strip + abbrev/money/percent/ordinal/year/number)."""
    s = _strip_markdown_and_symbols(s)
    for abbr, full in _ABBREV.items():
        s = s.replace(abbr, full)
    # $1,234.50  ->  dollars (and cents).  Do money before bare numbers.
    s = re.sub(r"\$(\d[\d,]*)(\.\d{1,2})?", _money, s)
    # 50%  ->  fifty percent
    s = re.sub(r"(\d[\d,]*(?:\.\d+)?)\s*%",
               lambda m: _decimal_to_words(m.group(1)) + " percent", s)
    # 1st / 2nd / 21st  ->  ordinals
    s = re.sub(r"\b(\d+)(?:st|nd|rd|th)\b",
               lambda m: _ordinalize(_int_to_words(int(m.group(1)))), s)
    # Four-digit calendar years read naturally (1999 -> "nineteen ninety-
    # nine", not "one thousand nine hundred ninety-nine"). Bounded 1000-2099
    # to limit false positives — a standard TTS normalization trade-off.
    s = re.sub(r"\b(1\d{3}|20\d{2})\b",
               lambda m: _year_to_words(int(m.group(1))), s)
    # remaining bare numbers / decimals
    s = re.sub(r"\b\d[\d,]*(?:\.\d+)?\b",
               lambda m: _decimal_to_words(m.group(0)), s)
    return s


def normalize_for_speech(text: str) -> str:
    """Expand numbers/currency/percents/ordinals/abbreviations for TTS.

    Backtick code spans are treated as ATOMIC: exempt from the English
    rules, spoken with a minimal code-reading form instead. Returns a
    speakable version of ``text``. Never raises: any unexpected input
    yields the original string so a reading session is never interrupted.
    """
    try:
        if not text:
            return text or ""
        parts = _CODE_SPAN.split(text)
        # re.split with one capture group alternates prose / code / prose ...
        out = []
        for i, seg in enumerate(parts):
            out.append(_normalize_code_span(seg) if i % 2
                       else _normalize_prose(seg))
        joined = "".join(out)
        # Q42 (2026-12-19): clean stray line-leading commas ONLY on true lines
        # AFTER rejoining code spans, so mid-line `, ` separators between
        # backtick filenames (`A.md`, `B.md`) are never stripped and glued.
        joined = re.sub(r"(?m)^[ \t]*,[ \t]+", "", joined)
        # Trim outer and duplicate horizontal whitespace per line cleanly.
        lines = [_MULTI_SPACES.sub(" ", line).strip() for line in joined.split("\n")]
        return "\n".join(lines).strip()
    except Exception:
        return text
