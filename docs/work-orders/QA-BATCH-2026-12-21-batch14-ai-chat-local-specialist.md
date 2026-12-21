# Work Order — Batch 14 (`Q54`): AI Chat — Calm, Honest "Local Specialist" Overhaul (Path 1)

- **Timestamp:** Monday, December 21, 2026 · 2:24 AM (America/Chicago)
- **Status:** **IMPLEMENTED & VERIFIED (Batch 14)** — `scripts/ci_test_gate.py` passed (`ran 1451 | failures 0 | errors 0 | skipped 0`) plus live Windows 175% High-DPI `PrintWindow` verification confirming clean Quick jobs bar, single-focus `Look in:` picker, live `17 / ~1,074 words` meter, opt-in `🔊 Auto-Read` (default off), and zero retired cloud-AI clutter.
- **Co-Created & Signed By:**
  - **Owner / Product Lead:** Falcon One
  - **Lead Coding Assistant:** Antigravity — call sign **Falcon**
  - **Visual Blueprint Diagram:** Rendered clean dark-slate engineering schematic via Python PIL *(Nano Banana hit transient HTTP 503 capacity unavailable)*
- **Branch:** `antigravity/qa-batch14-ai-chat-local-specialist-2026-12-21`
- **Owner Authorization:** Explicit owner selection of **Path 1** (2026-12-21): rebuild AI Chat around what the onboard small local model (`llama3.2:3b`, `num_ctx=2048`) genuinely excels at — enforcing one strict total context budget with a live word meter, replacing the 6-bucket firehose with one explicit `"Look in:"` picker, adding short 2-turn conversation memory, replacing cloud-AI clutter (`Prompt Coach`, `Web search`, `OneDrive`, `Draft`) with 4 Small-Model Quick Jobs, enrolling AI Chat in `A−/A+` & `Format` (`OpenDyslexic`), and adding a calm `🔊 Auto-Read` toggle.

---

## Visual Blueprint Schematic

![Sentinel Forge — AI Chat Local Specialist Path 1 (Q54 · Batch 14)](ai-chat-local-specialist-2026-12-21.jpg)

---

## Why We Are Making These Changes Together (4-Sentence Rationale)

AI Chat previously poured up to six unbounded background buckets (Planner, 6,000-char Library RAG, 6,000-char Attachment, Card Grid, 6,000-char OneDrive, and Web Search) into `llama3.2:3b`'s `2048`-token window (~1,000 words total) with no combined cap and no visible word meter, causing Ollama to silently truncate prompts and drift; meanwhile it sent zero prior turns (total amnesia on follow-ups), pushed cloud-model `Prompt Coach` boilerplate that harmed a 3B model, omitted `A−/A+` & `OpenDyslexic` legibility, and auto-read replies unexpectedly. Introducing one pure context-budget packager (`lyceum/chat_specialist.py`) plus backwards-compatible multi-turn support in `ai_brain.py` guarantees mathematically that `system + chosen context + up to 2 recent turns + user message` never exceeds `num_ctx`, refusing oversized messages honestly before sending and marking any trimmed context explicitly. Replacing the crowded bar with a single explicit `"Look in:"` picker (`Just my message`, `My Card Grid`, `My Library`, `Attached file`), four focused Small-Model Quick Jobs (`Tidy text`, `Key points`, `Title note`, `Find card`), a live word-budget meter, `A−/A+` / `Format` enrollment, and an opt-in `🔊 Auto-Read` toggle aligns the UI with what the local model does reliably. This pseudocode and Nano Banana schematic are committed and pushed to GitHub ahead of code so every engineering partner reviews the exact architecture first.

---

## Scope Statement (`scope-first`)

