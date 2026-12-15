# Batch 2026-12-15 — floating toolbar, found by using the app

**Status.** The owner authorized the code on 2026-12-15, about
5:05 AM America/Chicago. B28, B29, and B30 are coded. B27's installer
now names Amy and Ryan. The voice files are still fetched on the live
install, not from this session. B22 was already on main and was not
recoded.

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

On 2026-12-15, about 4:22 AM America/Chicago, the owner asked that the
next batch install both, if possible: one female voice and one male
voice. That is the requirement for this item. The female voice already
named by the installer is **en_US-amy-medium**. The male voice is a
male Piper model. This walk did not choose a new file name for him.
**en_US-ryan-medium** remains the example already on the record, not a
choice made today. No download was run.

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

**Pass.** The voice menu lists one female Piper voice and one male
Piper voice, and Read speaks with the one the owner picks. The female
voice is **en_US-amy-medium**. The male voice is a male Piper model.
Microsoft voices may stay in the list. If the voice files are not on
the machine, the menu says they are not installed and names
`scripts/install_tts.ps1`.

No download in this walk. The four lines still have to be agreed
before anyone runs the installer or edits it. The owner has already
said the pair is one female voice and one male voice.

## B28 — The purpose box has no right-click menu

About 4:27 AM America/Chicago the owner opened **Edit** on the purpose
banner. The window title was **The Sentinel challenges you**. The
instruction still asked for one dated aim and gave the example “Earn
my Computer Science Degree by 2028.” That is the purpose box from
before the first-screen fix. The merged copy titles this box **State
your purpose** and shortens the instruction. This walk is on the older
box until the live install is the merged commit.

Inside that box, the mouse cannot copy or paste. Right-click does not
open a menu. Control-C and Control-V work. The owner wants the mouse:
right-click **Copy**, right-click **Paste**, **Select all**, **Clear**,
and **Cut** after Select all.

The box is a one-line entry built by `_ask_text`. That builder does not
attach `_attach_clipboard_menu`. Other fields already get Cut, Copy,
Paste, Select all, and Clear from that menu. The same builder also
opens other short prompts, including a new system, a new plan, and a
target date. The owner asked for this purpose box. The next batch says
whether the menu is added here only, or on every box that builder
opens, before any code.

The sentence in the box, as first shown, began “A test the Sentinel…”
The Q from “QA” was not in the field. The owner put the Q back before
OK. The banner now shows the full sentence.

**Pass.** Right-click in the purpose box opens Cut, Copy, Paste,
Select all, and Clear. Select all, then Cut, removes the sentence.
Control-C and Control-V still work. The purpose that remains on the
banner is the full sentence, including the Q.

## B29 — The purpose box does not wrap

About 4:33 AM America/Chicago the same purpose box was still open.
The sentence was the full QA line. The box is one line high, and the
line does not wrap. The last word was cut at the right edge: the field
showed “change” and the final “d.” sat past the edge. OK and Cancel
were still on screen, so this was before the save.

The owner clicked OK. The banner then showed the whole sentence,
wrapped onto two lines, ending in “changed.” The strip at the right
showed **Tue · 2026-12-15**. The owner described that stamp as a date
and a time. The banner code writes the weekday and the date. It does
not write a clock time.

The edit box is a one-line entry from `_ask_text`. A one-line entry
cannot wrap. The banner is a label that wraps to the width of the
bar. You can read the whole purpose after it is saved, and you cannot
read the end of it while you are still editing it.

**Pass.** Before OK, the purpose box shows the whole sentence,
including “changed.”, wrapped inside the box. After OK, the banner
still shows that whole sentence, and the date remains on the strip.

## B30 — The lead-measure lines need a mouse menu

About 4:40 AM America/Chicago the owner opened the scoreboard gear.
The strip still read **0/3 — win the day**. The three chips still
ended in an ellipsis. The book tip still ended at “Librar.” A close
view of the control was only the gear. Those are B3, B4, B5, and B6
from the first-screen batch, still on this copy. The gear does need
words. The merged copy names that button **Daily lead measures**.
This walk is still on the older scoreboard.

The gear opened **Daily lead measures**. The three lines held the
hospice-packet sentences from the last practice. The owner cleared
them. Each line is a one-line entry. Right-click does not open a
menu. Copy and paste are Control-C and Control-V. Clearing is
Backspace. The room works. The owner asked for a small upgrade, not
a new design: right-click **Cut**, **Copy**, **Paste**, **Select
all**, and **Clear**. The three lines, the instruction, and the Save
button stay where they are.

