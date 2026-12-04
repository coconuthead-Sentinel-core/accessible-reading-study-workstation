"""Neural-voice availability — GATE-04. Pure kernel, no Tk, no subprocess.

**The defect this file exists to prevent.** On 2026-12-04 the owner
noticed that the two neural voices built for this app were missing from
the Read picker. They had been missing for some time. The application
*knew* — it computes `HAS_PIPER` at import and branches on it — and said
nothing, serving a lower-quality Windows voice in their place.

He found it by **remembering a feature**. That is the worst possible
detection mechanism: an owner who had forgotten would never have found it
at all.

The `tts/` folder is gitignored by design, and that decision was right —
binaries do not belong in a repository. What was missing is any check
that the assets a correct decision excludes are actually present on the
machine, and any word to the user when they are not.

    An absent feature is announced where the user looks for it, in terms
    that say what is missing and what restores it. Silence is a defect.
"""
from __future__ import annotations

import os

#: The script that downloads piper.exe and the voice models. Named in
#: every message, because telling someone a thing is missing without
#: telling them how to get it back is half a message.
INSTALLER = "scripts/install_tts.ps1"

#: Shown as the last entry of the voice picker when the neural voices
#: are unavailable. The absence belongs in the LIST, where he looks --
#: not only in a log he has no reason to open.
MISSING_ENTRY = "⚠ Neural voices not installed"


def is_available(piper_exe: str, voices_dir: str) -> bool:
    """Whether Piper can actually speak: binary present, voices present.

    All three conditions, because any one of them failing produces the
    same silence. A binary with no models is as mute as no binary.
    """
    try:
        if not os.path.exists(piper_exe):
            return False
        if not os.path.isdir(voices_dir):
            return False
        return any(f.endswith(".onnx") for f in os.listdir(voices_dir))
    except OSError:
        return False


def describe(piper_exe: str, voices_dir: str) -> str:
    """Why the neural voices are unavailable, in one sentence.

    Distinguishes the three causes rather than collapsing them, because
    "no engine" and "engine but no voices" need different repairs and a
    single vague message would hide which one applies.
    """
    try:
        has_exe = os.path.exists(piper_exe)
        has_dir = os.path.isdir(voices_dir)
        has_models = has_dir and any(
            f.endswith(".onnx") for f in os.listdir(voices_dir))
    except OSError as e:
        return (f"The neural voices could not be checked ({e}). "
                f"Windows voices are being used instead.")
    if has_exe and has_models:
        return ""
    if not has_exe and not has_dir:
        what = "the speech engine and its voices are not installed"
    elif not has_exe:
        what = "the voice files are here but the speech engine is not"
    elif not has_models:
        what = "the speech engine is here but no voice files are"
    else:
        what = "the neural voices are unavailable"
    return (f"Using a Windows voice — {what}. "
            f"Run {INSTALLER} to restore the built-in voices.")


def status_line(piper_exe: str, voices_dir: str) -> str:
    """What to put on the status bar. `""` when all is well.

    Empty on success is deliberate: an app that announces every working
    feature trains the user to ignore its messages, and then the one
    that matters is ignored too.
    """
    return describe(piper_exe, voices_dir)
