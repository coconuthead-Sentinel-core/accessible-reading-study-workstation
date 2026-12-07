"""lyceum/password_strength.py — password/passphrase strength via
Shannon entropy (functional core).

Reviewed from *Microsoft 365 Certified: Fundamentals (MS-900)* — the
identity-and-security material — and proven in pseudocode before this
module was written (3 proofs / 20 checks — see
docs/wiki/Review-M365Certified.md).

The canonical CS foundation under "password strength" is SHANNON
ENTROPY (Claude Shannon, 1948): the number of BITS of information in a
string. It is the most universally-taught algorithm in the field —
strictly academic, recognized on every university campus. This module
computes two textbook entropy estimates and takes the attacker-
favorable minimum:

  1. Search-space bits  = len * log2(charset_size)   (brute-force view)
  2. Shannon bits       = ( -Σ p(c)*log2 p(c) ) * len   (information
     content — penalizes low-diversity strings like "aaaaaaaa")

PRIVACY / SAFETY (load-bearing): this is a PURE function. It performs NO
storage, NO network, NO logging. It analyzes a candidate string locally
and returns a score — it NEVER authenticates anywhere and NEVER persists
the input. That is the standard strength-meter design (e.g. zxcvbn) and
it matches this app's local-first, nothing-leaves-the-laptop ethos.

Public API:
    strength(s) -> {bits, band, crack_time, length, charset_size,
                    common, tips}
    charset_size / search_space_bits / shannon_bits / band_for
"""

from __future__ import annotations

import math
from collections import Counter

_LOWER = set("abcdefghijklmnopqrstuvwxyz")
_UPPER = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
_DIGIT = set("0123456789")

# A small illustrative common-password set — membership => heavy
# penalty. A production build could ship a larger list; the point here
# is the algorithm, not the corpus.
_COMMON = {
    "password", "password1", "123456", "12345678", "123456789",
    "qwerty", "qwerty123", "letmein", "admin", "welcome", "monkey",
    "111111", "000000", "iloveyou", "abc123", "dragon", "sunshine",
    "princess", "football", "changeme", "passw0rd",
}


def charset_size(s: str) -> int:
    """Size of the brute-force alphabet implied by the character classes
    present in ``s`` (lower 26 + upper 26 + digit 10 + symbol ~32)."""
    chars = set(s)
    size = 0
    if chars & _LOWER:
        size += 26
    if chars & _UPPER:
        size += 26
    if chars & _DIGIT:
        size += 10
    if any(c not in _LOWER and c not in _UPPER and c not in _DIGIT
           for c in chars):
        size += 32
    return size


def search_space_bits(s: str) -> float:
    """Brute-force entropy: len * log2(charset_size). 0 for empty/one-class."""
    n = charset_size(s)
    if not s or n <= 1:
        return 0.0
    return len(s) * math.log2(n)


def shannon_bits(s: str) -> float:
    """Shannon entropy of the actual character distribution scaled by
    length: H = -Σ p(c)*log2 p(c); total = H * len. Zero for a single
    repeated character."""
    if not s:
        return 0.0
    counts = Counter(s)
    n = len(s)
    h = -sum((c / n) * math.log2(c / n) for c in counts.values())
    return h * n


def band_for(bits: float) -> str:
    """Plain-language strength band for a bit-count."""
    if bits < 28:
        return "Very weak"
    if bits < 36:
        return "Weak"
    if bits < 60:
        return "Reasonable"
    if bits < 128:
        return "Strong"
    return "Very strong"


def _crack_time(bits: float) -> str:
    """Rough human label for offline guessing at ~1e10 guesses/second
    (expected = half the search space)."""
    if bits <= 0:
        return "instant"
    seconds = (2 ** min(bits, 200)) / 1e10 / 2
    if seconds < 1:
        return "instant"
    for name, step in (("seconds", 60), ("minutes", 60), ("hours", 24),
                       ("days", 365), ("years", 1000)):
        if seconds < step:
            return f"~{seconds:.0f} {name}"
        seconds /= step
    return "centuries+"


