# Work Order — Stage 1: Optional BYOK Gemini API Client (`gemini-helium`) & Multimodal Image/PDF Input in AI Chat

- **Date:** 2026-12-31
- **Branch:** `antigravity/gemini-api-client-2026-12-31` (base: `origin/main` `8a10e55`)
- **Authorization:** Owner authorized 2026-12-31 ("Okay, please go ahead and start the build... Please go ahead and build the API.")
- **Scope amendment:** Logged in `docs/SCOPE.md` §1–§2 and `docs/wiki/Assistant-Notes.md` §5.

---

## Scope Statement (`scope-first`)

### Requirement (one sentence)
Allow the owner to opt into Google's Gemini Interactions API (`gemini-helium`) inside Sentinel's AI Chat with clipboard screenshot paste and image/PDF attachments using a local `GEMINI_API_KEY` environment variable, while keeping local offline Ollama as the default and keeping 100% of the app functional offline.

### In Scope
1. **Pure stdlib kernel (`lyceum/gemini_client.py`):** zero Tk, zero `google-genai` import. Handles mode constants, model/thinking-level validation (rejecting deprecated `gemini-1.5-*`/`2.0-*`/`2.5-*`/`4-argon`), live configuration status (`GeminiStatus`, never exposing the API key), image/PDF MIME & size validation and base64 encoding (`MediaAttachment`), Interactions API payload assembly (`store=False` invariant, no `temperature`/`top_p`/`top_k`), response text extraction (`output_text` + `steps` fallback), cloud budget meter wording, and plain-English error sanitization.
2. **Optional SDK adapter (`gemini_brain.py`):** sibling to `ai_brain.py`. Imports `google.genai` under `try/except ImportError`, exposes `GeminiBrain` (`recheck()`, `status()`, `ask()`, `stream()`, `explain()`) and `get_gemini_brain()`, reads `GEMINI_API_KEY` from the process environment at call time (never persisted to Git, OneDrive, `HANDOFF_STATE.json`, or `study.db`), and degrades cleanly when the SDK or key is absent.
3. **AI Chat UI wiring (`sentinel_personal_development.py`):**
   - Engine selector in Row 0 (`💻 Local (Offline)` default | `✦ Gemini Helium`) with live status label.
   - `🖼 Paste img` button in Row 3 + smart `Ctrl+V` image paste in `chat_input` using already-installed `PIL.ImageGrab.grabclipboard()`.
   - Extend `📎 Attach` file dialog to accept images (`.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`) and preserve raw PDF bytes (≤ 14 MB) alongside extracted text so Cloud mode reads full visual PDFs (e.g., health/auto insurance forms) while Local mode keeps working offline.
   - Visible attachment chip (`🖼 name (WxH · N KB)  ✕ remove`) with click-to-clear.
   - Clear non-silent declines (Law 3) with `_qlog` breadcrumbs if: Cloud mode has no SDK or no `GEMINI_API_KEY`, `Paste img` finds no clipboard image, or an image is attached while in text-only Local mode.
   - Preserve 100% of Batch 14/15 layout and behavioral contracts (5-row grid, `32 pt OpenDyslexic` roominess, right-locked `Send`, retired clutter absent, 4 Quick Jobs, `Look in:` isolation, 2-turn local memory, `KP_Enter`, `recheck()`).
4. **Tests & Gates:** Headless unit tests (`tests/test_gemini_client.py`) covering pure core + mocked SDK adapter, plus real-Tk tests (`tests/test_ai_chat_gemini_ui.py`) using `gui_base._shared_root()` and `temp_study_db()` proving mode switching, clipboard image paste, offline/missing-key decline feedback, Cloud send with image payload, and `32 pt OpenDyslexic` layout fit. Full `scripts/ci_test_gate.py` green with `0` skips.

### Out of Scope (explicitly parked)
- Image generation (`gemini-nano-banana-3`), video generation (`gemini-omni-1.2-flash`), Genie 4 worlds, or Live WebRTC/WebSocket audio sessions.
- FastAPI backend server, Android companion app, or OneDrive Receipt Inbox watcher (queued to Stages 2–3).
- Smart Flashcard Harvest via Gemini (queued to Phase 2 after Stage 1 UAT).
- Persisting `GEMINI_API_KEY` into any project file, SQLite table, or OneDrive JSON file.
- Modifying `Zero-Based Audit` or Treasury drawers (separate focused ticket).