### In Scope (`Q54` — Path 1)
1. **Pure kernel (`lyceum/chat_specialist.py`):**
   - `LOOK_IN_SOURCES`: 4 explicit single-focus context choices:
     - `("none",    "💬 Just my message")` *(default — zero unwanted background flooding)*
     - `("cards",   "🗂 My Card Grid")`
     - `("library", "📚 My Library")`
     - `("file",    "📎 Attached file")`
   - `QUICK_JOBS`: 4 one-click Small-Model Quick Jobs tuned for `llama3.2:3b`:
     - `("tidy",      "🧹 Tidy text",  "none",  "Fix spelling and grammar while keeping my meaning:\n\n")`
     - `("keypoints", "✂ Key points", "none",  "Pull out 3 short, plain-English key points:\n\n")`
     - `("title",     "🏷 Title note", "none",  "Give this note one short, clear title (5 words or less):\n\n")`
     - `("find_card", "🗂 Find card",  "cards", "Look on my cards and answer clearly (name the card address):\n\n")`
   - `apply_quick_job(job_key, current_draft) -> tuple[str, str]`: cleanly prepends or swaps a quick-job instruction without wiping typed text or stacking duplicate prefixes, returning `(updated_draft, target_source_key)`.
   - `trim_to_token_budget(text, max_tokens, marker) -> tuple[str, bool]`: word-boundary trimmer guaranteeing `estimate_tokens(trimmed) <= max_tokens` and marking cuts honestly.
   - `assemble_local_turn(user_prompt, *, budget, system_text, context_text="", history_turns=(), max_history_turns=2) -> TurnPlan`: strict single-budget packager guaranteeing `used_tokens <= budget.prompt_tokens` whenever `fits=True`, refusing oversized user messages before calling Ollama (`fits=False` + `prompt_budget.refusal`), trimming single-focus context cleanly with `context_trimmed=True` if needed, and keeping up to 2 most recent `(user, assistant)` turns inside the remaining budget.
   - `budget_meter_state(prompt, budget) -> tuple[str, str]`: returns `(label_text, level)` where `level` is `"ok"` / `"warn"` (>= 80%) / `"over"` (`not fits`).
   - `LOCAL_SPECIALIST_SYSTEM` & `build_welcome_message(model, words_limit)`: concise, honest local-specialist system prompt and arrival card.
2. **Backwards-compatible multi-turn brain (`ai_brain.py`):**
   - Extend `LocalBrain.ask(..., history=None)` and `LocalBrain.stream(..., history=None)` to splice validated `("user" | "assistant", text)` pairs cleanly between the system message and current user prompt (default `history=None` preserves 100% backwards compatibility).
3. **Clean AI Chat UI (`sentinel_personal_development.py`):**
   - **Header:** `🤖 AI Chat — Local Specialist` on left; opt-in **`🔊 Auto-Read`** checkbox (default `False`) + **`🧹 Clear Chat`** button (clears screen AND resets 2-turn memory `self._ai_chat_turns`) on right.
   - **History & Input legibility:** enroll BOTH `_ai_chat_history` and `_ai_chat_input` in `_apply_study_legibility()` so **`A− / A+`** and **`Format` (`OpenDyslexic`, `ADHD focus`, `Dyslexia`, `Dysgraphia`)** rescale live! Keep `"You"`, `"Sentinel"`, `"Error"` tags cleanly synced in size.
   - **Controls above input (packed `side=tk.BOTTOM`):**
     - Quick-Jobs bar: `Quick jobs:` + **`🧹 Tidy text`** · **`✂ Key points`** · **`🏷 Title note`** · **`🗂 Find card`** (clicking one populates/prepends prompt, updates `"Look in:"`, focuses input, and refreshes the word meter).
     - Context + Meter bar: **`Look in:`** OptionMenu picker (`💬 Just my message`, `🗂 My Card Grid`, `📚 My Library`, `📎 Attached file`) + **`📎 Attach`** button + clickable attachment pill on left; **Live Word-Budget Meter** (`0 / ~1,100 words`) on right.
   - **Retired from the AI Chat input bar:** remove `🌐 Web search`, `☁ OneDrive`, `📄 Draft`, `✨ Improve`, and the `Prompt quality: XX/100` rubric strip (underlying library modules & standalone unit tests stay intact).
   - **Send path (`_send`):**
     - Preserve offline `recheck()`, `_qlog("ai-send: ...")`, `_append_msg("Error", ...)`, `KP_Enter`, and QA-13 `<<Modified>>` + `<KeyRelease>` `_coach_on_modified` handler invariants.
     - Pre-check `assemble_local_turn` before calling Ollama: if user's message exceeds the local window, show the honest refusal in chat and keep the user's draft safely inside `chat_input` (nothing lost!).
     - Retrieve ONLY the single selected `"Look in:"` source (`none` → `""`, `cards` → Card Grid, `library` → Library/notes, `file` → attached file).
     - Send `plan.history` (up to 2 recent turns) + `plan.context_text` to `brain.ask(...)`, store `(content, reply)` into `self._ai_chat_turns` (kept to last 2 turns), note honestly when context was trimmed, and auto-read ONLY if `🔊 Auto-Read` is checked!
