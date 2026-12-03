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

## Plan Review
**Status**: complete
**When**: 2026-12-03 12:14 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: needs-work

**Issue**: #443 — marine_interfaces: coverage messages and docs/interfaces.md still state the old "above the water surface is not covered" rule
**Plan**: `.agent/work-plans/issue-443/plan.md` at `4c61c5a8`
**Branch**: `feature/issue-443`
**Repository**: rolker/unh_marine_autonomy
**Serves**: none: the project keeps no goals document; it keeps the interface statement in step with rolker/cube_bathymetry#188 (the owner's 2026-12-01 decision to take the field rule). Design section: none.

Checked against the source of truth: rolker/cube_bathymetry `fef36ef` (coverage_assessor.cpp/.h, node WARN) and `ff47b98` (coverage_assessment/README.md "The drying rule"), both on cube_bathymetry `rolling` and `jazzy` (read-only clone at ~/project11/rolling/sensors/src/cube_bathymetry). The plan's rule summary matches the code (covers on finite elevation; competes on finite elevation and finite u >= 0; judged depth `max(depth, 0)`; tie on the smaller judged depth; covered-but-no-competitor does not meet). The gaps are places and consequences the plan does not carry.

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | Comment and doc text only, one PR, no field lines; cherry-picks cleanly to jazzy. |
| Issue alignment | Needs work | All the issue's places and the Issue Review's extra ones are listed, and the issue's two consumer consequences are carried. Two places that state the old judged depth are missed (findings 1, 2), and one consumer consequence from the source README is missing (finding 3). Serves line checked: no goals document, "none" is acceptable. |
| File targeting | Needs work | Missing `docs/interfaces.md` line 305 and `marine_interfaces/msg/SurveyStandard.msg` lines 12-15. |
| Consequences | Needs work | Consumer consequence that the assessment's `area_meeting_standard` can still fall at low water is absent; the cube_bathymetry "pending" follow-up is correctly left as an open question for the owner. |
| Principle alignment | Needs work | "A change includes its consequences": the Principles Self-Check states that `SurveyStandard.msg` wording "stays right", but its "allowed(depth) for its own depth" now contradicts the clamp for a drying cell (finding 2). "Test what breaks": comment-only; the build check is the right verification. |
| ADR compliance | Good | No ADR triggered. Minor: local ADRs now run to 0013, not 0010 (none of 0011-0013 is triggered). |
| ROS conventions | Good | Comment-only `.msg` edits; no field, type or hash change; build via the package's build.sh with a job count. |

### Findings

1. **[File targeting] must-fix** — `docs/interfaces.md` line 305 (`CoverageAssessment.area_meeting_standard`: "smallest uncertainty across competing sources is at most `allowed(depth)`, depth from that source") is not in the plan. Under the new rule it is `allowed(max(depth, 0))`, the judged depth (coverage_assessor.cpp: `judged = std::max(depth, 0.0)`; `meets(u, judged)`). Add it to step 2 and the Files table. The planned grep (`depth >= 0\|above the water surface`) would not catch it; also grep for `allowed(depth)` and `own depth` over `marine_interfaces` and `docs`.
2. **[Principle alignment] must-fix** — `SurveyStandard.msg` lines 12-15 say a cell meets "when its uncertainty ... is at most allowed(depth) for its own depth". For a cell above the surface the depth is negative and `sqrt(a^2 + (b*depth)^2)` would exceed `a`, whereas the assessor uses `a` (depth 0). The plan's self-check says this wording "stays right"; it does not. Add a comment-only change there (e.g. "for its own depth, taken as 0 for a cell above the instantaneous surface (IHO S-44 6.1.0 3.2.2); see CoverageAssessment"), or say explicitly why the assessment's statement alone suffices. The interfaces.md `SurveyStandard.a` bullet (line 289) reads fine as a formula and needs no change.
3. **[Consequences] must-fix** — The plan writes only "`area_covered` no longer drops at low water; a wrong tide ... can show only in `area_meeting_standard` and the WARN". The source README (ff47b98, "What an operator should know") adds a consumer-visible case: the assessment's `area_meeting_standard` can still **fall** as the tide falls, when a dried source has a smaller or equal uncertainty than a submerged one (it wins, is judged at `a`, and can fail where the submerged one met; test `ADriedWinnerCanLowerTheUnionMeetingArea`), while a per-source `area_meeting_standard` can only rise. Without it, a consumer reading the new statement would take every drop in `area_meeting_standard` at low water as a tide/datum fault. Add it to the one consumer-consequences sentence.
4. **[Issue alignment] suggestion** — In the union-test text, the parenthetical "(NaN, infinite, negative or nodata-sentinel values do not)" must not survive as is: "negative" now applies to uncertainty only, never to depth. Also write "supplies the (judged) depth" rather than "supplies the depth", and state that the clamp applies per source too (README: "The clamp is applied before the tie-break and before the standard test, for the union and per source alike"), in the `CoverageContribution.msg` header and interfaces.md line 312.
5. **[Consequences] suggestion** — The README says `area_covered`, per-source `area_covered` and `area_unique` "no longer depend on the water surface at all"; that is a cleaner consumer statement than "no longer drops at low water" and also covers `area_unique` (interfaces.md line 313 "by the same rule" then needs no change).
6. **[ADR compliance] suggestion** — Correct the ADR row to "Local ADRs 0001-0013: none triggered".

### Summary

The rule summary in the plan matches cube_bathymetry `fef36ef`/`ff47b98`, and the plan is well scoped and comment-only. It misses two places that still state the unclamped judged depth (interfaces.md line 305, SurveyStandard.msg lines 12-15) and one consumer consequence (the union meeting area can still fall at low water). Add those and it is ready.

### Recommended Actions