### Acceptance Criteria
1. `lyceum/gemini_client.py` passes 100% headless unit tests with zero Tk and zero `google-genai` installed.
2. `gemini_brain.py` works cleanly with mocked `google-genai` SDK AND degrades cleanly when `google-genai` is missing or `GEMINI_API_KEY` is unset.
3. In real Tk (`1087×680`, `32 pt OpenDyslexic`, docked toolbar), AI Chat keeps `Send` unclipped, `Quick jobs` unsliced, and Chat History `>= 120 px` tall, while allowing mode switch, image paste, attachment clear, and Cloud send.
4. `scripts/ci_test_gate.py` exits `0` with `failures 0 | errors 0 | skipped 0` (including `test_designlaws`, `test_ip_terms_gate`, `test_ai_chat_send_gate`, and `test_qa_batch14_ai_chat_local_specialist_2026_12_21`).

### Lifecycle Target
5–10 years, single owner + AI assistant. Core logic in `lyceum/` stays pure Python stdlib; `google-genai` stays optional behind `try/except ImportError`.

---

## Pseudocode — NORMATIVE CONTRACT

```text
MODULE lyceum/gemini_client.py  (stdlib only — zero Tk, zero google-genai):

  CONSTANTS:
    DEFAULT_GEMINI_MODEL = "gemini-helium"
    ENV_API_KEY          = "GEMINI_API_KEY"
    ENV_MODEL            = "SENTINEL_GEMINI_MODEL"
    ENV_THINKING         = "SENTINEL_GEMINI_THINKING"
    ALLOWED_THINKING     = ("minimal", "low", "medium", "high", "xhigh")
    CHAT_MODES           = (("local", "💻 Local (Offline)"), ("cloud", "✦ Gemini Helium"))
    MAX_IMAGE_BYTES      = 10 * 1024 * 1024   # 10 MB inline cap
    MAX_DOC_BYTES        = 14 * 1024 * 1024   # 14 MB inline cap (under 20 MB b64 limit)

  FUNCTION validate_model(raw):
    m = strip(raw)
    if empty(m) or matches deprecated prefix (gemini-1.5, gemini-2.0, gemini-2.5, gemini-3.0, gemini-4-argon):
      return DEFAULT_GEMINI_MODEL
    return m

  FUNCTION validate_thinking_level(raw):
    lvl = lower(strip(raw))
    return lvl if lvl in ALLOWED_THINKING else "medium"

  FUNCTION check_status(api_key, sdk_installed, model=DEFAULT_GEMINI_MODEL):
    clean_model = validate_model(model)
    has_key = bool(strip(api_key))
    if not sdk_installed:
      return GeminiStatus(ready=False, reason="google-genai package not installed (run: pip install -U google-genai)", ...)
    if not has_key:
      return GeminiStatus(ready=False, reason="GEMINI_API_KEY environment variable is not set", ...)
    return GeminiStatus(ready=True, reason="Ready (store=off)", ...)

  FUNCTION encode_media_bytes(raw_bytes, name, mime_type, width=0, height=0, source="file"):
    validate mime_type in supported image/pdf set
    validate raw_bytes is non-empty and len(raw_bytes) <= cap for mime_type
    b64 = base64_ascii(raw_bytes)
    return (MediaAttachment(name, mime_type, b64, len(raw_bytes), width, height, source), "")

  FUNCTION build_interaction_payload(prompt, system_text, context_text="", history_turns=(),
                                     attachments=(), model=DEFAULT_GEMINI_MODEL,
                                     thinking_level="medium", max_history_turns=6):
    # Always assemble prior turns + context cleanly so store=False stays 100% stateless
    sections = []
    if context_text.strip():
      sections.append("Context:\n" + context_text.strip())
    kept_turns = last max_history_turns non-empty (user, assistant) pairs
    if kept_turns:
      sections.append("Recent conversation:\n" + formatted pairs)
    user_text = prompt.strip()
    if not user_text and attachments:
      user_text = "Please examine the attached image or document and explain what you see clearly."
    sections.append(user_text)
    assembled = "\n\n".join(sections)

    if attachments:
      input_value = []
      for att in attachments:
        block_type = "document" if att.mime_type == "application/pdf" else "image"
        input_value.append({"type": block_type, "mime_type": att.mime_type, "data": att.data_b64})
      input_value.append({"type": "text", "text": assembled})
    else:
      input_value = assembled

    return {
      "model": validate_model(model),
      "input": input_value,
      "system_instruction": system_text.strip(),
      "store": False,
      "generation_config": {"thinking_level": validate_thinking_level(thinking_level)},
    }

  FUNCTION extract_output_text(response):
    if response is None: return ""
    if getattr(response, "output_text", None): return str(response.output_text).strip()
    walk response.steps -> model_output -> content text parts -> join and strip

  FUNCTION format_api_error(exc, api_key=None):
    classify auth (401/403), rate limit/quota (429), timeout, network/DNS, bad request (400)
    scrub api_key if somehow present in str(exc)
    return calm plain-English explanation

MODULE gemini_brain.py (optional SDK wrapper beside ai_brain.py):

  try: from google import genai; _GENAI_IMPORTED = True
  except Exception: _GENAI_IMPORTED = False

  CLASS GeminiBrain:
    init(model=None, thinking_level=None, client_factory=None):
      self.model = validate_model(model or env(SENTINEL_GEMINI_MODEL))
      self.thinking_level = validate_thinking_level(thinking_level or env(SENTINEL_GEMINI_THINKING))
      self.recheck()

    recheck():
      read key live from env(GEMINI_API_KEY) (never save key on self)
      st = check_status(key, _GENAI_IMPORTED or bool(client_factory), self.model)
      self.available = st.ready
      self.last_error = None if st.ready else st.reason
      return self.available

    ask(prompt, system=None, context="", history=None, attachments=None, timeout_ms=120_000):
      if not self.recheck(): return None
      key = env(GEMINI_API_KEY)
      payload = build_interaction_payload(...)
      client = client_factory(key, timeout_ms) or genai.Client(api_key=key, http_options={"timeout": timeout_ms})
      resp = client.interactions.create(**payload)
      text = extract_output_text(resp)
      if not text: self.last_error = "Gemini returned an empty reply."; return None
      return text

UI WIRING in sentinel_personal_development.py (_build_tab_ai_chat & helpers):

  Row 0 (head):
    add compact mode OptionMenu (💻 Local (Offline) | ✦ Gemini Helium, default Local)
    add dynamic mode status label next to it (updates on switch & recheck)
    keep 🔊 Auto-Read (default False) and 🧹 Clear Chat unchanged

  Row 3 (context_bar):
    keep Look in: picker and 📎 Attach (now also accepts images + preserves PDF bytes <= 14MB)
    add 🖼 Paste img button -> _ai_chat_paste_image() using PIL.ImageGrab.grabclipboard()
    chip label shows attached text file and/or image/PDF with click-to-clear
    budget label shows local word ceiling in Local mode, cloud summary in Cloud mode

  Row 4 (chat_input):
    bind <Control-v>/<Control-V>: if clipboard has an image (and no text), call _ai_chat_paste_image() and return "break"
    otherwise let normal text paste run untouched

  _send():
    mode = mode_key_for_label(self._ai_mode_var.get())
    IF mode == "local":
      if image attachment present:
        _qlog + _append_msg("Error", "Local model is text-only — switch to ✦ Gemini Helium or clear image.")
        return "break"   # keep draft + image intact
      run existing Local Specialist path identically
    ELSE (mode == "cloud"):
      re-probe self._gemini_brain.recheck()
      if not available:
        _qlog("ai-send: gemini unavailable: ...")
        _append_msg("Error", plain-English setup instructions for google-genai / GEMINI_API_KEY; keep draft!)
        return "break"
      allow text-only, text+media, or media-only prompt
      gather optional Look in: context (cards / library / file text) + media attachments
      send on daemon worker thread -> GeminiBrain.ask(..., attachments=...)
      on reply: clear sent media attachment, append reply, update _ai_chat_turns, honor opt-in Auto-Read
```