# ---------------------------------------------------------------------------
# GATE-28 P1/P2 (2026-12-06) — guessability, not character variety.
#
# Everything above this line measures how VARIED a string's characters are.
# That is not how passwords are broken. A cracker runs wordlists, keyboard
# walks, digit runs and leet substitutions long before it tries arbitrary
# characters, and the shipped meter modelled none of them. Measured, from the
# code above: the whole keyboard read top-to-bottom scored 186.1 bits and
# "cracks in centuries+". A person's name plus 1234 scored 70.0 and "Strong".
#
# The model below is the standard one (Wheeler, "zxcvbn: Low-Budget Password
# Strength Estimation", USENIX Security 2016), reduced to what the stdlib can
# carry: enumerate the patterns an attacker actually tries, give each a guess
# count, then find the CHEAPEST way to cover the whole string with them. Bits
# are log2 of that total. Anything the patterns do not explain falls back to
# brute force, so an unpredictable string is not punished.
#
# Deliberately NOT done here: shipping a full 30k-word frequency list. The
# corpus below is small and ranked, which is honest about its own limits --
# it catches the families that broke the owner's examples, and the panel says
# plainly that a clean score is not a guarantee.
# ---------------------------------------------------------------------------

#: Ranked: earlier entries are tried first by a real cracker, so they cost
#: fewer guesses. Rank IS the guess count.
_COMMON_RANKED = (
    "password", "123456", "12345678", "1234567", "qwerty", "abc123",
    "111111", "123123", "admin", "letmein", "welcome", "monkey", "dragon",
    "sunshine", "princess", "football", "iloveyou", "000000", "qwerty123",
    "passw0rd", "password1", "changeme", "superman", "baseball", "master",
    "shadow", "michael", "jennifer", "trustno1", "batman", "login",
    "starwars", "whatever", "freedom", "hello", "charlie", "jordan",
    "summer", "ginger", "hunter", "buster", "soccer", "harley", "ranger",
    "pepper", "daniel", "hannah", "thomas", "robert", "matthew", "jessica",
    "ashley", "amanda", "joshua", "andrew", "nicole", "chelsea", "biteme",
    "access", "flower", "secret", "cookie", "maggie", "jasper", "tigger",
    "purple", "orange", "yellow", "silver", "golden", "winter", "spring",
    "autumn", "august", "monday", "friday", "money", "love", "angel",
    "computer", "internet", "samsung", "google", "yahoo", "facebook",
)

#: Common English words. A phrase built from these is cheap to guess as a
#: SEQUENCE OF WORDS, which is the whole point -- character entropy cannot
#: see that "my password is password" is four tokens.
_WORDS_RANKED = (
    "the", "be", "to", "of", "and", "a", "in", "that", "have", "it", "for",
    "not", "on", "with", "he", "as", "you", "do", "at", "this", "but", "his",
    "by", "from", "they", "we", "say", "her", "she", "or", "an", "will", "my",
    "one", "all", "would", "there", "their", "what", "so", "up", "out", "if",
    "about", "who", "get", "which", "go", "me", "when", "make", "can", "like",
    "time", "no", "just", "him", "know", "take", "people", "into", "year",
    "your", "good", "some", "could", "them", "see", "other", "than", "then",
    "now", "look", "only", "come", "its", "over", "think", "also", "back",
    "after", "use", "two", "how", "our", "work", "first", "well", "way",
    "even", "new", "want", "because", "any", "these", "give", "day", "most",
    "us", "is", "was", "are", "been", "has", "had", "were", "said", "did",
    "test", "home", "house", "name", "life", "world", "school", "family",
    "friend", "water", "fire", "light", "night", "morning", "music", "book",
    "phone", "email", "game", "team", "city", "state", "country", "street",
    "river", "mountain", "forest", "garden", "window", "table", "chair",
    "horse", "battery", "staple", "correct", "coffee", "guitar", "orange",
    "purple", "silver", "rocket", "planet", "doctor", "nurse", "teacher",
    "driver", "worker", "market", "dollar", "number", "letter", "paper",
    "story", "movie", "happy", "angry", "quiet", "strong", "little", "great",
)

