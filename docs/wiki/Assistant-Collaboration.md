# Assistant Collaboration

GitHub `main` is the shared source of truth. Each assistant can start
from the [README](../../README.md), [AGENTS.md](../../AGENTS.md), and
[engineering index](Engineering-Index.md).

## Assign a change

- The maintainer, Codex or Claude, gives Antigravity one task with the base
  commit, scope, acceptance checks, and relevant blueprint or defect ID.
- Antigravity opens its local checkout, fetches `origin`, and starts from
  the current `origin/main` on an `antigravity/<assignment>` branch.
  Use the [Sentinel Change Record skill](../../.claude/skills/sentinel-change-record/SKILL.md)
  to file design and verification evidence.
- All test runs use isolated data. The
  [installed workspace](Development-Workflow.md#1-the-four-stations-and-the-golden-rule)
  is the deployment copy.

## Return the work

1. Antigravity pushes its assignment branch to `origin` and returns the
   branch name, commit, diff summary, and exact test commands with results.
   Include any validation still pending.
2. The maintainer opens or reviews a draft pull request against `main`,
   checks the scope and diff, and reruns the necessary tests. For UI
   changes, verify the actual Windows workflow. Record requested revisions
   in the same assignment and review the updated commit.
3. When review and acceptance are complete, the maintainer integrates the
   change and verifies the four release stations. Refresh Antigravity's
   checkout from `main` before the next assignment.

The local Antigravity checkout uses the laptop's configured Git sign-in.
The branch name and pull request identify the assignment for review.