An empty line retires that measure. The next batch does not treat a
cleared box as a blank form that is safe to save.

About 4:45 AM America/Chicago the owner saved three lines. The status
said **Scoreboard updated.** Line 1 was the walk sentence. Lines 2
and 3 were the same sentence, the gear-and-score check. The third
sentence, about filing the failure and leaving the room unchanged,
was not in line 3. The chips read “Walk one dashboard …”, “Check the
gear, the…”, and “Check the gear, the…”. The score still said
**0/3 — win the day**. The gear was still only a gear. The tip still
ended at “Librar.” Save stored the lines. The strip still cuts them.

About 4:47 AM the owner replaced line 3 and saved again. The editor
then held all three sentences: the walk, the gear-and-score check,
and “File each failure in the next batch and leave the room design
unchanged.” The status again said **Scoreboard updated.** The chips
read “Walk one dashboard …”, “Check the gear, the…”, and “File each
failure i…”. The score still said **0/3 — win the day**. The gear
was still only a gear. The full sentences are in the editor. The
strip still cuts them.

**Pass.** Right-click on each lead-measure line opens Cut, Copy,
Paste, Select all, and Clear. Select all, then Clear, empties that
line. Control-C, Control-V, and Backspace still work. The room’s
layout is the one the owner already uses.

## B31 — Last session still leads with the hospice packet

About 4:54 AM America/Chicago the owner opened **Session setup**.
**Last session** is a read-only box. It led with the mock packet
SYN-HOSPICE-001 and its three checks. Under that, **Next task** was
“Pull the live install to 4a64d40 and walk the first-screen fixes,
writing down any line that still fails.” **Blocker** was None.

**One primary task for this session** held that same pull sentence.
It stays. This copy is still the older first screen, so the pull has
not happened, and the walk is the work of this sitting.

**Session notes** held the same hospice packet. On this copy, Last
session is built from the notes first, and editing the notes refreshes
that box. The merged copy waits until End session and leads with the
finished-work sentence. The hospice packet is the previous practice.
This sitting’s notes replace it. The primary task is not cleared.

## Session setup — checked at 5:00 AM

The owner cleared **Session notes**, then pasted this sitting’s
record. Right-click, copy, paste, and clear work in this section.
The notes wrap. **One primary task** stayed the pull sentence. After
the clear, **Last session** showed the finished-work handoff: the
first-screen batch is closed on GitHub, main is 4a64d40, and the
blocker is None. After the paste, **Last session** changed to the new
notes, and the next-task line and Blocker: None stayed under them.

That rewrite is B22. It is already on the first-screen batch. This
section does not add a mouse-menu item. The same screen still shows
“Today’s march — 0 open tasks” and “Do Now holds 18 items,” then
“The Sentinel walks with you — Begin when ready.” Those three lines
are the older briefing. The one-task line from the merged copy is
not on this screen, so the pull to 4a64d40 is still open.

## Authorized the same morning

The owner asked for the defects from this walk to be coded before
the next room.

1. Intent. The purpose box wraps and takes a mouse menu, each lead
   line takes that menu, and the installer fetches one female Piper
   voice and one male Piper voice.
2. Sentinel fact. The purpose and the three lead measures are the
   owner's sentences, and the toolbar is what reads them back.
3. Not built. No new room, no new scoreboard, no voice the paperwork
   does not name, and no download onto the live install from this
   session. Last session was not recoded. That fix is already on main.
4. Behavior. Right-click on the purpose box and on each lead line
   offers Cut, Copy, Paste, Select all, and Clear. The purpose
   sentence stays inside the box. The installer writes
   en_US-amy-medium and en_US-ryan-medium. Ryan is the male file
   already named in the 2026-12-04 note.

## The red test — decided at 9:30 AM

About 9:30 AM America/Chicago the owner said pull request 56 waits
until `test_wheel_navigation_color_and_goal_carry` is updated. The
GitHub record in pull request 57 still says that decision was open,
because that note was filed from the 8:25 AM scope decision.

1. Intent. Point the Start-room gate at the opening task and leftover
   line the first-screen batch already shows.
2. Sentinel fact. Session setup leads with today's one primary task
   and the leftover count.
3. Not built. No change to the session panel, no merge of pull
   request 56, and no new briefing paragraph.
4. Behavior. The test looks inside the session-start builder for
   calls to opening_task, leftover_line, and count_do_items. It stops
   requiring a local import of session_briefing. The wheel color and
   goal-carry checks stay as they are.