_KEYBOARD_RUNS = (
    "qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890",
    "qazwsxedcrfvtgbyhnujmikolp", "!@#$%^&*()",
)

_SEQUENCES = ("abcdefghijklmnopqrstuvwxyz", "0123456789")

_LEET = {"4": "a", "@": "a", "8": "b", "3": "e", "1": "l", "!": "i",
         "0": "o", "5": "s", "$": "s", "7": "t", "+": "t", "9": "g",
         "2": "z", "6": "g"}

#: Guesses charged for a word found in a ranked list, as a floor. A cracker
#: enumerating a wordlist pays its rank, not its character entropy.
_MIN_WORD_GUESSES = 2.0


def _deleet(s: str) -> str:
    return "".join(_LEET.get(c, c) for c in s.lower())


def _rank_in(token: str, corpus) -> float | None:
    """1-based rank of ``token`` in a ranked corpus, trying leet and case."""
    t = token.lower()
    for candidate in (t, _deleet(t)):
        try:
            return float(corpus.index(candidate) + 1)
        except ValueError:
            continue
    return None


def _run_match(sub: str, runs) -> bool:
    """True when ``sub`` (>=3 chars) is a straight run in ``runs``, either
    direction. Keyboard walks and alphabet/digit sequences both land here."""
    low = sub.lower()
    rev = low[::-1]
    for run in runs:
        if low in run or rev in run:
            return True
    return False


def _find_matches(s: str, user_tokens=()):
    """Every (start, end, guesses) an attacker could use to cover part of s."""
    out = []
    n = len(s)
    utoks = tuple(t.lower() for t in (user_tokens or ()) if t)
    for i in range(n):
        for j in range(i + 1, n + 1):
            sub = s[i:j]
            L = j - i
            if L < 3:
                continue
            # A token the attacker already knows about this person is nearly
            # free: a name, a pet, a birth year. This is why "<name> 1234"
            # must not score 70 bits.
            if utoks and _deleet(sub) in utoks:
                out.append((i, j, 10.0))
                continue
            r = _rank_in(sub, _COMMON_RANKED)
            if r is not None:
                out.append((i, j, max(_MIN_WORD_GUESSES, r)))
                continue
            r = _rank_in(sub, _WORDS_RANKED)
            if r is not None:
                # x2 for an unknown capitalisation pattern, as zxcvbn does.
                mult = 2.0 if sub != sub.lower() else 1.0
                out.append((i, j, max(_MIN_WORD_GUESSES, r) * mult))
                continue
            if _run_match(sub, _KEYBOARD_RUNS):
                # ~ (starting keys) x (2 directions) x length
                out.append((i, j, float(40 * 2 * L)))
                continue
            if _run_match(sub, _SEQUENCES):
                out.append((i, j, float(2 * 10 * L)))
                continue
            if len(set(sub)) == 1:                      # "aaaa"
                out.append((i, j, float(len(set(s)) * L)))
    return out


def guess_estimate(s: str, user_tokens=()) -> float:
    """Expected guesses to reach ``s``, by cheapest pattern cover.

    Dynamic programming: ``best[k]`` is the fewest guesses that explain the
    first k characters. Each character may always be covered by brute force
    at the cost of the alphabet in play, so a string with no recognisable
    pattern is scored exactly as the old model scored it.
    """
    if not s:
        return 1.0
    n = len(s)
    per_char = float(max(2, charset_size(s)))
    best = [float("inf")] * (n + 1)
    best[0] = 1.0
    matches = _find_matches(s, user_tokens)
    by_end = {}
    for i, j, g in matches:
        by_end.setdefault(j, []).append((i, g))
    for k in range(1, n + 1):
        best[k] = best[k - 1] * per_char          # brute force this character
        for i, g in by_end.get(k, ()):
            # x2 per extra piece: the attacker must also guess the ARRANGEMENT.
            cand = best[i] * g * 2.0
            if cand < best[k]:
                best[k] = cand
    return max(1.0, best[n])


