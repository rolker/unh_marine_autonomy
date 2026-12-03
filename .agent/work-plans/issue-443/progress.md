---
issue: 443
---

# Issue #443 — marine_interfaces: coverage messages and docs/interfaces.md still state the old "above the water surface is not covered" rule

## Issue Review
**Status**: complete
**When**: 2026-12-03 12:08 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)

**Issue**: #443

### Scope Assessment

**Well-scoped?** Yes — comment and documentation text in three files, one PR, no field changes. The issue's list of places to change is incomplete (see Recommendations).
**Right repo?** Yes — `marine_interfaces` messages and `docs/interfaces.md` live here; the scoring code is in rolker/cube_bathymetry.
**Serves**: none (the project keeps no goals document that this issue cites); it keeps the interface statement in step with cube_bathymetry#188.
**Design picture?** No change — the owner's rule decision of 2026-12-01 is settled; this restates it. The project has no design document to update.
**Dependencies**: rolker/cube_bathymetry#188 part 5 (the rule itself). Backport to `jazzy` by cherry-pick, by deadpool agents.

### Principle Alignment

| Principle | Status | Notes |
|---|---|---|
| Modularity and Decoupling | Watch | `marine_interfaces` is the one statement producer and consumers read ("so that producer and consumers read one statement"); the rule must be restated in every place that carries it, not only the three listed. |
| Standards Compliance | OK | S-44 depth wording in `SurveyStandard.msg` (line 10) stays correct: the standard is still judged at a depth below the instantaneous surface; only coverage changes. |

### ADR Applicability

| ADR | Triggered | Notes |
|---|---|---|
| Local ADRs (docs/decisions, 0001-0010) | No | Message comments and docs only; none of the 0001-0010 ADRs cover the coverage rule. |

### Consequences

- Message comment edits change the `.msg` files, which changes their message hash only if field lines change; comment-only edits do not, so no consumer rebuild is forced.
- The issue itself says the consumer consequences must be written: `area_covered` no longer drops at low water; a wrong tide, datum or sign shows only in `area_meeting_standard` and the assessor's above-surface WARN.

### Recommendations

- Extend the list of statements to change beyond the issue's three places. A grep for `depth >= 0` finds more: `docs/interfaces.md` line 312 (the `CoverageContribution.area_meeting_standard` bullet: "only if the source has a finite depth >= 0 ..."), line 311 (`CoverageContribution.area_covered`, "finite depth >= 0 there"), `CoverageAssessment.msg` line 49 (the `area_covered` field comment "any source covers it (finite depth >= 0)") and `CoverageContribution.msg` lines 11 and 30 (the "As in the union test ..." sentence and the `area_covered` field comment; the issue names only the header lines 7 to 11 and "the `area_covered` field comment").
- Decide the standard's depth wording for competing sources: in the union test and `area_meeting_standard` statements, state what happens to a source whose cell is above the surface (judged at depth 0, allowance `a`, per the issue) so a competing above-surface source's depth is stated, not left as "finite depth >= 0"; also check `docs/interfaces.md` line 280 ("Depth is depth below the instantaneous water surface, positive down; ... converted by the assessor") still reads right when depth can be negative before clamping to 0.
- Check the final wording against the cube_bathymetry field commits `fef36ef` and `ff47b98` (gitcloud) before writing, so the tie-break and "no source competes" sentences match what the assessor does, and write the backport as a clean cherry-pick (comment-only, no conflicts expected).


### Actions
- [ ] `marine_interfaces` is the one statement producer and consumers read ("so that producer and consumers read one statement"); the rule must be restated in every place that carries it, not only the three listed.
- [ ] Extend the list of statements to change beyond the issue's three places. A grep for `depth >= 0` finds more: `docs/interfaces.md` line 312 (the `CoverageContribution.area_meeting_standard` bullet: "only if the source has a finite depth >= 0 ..."), line 311 (`CoverageContribution.area_covered`, "finite depth >= 0 there"), `CoverageAssessment.msg` line 49 (the `area_covered` field comment "any source covers it (finite depth >= 0)") and `CoverageContribution.msg` lines 11 and 30 (the "As in the union test ..." sentence and the `area_covered` field comment; the issue names only the header lines 7 to 11 and "the `area_covered` field comment").
- [ ] Decide the standard's depth wording for competing sources: in the union test and `area_meeting_standard` statements, state what happens to a source whose cell is above the surface (judged at depth 0, allowance `a`, per the issue) so a competing above-surface source's depth is stated, not left as "finite depth >= 0"; also check `docs/interfaces.md` line 280 ("Depth is depth below the instantaneous water surface, positive down; ... converted by the assessor") still reads right when depth can be negative before clamping to 0.
- [ ] Check the final wording against the cube_bathymetry field commits `fef36ef` and `ff47b98` (gitcloud) before writing, so the tie-break and "no source competes" sentences match what the assessor does, and write the backport as a clean cherry-pick (comment-only, no conflicts expected).

## Checkpoint
**Status**: complete
**When**: 2026-12-03 12:09 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: the actions widen the same restatement to places the issue missed; no scope change)
**After**: issue-actions
**Decision**: proceed

The Issue Review's actions (restate the rule everywhere it appears, including docs/interfaces.md lines 311-312, CoverageAssessment.msg line 49 and CoverageContribution.msg lines 11 and 30; say what the union test and area_meeting_standard do with an above-surface source; re-check the line-280 wording; check against cube_bathymetry fef36ef/ff47b98; stay comment-only) are all inside the issue's goal of restating the new rule, so they go to the plan.

## Plan Authored
**Status**: complete
**When**: 2026-12-03 12:09 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Plan**: `.agent/work-plans/issue-443/plan.md` at `4c61c5a8`

Restate the new coverage rule (any finite elevation covers; standard judged at max(depth,0); consumer consequences) in the three message comments and six places in docs/interfaces.md, including the five the issue omits; comment-only, separate commits so they cherry-pick to jazzy. Open: stale "pending" notes in cube_bathymetry need a follow-up there (owner's call).
