---
name: sentinel-change-record
description: Record Sentinel Personal Development changes, rebuildable pseudocode, verification, and recurring defects. Use when planning or shipping a change, investigating a regression, or handing this repository to another assistant.
---

# Sentinel Change Record

Open [AGENTS.md](../../../AGENTS.md) and the [change and defect index](../../../docs/wiki/Engineering-Index.md) from the Sentinel checkout. Use the index to find the current record, then confirm it against the code, tests, and Git history.

## Store a change

1. Before implementation, update the relevant section of the [Rebuild Blueprint](../../../docs/wiki/Rebuild-Blueprint.md) or link the approved feature blueprint there. Describe inputs, decisions, state transitions, save points, and the feedback on success or failure. Record enough detail to rebuild the behavior.
2. If reconstructing a shipped change, label it as reconstructed and cite the commit. Use Git for the exact source and keep the blueprint focused on behavior.
3. After validation, record the user-visible outcome in the [changelog](../../../CHANGELOG.md). Add the commit, design pointer, test names or commands, and verified outcome to the index. Distinguish automated results, Windows walkthroughs, and owner acceptance. Mark unverified items as pending.

## Look up and record a defect

1. Search the [Shop Punch List](../../../docs/wiki/Shop-Punch-List.md), [Former Bugs](../../../docs/wiki/Former-Bugs-and-Regressions.md), and the QA records linked in the index. Search by visible symptom, affected screen, handler, and any log marker. Read the available breadcrumbs before naming the cause.
2. Keep an open item under its existing ID. Record a recurrence when evidence identifies a separate incident or affected path, then link it to the existing class. Count each confirmed incident once. A retest, duplicate report, or wider fix is evidence for the same incident. Apply the recurrence threshold recorded on the punch list.
3. For a verified fix, connect the defect ID, root cause, affected paths, commit, and regression check. Preserve the history and use the punch list for outstanding field acceptance. Store only the project evidence needed to reproduce the defect.

Use the project's temporary database for tests as described in AGENTS.md. The change records live in Git, so the next assistant can read them from any synced checkout.
