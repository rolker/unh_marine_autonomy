---
issue: 433
---

# Issue #433 — Follow-ups from the Rolling port of mission_manager: intermittent integration tests, test and CI gaps

## Issue Review
**Status**: complete
**When**: 2026-12-04 14:21 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)

**Issue**: #433

### Scope Assessment

**Well-scoped?** No, as one PR: six unrelated items. Items 1-3 are test work, 4-5 small CI/build edits, 6 a verification run.
**Right repo?** Yes, all in rolker/unh_marine_autonomy.
**Serves**: none written down; supports uma#396 milestone 3 (basic mission end to end in the ben sim on Rolling). Design section: none.
**Design picture?** No change.
**Dependencies**: Part of #415. Item 6 depends on the real navigator on Rolling (nav#127).

### Principle Alignment

| Principle | Status | Notes |
|---|---|---|
| Only what's needed | Watch | Item 2 found no actual collision today; do only if cheap. |
| Test what you change | Action needed | Item 1 is not reproduced. Add the fail-fast get_state check in setUp first so the next failure is diagnosable. |

### ADR Applicability

| ADR | Triggered | Notes |
|---|---|---|
| ADR-0013 | Yes | This entry. |

### Consequences

- Item 4's guard should copy rolker/unh_marine_simulation's workflow guard.
- Item 1 fix touches launch description and test setup; check both CI jobs.
- nav#127 observation (done_hover sent ~1 s after navigator configured, "Goal rejected", no retry) resembles item 1's on_activate/navigator timing but is on the deferred CAMP-to-mission_manager path, which #433 excludes. Not in scope.

### Recommendations

- Split: one PR for item 1, one for items 2-5, item 6 as a verification task.
- For item 1, land the fail-fast check in setUp first, then choose the fix; cover the 2 s on_activate wait and the discovery-gate gap.
- Record the done_hover "Goal rejected" observation on the deferred CAMP-to-mission_manager review, not in #433.

### Actions
- [ ] Item 1 is not reproduced. Add the fail-fast get_state check in setUp first so the next failure is diagnosable.
- [ ] Split: one PR for item 1, one for items 2-5, item 6 as a verification task.
- [ ] For item 1, land the fail-fast check in setUp first, then choose the fix; cover the 2 s on_activate wait and the discovery-gate gap.
- [ ] Record the done_hover "Goal rejected" observation on the deferred CAMP-to-mission_manager review, not in #433.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 14:21 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: proceed, no scope change. Delivered in parts within this issue: PR 1 item 1 (the flake: fail-fast get_state check in setUp first, then the activation/on_activate wait/discovery-gate fix), PR 2 items 2-5, item 6 a verification task recorded in progress. The done_hover "Goal rejected" observation stays with the deferred CAMP→mission_manager review, not here)
**After**: issue-actions
**Decision**: proceed

## Plan Authored
**Status**: complete
**When**: 2026-12-04 14:40 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Plan**: `.agent/work-plans/issue-433/plan.md` at `46139c5d`

Two PRs: PR 1 (item 1) lands a fail-fast get_state check in setUp, then test-node-driven configure/activate, a wait for the mock navigator and a wider discovery gate, with before/after run counts (same family as ben_project11#35); PR 2 covers items 2-5, the CI zero-test guard as a separate commit needing the owner's yes. Item 6 is a verification task: launch the ben sim on Rolling with the real navigator once nav#127 allows, send one mission, confirm Navigator=active, and record the result here and on nav#127.
