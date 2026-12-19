"""Pure read-aloud chunking, extracted from the CC-58 _ftb_read_toggle engine.

Given the text and a unit (Word / Sentence / Paragraph), compute the character
spans to speak. This is the ONE genuinely pure, testable piece of the read engine
— and the area where the historical "stops after one chunk" bugs lived, so making
it unit-testable is the high-value part. The widget index-mapping, threading, and
audio playback stay in the GUI (they can't be unit-tested headlessly).
"""
from __future__ import annotations

import re

_WORD = re.compile(r"\S+")
_PARAGRAPH = re.compile(r"[^\n]+(?:\n[^\n]+)*")
# A sentence: run up to terminal . ! ? (with optional closing quote/bracket)
# followed by whitespace/end, or up to a newline, or end of text.
_SENTENCE = re.compile(r"\S[^\n]*?(?:[.!?]+[\"')\]]?(?=\s|$)|(?=\n)|$)", re.MULTILINE)


_HAS_SPOKEN_CHAR = re.compile(r"[A-Za-z0-9]")
_CLAUSE_SEPS = ("; ", ": ", ", ", " ")


def _split_long_clause(sentence: str, max_chars: int) -> list[str]:
    """Break an over-long sentence at natural clause pauses so Piper VITS never
    hits its long-sequence duration collapse ("running water" garbling)."""
    out: list[str] = []
    rest = sentence.strip()
    while len(rest) > max_chars:
        window = rest[: max_chars + 1]
        cut = -1
        for sep in _CLAUSE_SEPS:
            idx = window.rfind(sep)
            # Avoid tiny stub splits near the very start of the string.
            if idx >= max_chars // 3:
                cut = idx + len(sep)
                break
        if cut <= 0:
            # No punctuation/space inside window — fall back to next space or hard split.
            nxt = rest.find(" ", max_chars)
            cut = nxt + 1 if nxt != -1 else max_chars
        head = rest[:cut].strip()
        if head and _HAS_SPOKEN_CHAR.search(head):
            out.append(head)
        rest = rest[cut:].strip()
    if rest and _HAS_SPOKEN_CHAR.search(rest):
        out.append(rest)
    return out


def piper_utterances(text: str, max_chars: int = 220) -> list[str]:
    """Split a normalized speech chunk into short Piper-safe utterances (Q32).

    Piper VITS models (especially en_US-ryan-medium) collapse their duration
    predictor when fed oversized multi-sentence chunks (>~400-500 phonemes),
    squashing words together like "running water." Breaking each highlighted
    block into individual sentences capped at ``max_chars`` keeps every call
    inside VITS's clear cadence window while keeping on-screen highlighting
    unchanged.
    """
    if not text:
        return []
    limit = max(40, int(max_chars))
    utterances: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or not _HAS_SPOKEN_CHAR.search(line):
            continue
        for m in _SENTENCE.finditer(line):
            sent = m.group(0).strip()
            if not sent or not _HAS_SPOKEN_CHAR.search(sent):
                continue
            if len(sent) <= limit:
                utterances.append(sent)
            else:
                utterances.extend(_split_long_clause(sent, limit))
    return utterances


def read_spans(text, unit):
    """Return [(start, end), ...] character spans to read.

    ``unit`` is 'Word' or 'Sentence'; anything else is treated as 'Paragraph'
    (mirrors the GUI, which only ever passes those three). Empty/whitespace-only
    spans are dropped. Pure — no widget, deterministic, unit-testable.
    """
    if not text:
        return []
    if unit == "Word":
        pattern = _WORD
    elif unit == "Sentence":
        pattern = _SENTENCE
    else:
        pattern = _PARAGRAPH
    spans = []
    for m in pattern.finditer(text):
        s, e = m.span()
        if text[s:e].strip():
            spans.append((s, e))
    return spans
