# Defect law — an always-on-top window cannot be screen-captured when maximized

**Earned:** 2026-12-05, owner QA, ⏱ Time Check panel.
**Cost:** four separate fixes before the real cause was found. Three of them
were correct repairs to *other* problems. Filed so the next one takes minutes.

---

## The symptom, as reported

> "I can use the snippet tool on the Winner's Time Log. I can use it on the
> Time Check popup. If I maximize the Time Check popup, I cannot."

## Why it is hard to see

The window works at normal size. It is only broken in one *state*, and the
state is one the developer never tests because the window was designed small.
Every intermediate theory is partly right, which is what makes it expensive:

| theory | status | why it misled |
|---|---|---|
| the window is too big | true of a *different* window | fixed the Time Log, symptom persisted |
| it's always-on-top | true, but not sufficient | the popup snips fine at normal size |
| the note box is too small | true, and the *reason* he maximized | removed the trigger, not the fault |
| **maximized + always-on-top** | **the actual cause** | needs both conditions at once |

## The mechanism

The Windows snip overlay (`Win+Shift+S`) is itself a topmost, full-screen
window. Z-order inside the topmost band is not guaranteed in your favour.

- **Normal size** — the panel covers one corner. The overlay is reachable on
  bare screen, the drag starts there, and the frozen screen image includes
  the panel. Works.
- **Maximized** — the panel covers 100% of the display and is *still* topmost.
  The overlay renders underneath it. There is nowhere to begin a selection,
  and every click lands on a category button, which files the check-in and
  closes the window mid-snip. The user sees "the snip tool doesn't work here."

## The diagnostic — do this FIRST next time

Do not theorise about z-order. Read the flag off the live windows and compare
a window that works against one that does not. One `EnumWindows` pass:

```
for each visible top-level window of the target process:
    ex ← GetWindowLongW(hwnd, GWL_EXSTYLE)          # GWL_EXSTYLE = -20
    topmost ← (ex AND WS_EX_TOPMOST) ≠ 0            # WS_EX_TOPMOST = 0x8
    report (title, hex(ex), topmost)
```

Real output that cracked this case:

```
⏱ Time Check          exstyle 0x00000108   topmost = YES
⏱ Winner's Time Log   exstyle 0x00000100   topmost = no
main window           exstyle 0x00000100   topmost = no
```

One bit different between the window that captures and the one that does not.

## The law

```
RULE  topmost-is-pointless-when-maximized

    A window that covers the whole screen gains nothing from always-on-top,
    and pays for it by becoming impossible to capture.

    on window state change:
        zoomed ← (window.state == "zoomed")
        if zoomed = previous_zoomed: return      # <Configure> fires constantly
        previous_zoomed ← zoomed

        window.topmost ← user_pin_setting AND NOT zoomed

    INVARIANTS
      I1  a manual unpin is never silently re-applied by maximize/restore
      I2  restoring the window restores the user's pin setting, not `true`
      I3  any other path that sets topmost (hide/show, re-pin timers) must
          route through the same expression, or the two will fight
```

## Always give a second path that cannot fail

Fixing the z-order is correct but it is still a negotiation with the window
manager. Offer a capture route that has no z-order at all:

```
FUNCTION capture_window_png(window, path)
    hwnd ← window handle
    window.update()                       # or edges render blank
    rect ← GetWindowRect(hwnd)
    dc   ← CreateCompatibleDC(GetWindowDC(hwnd))
    bmp  ← CreateCompatibleBitmap(..., rect.width, rect.height)
    SelectObject(dc, bmp)

    ok ← PrintWindow(hwnd, dc, PW_RENDERFULLCONTENT)   # flag 2
    #    ^ the window renders ITSELF. Nothing to do with what is in front.

    GetDIBits(... biHeight = −height ...)  # negative ⇒ top-down rows
    save as PNG
    FINALLY: DeleteObject(bmp); DeleteDC(dc); ReleaseDC(hwnd)
```

**Do not use `PIL.ImageGrab` for this.** It reads the *screen rectangle*, so
a covered window silently yields a picture of whatever is covering it — with
no error and a plausible file size. Two "successful" captures during this fix
were pictures of the chat window. It was caught only by *opening the image*.

> Same family as the scoring-function law: a result that looks healthy in
> every metric you checked, because you never checked the one that mattered.
> Open the output. Do not trust the byte count.

## Gate required at batch close

1. Static: grep for `attributes("-topmost", True)` with a literal `True` on
   any resizable `Toplevel`. Each hit must route through a zoom-aware
   expression instead.
2. Behavioural: maximize the window, assert `GetWindowLongW(...) & 0x8 == 0`;
   restore, assert the user's pin setting is back.
3. **Verify the gate bites by reintroducing the defect.** Four gates in the
   previous batch were green with their defect in place.

## Where this is implemented

- `_show_time_audit_popup()` — `_sync_topmost_to_zoom()`, the 📌 toggle, and
  the `_apply_pin()` expression all share one topmost rule (invariant I3).
- `_capture_window_png()` — the PrintWindow path, used by 📸.
- Commits: `7cfd9b0`, `6dd489a`, `ee7eb05`, `1be8fa1`, `5c1c9e3`.
