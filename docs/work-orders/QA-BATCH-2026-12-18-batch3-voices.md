# Work Order — Batch 3: Piper Speech Clarity (`Q32`) & Curated UK Offline Voices (`Q33`)

- **Date:** 2026-12-18
- **Branch:** `antigravity/qa-batch3-voices-speech-2026-12-18` (branched from Batch 2 `1143bf9`)
- **Owner authorization:** Explicit go-ahead given after live QA of Batch 2 and root-cause proof on `voice_debug.log` + `piper.exe`.
- **Scope:** Strictly `Q32` (fix Piper garbled/"running water" reading on markdown/long text) and `Q33` (add curated British Female + British Male offline `v1.0.0` Piper voices with clean dropdown labels).

---

## Measured Root Cause (`Q32`)

Live probe of `%USERPROFILE%\OneDrive\Sentinel personal development\tts\piper.exe` on the owner's actual `Study Notes` paragraph (`67` words with `**bold**`, `*italics*`, `—`, and emojis):

1. **Raw Markdown & emojis handed to `espeak-ng`:** `normalize_for_speech()` left `**`, `*`, emojis, `—`, and `→` intact. Piper literally phonemized `"asterisk-asterisk"` and `"headphone"`, and `**` touching a period (`voice.**`) broke `espeak-ng` sentence boundary detection.
2. **Oversized chunks collapse VITS duration prediction:** On `Scope: Entire text`, Sentinel sent entire paragraphs / multi-line bullet lists in one `piper.exe` call (`1,045` phoneme IDs on that 67-word paragraph). On `en_US-ryan-medium`, that collapsed ~23 seconds of speech into **`13.82 s` (`4.85 words/sec` ≈ 291 WPM)** — rushing words together like "running water."
3. **Measured fix proof:** Stripping markdown/emojis for speech only (keeping on-screen text untouched) and splitting into clean short sentences restored the exact same paragraph on `en_US-ryan-medium` to **`23.03 s` (`2.87 words/sec`)** and `en_US-amy-medium` to **`26.60 s` (`2.48 words/sec`)**.

---

## Pseudocode

### 1. Pure Speech Cleaner (`lyceum/text_norm.py`)
```text
function _strip_markdown_and_symbols(prose):
    strip leading markdown headings (#..###### ), blockquotes (> ), and bullet markers (- , * , • ) per line
    unwrap markdown bold/italic wrappers (***x***, **x**, __x__, *x*) -> x
    remove stray ** or __ fragments left by partial selections/chunks
    convert number ranges (\d+ [–—] \d+) -> "\1 to \2"
    replace em-dash (—), spaced en-dash ( – ), arrows (→, ->, ←), and pipes (|) with ", "
    strip Unicode emojis, pictographs, dingbats, variation selectors (U+FE0E/U+FE0F), ZWJ (U+200D), and UI symbols
    collapse repeated horizontal spaces per line while preserving newlines
    collapse repeated empty punctuation (", ," -> ",")
    return cleaned prose

function normalize_for_speech(text):
    split text on atomic `code spans` (unchanged contract)
    for prose segments: run _strip_markdown_and_symbols -> existing abbrev/money/percent/ordinal/year/number rules
    for code segments: keep existing _normalize_code_span unchanged
    return joined result
```

### 2. Pure Piper-Safe Sentence Chunker (`lyceum/reading.py`)
```text
function piper_utterances(text, max_chars=220):
    if not text: return []
    utterances = []
    for raw_line in split text on newlines:
        line = strip(raw_line)
        if no alphanumeric char in line: continue
        for sentence in split line after [.!?]+["')]]? followed by whitespace or end:
            if len(sentence) <= max_chars:
                append sentence if it has alphanumeric char
            else:
                recursively split near max_chars at preferred boundary:
                    '; ' -> ': ' -> ', ' -> ' '
                append each piece that has alphanumeric char
    return utterances
```

### 3. Curated 4-Voice Offline Pack & Clean Labels (`lyceum/tts_voices.py`)
```text
FEMALE_VOICE    = "en_US-amy-medium"     -> "Amy (US Female)"
MALE_VOICE      = "en_US-ryan-medium"    -> "Ryan (US Male)"
UK_FEMALE_VOICE = "en_GB-cori-medium"    -> "Cori (UK Female)"
UK_MALE_VOICE   = "en_GB-alan-medium"    -> "Alan (UK Male)"
DEFAULT_VOICES  = (FEMALE_VOICE, MALE_VOICE, UK_FEMALE_VOICE, UK_MALE_VOICE)

All 4 configs verified live on HuggingFace resolve/v1.0.0:
  voice_config_compatible() == (True, "")

function voice_display_label(voice_id_or_filename):
    strip trailing ".onnx"
    if known id in VOICE_LABELS -> return friendly label
    parse via split_voice_id -> "<Speaker> (<Region>)" (e.g. "Alba (UK)")
    fallback -> clean title-cased stem

function resolve_saved_voice(saved_label, available_voices):
    if saved_label in available_voices -> return saved_label
    map legacy labels ("Amy-Medium" -> "Amy (US Female)", "Ryan-Medium" -> "Ryan (US Male)")
    return None
```

### 4. App Wiring (`sentinel_personal_development.py`)
- Both `_ftb_read_toggle()` and `read_aloud()` split each normalized display chunk via `piper_utterances(chunk_text)` when `tts_mode == "piper"`, keeping the full display chunk highlighted while synthesizing and playing each clean sentence back-to-back with `--sentence_silence 0.25` (checking cancellation between every utterance so `■ Stop` is instantaneous).
- Voice picker loads `.onnx` models in canonical order (`DEFAULT_VOICES` first, then any extra `.onnx` files alphabetically) using `voice_display_label()` and migrates any legacy saved `"Amy-Medium"` / `"Ryan-Medium"` preference smoothly.

---

## Verification Plan
1. Unit tests in `tests/test_text_norm.py`, `tests/test_reading.py`, and `tests/test_tts_voices.py` (all existing contracts preserved + new Batch 3 proofs).
2. Full `scripts/ci_test_gate.py` green (`0` failures, `0` errors, `0` skipped) under Python 3.13.
3. Run `scripts/install_tts.ps1` on live install to fetch `en_GB-cori-medium` & `en_GB-alan-medium`, then run live `piper.exe` WAV + speech-rate proof across **all 4 voices** (Amy, Ryan, Cori, Alan) on the exact raw-markdown GPS paragraph that previously collapsed to `4.85 w/s`!
