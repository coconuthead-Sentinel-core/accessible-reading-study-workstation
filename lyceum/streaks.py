"""Two-lapse streak protocol — the pure kernel behind "Never Miss Twice".

One missed day is a LAPSE, not a broken chain: the banner encourages
(self-compassion after a lapse predicts faster recovery — Neff, 2003,
*Self and Identity*). Only a SECOND consecutive miss escalates to a
fresh-start reset prompt (fresh-start effect — Dai, Milkman & Riis, 2014,
*Management Science*) that asks for an exact time, because specific
if-then plans beat vague intent (implementation intentions —
Gollwitzer & Sheeran, 2006, meta-analysis, d≈0.65).

Pure logic — no Tk, no I/O. The Never-Miss-Twice window feeds it three
booleans and paints whatever comes back.
"""
from __future__ import annotations

# Banner severity levels, mildest -> strongest.
GREEN = "GREEN"    # done today
OK = "OK"          # nothing due yet; neutral nudge
AMBER = "AMBER"    # one lapse; encouragement, never shame
RED = "RED"        # two consecutive lapses; fresh-start protocol


def classify_lapse(done_today: bool, missed_yesterday: bool,
                   missed_day_before: bool) -> str:
    """Classify the streak state. Precedence: today's completion wins,
    then a clean yesterday, then one lapse, then two."""
    if done_today:
        return "done_today"
    if not missed_yesterday:
        return "active"
    if not missed_day_before:
        return "first_miss"
    return "recovery"


def lapse_message(state: str, streak: int, best: int,
                  at_time=None) -> tuple[str, str]:
    """(banner_text, level) for a streak state.

    first_miss is deliberately shame-free: a rest day framing with an
    immediate, doable action. recovery offers the implementation-intention
    form (Gollwitzer & Sheeran) rather than "try harder".

    GATE-27 S1 / Law 4 -- this used to print the literal blank
    ``"At ___ I will do this habit."``. There was no control anywhere that
    accepted a time and no column that stored one: ``habits`` carried
    ``cue`` (Clear's habit-stacking anchor, "After I X, I will Y") and
    nothing else. The coaching text implemented one theory and the data
    model implemented another. The owner read the instruction and went
    looking for the field. An instruction the user CANNOT follow is worse
    than a dead button -- a dead button looks broken, while this reads to
    the user as their own failure. ``at_time`` is now a real stored value,
    and the banner either asks for it by naming the field that takes it,
    or reads it back.

    GATE-27 S2 / Law 5 -- "missed" here means only that no row exists in
    ``habit_marks``, which records completions and nothing else. It does
    not mean the owner failed; it means nobody clicked. A night-shift
    worker who simply did not open the app was being told he had broken
    his chain. The wording now states what is actually known.
    """
    if state == "done_today":
        return ("✅ Done today. The chain grows.", GREEN)
    if state == "active":
        return ("Keep the chain alive — green dot today.", OK)
    if state == "first_miss":
        return ("🟡 No check-in recorded yesterday — that is a gap in the "
                "log, not a broken chain. Mark it today and the streak "
                "keeps going.", AMBER)
    # recovery — no completion recorded on either of the last two days
    if at_time:
        return ("🔴 Fresh start. No check-in recorded for two days. "
                f"Your plan says {at_time} — is that still the right time? "
                "Change it below if the hour stopped fitting.", RED)
    return ("🔴 Fresh start. No check-in recorded for two days. Give the "
            "habit an exact time in the “At what time?” field below — a "
            "plan with an hour in it beats more willpower.", RED)
