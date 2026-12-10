"""Run the suite and FAIL when a test skipped for a reason nobody approved.

Why this exists
---------------
``unittest`` exits 0 on ``OK (skipped=N)``. That is correct for a developer
and catastrophic for a quality gate: a test that cannot run is reported as
a test that passed. This repository shipped a green CI check for an unknown
number of commits while thirteen tests were silently skipping, because the
workflow installed none of their dependencies.

Commit ``9a14980`` fixed the cause it had found -- missing packages -- by
asserting three imports. An independent contributor then pointed out that
the fix addressed a cause and not the FAILURE MODE: the exit code still
treats a skip as a pass, so the next silent skip through any other door
would be just as invisible. They were right. This is that fix.

Why an allowlist and not "fail on any skip"
-------------------------------------------
A blanket fail-on-skip turns the gate permanently red on a headless runner,
because Tk genuinely cannot open a window without a display. A gate that is
always red gets scrolled past, which is the disease we started with. So a
skip is permitted only when its REASON matches a rule written down below,
each with a sign-off. Everything else fails the build by name.

Adding to ALLOWED_SKIPS is a deliberate act. It should be a nuisance.
"""
from __future__ import annotations

import re
import sys
import unittest

#: Reasons a skip is acceptable on a CI runner. Each needs a comment saying
#: WHO decided and WHY. A skip whose reason matches none of these fails.
ALLOWED_SKIPS: tuple[tuple[re.Pattern[str], str], ...] = (
    # Tk cannot open a root without a display. A headless runner skipping
    # the GUI suite is the environment being honest, not the gate failing.
    # The 34 methods behind this are counted and named in the punch list so
    # the number cannot drift unnoticed.
    (re.compile(r"no display for Tk"),      "headless runner, environmental"),
    (re.compile(r"no display available"),   "headless runner, environmental"),
    (re.compile(r"tkinter unavailable"),    "Python built without Tk"),
)


def main() -> int:
    suite = unittest.defaultTestLoader.discover("tests")
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    unapproved = []
    approved = []
    for test, reason in result.skipped:
        for pattern, sign_off in ALLOWED_SKIPS:
            if pattern.search(reason):
                approved.append((test, reason, sign_off))
                break
        else:
            unapproved.append((test, reason))

    print("\n" + "=" * 70)
    print(f"ran {result.testsRun} | failures {len(result.failures)} | "
          f"errors {len(result.errors)} | skipped {len(result.skipped)}")
    if approved:
        print(f"\napproved skips ({len(approved)}):")
        for test, reason, sign_off in approved:
            print(f"  - {test.id()}\n      reason: {reason}\n      ok because: {sign_off}")
    if unapproved:
        print(f"\nUNAPPROVED SKIPS ({len(unapproved)}) -- these FAIL the build:")
        for test, reason in unapproved:
            print(f"  ! {test.id()}\n      reason: {reason}")
        print("\nA test that did not run is not a test that passed.")
        print("Either make it runnable, or add its reason to ALLOWED_SKIPS in")
        print("tools/ci_test_gate.py with a sign-off saying who decided and why.")
    print("=" * 70)

    if not result.wasSuccessful():
        return 1
    return 1 if unapproved else 0


if __name__ == "__main__":
    sys.exit(main())
