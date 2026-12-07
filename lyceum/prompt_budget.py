"""Context-window budget for the local model — measured, stated, and refused
when it does not fit.

Why this module exists
----------------------
`LocalBrain.ask()` and `.stream()` passed the user's text straight to Ollama.
There was no measurement, no warning and no refusal when the prompt exceeded
the context window. Ollama does not error on an over-long prompt: it **drops
the overflow and answers anyway**.

So past roughly a thousand words the owner received a confident, fluent reply
about text the model never read — no error, no truncation notice, and no way
to tell from the output that anything was missing. This is the silent-decline
family at its worst: not a refused action but a *wrong answer presented as a
right one*, on exactly the material the feature was pointed at.

The second half of the defect is that the ceiling was invisible even to
someone who knew it existed. The owner believed the limit was 200 words. It
is nowhere in the code; he had been working at a fifth of capacity. A budget
nobody can see is not a budget.

Token estimation
----------------
Estimating without a tokenizer is approximate, so the estimate is
deliberately **pessimistic** — it is better to refuse a prompt that would
just have fitted than to accept one that gets silently truncated. The model
is char/4 with a floor of one token per whitespace-separated word, which
tracks BPE behaviour closely enough for a guard: ordinary prose lands near
char/4, while number-heavy and punctuation-heavy text tokenizes worse and is
caught by the per-word floor.

Pure: no network, no Ollama, no Tk.
"""

from __future__ import annotations

from typing import NamedTuple

#: Reserved for the reply. Mirrors ``num_predict`` in ai_brain.LocalBrain.
DEFAULT_NUM_PREDICT = 512

#: Headroom for chat-template scaffolding (role markers, BOS/EOS) that the
#: prompt text itself does not contain but which still occupies the window.
TEMPLATE_OVERHEAD = 24

#: Words per token, used only to turn a token figure back into a word figure
#: for the message. Prose averages ~0.75 tokens/word.
WORDS_PER_TOKEN = 0.75


def estimate_tokens(text: str) -> int:
    """A pessimistic token count: max(chars/4, words)."""
    if not text:
        return 0
    chars = len(text)
    words = len(text.split())
    return max(1, int(chars / 4.0 + 0.5), words)


def words(text: str) -> int:
    return len(text.split()) if text else 0


class Budget(NamedTuple):
    num_ctx: int
    num_predict: int
    system_tokens: int
    overhead: int

    @property
    def prompt_tokens(self) -> int:
        """Tokens available to the user's text."""
        return max(0, self.num_ctx - self.num_predict
                   - self.system_tokens - self.overhead)

    @property
    def prompt_words(self) -> int:
        """The same ceiling expressed in words, which is the unit the owner
        thinks in. Rounded DOWN, so the stated figure is always safe."""
        return int(self.prompt_tokens * WORDS_PER_TOKEN)


def budget(num_ctx: int, system_text: str = "",
           num_predict: int = DEFAULT_NUM_PREDICT,
           overhead: int = TEMPLATE_OVERHEAD) -> Budget:
    return Budget(int(num_ctx), int(num_predict),
                  estimate_tokens(system_text), int(overhead))


class Check(NamedTuple):
    fits: bool
    tokens: int
    limit: int
    words_in: int
    words_limit: int

    @property
    def over_by_words(self) -> int:
        return max(0, self.words_in - self.words_limit)


def check(prompt: str, b: Budget) -> Check:
    return Check(fits=estimate_tokens(prompt) <= b.prompt_tokens,
                 tokens=estimate_tokens(prompt),
                 limit=b.prompt_tokens,
                 words_in=words(prompt),
                 words_limit=b.prompt_words)


def counter_label(prompt: str, b: Budget) -> str:
    """Live counter for the input box, so the ceiling is visible BEFORE the
    owner has written past it."""
    c = check(prompt, b)
    if c.words_in == 0:
        return "0 / ~%d words" % c.words_limit
    mark = "" if c.fits else "  \u26a0 too long"
    return "%d / ~%d words%s" % (c.words_in, c.words_limit, mark)


def refusal(prompt: str, b: Budget) -> str:
    """The refusal, with the numbers in it. Never a bare 'too long'.

    It names the real figures and both ways out, because 'split it' is not
    always the right answer — this machine's window is set small on purpose
    and the owner is entitled to know the knob exists.
    """
    c = check(prompt, b)
    return (
        "That request is about %d words (~%d tokens). This model can read "
        "about %d words (%d tokens) at a time, and the rest would be "
        "silently dropped - you would get a confident answer about text it "
        "never saw.\n\n"
        "Trim it by about %d words, split it into two requests, or raise the "
        "window with the SENTINEL_AI_NUM_CTX environment variable (it is set "
        "to %d to keep memory use low on this machine)."
        % (c.words_in, c.tokens, c.words_limit, c.limit,
           c.over_by_words, b.num_ctx)
    )