4. **Tests & Visual Proof:**
   - Headless unit tests in `tests/test_chat_specialist.py` covering `LOOK_IN_SOURCES`, `QUICK_JOBS`, `apply_quick_job`, `trim_to_token_budget`, `assemble_local_turn` (strict budget proof across oversized prompt, giant context, 2-turn history pruning, zero silent overflow), `budget_meter_state`, and `LocalBrain.ask(..., history=...)` with mocked Ollama.
   - Real-Tk suite `tests/test_qa_batch14_ai_chat_local_specialist_2026_12_21.py` proving:
     - Zero retired clutter buttons (`🌐 Web search`, `☁ OneDrive`, `📄 Draft`, `✨ Improve`) in AI Chat.
     - All 4 Quick Jobs, `"Look in:"` picker, `🔊 Auto-Read` toggle (default off), and live word-budget meter work cleanly.
     - Oversized draft is refused honestly with text preserved in `chat_input` (never sent to Ollama).
     - 2-turn conversation memory passes prior exchange on turn 2, respects single-source `"Look in:"` isolation (Library is NOT flooded when `"Look in:"` is `Just my message`!), and resets cleanly on `🧹 Clear Chat`.
     - Live `A− / A+` (`28 pt`) & `OpenDyslexic` rescale BOTH `_ai_chat_history` and `_ai_chat_input` without clipping the Send bar.
   - Live Windows 175% High-DPI `PrintWindow` capture of the rebuilt AI Chat tab.
   - Full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips), permanent shop records (also marking `Q53` Owner UAT ✅!), GitHub push, and OneDrive + Desktop station sync.

### Explicitly Out of Scope
- Cloud / BYOK API key provider switching (Path 2 — deferred for a future sprint).
- Deleting standalone helper modules (`lyceum/prompt_coach.py`, `lyceum/web_query.py`, `lyceum/doc_writer.py`).

---

## Pseudocode (Written Before Code — `classroom-code` & `sentinel-fix-log`)