- [ ] Add `docs/interfaces.md` line 305 to step 2 and the Files table: `allowed(max(depth, 0))`, the judged depth; widen the step 3 grep to `allowed(depth)` and `own depth`.
- [ ] Add `marine_interfaces/msg/SurveyStandard.msg` lines 12-15 (comment-only) so "its own depth" is taken as 0 above the surface, and fix the Principles Self-Check row that says its wording stays right.
- [ ] Add the consumer consequence: the assessment's `area_meeting_standard` can still fall at low water when a dried source wins on uncertainty; per-source `area_meeting_standard` can only rise.
- [ ] (Suggestion) Drop "negative" for depth from the union-test parenthetical; "supplies the judged depth"; state the clamp applies per source too.
- [ ] (Suggestion) Use "no longer depend on the water surface" for `area_covered`/`area_unique`; ADR row 0001-0013.

## Checkpoint
**Status**: complete
**When**: 2026-12-03 12:12 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: plan review needs-work with 3 must-fix; all within the issue's goal of restating the new rule)
**After**: plan
**Decision**: revise

Revise the plan to take in the Plan Review's three must-fix findings (docs/interfaces.md line 305 area_meeting_standard bullet and a wider check grep; SurveyStandard.msg lines 12-15 comment; the consumer consequence that the assessment's area_meeting_standard can still fall at low water while each source's own can only rise) and its three suggestions. SurveyStandard.msg is added as a comment-only change: it states the same rule, so it is inside the issue's goal.

## Plan Authored
**Status**: complete
**When**: 2026-12-03 12:25 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Plan**: `.agent/work-plans/issue-443/plan.md` at `8453c7e4`

