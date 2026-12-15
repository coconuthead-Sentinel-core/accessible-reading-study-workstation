# Batch 2026-12-15 — floating toolbar, found by using the app

**Status.** Identification only. The owner has not authorized code.
This file is the next batch after the first-screen walk. Do not start
from this file alone.

**Walk.** 2026-12-15, about 4:14 AM America/Chicago. The handoff from
the first session was already saved. The owner started with the docked
floating toolbar and asked for the missing voices to be written down.

## Already on the record — do not treat this as a new engine

This is GATE-04, found 2026-12-04 and written in
[the December 4 gates sweep](../QA_SWEEP_2026-12-04_GATES.md). The same
screen failed again on 2026-12-15.

The two extra voices are open-source **Piper** voices
(`rhasspy/piper`). They are the voices that read. Whisper is the
microphone, and the owner confirmed on this walk that the microphone
still works. On 2026-12-04 the owner remembered the reading voices as
Whisper. The record corrected that the same day. He said again on
2026-12-15 that he did not think the name was Piper. The correction
stands.

The voice files live in `tts/`, which is gitignored on purpose.
Binaries were never committed. On 2026-12-04 the live install had no
`tts/` folder, so the picker showed only Windows voices. The code half
of GATE-04 was fixed that day: when the neural voices are absent, the
voice menu is supposed to end with **⚠ Neural voices not installed**,
and `qa_debug.log` gets `voices: DECLINED`. The files were not
restored. The installer was not run.

## What the paperwork can name, and what it cannot

The installer `scripts/install_tts.ps1` downloads one voice unless it
is told otherwise. That default is **en_US-amy-medium**, a female
Piper voice, about 60 MB, from `huggingface.co/rhasspy/piper-voices`.

The owner described the pair as one female voice and one male voice.
The male model was never written down. The 2026-12-04 note gives
**en_US-ryan-medium** only as an example of a second run. It is not a
record that Ryan was the voice installed on the machine. Which two
models were originally installed is still a fact only the owner has.

## B27 — The two neural voices are not on the toolbar

The docked toolbar’s voice control showed **Windows: Microsoft David
Desktop**. Quality was Accurate, the read scope was Entire text, the
highlight was Yellow, and the speed was Normal. The two open-source
voices were not on the control.

The owner then opened the voice menu. The notice in that list is
**⚠ Neural voices not installed**. The December 4 code fix is doing
what it was written to do: the absence is in the menu, where he looks.
The voice files are still not on the machine, so there is still no
Piper voice to pick.

**Pass.** The voice menu lists the two Piper voices by name, and Read
speaks with the one the owner picks. Microsoft voices may stay in the
list. If the voice files are not on the machine, the menu says they
are not installed and names `scripts/install_tts.ps1`. The male voice
is not chosen by a later assistant. The owner names it before any
download.

No code in this walk. The four lines still have to be agreed before
anyone installs a voice or edits the installer.