def guess_bits(s: str, user_tokens=()) -> float:
    """log2 of :func:`guess_estimate` — the honest bit count."""
    return math.log2(guess_estimate(s, user_tokens))


def _pattern_notes(s: str, user_tokens=()):
    """Plain-language reasons the score is low, for the tips list."""
    notes = []
    low = _deleet(s)
    if any(_run_match(s[i:i + 4], _KEYBOARD_RUNS)
           for i in range(max(0, len(s) - 3))):
        notes.append("Contains a keyboard pattern (like 'qwerty' or 'asdf') "
                     "— crackers try those first.")
    if any(_run_match(s[i:i + 4], _SEQUENCES)
           for i in range(max(0, len(s) - 3))):
        notes.append("Contains a straight run (like '1234' or 'abcd').")
    if any(w in s.lower() or w in low
           for w in _COMMON_RANKED[:40] if len(w) >= 4):
        notes.append("Contains a well-known password — even spelled with "
                     "numbers for letters, that is the first thing tried.")
    utoks = [t for t in (user_tokens or ()) if t and t.lower() in low]
    if utoks:
        notes.append("Contains something someone could know about you — "
                     "a name or a date is almost free to guess.")
    return notes


def strength(s: str, user_tokens=()) -> dict:
    """Estimate password/passphrase strength. Pure, local, no storage.

    Returns a dict:
        bits          float   information bits (attacker-favorable min)
        band          str     "Very weak" … "Very strong"
        crack_time    str     rough offline-guessing label
        length        int
        charset_size  int
        common        bool    is a well-known password
        tips          [str]   actionable guidance
    """
    s = s or ""
    if not s:
        return {"bits": 0.0, "band": "Very weak", "crack_time": "instant",
                "length": 0, "charset_size": 0, "common": False,
                "tips": ["Enter a password to analyze."]}
    # GATE-28 P1: the character-entropy pair is now only an UPPER BOUND.
    # The real figure is how few guesses a pattern-aware attacker needs.
    bits = min(search_space_bits(s), shannon_bits(s),
               guess_bits(s, user_tokens))
    # GATE-28 P2: membership was `s.lower() in _COMMON` against 21 entries --
    # exact match only, so "password123" and "Password" both read as unknown,
    # and "1234567" was missing from the list entirely while 123456 and
    # 12345678 were present. Substring and leet-normalised now.
    # Check BOTH forms: _deleet maps digits to letters, so a purely
    # numeric password like "1234567" de-leets to "lzeasgt" and would
    # never match the digit entries. Caught by
    # test_1234567_is_recognised_as_common -- and 1234567 is exactly the
    # entry the original 21-item list was missing, while 123456 and
    # 12345678 were both present.
    low_raw, low_leet = s.lower(), _deleet(s)
    common = (s.lower() in _COMMON
              or any(w in low_raw or w in low_leet
                     for w in _COMMON_RANKED if len(w) >= 4))
    if common:
        bits = min(bits, 8.0)          # a known password is effectively free
    tips = []
    if len(s) < 12:
        tips.append("Use at least 12 characters — length matters most.")
    if charset_size(s) < 62:
        tips.append("Mix upper- and lower-case, digits, and symbols.")
    if common:
        tips.append("This is a well-known password — choose something unique.")
    tips.extend(_pattern_notes(s, user_tokens))
    if len(set(s)) < max(1, len(s) // 2):
        tips.append("Avoid repeated characters.")
    if not tips:
        tips.append("Strong — a passphrase of several random words is "
                    "even better.")
    return {"bits": round(bits, 1) or 0.0, "band": band_for(bits),
            "crack_time": _crack_time(bits), "length": len(s),
            "charset_size": charset_size(s), "common": common,
            "tips": tips}