Revision: takes in the three must-fix findings (interfaces.md line 305 judged depth; SurveyStandard.msg lines 12-15 comment-only; the consumer consequence that the assessment's area_meeting_standard can still fall at low water while per-source can only rise) and the three suggestions (drop "negative" for depth and say "judged depth" and the per-source clamp; "no longer depend on the water surface" for area_covered/area_unique; ADR row 0001-0013). Check grep widened to allowed(depth) and own depth.

## Plan Review
**Status**: complete
**When**: 2026-12-03 12:13 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: ready

**Issue**: #443 — marine_interfaces: coverage messages and docs/interfaces.md still state the old "above the water surface is not covered" rule
**Plan**: `.agent/work-plans/issue-443/plan.md` at `8453c7e4`
**Branch**: `feature/issue-443`
**Repository**: rolker/unh_marine_autonomy
**Serves**: none: the project keeps no goals document; it keeps the interface statement in step with rolker/cube_bathymetry#188 (the owner's 2026-12-01 decision to take the field rule). Design section: none.

Review of the revised plan. Rule wording re-checked against rolker/cube_bathymetry (read-only clone at ~/project11/rolling/sensors/src/cube_bathymetry, `rolling`): `coverage_assessor.cpp` (cover on finite elevation; compete on finite u >= 0; `judged = std::max(depth, 0.0)`; `meets(u, judged)`; tie `u == win_u && judged < win_depth`), `coverage_assessor.h` rules block and README "The drying rule" / "What an operator should know" (ff47b98). The plan's rule summary matches on every point, including the clamp before the tie-break and per source. Whole-repo grep (`depth >= 0`, `above the (water) surface`, `allowed(depth)`, `own depth`, `finite depth`, `low water|low tide|drying`, and every file naming `area_covered`/`CoverageAssessment`/`CoverageContribution`) finds the old rule only in the places the plan lists: CoverageAssessment.msg 17-28 and 49, CoverageContribution.msg 7-12 and 30, SurveyStandard.msg 12-15, docs/interfaces.md 280, 284, 285, 304, 305, 311, 312. No other package or README carries it.

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | Comment and doc text in four files; no field line; one PR, cherry-picks cleanly to jazzy. |
| Issue alignment | Good | Previous must-fix 1 (interfaces.md 305, judged depth `allowed(max(depth, 0))`), 2 (SurveyStandard.msg 12-15, depth taken as 0 above the surface, S-44 6.1.0 3.2.2; self-check row corrected) and 3 (assessment's `area_meeting_standard` can still fall when a dried source wins on smaller or equal uncertainty; per-source can only rise) are all taken in. Suggestions 4-6 taken in too. Serves "none" acceptable (no project goals document). |
| File targeting | Good | Matches the grep above; line 313 (`area_unique`, "by the same rule") and line 289 (formula) rightly left alone. |
| Consequences | Good | Message hash unaffected; cube_bathymetry "pending" notes left as an owner follow-up; jazzy cherry-pick. One wording nuance (finding 1). |
| Principle alignment | Good | One statement for producer and consumers; "Test what breaks": comment-only, build of marine_interfaces plus grep is the right check. |
| ADR compliance | Good | Local ADRs 0001-0013, none triggered. |
| ROS conventions | Good | Comment-only `.msg` edits, trailing field comments only; build with a job count. |

### Findings

1. **[Consequences] suggestion** — The plan's consumer sentence ends "a fall in the assessment's `area_meeting_standard` at low water is not by itself a tide or datum fault (the assessor's above-surface WARN is the check)". The README is narrower: the WARN and count see only cells more than 1 m above the surface, and a surface off by less than that can show in the standard alone, "and need not show there either" (a dried cell that still passes at `a`). Do not present the WARN as the complete check; say it catches cells more than 1 m above the surface, as the README does.
2. **[Issue alignment] suggestion** — CoverageContribution.msg lines 21-23 and interfaces.md line 314 explain that a single source's `area_meeting_standard` can exceed the assessment's "because the union test takes depth from the source with the smallest uncertainty". Not wrong, but under the new rule the README's phrasing ("the union takes the verdict from the smallest uncertainty") is the accurate one, since the winner's judged depth is clamped; optionally align these two sentences while the paragraphs are open.

### Summary

The revision takes in all three must-fix findings and the three suggestions of the previous review, its rule wording matches the cube_bathymetry code and README, and no statement of the old rule is left outside the plan's list. Ready for implementation; two wording suggestions.

### Recommended Actions

- [ ] (Suggestion) Qualify the WARN in the consumer sentence: it sees only cells more than 1 m above the surface.
- [ ] (Suggestion) Optionally say "takes the verdict from" in CoverageContribution.msg 21-23 and interfaces.md 314.

## Checkpoint
**Status**: complete
**When**: 2026-12-03 12:14 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: revised plan's review has no must-fix; its two suggestions are wording directions for the implement pass)
**After**: plan
**Decision**: proceed

Directions for the implement pass, from the second Plan Review: (1) the consumer sentence must not present the above-surface WARN as the check: per the cube_bathymetry README the WARN only sees cells more than 1 m above the surface, so a smaller tide or datum error may show nowhere; say that. (2) In CoverageContribution.msg lines 21-23 and docs/interfaces.md line 314, say the union "takes the verdict from" the smallest-uncertainty source (the README's words), not "takes depth from".

## Implementation
**Status**: complete
**When**: 2026-12-03 12:15 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Branch**: feature/issue-443 at `20310bcf`

- `CoverageAssessment.msg`: coverage paragraph restates the drying rule (finite elevation covers; compete on finite elevation and finite u >= 0; judged depth `max(depth, 0)`, allowance `a` above the surface, S-44 6.1.0 3.2.2; clamp before tie-break, union and per source); one consumer-consequences paragraph (area_covered/area_unique independent of the surface; assessment's area_meeting_standard can still fall when a dried source wins, per-source only rises; WARN sees only cells more than 1 m above the surface, so a smaller error may show nowhere); `area_covered` field comment.
- `CoverageContribution.msg`: header (finite elevation, per-source clamp), "takes the verdict from", `area_covered` field comment.
- `SurveyStandard.msg`: "its own depth" taken as 0 above the surface (allowance `a`).
- `docs/interfaces.md`: Conventions depth bullet, new coverage bullet, union test, consumer-consequences bullet, defaults bullet, `CoverageAssessment.area_covered`/`area_meeting_standard`, `CoverageContribution.area_covered`/`area_meeting_standard`, invariants "takes the verdict from".
- Comment-only: field lines change only in trailing comments; grep finds no old-rule statement left. `marine_interfaces` builds (`build.sh --packages-select marine_interfaces --parallel-workers 4`).
- Code commit `20310bcf` is separate from `.agent/` record commits, for a clean jazzy cherry-pick.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-03 12:22 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: changes-requested

**Branch**: feature/issue-443 at `22e287eb`
**Base**: origin/rolling
**Depth**: Deep (reason: 355 changed lines incl. the .agent records; 30 lines of comment/doc text in 4 files)
**Must-fix**: 2 | **Suggestions**: 3
**Round**: 1 | **Ship**: continue — round 1: 2 must-fix; first round always re-reviews after fixes

Checked against cube_bathymetry rolling (`coverage_assessor.cpp` assessArea, `coverage_assessor.h`, `coverage_assessment_node.hpp` WARN, README "The drying rule"): coverage on finite elevation, competition on finite elevation and finite u >= 0, clamp `max(depth, 0)` before tie-break and test for union and per source, ties to the shallower judged depth, WARN at depth < -1 m, S-44 6.1.0 3.2.2 citation all match. Field lines of all three .msg files are identical to origin/rolling with comments stripped. No old-rule wording left outside `.agent/`. Reviewers: Claude adversarial, gemini and codex all completed.

### Findings
- [x] (must-fix) Tide trend is backwards: as the tide falls the judged depth and allowed() shrink, so every area_meeting_standard (per source and union) can only stay or fall; the README's "can only rise / can fall" compares the new rule with the old one at a fixed tide, not a falling tide. Restate both points correctly — `marine_interfaces/msg/CoverageAssessment.msg:37-41`, `docs/interfaces.md:286` (all 3 reviewers + lead)
- [x] (must-fix) "a smaller surface error may show nowhere" implies a large one shows; a surface set too high never trips the WARN at any size and only loosens the standard. Say the WARN catches only a surface too low by more than 1 m — `marine_interfaces/msg/CoverageAssessment.msg:42-44`, `docs/interfaces.md:286` (Claude adversarial, gemini)
- [x] (suggestion) Nodata sentinels: the union test says they do not compete but coverage says any finite elevation covers, and the assessor only tests isfinite; say nodata must arrive as NaN (or apply one predicate to both) — `marine_interfaces/msg/CoverageAssessment.msg:19,27`, `docs/interfaces.md:284-285` (all 3 reviewers)
- [x] (suggestion) `h_surface` is never defined (instantaneous water-surface height, positive up, in the grid's vertical datum), and "(a drying height)" is a chart-datum term; say "drying at the current tide" — `marine_interfaces/msg/CoverageAssessment.msg:17-18`, `docs/interfaces.md:280`
- [x] (suggestion) The citation reads as if S-44 3.2.2 prescribes depth 0; it caps drying-zone uncertainty at the adjacent submerged limit. Present the clamp as the assessor's fail-closed choice consistent with 3.2.2 — `marine_interfaces/msg/SurveyStandard.msg:15`, `CoverageAssessment.msg:24-25`, `docs/interfaces.md:280` (codex)

## Implementation
**Status**: complete
**When**: 2026-12-03 12:23 -05:00
**By**: Claude Code Agent (claude-opus-5-5)

**Branch**: feature/issue-443 at `760ff6bf`
**Addressed**: Local Review (Pre-Push) at `22e287eb` (2026-12-03 12:22 -05:00)
**Commits**: 760ff6bf

All five findings checked against cube_bathymetry (rolling clone) coverage_assessor.cpp/.h, source_accumulator.cpp and coverage_assessment_node.hpp; the code agrees with each. The edits overlap in the same comment paragraphs, so they share one comment-only commit (no field or hash change; cherry-picks to jazzy on its own). marine_interfaces rebuilt clean (`./build.sh --packages-select marine_interfaces --parallel-workers 4`, only the existing CMake deprecation warning). No script suites apply (no scripts changed).

### Actions
- [x] (must-fix) Tide trend restated: the competing set and the winner's uncertainty do not depend on the tide, and judged depth max(h_surface - elevation, 0) falls with it, so the assessment's and every source's area_meeting_standard can only stay or fall as the tide falls; the dried-winner case is the new-vs-old rule comparison and is left to the README — `marine_interfaces/msg/CoverageAssessment.msg:45-55`, `docs/interfaces.md:286`
- [x] (must-fix) WARN reach: it counts depth < -kNegativeDepthMargin (1 m) only; a surface set too high never trips it and only loosens the standard; only a surface too low by > 1 m can, where seafloor then lies > 1 m above it — same lines
- [x] (suggestion) Nodata must arrive as NaN: assessor and accumulator test only isfinite (and u >= 0), no sentinel handling; the union test's "nodata-sentinel values do not" claim removed — `CoverageAssessment.msg:25-27`, `docs/interfaces.md:284-285`
- [x] (suggestion) h_surface defined (instantaneous water-surface height, positive up, grid's vertical datum; the node logs it as ellipsoid height) and "drying at the current tide" — `CoverageAssessment.msg:17-20`, `docs/interfaces.md:280`
- [x] (suggestion) Depth-0 clamp presented as the assessor's fail-closed choice, consistent with S-44 6.1.0 3.2.2 — `SurveyStandard.msg:15-18`, `CoverageAssessment.msg:28-35`, `docs/interfaces.md:280`

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-03 12:29 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: changes-requested
**Dispatch**: resumed (agent a115437589956ddf7, resume 1 of 3)

**Branch**: feature/issue-443 at `1dfbdd34`
**Base**: origin/rolling
**Depth**: Deep (reason: whole-diff classification, 6 files incl. the .agent records; about 50 lines of comment/doc text in 4 files)
**Must-fix**: 2 | **Suggestions**: 2
**Round**: 2 | **Ship**: recommended — round 2: 2 mechanical must-fix (prev 2), not rising — fix and ship rather than another full round

Round 1's fixes checked against cube_bathymetry rolling (`coverage_assessor.cpp`, `source_accumulator.cpp:182-194`, `coverage_assessment_node.hpp:1669-1676`, README). Correct now: tide trend (all area_meeting_standard non-increasing as the tide falls, union included), h_surface definition (ellipsoid height, as the node logs it), "drying at the current tide", the S-44 framing as the assessor's fail-closed choice, removal of the unbacked nodata-sentinel exclusion. Field lines of all three .msg files still identical to origin/rolling with comments stripped. Reviewers: Claude adversarial (fresh), gemini and codex all completed. Dropped: gemini's non-finite h_surface (assessArea throws and the node refuses the surface; raised and dropped in round 1 too) and two points on pre-existing wording.

### Findings
- [x] (must-fix) WARN statements are false: it fires for any cell where some source's seafloor lies more than 1 m above the given surface, so real drying ground trips it with a correct surface, a surface too low by under 1 m can trip it, and a surface too high only lowers the count (it can still fire). Say that, and that it cannot tell drying ground from an error — `marine_interfaces/msg/CoverageAssessment.msg:49-54`, `docs/interfaces.md:286` (all 3 reviewers + lead)
- [x] (must-fix) Nodata: "-9999 ... would count as a measured uncertainty" is wrong; uncertainty must be finite and >= 0 (`coverage_assessor.cpp:95`, `source_accumulator.cpp:186`), so a negative sentinel is treated as missing. Only elevation is tested for finiteness alone: a finite elevation sentinel covers (and is judged at a huge depth); a finite non-negative uncertainty sentinel would count as measured — `marine_interfaces/msg/CoverageAssessment.msg:25-27`, `docs/interfaces.md:284` (adversarial, gemini, codex)
- [x] (suggestion) Tide-trend wording: state it holds for unchanged grids and standard; "every judged depth shrinks" → "no judged depth grows" (cells clamped at 0 stay); "(and only rise as it rises)" → "can only stay the same or rise"; "deepens every judged depth and only loosens the standard" → "no judged depth gets shallower, so the standard never gets stricter" — `marine_interfaces/msg/CoverageAssessment.msg:45-53`, `docs/interfaces.md:286` (adversarial, codex)
- [x] (suggestion) S-44 3.2.2 paraphrase: add "navigable at high tide" and "submerged area outside it" (the README's quote) — `marine_interfaces/msg/CoverageAssessment.msg:31-33`, `docs/interfaces.md:280` (adversarial)

## Implementation
**Status**: complete
**When**: 2026-12-03 12:29 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent aaa445b9ce902ca72, resume 1 of 3)

**Branch**: feature/issue-443 at `08cc44f1`
**Addressed**: Local Review (Pre-Push) at `1dfbdd34` (2026-12-03 12:29 -05:00)
**Commits**: 08cc44f1

All four findings checked against cube_bathymetry (rolling clone) coverage_assessor.cpp:82-112, source_accumulator.cpp:181-186, coverage_assessment_node.hpp:1670-1675 and the README's drying-rule quote of S-44 3.2.2; the code agrees with each. One comment-only commit (overlapping paragraphs), no field or hash change. marine_interfaces rebuilt clean (`./build.sh --packages-select marine_interfaces --parallel-workers 4`, only the existing CMake deprecation warning). No scripts changed, so no suites apply.

### Actions
- [x] (must-fix) WARN stated as a count of cells where some covering source's seafloor lies > 1 m above the given surface (checked before the uncertainty test), not an error detector: drying ground trips it with a correct surface, it cannot tell the two apart, a surface too low raises the count and one too high lowers it but can still fire — `marine_interfaces/msg/CoverageAssessment.msg:47-61`, `docs/interfaces.md:286`
- [x] (must-fix) Nodata narrowed to elevation: only it is tested for finiteness alone, so a finite sentinel covers and is judged at a meaningless depth; uncertainty must be finite and >= 0, so a negative sentinel is missing and a finite non-negative one counts — `CoverageAssessment.msg:25-29`, `docs/interfaces.md:284`
- [x] (suggestion) Tide trend: holds with grids and standard unchanged; "no judged depth grows" (clamped cells stay at 0); "can only stay the same or rise" as it rises; a surface too high means no judged depth gets shallower, so the standard never gets stricter — same lines as the WARN
- [x] (suggestion) S-44 3.2.2 paraphrase now says "a drying zone that is navigable at high tide" and "the submerged area outside it" — `CoverageAssessment.msg:33-35`, `docs/interfaces.md:280`

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-03 12:31 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved
**Dispatch**: resumed (agent a115437589956ddf7, resume 2 of 3)

**Branch**: feature/issue-443 at `568ae497`
**Base**: origin/rolling
**Depth**: Deep (reason: round 3 convergence check per handoff)
**Must-fix**: 0 | **Suggestions**: 0
**Round**: 3 | **Ship**: recommended — no must-fix findings

Scope: round 2's four findings and the fix diff 0e5ac910..08cc44f1 (outside `.agent/`), checked by the lead and a fresh Claude adversarial against cube_bathymetry rolling (`coverage_assessor.cpp:82-108`, `source_accumulator.cpp:182-194`, `coverage_assessment_node.hpp:1648-1676`, README). All four are resolved and correct: the WARN is stated as a count (drying ground trips it with a correct surface; too low raises, too high lowers but can still fire); nodata elevation must be NaN, while a negative uncertainty sentinel is treated as missing and a non-negative one counts; the tide trend is qualified (unchanged grids and standard, clamped cells stay at 0, stay-or-fall / stay-or-rise); the S-44 3.2.2 paraphrase now says "navigable at high tide" and "outside it". Field lines of all three .msg files still identical to origin/rolling with comments stripped. Cross-model: skipped (round-3 convergence check, per handoff). Two optional nits were below the threshold and dropped: "raises the count" could read "can only raise", and the node sums the count over overlapping areas.

### Findings
- [ ] No issues found. LGTM.

## Checkpoint
**Status**: complete
**When**: 2026-12-03 12:30 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: round-3 convergence check approved, 0 must-fix, 0 suggestions)
**After**: publish
**Decision**: publish

Published to `rolling` as "Part of #443"; the jazzy cherry-pick of the three comment-only commits (20310bcf, 760ff6bf, 08cc44f1) is for the deadpool agent.

## Integrated Review
**Status**: complete
**When**: 2026-12-03 12:31 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Reviews-read**: none

**PR**: #446 at `0a170ac`
**Sources**: 2 (Local Review (Pre-Push) @ `568ae497` (covers 0a170ac via bookkeeping), CI rollup)
**Cross-source confirmations**: 0
**CI**: pending

Three pre-push rounds: round 1 (5 findings) and round 2 (4 findings) were all fixed and ticked; round 3 at `568ae497` approved with 0 must-fix and 0 suggestions. The head adds only the issue-443 progress commits. No GitHub reviews or conversation comments; no Copilot review was requested. CI `build-and-test (rolling)` and `build-and-test (jazzy)` were still running when read.

### Findings
- [x] No open findings. (deferred: not a finding: the triage's 'no open findings' line written as a checkbox; nothing to fix)

### False positives
- None.

## Checkpoint
**Status**: complete
**When**: 2026-12-03 12:42 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: the only open box is "- [ ] No open findings.", a non-finding the triage wrote as a checkbox; merging past it would be the owner's answer, so the fix pass closes it)
**After**: findings
**Decision**: address

CI passed on head 0a170ac: build-and-test (jazzy) pass 10m0s, build-and-test (rolling) pass 7m19s. The fix pass ticks the non-finding box with a note and changes no code; the PR-mode re-review after it runs as the cold read.

## Implementation
**Status**: complete
**When**: 2026-12-03 12:42 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent aaa445b9ce902ca72, resume 2 of 3)

**PR**: #446 at `def4ad28`
**Addressed**: Integrated Review at `0a170ac` (2026-12-03 12:31 -05:00)
**Commits**: none (no code or docs changed)

The Integrated Review's only open box was "No open findings.", a non-finding the triage wrote as a checkbox. It is ticked with that note; no code, message or doc changed, so no rebuild or suite was needed. CI on 0a170ac passed (per the Checkpoint at 12:42).

### Actions
- [x] "No open findings." — progress.md Integrated Review (deferred: not a finding; nothing to fix)

## Local Review
**Status**: complete
**When**: 2026-12-03 12:44 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**PR**: #446 at `33a259b`
**Depth**: Standard (reason: cold read, cross-model only: codex, per handoff)
**Must-fix**: 0 | **Suggestions**: 3

Codex ran (EXIT=0) on title, URL and final diff only. It reported 1 must-fix and 2 suggestions. The lead judged them as follows: the float-rounding must-fix becomes a suggestion, because it is an omission the old text already had and lies outside the drying rule. The before/after-rule comparison is dropped: a field comment states the current rule, not its history. The output-scope finding is split in two.

### Findings
- [ ] (suggestion) The stated comparison `u <= allowed(max(depth, 0))` omits that the assessor rounds the allowance to float before comparing (`SurveyStandard::meets` in cube_bathymetry `area_registry.h`). At the threshold, e.g. a drying cell with a = 0.1 and u = 0.1f, a consumer comparing in double disagrees with the producer. Say so in the union and per-source text. — `docs/interfaces.md:285`, `marine_interfaces/msg/CoverageAssessment.msg:39`
- [ ] (suggestion) "A wrong tide, datum or sign ... can show only in area_meeting_standard and in the above-surface WARN" leaves out the published `coverage_grid` meets-standard layer, which shows it too. — `marine_interfaces/msg/CoverageAssessment.msg:52`, `docs/interfaces.md:287`
- [ ] (suggestion) The WARN is described as "a count of cells", but the node sums per-area counts (`coverage_assessment_node.hpp:1650`), so a cell inside overlapping survey areas counts more than once. Say it is summed over areas. — `marine_interfaces/msg/CoverageAssessment.msg:55`, `docs/interfaces.md:287`

## Integrated Review
**Status**: complete
**When**: 2026-12-03 12:44 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent af8afb006f2549249, resume 1 of 3)
**Reviews-read**: none

**PR**: #446 at `4f84184`
**Sources**: 2 (Local Review @ `33a259b` (covers 4f84184 via bookkeeping; codex cold read), CI rollup)
**Cross-source confirmations**: 0
**CI**: pending

CI on GitHub head 33a259b was re-running (both jobs pending) when read; the same comment-only content passed on 0a170ac (jazzy, rolling). No GitHub reviews or conversation comments; no Copilot review requested. The cold read's three suggestions were checked against cube_bathymetry rolling (dd36299) and all three hold. None is must-fix; all are one-clause wording fixes.

### Findings
- [x] (suggestion, Local Review @ `33a259b`) The stated test `u <= allowed(max(depth, 0))` omits that the assessor compares in float: `SurveyStandard::meets` is `float(u) <= float(allowed(depth))` (`coverage_assessment/include/coverage_assessment/area_registry.h:67-69`), so a consumer comparing in double can disagree at the threshold. Present before this PR (the old text said `allowed(depth)` the same way), so it lies outside the drying rule, but the text claims "producer and consumers read one statement"; add "compared in float32" to the union test — `marine_interfaces/msg/CoverageAssessment.msg:41`, `docs/interfaces.md:285`
- [x] (suggestion, Local Review @ `33a259b`) "it can show only in area_meeting_standard and in the assessor's above-surface WARN" leaves out the published `coverage_grid` layer `meets_standard`, built from the same per-cell verdicts (`assessment_raster.h:46-52`, `coverage_assessment_node.hpp` buildCoverageGrid after the WARN). Name it too — `marine_interfaces/msg/CoverageAssessment.msg:53-54`, `docs/interfaces.md:286`
- [x] (suggestion, Local Review @ `33a259b`) The WARN is called "a count of cells", but the assessor counts each cell once per area (`coverage_assessor.cpp:88-113`) and the node sums over areas (`coverage_assessment_node.hpp:1649-1650`), so a cell inside overlapping areas counts once per area. Say "summed over areas" — `marine_interfaces/msg/CoverageAssessment.msg:55`, `docs/interfaces.md:286`

### False positives
None.

## Checkpoint
**Status**: complete
**When**: 2026-12-03 12:45 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: three valid one-clause wording fixes from the cold read; merging past open findings is the owner's alone)
**After**: findings
**Decision**: address

Fix the three open suggestions of Integrated Review 2138ad2d: "compared in float32" (CoverageAssessment.msg:41, docs/interfaces.md:285); name the coverage_grid meets_standard layer beside area_meeting_standard and the WARN (msg:53-54, interfaces.md:286); the WARN count is summed over areas, so a cell in overlapping areas counts more than once (msg:55, interfaces.md:286). Comment-only, one commit.

## Implementation
**Status**: complete
**When**: 2026-12-03 12:45 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent aaa445b9ce902ca72, resume 3 of 3)

**PR**: #446 at `9be20698`
**Addressed**: Integrated Review at `4f84184` (2026-12-03 12:44 -05:00)
**Commits**: 9be20698

All three suggestions checked against cube_bathymetry (rolling clone): area_registry.h:67-69, assessment_raster.cpp:92-112, coverage_assessor.cpp:88-113, coverage_assessment_node.hpp:1649-1670; the code agrees with each. One comment-only commit, no field or hash change. marine_interfaces rebuilt clean (`./build.sh --packages-select marine_interfaces --parallel-workers 4`, only the existing CMake deprecation warning). No scripts changed, so no suites apply.

### Actions
- [x] (suggestion) Union test now says the uncertainty and allowed(max(depth, 0)) are compared as float32, for the union and per source — `marine_interfaces/msg/CoverageAssessment.msg:41-43`, `docs/interfaces.md:285`
- [x] (suggestion) The coverage_grid `meets_standard` layer named beside area_meeting_standard and the WARN as where a wrong surface can show — `CoverageAssessment.msg:55-58`, `docs/interfaces.md:286`
- [x] (suggestion) The WARN count is summed over areas, so a cell inside overlapping areas counts once per area — `CoverageAssessment.msg:58-60`, `docs/interfaces.md:286`

## Local Review
**Status**: complete
**When**: 2026-12-03 12:51 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**PR**: #446 at `c9ffca8`
**Depth**: Standard (reason: fix-round re-review classified on the whole diff, comment/doc-only in 4 files plus .agent records; static, governance, plan drift, Claude adversarial, gemini + codex)
**Must-fix**: 0 | **Suggestions**: 5

Fix 9be20698 verified against cube_bathymetry rolling (dd36299): float32 compare (`area_registry.h:67-69`), meets_standard layer from the same verdicts (`assessment_raster.h:49-53`), WARN per area and summed (`coverage_assessor.cpp:88-113`, `coverage_assessment_node.hpp:1648-1650`). With comments stripped, every .msg field line is identical to origin/rolling. Dropped as false positive: gemini's non-finite h_surface fail-open (std::max(NaN, 0.0) returns NaN and meets() then fails closed; the node skips scoring without an accepted surface); gemini's float-narrowing, elevation-vs-depth grid and layer-coupling notes (out of scope or below threshold).

### Findings
- [ ] (suggestion) Reflow the paragraph 9be20698 left unevenly wrapped: line 42 is 91 columns, line 60 stops at "trips" — `marine_interfaces/msg/CoverageAssessment.msg:42,60` (Claude adversarial, gemini)
- [ ] (suggestion) WARN count is a threshold count, so "a surface set too low raises the count; one set too high lowers it" should be "can only raise or keep / lower or keep" — `marine_interfaces/msg/CoverageAssessment.msg:62`, `docs/interfaces.md:286` (Claude adversarial, codex, gemini)
- [ ] (suggestion) "can show only in area_meeting_standard, ..." holds for an accepted surface; when the surface is unavailable, stale, too far or misconfigured the node skips scoring and the last assessment stays latched (`coverage_assessment_node.hpp:1598-1620`); say so or scope the sentence — `marine_interfaces/msg/CoverageAssessment.msg:53-57`, `docs/interfaces.md:286` (codex)
- [ ] (suggestion) PR body lists three comment commits for the Jazzy cherry-pick and three review rounds; 9be20698 is a fourth comment-only commit and the cold read plus this re-review are missing — PR #446 body (lead)
- [ ] (suggestion) Pre-existing, follow-up rather than this PR: "depth below the instantaneous water surface, as S-44 defines it" may misattribute; S-44 6.1.0 3.2.1 speaks of reduced depth in a vertical reference frame (codex; S-44 text not checked locally) — `marine_interfaces/msg/SurveyStandard.msg:9-10`

## Integrated Review
**Status**: complete
**When**: 2026-12-03 12:52 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent af8afb006f2549249, resume 2 of 3)
**Reviews-read**: none

**PR**: #446 at `e0640eb`
**Sources**: 2 (Local Review @ `c9ffca8` (covers e0640eb via bookkeeping), CI rollup)
**Cross-source confirmations**: 0
**CI**: pending

CI on GitHub head c9ffca81 was still running (both jobs pending) when read. No GitHub reviews or conversation comments; no Copilot review requested. The re-review's five suggestions were checked against cube_bathymetry rolling (dd36299): three are valid wording fixes for this PR, none must-fix.

Not boxed: the stale PR #446 body (it lists three comment-only commits for the Jazzy cherry-pick and three review rounds; 9be20698 is a fourth comment-only commit and the cold read and fix round are missing) is the host's to update, not a code finding. The S-44 attribution in `marine_interfaces/msg/SurveyStandard.msg:9-10` ("depth below the instantaneous water surface, ... as S-44 defines it") is out of scope: that line is unchanged by this PR (the diff touches only lines 15-18) and concerns the depth definition, not the drying rule #443 restates. The S-44 text was not checked locally. Whether to open a follow-up issue is the owner's decision.

### Findings
- [x] (suggestion, Local Review @ `c9ffca8`) Reflow the paragraph 9be20698 left unevenly wrapped: line 42 is 91 columns (the rest stay at or under 77) and line 60 stops at 45 after "trips" — `marine_interfaces/msg/CoverageAssessment.msg:41-64` (deferred: text removed in ac01ea06 on the owner's direction to trim (Checkpoint e748ab11): the paragraph is gone, pointer to cube_bathymetry README 'The drying rule' instead)
- [x] (suggestion, Local Review @ `c9ffca8`) The WARN counts cells with h_surface - elevation < -1 m (`coverage_assessor.cpp:87-89`), a threshold test, so a lower surface can only raise the count or leave it unchanged, and a higher one can only lower it or leave it unchanged. "raises the count" / "lowers it" overstate; say "can only raise (or keep) / lower (or keep)" — `marine_interfaces/msg/CoverageAssessment.msg:62`, `docs/interfaces.md:286` (deferred: text removed in ac01ea06 on the owner's direction to trim (Checkpoint e748ab11): the paragraph is gone, pointer to cube_bathymetry README 'The drying rule' instead)
- [x] (suggestion, Local Review @ `c9ffca8`) "it can show only in area_meeting_standard, ..." holds only for a surface the node accepts. An unavailable, stale, too-far or misconfigured surface stops scoring and leaves the last assessment latched (`coverage_assessment_node.hpp:1595-1620`, "Not scoring ... the last assessment stays published"). Scope the sentence with "for a surface the assessor accepts" — `marine_interfaces/msg/CoverageAssessment.msg:53-57`, `docs/interfaces.md:286` (deferred: text removed in ac01ea06 on the owner's direction to trim (Checkpoint e748ab11): the paragraph is gone, pointer to cube_bathymetry README 'The drying rule' instead)

### False positives
None.

## Checkpoint
**Status**: complete
**When**: 2026-12-03 13:35 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner
**After**: findings
**Decision**: address

The host explained that the review rounds kept finding fault with consequence prose (tide trend, WARN meaning, surface-error detection) rather than with the rule, and proposed trimming the comments to a short statement of the rule with a pointer to cube_bathymetry's README for the consequences, plus a separate design issue on which water level the standard is judged against. The owner answered: "yes, trim #446 and draft the datum issue. For simple coverage, the water level shouldn even matter."

Direction for the fix pass: state the rule briefly (coverage = finite elevation, independent of the water surface; competing sources = finite elevation and finite uncertainty >= 0; standard judged at max(depth, 0) per source and in the union, compared in float32; missing elevation as NaN; h_surface defined). Remove the consequence paragraphs (tide trend, WARN behaviour, surface-error detection) from the .msg files and docs/interfaces.md, replacing them with one sentence pointing to cube_bathymetry's coverage_assessment README ("The drying rule") for how results move with the water surface. This closes the three open boxes (F1 reflow, F2 raises-or-keeps, F3 accepted surface) by removing the text they are about.

## Implementation
**Status**: complete
**When**: 2026-12-03 13:39 -05:00
**By**: Claude Code Agent (claude-opus-5-5)

**PR**: #446 at `ac01ea06`
**Addressed**: Integrated Review at `e0640eb` (2026-12-03 12:52 -05:00), on the owner's direction in Checkpoint 2026-12-03 13:35 -05:00 (trim)
**Commits**: ac01ea06

Trimmed `CoverageAssessment.msg`, `CoverageContribution.msg`, `SurveyStandard.msg` and `docs/interfaces.md` to a brief statement of the rule: coverage on finite elevation (independent of the water surface; missing elevation must be NaN); competition on finite elevation and finite uncertainty >= 0; standard judged at `max(depth, 0)` per source and in the union, float32 compare, ties to the shallower judged depth; `h_surface` defined in one clause; SurveyStandard's depth taken as 0 above the surface. The S-44 citation stays as one clause (the assessor's fail-closed choice, consistent with 6.1.0 3.2.2). Removed the tide-trend, above-surface WARN, surface-error and "can show only in" paragraphs; one sentence now points to rolker/cube_bathymetry `coverage_assessment/README.md`, section "The drying rule". Every remaining statement checked against cube_bathymetry rolling `dd36299` (`coverage_assessor.cpp` assessArea, `area_registry.h` isSet/allowed/meets, README "Rasterising and judging" and "The drying rule"). Field lines of all three .msg files identical to origin/rolling with comments stripped; only field lines exceed 79 columns. Net change in the four files against the previous head: +35 / -67 (against origin/rolling: +43 / -32). `./build.sh --packages-select marine_interfaces --parallel-workers 4`: finished, 1 package (11.1 s). No script suites apply (no script changed).

### Actions
- [x] Reflow the unevenly wrapped paragraph — `marine_interfaces/msg/CoverageAssessment.msg:41-64` (deferred: paragraph removed by the trim in ac01ea06)
- [x] "raises the count" / "lowers it" overstate — `marine_interfaces/msg/CoverageAssessment.msg:62`, `docs/interfaces.md:286` (deferred: WARN text removed by the trim in ac01ea06)
- [x] Scope "can show only in" to an accepted surface — `marine_interfaces/msg/CoverageAssessment.msg:53-57`, `docs/interfaces.md:286` (deferred: sentence removed by the trim in ac01ea06)

## Local Review
**Status**: complete
**When**: 2026-12-03 13:38 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**PR**: #446 at `8773ffe`
**Depth**: Standard (reason: round 3 convergence check per handoff; scope the owner-directed trim ac01ea06, `git diff c9ffca81 ac01ea06`)
**Must-fix**: 0 | **Suggestions**: 2

Cross-model: skipped (round-3 convergence check, per handoff). Every remaining statement checked against cube_bathymetry rolling (dd36299): coverage on finite elevation only (`coverage_assessor.cpp:82-84`); competition needs finite u >= 0 (`:95-97`); judged depth `max(depth, 0)` per source and in the union (`:101-108`); ties to the smaller judged depth (`:105`); float32 compare (`area_registry.h:67-69`); no winner or standard not set does not meet (`:122`). Nothing the rule needs was cut: the rule's terms (h_surface, depth, NaN elevation, competition, clamp, tie-break, float32, no-competitor case, fail-closed defaults) all remain. The README pointer names an existing section (`coverage_assessment/README.md:388` "### The drying rule"). With comments stripped, the field lines of CoverageAssessment, CoverageContribution, SurveyStandard and SurveyArea are identical to origin/rolling. `marine_interfaces` builds on Rolling (colcon, 4 workers); the installed .msg matches the source. Round 2's three prose suggestions (reflow, WARN monotonicity, latched-on-skip) are moot: the owner removed that prose.

### Findings
- [ ] (suggestion) PR body is stale: "Commits" lists three comment commits (9be20698 and ac01ea06 are missing from the Jazzy cherry-pick list), "What follows for consumers" restates the consequence prose now moved to the README, and "Review" stops at the pre-push rounds — PR #446 body
- [ ] (suggestion) Carried from round 2, pre-existing, follow-up rather than this PR: "as S-44 defines it" may misattribute the depth definition — `marine_interfaces/msg/SurveyStandard.msg:9-10`

## Integrated Review
**Status**: complete
**When**: 2026-12-03 13:39 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent af8afb006f2549249, resume 3 of 3)
**Reviews-read**: none

**PR**: #446 at `1341674`
**Sources**: 2 (Local Review @ `8773ffe` (covers 1341674 via bookkeeping), CI rollup)
**Cross-source confirmations**: 0
**CI**: pending

CI on GitHub head 8773ffee was still running when read (`gh pr checks`: build-and-test (jazzy) pending, build-and-test (rolling) pending). The same messages built clean locally, and CI passed at 0a170ac before the trim. No GitHub reviews or conversation comments; no Copilot review requested. The owner-directed trim (ac01ea06) removed the prose behind round 2's three suggestions; the Implementation entry ticked them and round 3 at 8773ffe approved with 0 must-fix.

Round 3's two suggestions, neither boxed:
- Stale PR body: resolved. The host updated the body, and I checked it as read now: it lists five comment-only commits for the Jazzy cherry-pick (20310bcf, 760ff6bf, 08cc44f1, 9be20698, ac01ea06), states the trimmed rule with the README pointer in place of the consequence prose, and gives the full review history (three pre-push rounds, cold read, full re-review, trim check).
- "as S-44 defines it" at `marine_interfaces/msg/SurveyStandard.msg:9-10`: pre-existing (unchanged by this PR) and out of scope for #443. It goes into the datum design issue the host has drafted for the owner.

### Findings
None open.

### False positives
None.

## Checkpoint
**Status**: complete
**When**: 2026-12-03 14:18 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner
**After**: merge
**Decision**: merge

Owner answered "Merge (Recommended)" for #446 into rolling with Rolling CI red: three runs on 8773ffee timed out waiting for the Navigator=done heartbeat in mission launch tests (navigation_override twice, navigation_failure once); c9ffca81 re-ran green; the change is comment-only. Merged with --no-wait under the owner's port rule.
