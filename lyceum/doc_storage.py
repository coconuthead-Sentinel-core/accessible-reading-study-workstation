"""Where a generated document is written — and saying so out loud.

Why this module exists
----------------------
The Draft feature was built for private material: the owner pointed it at
budgets, balances and sleep notes, and the design intent he stated was "keep
it private and local, off the Internet... you still want something local
offline in case you don't have access to the cloud."

Its output folder was ``<OneDrive>\\Desktop\\Sentinel Documents``. Every file
there carried the ``ReparsePoint`` attribute, i.e. OneDrive Files-On-Demand
management. Two separate mismatches with the stated intent:

- **Confidentiality.** The output is uploaded to Microsoft. That is private
  cloud rather than a public repo, so the exposure is far smaller than the
  GitHub question — but it is not "off the Internet", and the owner should
  make that choice knowingly rather than discover it.
- **Availability.** A file evicted to a cloud-only placeholder is *not there*
  when the connection is not. The feature's own offline promise was not
  guaranteed by its storage location. The C: drive on this machine runs
  near-full, which is exactly when Windows reclaims space that way.

Decided 2026-12-05: personal material writes to ``%LOCALAPPDATA%`` and never
syncs. Shareable material may keep going to OneDrive, because sync is the
point when a document is meant to leave the machine.

The rule this encodes is not really about folders. **A feature that makes a
storage choice on the user's behalf must state which choice it made.** The
old code made a silent one, and silence is what let the mismatch stand for
months. Every return value here carries the path and a sentence naming it.

Existing files are not moved. Relocating the owner's documents without asking
would be a second silent decision, and the whole point is that he makes this
one.

Pure except for ``os.path`` joining: nothing is created, nothing is moved.
"""

from __future__ import annotations

import os
from typing import NamedTuple

PRIVATE = "private"
SHAREABLE = "shareable"

#: Document kinds the Draft dialog offers that are private by default.
#: Money, health, sleep and reflection are the owner's own categories.
PRIVATE_KINDS = (
    "budget", "finance", "money", "balance", "bank", "debt",
    "health", "medical", "sleep", "symptom", "medication",
    "journal", "reflection", "review", "diary", "personal", "note",
    "payslip", "tax", "statement", "expense",
)

#: Kinds whose entire purpose is to be sent to someone else.
SHAREABLE_KINDS = (
    "resume", "cv", "cover letter", "proposal", "readme",
    "memo", "quote", "estimate", "portfolio", "application",
)


class Target(NamedTuple):
    lane: str
    directory: str
    synced: bool

    def path(self, filename: str) -> str:
        return os.path.join(self.directory, filename)

    def sentence(self, filename: str = "") -> str:
        """The line shown to the owner. Names the sync status and the full
        path, because a path he cannot see is a path he cannot check."""
        where = self.path(filename) if filename else self.directory
        if self.synced:
            return ("Saved to your OneDrive folder, which syncs to the cloud:"
                    "\n%s" % where)
        return ("Saved to this computer only - not synced, not uploaded:"
                "\n%s" % where)


def private_dir(localappdata: str) -> str:
    return os.path.join(localappdata, "SentinelForge", "Documents")


def shareable_dir(onedrive_desktop: str) -> str:
    return os.path.join(onedrive_desktop, "Sentinel Documents")


def classify(kind: str) -> str:
    """Which lane a document kind belongs in.

    Unknown kinds are PRIVATE. That direction is deliberate: the cost of
    wrongly keeping a shareable document local is that the owner copies it
    once. The cost of wrongly uploading a private one cannot be undone.
    """
    k = (kind or "").strip().lower()
    if not k:
        return PRIVATE
    for token in SHAREABLE_KINDS:
        if token in k:
            return SHAREABLE
    for token in PRIVATE_KINDS:
        if token in k:
            return PRIVATE
    return PRIVATE


def target(kind: str, localappdata: str, onedrive_desktop: str,
           force_lane: str = "") -> Target:
    """Where to write. ``force_lane`` is the dialog's checkbox: an explicit
    choice by the owner always beats the classifier."""
    lane = force_lane if force_lane in (PRIVATE, SHAREABLE) else classify(kind)
    if lane == SHAREABLE:
        return Target(SHAREABLE, shareable_dir(onedrive_desktop), True)
    return Target(PRIVATE, private_dir(localappdata), False)
