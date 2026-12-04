---
issue: 393
---

# Issue #393 — Rethink the documentation collection as a tree: Environment component, #628 vocabulary, world store vs sonar docs

## Local Review
**Status**: complete
**When**: 2026-12-04 16:47 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: changes-requested

**PR**: #458 at `ae7cc9e5`
**Depth**: Standard (reason: 161 changed lines)
**Must-fix**: 3 | **Suggestions**: 10

### Findings
- [ ] (must-fix) Direction section says it holds no status or dates, then carries a dated draft note — `docs/roadmap.md:15`
- [ ] (must-fix) The manifest line is already true (PR #438 merged into rolling) but its check reads false because #436 stayed open; design.md also lists #436 as "issues only" — `docs/roadmap.md:34`, `docs/design.md:102`
- [ ] (must-fix) "One store for everything" contradicts ADR-0010 D1 ("one umbrella, not one database") — `docs/roadmap.md:37`
- [ ] (suggestion) "on the default branch" overstates what file-exists checks (the checkout) — `docs/roadmap.md:24`
- [ ] (suggestion) The documents-tree line hangs on #393 closing; keep #393 open until the tree work lands — `docs/roadmap.md:25`
- [ ] (suggestion) Helm: standby sends nothing; output is out/helm and/or out/cmd_vel — `docs/design.md:38`
- [ ] (suggestion) Missions: link the mission diagram in data_flows.md and the run_tasks contract in interfaces.md; name which README — `docs/design.md:51`
- [ ] (suggestion) Status phrases that go stale on merge (#392 not merged, #393 not decided) — `docs/design.md:66`
- [ ] (suggestion) Mention existing non-design docs: perception capability report, camp architecture_design.md, simulation notes — `docs/design.md:69`
- [ ] (suggestion) The site layer (ccomjhc_project11) is in no part — `docs/design.md:17`
- [ ] (suggestion) Interfaces sentence sits under Decision records; ADRs 0005-0009 unlinked; Bringup names no repositories — `docs/design.md:105`
- [ ] (suggestion) .repos files still exist beside the manifest; say which consumers read which — `docs/design.md:17`
- [ ] (suggestion) README links neither design.md nor roadmap.md — `README.md`

## Merge (report-only)
**Status**: complete
**When**: 2026-12-04 16:53 -05:00
**By**: merge_pr.sh (Claude Code Agent)

**PR**: #458 at `b328ee6`
**Mode**: enforce
**Scope**: package
**Conditions**: latest Local Review entry is at `ae7cc9e5`, not the PR head `b328ee6` (stale review: touches `README.md`, which is not a merge-time document file)
