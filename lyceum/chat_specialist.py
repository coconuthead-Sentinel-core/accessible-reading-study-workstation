"""lyceum/chat_specialist.py — pure kernel for the Calm Local Specialist AI Chat (Batch 14 · Q54 Path 1).

Why this module exists
----------------------
A small onboard model (e.g. ``llama3.2:3b`` at ``num_ctx=2048``) only holds
~1,000 words of total input once the reply reserve and system prompt are
subtracted. Dumping up to six unbounded background sources (Library + OneDrive
+ Attachment + Card Grid + Planner + Web Search) silently overflowed Ollama's
context window, causing drift and hallucinations, while sending zero prior
turns caused total amnesia on follow-ups.

This module is the pure, zero-Tk, zero-Ollama contract for Path 1:
1. One explicit single-focus ``Look in:`` source selector (default: just the
   user's message — zero hidden book flooding).
2. Four focused Small-Model Quick Jobs tuned for a 3B model.
3. One strict total-budget turn assembler (``assemble_local_turn``) using
   ``lyceum.prompt_budget`` as the single source of truth so
   ``system + chosen context + up to 2 recent turns + user prompt`` NEVER
   exceeds the model's window silently.
4. A live word-budget meter helper (``budget_meter_state``) and honest
   Local Specialist welcome message.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from lyceum import prompt_budget as _pb

#: Single-focus context sources for the "Look in:" picker.
LOOK_IN_SOURCES: tuple[tuple[str, str], ...] = (
    ("none", "💬 Just my message"),
    ("cards", "🗂 My Card Grid"),
    ("library", "📚 My Library"),
    ("file", "📎 Attached file"),
)

_SOURCE_KEY_BY_LABEL: dict[str, str] = {
    label: key for key, label in LOOK_IN_SOURCES
}
_SOURCE_LABEL_BY_KEY: dict[str, str] = {
    key: label for key, label in LOOK_IN_SOURCES
}

#: Four one-click Small-Model Quick Jobs: (key, button_label, default_source, starter_prefix).
QUICK_JOBS: tuple[tuple[str, str, str, str], ...] = (
    (
        "tidy",
        "🧹 Tidy text",
        "none",
        "Fix spelling and grammar while keeping my meaning:\n\n",
    ),
    (
        "keypoints",
        "✂ Key points",
        "none",
        "Pull out 3 short, plain-English key points:\n\n",
    ),
    (
        "title",
        "🏷 Title note",
        "none",
        "Give this note one short, clear title (5 words or less):\n\n",
    ),
    (
        "find_card",
        "🗂 Find card",
        "cards",
        "Look on my cards and answer clearly (name the card address):\n\n",
    ),
)

_JOB_BY_KEY: dict[str, tuple[str, str, str, str]] = {
    job[0]: job for job in QUICK_JOBS
}

#: Concise, honest system prompt built for a small local 3B model.
LOCAL_SPECIALIST_SYSTEM: str = (
    "You are the calm onboard Local Specialist inside Sentinel Forge, running "
    "privately on the user's laptop. Stay focused on the single task asked. "
    "Use short, plain English. Only cite facts that appear in the provided "
    "context or conversation; if a detail is missing or you are unsure, say so "
    "plainly instead of guessing."
)

#: Per-turn role/framing overhead reserved when counting prior chat turns.
_TURN_FRAMING_TOKENS = 8
#: Marker appended whenever retrieved context is trimmed to fit the window.
TRIM_MARKER = " … [trimmed to fit local window]"
#: Maximum font size for the compact 2-line AI Chat composer (Q55).
#: Keeps OpenDyslexic / chosen accessible family while preventing a zoomed
#: 28-32pt input box from ballooning past 300px on 175% High-DPI and crushing
#: Chat History (which scales freely all the way to 32pt).
INPUT_MAX_FONT_SIZE = 16


def input_legibility_spec(
    spec: dict, max_size: int = INPUT_MAX_FONT_SIZE
) -> dict:
    """Derive a compact composer legibility spec from the active Study preset.

    Honors the owner's chosen accessible font family (e.g. OpenDyslexic) while
    capping size to ``max_size`` (at least 12pt per BDA minimum) and compact
    2px line spacing so the 2-line composer never crushes Chat History.
    """
    raw_size = spec.get("size") if isinstance(spec, dict) else 14
    try:
        sz = int(raw_size)
    except (TypeError, ValueError):
        sz = 14
    fam = (spec.get("family") if isinstance(spec, dict) else None) or "Segoe UI"
    return {
        "family": str(fam),
        "size": min(int(max_size), max(12, sz)),
        "spacing1": 2,
        "spacing3": 2,
        "wrap": "word",
    }


def source_key_for_label(label: str) -> str:
    """Map a UI 'Look in:' label back to its canonical source key."""
    return _SOURCE_KEY_BY_LABEL.get((label or "").strip(), "none")


def source_label_for_key(key: str) -> str:
    """Map a canonical source key to its UI 'Look in:' label."""
    return _SOURCE_LABEL_BY_KEY.get((key or "").strip(), LOOK_IN_SOURCES[0][1])


def apply_quick_job(job_key: str, current_draft: str) -> tuple[str, str]:
    """Apply one of the 4 Small-Model Quick Jobs without losing user text.

    If ``current_draft`` already begins with another quick-job starter, swap
    the starter cleanly instead of stacking prefixes. Returns
    ``(updated_draft, recommended_source_key)``.
    """
    if job_key not in _JOB_BY_KEY:
        raise ValueError(f"unknown quick job {job_key!r}")
    _k, _lbl, target_source, starter = _JOB_BY_KEY[job_key]
    body = (current_draft or "").strip()
    for _ok, _olbl, _osrc, prefix in QUICK_JOBS:
        p_strip = prefix.strip()
        if body.startswith(p_strip):
            body = body[len(p_strip):].lstrip()
            break
    if not body:
        return starter, target_source
    return f"{starter}{body}", target_source


def trim_to_token_budget(
    text: str,
    max_tokens: int,
    marker: str = TRIM_MARKER,
) -> tuple[str, bool]:
    """Trim ``text`` at a word boundary so ``estimate_tokens(out) <= max_tokens``.

    Returns ``(result_text, was_trimmed)``. Never silently drops text without
    appending ``marker`` when room allows.
    """
    raw = (text or "").strip()
    if not raw:
        return "", False
    cap = max(0, int(max_tokens))
    if cap == 0:
        return "", True
    if _pb.estimate_tokens(raw) <= cap:
        return raw, False

    words = raw.split()
    marker_toks = _pb.estimate_tokens(marker)
    if cap <= marker_toks:
        # Extreme tight budget: take the longest prefix that fits bare.
        lo, hi = 0, len(words)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            cand = " ".join(words[:mid])
            if _pb.estimate_tokens(cand) <= cap:
                lo = mid
            else:
                hi = mid - 1
        return (" ".join(words[:lo]), True) if lo > 0 else ("", True)

    lo, hi = 0, len(words)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        cand = (" ".join(words[:mid]) + marker).strip()
        if _pb.estimate_tokens(cand) <= cap:
            lo = mid
        else:
            hi = mid - 1
    if lo == 0:
        return "", True
    return " ".join(words[:lo]) + marker, True


@dataclass(frozen=True)
class TurnPlan:
    """Complete, strictly budgeted package for one Local Specialist turn."""
    fits: bool
    system_text: str
    history: tuple[tuple[str, str], ...]
    user_prompt: str
    context_text: str
    used_tokens: int
    limit_tokens: int
    context_trimmed: bool
    history_turns_kept: int
    refusal_text: str


def assemble_local_turn(
    user_prompt: str,
    *,
    budget: _pb.Budget,
    system_text: str = LOCAL_SPECIALIST_SYSTEM,
    context_text: str = "",
    history_turns: Sequence[tuple[str, str]] = (),
    max_history_turns: int = 2,
) -> TurnPlan:
    """Pack user prompt + single Look-In context + up to 2 prior turns strictly
    inside ``budget.prompt_tokens``.

    Guarantees:
    - If ``user_prompt`` alone exceeds ``budget.prompt_tokens``, ``fits`` is
      ``False`` and ``refusal_text`` names the exact word ceiling so the caller
      never sends a prompt Ollama would silently chop.
    - Whenever ``fits`` is ``True``, ``used_tokens <= budget.prompt_tokens``
      (including context and all kept history turns).
    """
    prompt = (user_prompt or "").strip()
    limit = max(0, int(budget.prompt_tokens))
    user_toks = _pb.estimate_tokens(prompt)
    if user_toks > limit:
        return TurnPlan(
            fits=False,
            system_text=system_text,
            history=(),
            user_prompt=prompt,
            context_text="",
            used_tokens=user_toks,
            limit_tokens=limit,
            context_trimmed=False,
            history_turns_kept=0,
            refusal_text=_pb.refusal(prompt, budget),
        )

    remaining = limit - user_toks
    recent: list[tuple[str, str]] = []
    if max_history_turns > 0 and history_turns:
        for u_txt, a_txt in list(history_turns)[-int(max_history_turns):]:
            u_clean = (u_txt or "").strip()
            a_clean = (a_txt or "").strip()
            if u_clean and a_clean:
                recent.append((u_clean, a_clean))

    # 1. Single Look-In context gets up to 70% of remaining room (100% if no
    #    history yet), explicitly trimmed & marked if larger than its share.
    raw_ctx = (context_text or "").strip()
    if raw_ctx:
        # Small wrapper overhead for "\n\nContext:\n" in ai_brain.
        ctx_overhead = 4
        avail_for_ctx = remaining if not recent else int(remaining * 0.70)
        ctx_cap = max(0, avail_for_ctx - ctx_overhead)
        final_ctx, ctx_trimmed = trim_to_token_budget(raw_ctx, ctx_cap)
        if final_ctx:
            remaining -= _pb.estimate_tokens(final_ctx) + ctx_overhead
    else:
        final_ctx, ctx_trimmed = "", False

    # 2. Keep newest conversation turns inside whatever token room remains.
    kept_pairs: list[tuple[str, str]] = []
    for u_txt, a_txt in reversed(recent):
        cost = _pb.estimate_tokens(u_txt) + _pb.estimate_tokens(a_txt) + _TURN_FRAMING_TOKENS
        if cost <= remaining:
            kept_pairs.insert(0, (u_txt, a_txt))
            remaining -= cost
        else:
            break

    flat_history: list[tuple[str, str]] = []
    for u_txt, a_txt in kept_pairs:
        flat_history.append(("user", u_txt))
        flat_history.append(("assistant", a_txt))

    used = limit - remaining
    return TurnPlan(
        fits=True,
        system_text=system_text,
        history=tuple(flat_history),
        user_prompt=prompt,
        context_text=final_ctx,
        used_tokens=used,
        limit_tokens=limit,
        context_trimmed=ctx_trimmed,
        history_turns_kept=len(kept_pairs),
        refusal_text="",
    )


def budget_meter_state(prompt: str, budget: _pb.Budget) -> tuple[str, str]:
    """Return ``(label_text, level)`` for the live AI Chat word meter.

    ``level`` is ``"ok"`` (< 80%), ``"warn"`` (80%–100%), or ``"over"``.
    """
    c = _pb.check(prompt or "", budget)
    if c.words_in == 0:
        return f"0 / ~{c.words_limit:,} words", "ok"
    if not c.fits:
        return f"{c.words_in:,} / ~{c.words_limit:,} words  ⚠ too long", "over"
    if c.limit > 0 and (c.tokens / float(c.limit)) >= 0.80:
        return f"{c.words_in:,} / ~{c.words_limit:,} words  · nearly full", "warn"
    return f"{c.words_in:,} / ~{c.words_limit:,} words", "ok"


def build_welcome_message(model: str, words_limit: int) -> str:
    """Honest, calm arrival card explaining the Local Specialist's real lane."""
    return (
        f"I am {model}, your offline Local Specialist on this laptop "
        f"(safe budget: ~{words_limit:,} words per turn).\n\n"
        "WHAT I DO BEST — short, single-job tasks: click a Quick Job below "
        "(Tidy text, Key points, Title note, Find card), or ask one clear "
        "question. I remember our last 2 exchanges until you press Clear Chat.\n\n"
        "ONE FOCUS AT A TIME — use the 'Look in:' picker below to choose "
        "whether I read Just your message, your Card Grid, your Library, or "
        "one Attached file, so my small memory never overflows.\n\n"
        "BE CAREFUL — for deep life/finance/medical coaching or live web "
        "research, double-check anything important or use a full cloud model."
    )