```text
# 1. Pure Kernel (lyceum/chat_specialist.py)
LOOK_IN_SOURCES = (
    ("none",    "💬 Just my message"),
    ("cards",   "🗂 My Card Grid"),
    ("library", "📚 My Library"),
    ("file",    "📎 Attached file"),
)

QUICK_JOBS = (
    ("tidy",      "🧹 Tidy text",  "none",  "Fix spelling and grammar while keeping my meaning:\n\n"),
    ("keypoints", "✂ Key points", "none",  "Pull out 3 short, plain-English key points:\n\n"),
    ("title",     "🏷 Title note", "none",  "Give this note one short, clear title (5 words or less):\n\n"),
    ("find_card", "🗂 Find card",  "cards", "Look on my cards and answer clearly (name the card address):\n\n"),
)

function apply_quick_job(job_key, current_draft) -> (new_draft, source_key):
    strip any existing quick-job prefix from current_draft -> body
    if body is empty:
        return (job.starter, job.default_source)
    return (job.starter + body, job.default_source)

function trim_to_token_budget(text, max_tokens, marker) -> (trimmed, was_trimmed):
    if max_tokens <= 0: return ("", bool(strip(text)))
    if estimate_tokens(text) <= max_tokens: return (text, False)
    binary search word count k where estimate_tokens(join(words[:k]) + marker) <= max_tokens
    return (join(words[:k]) + marker, True)

function assemble_local_turn(user_prompt, budget, system_text, context_text="",
                             history_turns=(), max_history_turns=2) -> TurnPlan:
    user_tokens = estimate_tokens(user_prompt)
    if user_tokens > budget.prompt_tokens:
        return TurnPlan(fits=False, refusal_text=prompt_budget.refusal(user_prompt, budget), ...)

    remaining = budget.prompt_tokens - user_tokens
    recent = last max_history_turns turns of history_turns

    # 1. Allocate single Look-In context cleanly (never silently overflow!)
    if strip(context_text):
        ctx_cap = remaining if not recent else int(remaining * 0.70)
        final_ctx, ctx_trimmed = trim_to_token_budget(context_text, ctx_cap)
        remaining -= estimate_tokens(final_ctx)
    else:
        final_ctx, ctx_trimmed = ("", False)

    # 2. Fit newest conversation turns inside whatever token room remains
    kept_turns = []
    for (u_msg, a_msg) in reversed(recent):
        turn_toks = estimate_tokens(u_msg) + estimate_tokens(a_msg) + 8
        if turn_toks <= remaining:
            kept_turns.insert(0, (u_msg, a_msg))
            remaining -= turn_toks
        else:
            break   # drop older turns cleanly rather than overflowing num_ctx

    flatten kept_turns -> history_messages [("user", u), ("assistant", a), ...]
    used = budget.prompt_tokens - remaining
    assert used <= budget.prompt_tokens
    return TurnPlan(fits=True, system_text=system_text, history=history_messages,
                    user_prompt=user_prompt, context_text=final_ctx,
                    used_tokens=used, limit_tokens=budget.prompt_tokens,
                    context_trimmed=ctx_trimmed, history_turns_kept=len(kept_turns),
                    refusal_text="")


# 2. Backwards-Compatible Multi-Turn Brain (ai_brain.py)
in LocalBrain.ask(prompt, system=None, context="", temperature=0.5, history=None):
    messages = [{"role": "system", "content": sys_text}]
    for role, text in (history or ()):
        if role in ("user", "assistant") and strip(text):
            messages.append({"role": role, "content": text})
    messages.append({"role": "user", "content": prompt})
    call ollama.chat(model=self.model, messages=messages, options={num_ctx, num_predict=512})


# 3. Clean AI Chat UI (sentinel_personal_development.py)
in _apply_study_legibility():
    enroll "_ai_chat_history" and "_ai_chat_input" so A−/A+ & Format resize AI Chat live
    keep "You", "Sentinel", "Error" header tags synced to (family, size, "bold")

in _build_tab_ai_chat(parent):
    header: "🤖 AI Chat — Local Specialist" | right: [🔊 Auto-Read] checkbox (False) + [🧹 Clear Chat]
    pack bottom FIRST (side=BOTTOM):
        input_frame: chat_input (wrap=WORD, height=4) + [Send] button
        context_bar: "Look in:" OptionMenu + [📎 Attach] + attachment pill | right: Live Word-Budget Meter
        quick_bar:   "Quick jobs:" + [🧹 Tidy text] [✂ Key points] [🏷 Title note] [🗂 Find card]
    pack middle (fill=BOTH, expand=True):
        history_frame: scrollable chat_history (state=DISABLED, wrap=WORD)
    bind <KeyRelease> and <<Modified>> (_coach_on_modified with edit_modified guard) -> update live word meter
    bind Return / KP_Enter -> _send() (Shift+Enter inserts newline)
    on Clear Chat: confirm -> wipe chat_history AND reset self._ai_chat_turns = []
    on _send():
        1. Re-probe brain.recheck() if offline; breadcrumb + _append_msg("Error", ...) if offline
        2. Read content; pre-check budget with assemble_local_turn(content, ...):
             if not plan.fits: _append_msg("Error", plan.refusal_text); keep draft in chat_input; return
        3. Fetch ONLY the single chosen "Look in:" source (none / cards / library / file)
        4. Package full turn with assemble_local_turn(content, budget, system, ctx, self._ai_chat_turns)
        5. Call brain.ask(..., context=plan.context_text, history=plan.history)
        6. Append (content, reply) to self._ai_chat_turns[-2:], note if context trimmed
        7. Trigger _ftb_read_toggle() ONLY if auto_read_var is True
```
