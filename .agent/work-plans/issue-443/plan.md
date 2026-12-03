# Plan: marine_interfaces: coverage messages and docs/interfaces.md still state the old "above the water surface is not covered" rule

## Issue

https://github.com/rolker/unh_marine_autonomy/issues/443

## Context

cube_bathymetry's coverage_assessment (field commits `fef36ef`, `ff47b98`, in rolker/cube_bathymetry `jazzy` via PR 194 and in `rolling`) now covers a cell when a source has a finite elevation there, whatever the tide. A cell above the instantaneous surface is judged against the standard at depth 0 (allowance `a`). `marine_interfaces` still states the old rule ("finite depth >= 0") in 3 message comments and 5 places in `docs/interfaces.md`. This is comment and documentation text only: no field, no message hash change.

New rule, as the assessor states it (`coverage_assessor.h`, README):
- depth = h_surface - elevation, positive down, and can be negative;
- a source covers a cell when its elevation there is finite; uncertainty is not needed; covered when any source covers it;
- the standard is judged at `max(depth, 0)`;
- competing for the standard: a source with a finite elevation and a finite uncertainty >= 0; smallest uncertainty supplies the depth; ties go to the shallower judged depth; meets when `u <= allowed(max(depth, 0))`; a covered cell where none competes does not meet.

## Approach

1. **Message comments** — rewrite the coverage paragraph in `CoverageAssessment.msg` (lines 17-27), the header and field comment in `CoverageContribution.msg` (lines 7-12, 30) and the `area_covered` field comment in `CoverageAssessment.msg` (line 49) to the new rule, in the wording above. Add the consequences for consumers: `area_covered` no longer drops at low water; a wrong tide, datum or sign no longer shows as a drop in `area_covered` and can show only in `area_meeting_standard` and in the assessor's above-surface WARN. Comment lines only; no field line is touched.
2. **docs/interfaces.md** — same wording in: the Conventions "Depth is ..." bullet (line 280: say depth can be negative for a cell above the surface, and that the standard is judged at `max(depth, 0)`), the union-test bullet (284; keep "The assessing node must implement this rule"), the defaults bullet (285), `CoverageAssessment.area_covered` (304), `CoverageContribution.area_covered` (311) and `.area_meeting_standard` (312). Add a short consumer-consequences sentence once (in the union-test bullet or after it), not repeated per field.
3. **Check** — `grep -rn "depth >= 0\|above the water surface"` over `marine_interfaces` and `docs` finds no leftover statement of the old rule; confirm `git diff` for `.msg` files touches only `#` comment lines except the trailing field comments, which leave field type and name unchanged. Build marine_interfaces with the package's build.sh (`-j 4` if a job count is needed) to show the .msg files still generate.
4. **Commits** — code/doc commit(s) separate from the `.agent/work-plans/` record commits; the doc/message commit is a standalone change, so it cherry-picks cleanly to `jazzy` (deadpool agents do that).

## Files to Change

| File | Change |
|------|--------|
| `marine_interfaces/msg/CoverageAssessment.msg` | coverage paragraph (17-27) and `area_covered` comment (49) |
| `marine_interfaces/msg/CoverageContribution.msg` | header (7-12) and `area_covered` comment (30) |
| `docs/interfaces.md` | lines 280, 284, 285, 304, 311, 312 |

## Prior Art

The rule text already exists in cube_bathymetry (`coverage_assessor.h` rules block, `coverage_assessment/README.md`, commit messages of `fef36ef` and `ff47b98`, citing IHO S-44 6.1.0 3.2.2 for judging a drying cell at depth 0). Taken: its wording and its S-44 reference, so producer and consumers read one statement. Nothing new is built.

## Serves

none: the project keeps no goals document; it keeps the interface statement in step with rolker/cube_bathymetry#188 (the owner's 2026-12-01 decision to take the field rule). Design section: none.

## Design Picture

No change to the design picture; the project has no design document.

## Principles Self-Check

| Principle | Consideration |
|---|---|
| Modularity and Decoupling | `marine_interfaces` is the one statement both sides read; every place carrying the rule is restated, including the five the issue does not list |
| Standards Compliance | `SurveyStandard.msg` depth wording stays right (the standard is still judged at a depth below the surface); S-44 reference carried |

## ADR Compliance

| ADR | Triggered | How addressed |
|---|---|---|
| Local ADRs 0001-0010 | No | Comments and docs only |

## Consequences

| If we change... | Also update... | Included in plan? |
|---|---|---|
| Message comments | message hash | No effect: comment-only, no field change |
| The stated rule | cube_bathymetry's `coverage_assessor.h` block and README, which say the message comments "still" state the old rule | No, follow-up in rolker/cube_bathymetry: drop those "pending" notes once this lands |
| `rolling` commits | `jazzy` | Cherry-pick by deadpool agents; kept clean by comment-only, separate commits |

## Open Questions

- Owner/other repo: the "pending" notes in cube_bathymetry (header comment, README, AGENTS.md line) become stale when this merges; they need a follow-up there (cube_bathymetry#188 or a new issue, the owner's call).

## Estimated Scope

Single PR to `rolling`, then a cherry-pick to `jazzy`.
