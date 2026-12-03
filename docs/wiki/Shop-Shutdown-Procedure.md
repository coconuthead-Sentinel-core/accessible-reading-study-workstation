# Shop shutdown procedure

**Written 2026-12-03** at Falcon One's instruction: *"I don't know if
we've talked about a shutdown procedure, but at some point we need to do
that."* We had not. This is it.

It exists because the expensive failure is not a bug — it is **work that
is finished and not findable tomorrow.** Every step below answers one
question: *if the laptop died right now, what would be lost?*

Run it in order. It takes about five minutes.

---

## 1. Nothing uncommitted

```powershell
git -C "$HOME\OneDrive\Sentinel personal development" status --porcelain
```

Empty output, or nothing is finished. **Check specifically for lines
beginning `D`** — a long-path checkout failure on Windows can stage
deletions that look like ordinary noise and commit as real file loss.

## 2. The suite is green, and the number is recorded

Run the full suite and write the figure into the session's journal entry.
A green suite nobody wrote down is an unverified claim by tomorrow.

```powershell
python -m pytest tests/ -q
```

**The skip count is part of the figure.** A fix that silently converts a
passing test into a skipped one reads as "still green" and is not.

## 3. Pushed to GitHub, and confirmed pushed

```powershell
git -C "$HOME\OneDrive\Sentinel personal development" push; git -C "$HOME\OneDrive\Sentinel personal development" status -sb
```

The first line must show `## main...origin/main` with **no** `ahead` or
`behind`. "I ran push" is not the same as "it is on the remote."

## 4. OneDrive has actually taken the files

The live install lives inside OneDrive, so committing there is the
OneDrive backup — **provided OneDrive is running and has caught up.**

```powershell
if (Get-Process OneDrive -ErrorAction SilentlyContinue) { "syncing" } else { "NOT RUNNING - files are local only" }
```

**What this step can and cannot tell you.** That OneDrive is running is
the whole of it. Windows exposes no simple signal for "the upload queue
is empty", and the obvious-looking one is a trap: the `Offline` file
attribute on a OneDrive folder marks a **cloud-only placeholder** — a
file that is already safely uploaded and whose local copy has been freed
— so a high count there means the *opposite* of work pending. This was
checked at the first run of this procedure and the attribute reported
31,718 "pending" files in a folder where nothing was pending at all.

So treat OneDrive as the convenience copy and **GitHub as the backup
that is actually verified**, because step 3 can be confirmed and this one
cannot. If a specific file must be known to be in the cloud, open its
folder in Explorer and read the per-file sync icon, or right-click the
OneDrive tray icon for the current activity list. Two backups that fail
together are one backup; one backup you can verify beats two you cannot.

## 5. No stray clone or worktree holds the only copy of anything

```powershell
git -C "$HOME\OneDrive\Sentinel personal development" worktree list
```

Any extra worktree gets the same steps 1–3 or gets removed. A commit
sitting on a worktree branch that was never merged is invisible to the
folder the icon launches — **the live install is the product; a worktree
is not.**

## 6. The paperwork matches the code

Whatever changed today is reflected in:

- `docs/QA_SWEEP_2026-12.md` — the detailed register
- `docs/QA_COMPLETION_REPORT.md` — the summary, **hash or it does not
  appear**
- `docs/wiki/Whitepaper-Notes.md` — one to three sentences per docs touch
- `docs/wiki/Assistant-Notes.md` §5 — any queue item that got answered
  today is marked answered, so tomorrow does not re-ask a settled
  question
- the foreman's journal in `Claude AI\SENTINELS_FORGE_FOREMANS_JOURNAL.md`

## 7. Tomorrow's first move is written down before the shop closes

One line, in the journal entry: **what the next session starts on, and
whose move it is.** This is the step that makes the others worth doing.
A shutdown that leaves "where was I?" for tomorrow has moved the cost
rather than paid it.

## 8. What is OWED by the owner is listed separately from what is owed by
the shop

Field confirmations, decisions, and measurements that need the
application running are **not** open code tasks and must not be filed as
if they were. Mixing them makes the remaining work look larger than it
is and hides the fact that the shop is waiting.

---

## The one rule behind all eight

**A worktree commit is not delivery, and a green suite is not a backup.**
Work has landed when it is in the folder the icon launches, pushed
off-machine, and written down where tomorrow will look.
