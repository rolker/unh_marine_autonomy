---
issue: 436
---

# Issue #436 — Add the project manifest (project11.manifest.yaml) on rolling, covering jazzy, lyrical and rolling

## Issue Review
**Status**: complete
**When**: 2026-11-30 12:29 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)

**Issue**: #436

### Scope Assessment

**Well-scoped?** Yes — one new file plus deprecation notes, single PR. The "not here" list (CI job, `.repos` removal, copy on `jazzy`) matches the owner's 2026-11-30 decisions.
**Right repo?** Yes — the manifest lives in the repository it lists (`unh_marine_autonomy`, core layer), on `rolling` only.
**Serves**: none stated (project has no goals document consulted); design section: none. Per the workspace's `repos-manifest` design, "Where the manifest comes from" (`tools/repos-manifest/docs/design.md#where-the-manifest-comes-from`).
**Design picture?** No change.
**Dependencies**: none identified; the manifest in use is `/home/roland/project11/project11.manifest.yaml` (tracked nowhere), and it must be copied, not moved.

Checked against the tool (code and docs):
- Git-form read is real today. `init` with `--manifest-path` (and `--manifest-ref`) reads the file from a bare shallow clone of the branch or tag (`init.py` -> `manifest_location`/`read_manifest`; `fetch.py:read_git_file`); `sync`, `status` and `show` re-read it from the repo each run (design, "Where the manifest comes from"). The settings-table remark "Not read in this part: a URL" is about a plain http(s) URL of the file, not the git form; the git form is the part that is built. So `repos-manifest init <url> --manifest-ref rolling --manifest-path project11.manifest.yaml --distro jazzy` works. The URL must be the repo's URL; a `url.insteadOf` rewrite to another transport is refused.
- `local_manifest`: `init` sets it itself when the manifest is given in the git form and the repo is one the manifest lists (unh_marine_autonomy is listed; its URL is https://github.com/rolker/unh_marine_autonomy.git, so the URL given to `init` must name the same repo). Note the interaction: on the jazzy distro the manifest pins this repo at branch `jazzy`, which will have no copy, so the local copy does not exist there and `sync`/`status` keep reading `rolling` at the recorded location ("first of these that exists"). That is the wanted outcome, but on a rolling distro the local copy (the `rolling` checkout) is what is read after the first sync, so edits there count. Worth one line in the PR.
- `lyrical`: the spec requires adding `lyrical` to the top-level `distros:` list (now `[jazzy, rolling]`); resolving for an unlisted distro is an error, and a repo's `distros:` entry for an unlisted distro is also an error, so list and entries change together. A repo with a default `version` and no `lyrical` entry is on lyrical at the default; ported repos need `lyrical: {version: rolling}`. For repos marked `absent: true`, a repo is present only on distros with an entry: navigation2 (released for jazzy and lyrical) has a rolling entry only, so it is already absent on lyrical and needs nothing; grid_map (released for jazzy only) needs a `lyrical` entry, as rolling has, to be built from source. The 2026-11-18 comment in the file should be extended to name lyrical.
- Other `absent: true` repos in the file (if any) need the same per-distro check for lyrical, not only these two.

### Principle Alignment

| Principle | Status | Notes |
|---|---|---|
| Put each thing at the level it applies to | OK | One manifest on `rolling`, in the repo it lists |
| Keep one current design | Watch | The `.agents/README.md` "Manifest Repo Role" section describes `.repos` files and the branch-per-distro model (#384), which the manifest replaces; update or add a pointer |
| Only what's needed | OK | No CI job, no removal, no jazzy copy |

### ADR Applicability

| ADR | Triggered | Notes |
|---|---|---|
| ADR-0013 (progress timeline) | Yes | Entry persisted for this review |

### Consequences

- Docs that describe the `.repos` files and would carry the deprecation note: `.agents/README.md` ("Manifest Repo Role" table and "Manifest branches" paragraph, plus the line about the `config/repos/underlay.repos` Jazzy job), `README.md` line 36 (`config/` directory), `marine_autonomy/README.md` line 38 (`vcs import < ... simulation.repos`), and a header comment in each of `config/repos/*.repos`, `dependencies.repos`, `upstream.repos` (a YAML comment is safe for `vcs import`).
- `config/bootstrap.yaml` and the workspace consumers that read `.repos` stay untouched.

### Recommendations

- Add `lyrical` to the manifest's top-level `distros:` list in the same edit as any `lyrical` entry; give each ported repository `lyrical: {version: rolling}`, grid_map a `lyrical` entry (built from source), leave navigation2 without one, and mark in a comment that lyrical is untested until a Lyrical build has been done.
- Copy `/home/roland/project11/project11.manifest.yaml` to `project11.manifest.yaml` at the repository root on `rolling`; keep `unh_marine_autonomy` listed (rolling entry at `rolling`) and do not set `local_manifest` by hand: `init` sets it for a git-form manifest naming a listed repo.
- Verify with `repos-manifest validate --manifest project11.manifest.yaml` and resolve for each distro (jazzy, lyrical, rolling) and each role (robot, operator, developer, simulator), comparing repository sets with the `.repos` files (for jazzy) and expected absent/present underlay repos.
- Check the reading path in a scratch directory: `repos-manifest init <url> --manifest-ref rolling --manifest-path project11.manifest.yaml --distro jazzy` after the branch is pushed (or against the local repo path/URL before), so the second-machine setup is known to work; record the result in the PR.
- Add the deprecation note (pointing to `project11.manifest.yaml` and the `repos-manifest init` command) to `.agents/README.md`, `README.md`, `marine_autonomy/README.md` and as a header comment in `config/repos/*.repos`, `dependencies.repos` and `upstream.repos`; say they are removed later, not here.

### Actions
- [ ] Add `lyrical` to the manifest's top-level `distros:` list in the same edit as any `lyrical` entry; give each ported repository `lyrical: {version: rolling}`, grid_map a `lyrical` entry (built from source), leave navigation2 without one, and mark in a comment that lyrical is untested until a Lyrical build has been done.
- [ ] Copy `/home/roland/project11/project11.manifest.yaml` to `project11.manifest.yaml` at the repository root on `rolling`; keep `unh_marine_autonomy` listed (rolling entry at `rolling`) and do not set `local_manifest` by hand: `init` sets it for a git-form manifest naming a listed repo.
- [ ] Verify with `repos-manifest validate --manifest project11.manifest.yaml` and resolve for each distro (jazzy, lyrical, rolling) and each role (robot, operator, developer, simulator), comparing repository sets with the `.repos` files (for jazzy) and expected absent/present underlay repos.
- [ ] Check the reading path in a scratch directory: `repos-manifest init <url> --manifest-ref rolling --manifest-path project11.manifest.yaml --distro jazzy` after the branch is pushed (or against the local repo path/URL before), so the second-machine setup is known to work; record the result in the PR.
- [ ] Add the deprecation note (pointing to `project11.manifest.yaml` and the `repos-manifest init` command) to `.agents/README.md`, `README.md`, `marine_autonomy/README.md` and as a header comment in `config/repos/*.repos`, `dependencies.repos` and `upstream.repos`; say they are removed later, not here.

## Checkpoint
**Status**: complete
**When**: 2026-11-30 12:34 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: issue-actions
**Decision**: proceed

Asked: "Accept the issue review and go on to the plan, with F1 to F5 as the plan's steps?" (the review's five actions: add lyrical; copy the manifest to the repository root on rolling; validate and resolve for every distro and role; check the git reading path in a scratch directory; add the deprecation note to the READMEs and the .repos files). Owner's answer: "Proceed (Recommended)".

## Plan Authored
**Status**: complete
**When**: 2026-11-30 12:50 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Plan**: `.agent/work-plans/issue-436/plan.md` at `bc4e4bdd`

Copy the manifest in use to the root, add lyrical (12 ported repos at rolling, grid_map at its upstream lyrical branch, navigation2 without an entry), validate and resolve every distro and role, check the git reading path with a `file://` bare clone answering no at `init`'s prompt, then two commits: manifest and deprecation notes.

## Plan Review
**Status**: complete
**When**: 2026-11-30 12:49 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: needs-work

**Issue**: #436 — Add the project manifest (project11.manifest.yaml) on rolling, covering jazzy, lyrical and rolling
**Plan**: `.agent/work-plans/issue-436/plan.md` at `bc4e4bdd`
**Branch**: `feature/issue-436`

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | One new file plus notes in 12 files; two commits; matches the owner's "not here" list. |
| Issue alignment | Needs work | All four issue bullets and the five review actions are steps. But the plan's account of how systems will read the file rests on `local_manifest`, which the tool does not implement (F1), and the command it tells readers to run fails without `--role` (F2). Serves: "Project goals: none stated (no goals document consulted); design: none. Follows the tool's `tools/repos-manifest/docs/design.md#where-the-manifest-comes-from`" (the anchor exists in that file). |
| File targeting | Needs work | The right files for the manifest. For the deprecation notes, two of the nine `.repos` files are CI inputs that the manifest does not replace, and two others are still read by this branch's CI (F5). |
| Consequences | Needs work | Missing: Jazzy systems read every `rolling` push on their next sync, with no review step for Jazzy (F3); the port rule in `.agents/README.md` "Manifest branches" has to change (F3); the rolling comparison in step 3 will show 8 known differences (F4). |
| Principle alignment | Good | Only what's needed: yes. One current design: the `.agents/README.md` paragraphs are covered. Prior art: the tool is used as it is. Test what breaks: step 3 and step 4 are checks; their limits are in F4 and F7. |
| ADR compliance | Good | ADR-0013: Plan Authored entry present. No other ADR triggered. |
| ROS conventions | N/A | No ROS code, topics or parameters change. |

### Lyrical choices (checked)

Correct as planned. The 12 named repos are exactly the ones with a `rolling:` entry in `/home/roland/project11/project11.manifest.yaml`, and each has a `rolling` branch upstream (`git ls-remote`; the 8 not pinned at rolling in `config/repos` were checked too). `git ls-remote --heads https://github.com/ANYbotics/grid_map.git`: `lyrical`, `rolling` and `ros2` are all at `0ece1b53`, so `lyrical: {version: lyrical}` is right. Under spec.md "Versions and distros", a repo with `absent: true` is present only on distros that have an entry, so navigation2 with no `lyrical:` entry is absent on Lyrical, and grid_map with one is present. These are the only two `absent: true` repos. Repos with no `lyrical:` entry take their default (`jazzy` branch, or the fork branch) on Lyrical, as they do on Rolling today, so "lyrical equals rolling except navigation2 absent and grid_map at `lyrical`" is the right expectation.

### Findings

1. **[Issue alignment] High** — `local_manifest` is not implemented. `grep -rn local_manifest ~/agent_workspace/tools/repos-manifest/src` finds nothing. `init.py` builds `Config` with no such field. design.md's settings table says of `local_manifest` "Not read in this part", and its "sync" section says "Step 1 and `local_manifest` are not built yet: until they are, `sync` reads the location `manifest` records". Steps 1, 4 and 6 and Open Questions treat it as built. Step 1 says "the tool sets it on `init`". Step 4's caveat is about a line that does not exist. Step 6's PR note says "on rolling the local `rolling` checkout is what `sync` reads", which is false. Today every system, on every distro, reads `rolling` from the URL it was given on each `sync`, `status` and `show`. Resolution: remove these claims and state what the tool does today. Record as a future hazard (see F3) that once `local_manifest` is built, any copy of this file that reaches the `jazzy` branch (a hand backport, a whole-file copy) becomes what Jazzy systems read.
2. **[Issue alignment] High** — The documented command fails as written. The manifest has `roles:`, and spec.md ("Roles") says "If `roles:` is present, a role is given when resolving". `repos-manifest show /home/roland/project11/project11.manifest.yaml --distro jazzy` gives "ERROR: … has roles; give one of ['developer', 'operator', 'robot', 'simulator']". The issue body, the owner's second-machine command and step 5's deprecation wording all omit `--role`. Step 4 adds `--role developer`, so it never tests the command people will be told to run. Resolution: put `--role <role>` in the deprecation note's command, and add a line to the PR/report telling the owner the second-machine command needs `--role developer` (or the role he wants).
3. **[Consequences] Medium** — Jazzy is exposed to Rolling edits, and the header note belongs in the file. Because of F1, Jazzy systems read `rolling` at each sync. In this file every repo's default `version:` is its Jazzy pin, since no repo has a `jazzy:` entry. Every field with no per-distro form applies to all three distros: `url`, `layer`, `groups`, `optional`, `absent`, `roles:`, `groups:`, `layers:`, the top-level `distros:` list, and removing an entry (the "sync" section says a distro the manifest stops listing is reported and left alone). The concrete trap is the habit this repository teaches today. `.agents/README.md` "Manifest branches" says "Once a repository's port has landed, `rolling` pins it at its `rolling` branch", which on the `.repos` model means editing `version:`. Doing that here moves Jazzy (and Lyrical) silently. In the other direction, Lyrical follows the `rolling` branches of the 12 ported repos, so a Rolling-only change there reaches Lyrical systems. Resolution: (a) add a header comment along these lines: "The default `version:` of each repo is its Jazzy pin, and Jazzy systems read this file from `rolling` at every sync. A Rolling or Lyrical change goes under that repo's `distros:` and never changes the default. Any other field, and adding or removing a repo, changes every distro and is reviewed as a Jazzy change. A newly ported repo gets `rolling:` and `lyrical:` entries." (b) In step 5, rewrite the port rule in the "Manifest branches" paragraph to match, rather than only marking the paragraph superseded.
4. **[Consequences] Medium** — Step 3's rolling expectation is wrong. On this branch `config/repos/*.repos` pins only 4 repos at `rolling` (marine_ais, marine_control, unh_marine_navigation, unh_marine_autonomy); the manifest pins 12. "Rolling against `config/repos/*.repos` … plus navigation2 and grid_map" will therefore differ for manda_coverage, s57_tools, ben_project11, ben_description, mru_transform, cube_bathymetry, unh_marine_simulation and marine_colormap. That is the drift the issue names, and all 8 have a `rolling` branch upstream. Resolution: list these 8 as expected differences, say the manifest is authoritative, and report any difference beyond them.
5. **[File targeting] Medium** — The deprecation wording overclaims for files that are still read. (a) `ros-base-docker.yml`: its jazzy job runs on pushes and PRs to `rolling` as well, and imports `config/repos/underlay.repos` and `core.repos` (lines 60-61); the manifest replaces neither there. (b) `dependencies.repos` (downstream `vcs import` / industrial_ci) and `upstream.repos` (`ci_local.sh`) are CI source-dependency lists, not system pins. The manifest does not replace them, and step 5's template ("`project11.manifest.yaml` … replaces these files") would be false in them. (c) `config/bootstrap.yaml` consumers (`setup_layers.sh`, `manifest_fallback.sh`, the agent_workspace adapter) still read `config/repos`. Resolution: decide in the plan, not "say so if" at implementation. Leave `dependencies.repos` and `upstream.repos` out of the deprecation, or give them a note that they are CI inputs and not deprecated. In `underlay.repos`/`core.repos` (and in the `.agents/README.md` note), say they are still read by the jazzy CI job and the bootstrap consumers. State whether the rolling `.repos` files are still kept in step with the manifest while they are read (two sources of truth); otherwise they keep drifting with no owner.
6. **[Consequences] Low** — Merge risk is small but worth one line. A hand merge of `jazzy` into `rolling` conflicts only where `jazzy` edits the top lines of a `.repos` file. Its history (#213, #154) adds entries lower down, so conflicts are unlikely, and the resolution is always to keep rolling's header. The reverse direction matters more. The workflow header says "jazzy takes rolling's copy whole when a port is backported", so a whole-file backport of a `.repos` file (or of `project11.manifest.yaml`) carries rolling's content to `jazzy`. Resolution: one line in the plan/PR: keep the header on jazzy→rolling merges; never copy `project11.manifest.yaml` or rolling's `.repos` headers to `jazzy`.
7. **[Principle alignment] Low** — State the reading-path check's limits honestly. It does show: the git-form read (bare shallow clone, `ls-tree`/`cat-file` at an exact path, size and mode checks), that the committed file passes `init`'s parse and distro checks and resolves to a summary, and that answering "n" creates nothing. It does not show: an https or ssh transport and GitHub auth; the ref `rolling` (it reads `feature/issue-436`, and `rolling` has no file until merge); the command without `--role` (F2); or anything after "y": directory creation, the 44 clones (including the optional `git@github.com:CCOMJHC/…` repo, skipped on a machine without that key), rosdep and the build. The only gap the plan names is the `local_manifest` one, which is moot (F1). Resolution: list these limits in the PR. Optionally, once the host has pushed the branch, run the same "n" check against `https://github.com/rolker/unh_marine_autonomy.git --manifest-ref feature/issue-436`, which covers the transport cheaply.
8. **[File targeting] Low** — Step 3 writes `resolve --manifest …` (correct) and "`show` for the same pairs". `show` takes the manifest as a positional argument, not `--manifest`. Trivial; noted so the step's commands run first time.

### Summary

The Lyrical entries are right as planned. The plan needs revision before implementation: it describes a `local_manifest` mechanism the tool does not have, and it documents an `init` command that fails without `--role`. It should also add the Jazzy-exposure header note and the new port rule, list the 8 known rolling differences, and narrow the deprecation note for the `.repos` files that CI still reads.

### Recommended Actions

- [ ] Remove the `local_manifest` claims (steps 1, 4, 6, Open Questions) and state that every system reads `rolling` from its URL at each sync (F1).
- [ ] Add `--role <role>` to the deprecation-note command and tell the owner the second-machine command needs it (F2).
- [ ] Add the Jazzy-exposure header comment to `project11.manifest.yaml`, and rewrite the port rule in `.agents/README.md` "Manifest branches" to "add `rolling:`/`lyrical:` entries, never change the default" (F3).
- [ ] List the 8 expected rolling differences in step 3 (F4).
- [ ] Decide the wording for `dependencies.repos`/`upstream.repos` (not deprecated, or CI-input note), and say in `underlay.repos`/`core.repos` that the jazzy CI job and bootstrap consumers still read them; say whether the `.repos` files stay in step meanwhile (F5).
- [ ] One line on merges and backports: keep rolling's headers, and never copy the manifest to `jazzy` (F6).
- [ ] State the reading-path check's limits in the PR (F7); fix the `show` invocation (F8).

## Checkpoint
**Status**: complete
**When**: 2026-11-30 13:05 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: plan
**Decision**: revise

The plan review's verdict was needs-work (2 high, 3 medium, 3 low). The owner first asked for more context; after the findings were explained in plain terms he answered: "rewrite the plan and review it once more". On the finding about the deprecation wording he chose "Note on config/repos only (Recommended)": the seven `config/repos/*.repos` files get a header saying the manifest is the source of pins for setting up a system, that CI and the bootstrap scripts still read them, and that they are not kept in step; `dependencies.repos` and `upstream.repos` are left alone as CI inputs; moving CI and bootstrap to the manifest is a follow-up issue.

## Plan Authored
**Status**: complete
**When**: 2026-11-30 13:20 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Plan**: `.agent/work-plans/issue-436/plan.md` at `7696f4c7`

Revised plan answering the eight plan-review findings and the owner's decision: no `local_manifest` reliance (every system reads the recorded URL and ref at each sync), `--role` in every command, editing-rule header in the manifest and a rewritten port rule in `.agents/README.md`, the 8 expected rolling differences, a note on the seven `config/repos` files only, honest limits of the `file://` check plus the host's post-push https check, and a drafted follow-up issue (not opened).

## Plan Review
**Status**: complete
**When**: 2026-11-30 13:08 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: ready

**Issue**: #436 — Add the project manifest (project11.manifest.yaml) on rolling, covering jazzy, lyrical and rolling
**Plan**: `.agent/work-plans/issue-436/plan.md` at `7696f4c7`
**Branch**: `feature/issue-436`

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | One new file, a header note in seven `config/repos/*.repos` files, three READMEs; two commits. Matches the owner's "not here" list. |
| Issue alignment | Good | All eight first-review findings answered, checked against the source (below). Owner's decision followed: note on the seven `config/repos` files only, `dependencies.repos`/`upstream.repos` untouched, follow-up issue drafted, not opened. Serves: "Project goals: none stated (no goals document consulted); design: none. Follows the tool's `tools/repos-manifest/docs/design.md#where-the-manifest-comes-from`". |
| File targeting | Good | Line references checked: `.agents/README.md` 33, 162, 178, 185-190, 192-210; `README.md` 36; `marine_autonomy/README.md` 38. One wording point (F1). |
| Consequences | Good | Jazzy exposure, port rule, merge/backport line and follow-ups present. One table row left unqualified (F2). |
| Principle alignment | Good | Checks are real (validate/resolve/show per distro and role, `init` "n" check under a pty) and their limits are stated. |
| ADR compliance | Good | ADR-0013: Plan Authored entry present. No other ADR triggered. |
| ROS conventions | N/A | No ROS code, topics or parameters change. |

### First-review findings, checked against the source

- F1 (`local_manifest`): `grep -rn local_manifest ~/agent_workspace/tools/repos-manifest/src` finds nothing; the plan now says every system reads the URL and ref recorded at `init` and relies on nothing else. The future hazard is recorded and carried into the follow-up draft. Answered.
- F2 (`--role`): `repos-manifest show project11.manifest.yaml --distro jazzy` still errors "has roles; give one of [...]"; with `--role developer` it works. `--role <role>` is in the note's command, in step 4's checks, and in the PR note to the owner. Answered.
- F3 (Jazzy exposure): the header text is right against spec.md "Versions and distros" (a per-distro entry holds only `version` or `absent`, so every other field is shared). The "Manifest branches" port rule is rewritten, not only marked superseded. Answered.
- F4: the 8 expected rolling differences are listed. `validate` gives developer/jazzy 44 repos, developer/rolling 46, consistent with step 3. Answered.
- F5: decided in the plan, per the owner's decision. Answered, with the wording point in F1 below.
- F6: merge/backport line is in step 5. Answered.
- F7: limits listed; the https check is assigned to the host after push. `init.py` refuses a non-terminal stdin without `--yes` before printing the summary, so the `script -qec` pty is needed and correct. Answered.
- F8: `show` takes the manifest as a positional argument (`cli.py`). Answered.

### Findings

1. **[File targeting] Low** — The note text, as written for all seven files, says "CI (`ros-base-docker.yml`) and the bootstrap consumers ... still read this file". CI imports only `config/repos/underlay.repos` and `core.repos` (`ros-base-docker.yml` lines 60-61); the bootstrap consumers read all seven (every layer in `config/layers.txt`, `site` included). In `platforms`, `sensors`, `simulation`, `site` and `ui` the CI clause is false. Resolution: in those five, name only the bootstrap consumers (or say "CI reads `underlay.repos` and `core.repos`").
2. **[Consequences] Low** — The jazzy row of the "Manifest branches" table in `.agents/README.md` (line 200) says "Deployed machines pin it via `configs/project_bootstrap.url` and never read other branches". After this change, a Jazzy machine set up with `repos-manifest init ... --manifest-ref rolling` reads `rolling` at every sync. The plan rewrites the paragraph after the table but leaves this row. Resolution: qualify it as "machines set up from the bootstrap".
3. **[File targeting] Low** — Step 1 says the editing-rule header extends "the existing 2026-11-18 one". That comment is not a header: it is at lines 23-25 of the manifest, inside `repositories:` above navigation2/grid_map. Resolution: put the editing rule and the "lyrical is untested" line at the top of the file. Leave the 2026-11-18 comment where it is; it already names lyrical correctly.

### Summary

The revision answers all eight findings correctly and follows the owner's decision. The three remaining points are wording and placement, to fix during implementation; none blocks it. Ready for implementation.

### Recommended Actions

- [ ] Drop or narrow the CI clause in the note on the five `.repos` files CI does not read (F1).
- [ ] Qualify the jazzy row of the "Manifest branches" table (F2).
- [ ] Put the editing-rule header at the top of `project11.manifest.yaml`, not in the navigation2/grid_map comment (F3).

## Checkpoint
**Status**: complete
**When**: 2026-11-30 13:22 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: plan
**Decision**: proceed

Asked: "Proceed to implementation with F1 to F3 given to the implementer as corrections?" Owner's answer: "Proceed (Recommended)". The corrections, quoted in the implement handoff: in the notes on `platforms`, `sensors`, `simulation`, `site` and `ui` name only the bootstrap consumers (CI reads only `underlay.repos` and `core.repos`); qualify the jazzy row of the "Manifest branches" table in `.agents/README.md` as "machines set up from the bootstrap"; put the editing rule and the "lyrical is untested" line at the top of the manifest and leave the 2026-11-18 comment where it is.

## Implementation
**Status**: complete
**When**: 2026-11-30 13:24 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Branch**: feature/issue-436 at `fcd0b5a5`

- `e20f5a82`: `project11.manifest.yaml` at the repository root, copied from the port machine's file (source left untouched); editing rule and "lyrical is untested" as a comment at the very top (the 2026-11-18 comment stays above navigation2 and grid_map); `distros: [jazzy, lyrical, rolling]`; `lyrical: {version: rolling}` for the 12 ported repositories, grid_map `lyrical: {version: lyrical}`, navigation2 no lyrical entry.
- `fcd0b5a5`: header note on the seven `config/repos/*.repos` (CI named only in `underlay` and `core`, the two `ros-base-docker.yml` imports; the other five name the bootstrap consumers only); each file reparsed with `yaml.safe_load`, content unchanged. `.agents/README.md`: layout line, line-162 note, Manifest Repo Role note, jazzy row qualified (bootstrap-set-up machines; a `repos-manifest init --manifest-ref rolling` Jazzy machine reads `rolling` at every sync), port rule rewritten (record ports under `distros:`, never change the default; keep rolling's headers on jazzy merges; never copy the manifest to jazzy). `README.md` and `marine_autonomy/README.md`: the note. `dependencies.repos`, `upstream.repos`, `config/bootstrap.yaml` untouched.
- `validate`: valid. Counts (robot/operator/developer/simulator): jazzy 19/23/44/16, lyrical 20/24/45/17, rolling 21/25/46/18.
- Jazzy developer vs the nine `.repos` on `origin/jazzy`: 44 = 44, same URL, version and layer; navigation2 and grid_map left out. Rolling developer vs `config/repos` on this branch: exactly the 8 expected version differences (manda_coverage, s57_tools, ben_project11, ben_description, mru_transform, cube_bathymetry, unh_marine_simulation, marine_colormap: `rolling` vs `jazzy`) plus navigation2 and grid_map extra; nothing else. Lyrical vs rolling, every role: only navigation2 absent and grid_map at `lyrical`.
- Reading-path check (`init` against a scratch bare clone, `file://`, `--manifest-ref feature/issue-436`, developer, answered "n" under a pty, no `--yes`): jazzy, rolling and lyrical each printed the summary, `will create underlay/src/ ... ui/src/`, then `[y/N] Nothing was created.` (exit 1); jazzy "left out: navigation2 not on jazzy, grid_map not on jazzy", lyrical "left out: navigation2 not on lyrical", rolling none. Run directories stayed empty; scratch removed. The GitHub check is the host's after the push.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-11-30 13:31 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: changes-requested

**Branch**: feature/issue-436 at `c653ce15`
**Base**: origin/rolling
**Depth**: Deep (reason: 844 changed lines in 13 files; mostly a data file and records)
**Must-fix**: 2 | **Suggestions**: 6
**Round**: 1 | **Ship**: continue — round 1: 2 must-fix (both mechanical wording fixes); first round always re-reviews after fixes

Verified: `diff` against /home/roland/project11/project11.manifest.yaml shows only the header, `lyrical` in `distros:`, 12 `lyrical: {version: rolling}` and grid_map `lyrical: {version: lyrical}`. `repos-manifest validate`: valid, developer 44/45/46 (jazzy/lyrical/rolling). Resolved jazzy developer equals the `.repos` files on `origin/jazzy` (URL, version, layer; the dependencies/upstream entries duplicate core/underlay ones with the same URL and version). Resolved lyrical equals rolling except navigation2 absent and grid_map at `lyrical` (both branches exist upstream). All seven `config/repos/*.repos` load (`vcs validate`). `ros-base-docker.yml` imports only underlay.repos and core.repos, as the notes say. `init` requires `--role`/`--distro` here; `local_manifest` is design-only (not in src). rolker/agent_workspace is public. yamllint not installed (not run). Cross-model: gemini and codex completed.

### Findings
- [x] (must-fix) `.agents/README.md` keeps two statements that contradict the new text next to them: "The manifest is versioned per ROS 2 distro by branch of this repo ... (the manifest lives inside the core-layer checkout)" now reads as describing `project11.manifest.yaml`, which is one file on `rolling` for all distros; scope it to the bootstrap `config/` files. And "On `rolling`, every `.repos` entry other than this repo keeps the same `version:` as on `jazzy` until a real Rolling port of that repo lands" contradicts "the `.repos` pin on `rolling` is not changed for this" two lines later, and is already untrue (marine_ais, marine_control, unh_marine_navigation are at `rolling` in `rolling`'s core.repos); say that `.repos` pins on `rolling` are frozen as they are and ports are recorded only in the manifest — `.agents/README.md:201-203`, `.agents/README.md:215-217` (gemini, codex, lead)
- [x] (must-fix) The manifest's first header line points at `~/agent_workspace/tools/repos-manifest/docs/spec.md`, a path in one person's home directory that no reader of this public repo can reach; use https://github.com/rolker/agent_workspace/blob/main/tools/repos-manifest/docs/spec.md (repo verified public, file present on `main`) — `project11.manifest.yaml:1` (lead, gemini)
- [x] (suggestion) Header says lyrical "entries are the rolling ones until one is", but grid_map is pinned at `lyrical` and navigation2 is built for rolling only; say "entries are the rolling ones, except grid_map (branch `lyrical`) and navigation2 (released for lyrical, not built)" — `project11.manifest.yaml:9-10`
- [x] (suggestion) None of the notes says where `repos-manifest` comes from, and the `.repos` headers, `README.md` and `.agents/README.md` leave `<url>` as a placeholder; name the repo URL (https://github.com/rolker/unh_marine_autonomy.git) and that the tool is in rolker/agent_workspace (`tools/repos-manifest`), so someone on a new Jazzy machine can run the command as written (once merged to `rolling`) — `config/repos/*.repos:1-3`, `README.md:40-42`, `.agents/README.md:193-195`; in `marine_autonomy/README.md:61` the URL is given and then `<url>` is used anyway
- [x] (suggestion) `README.md` and `marine_autonomy/README.md` say CI (`ros-base-docker.yml`) reads "the `config/repos/*.repos` files"; it imports only `underlay.repos` and `core.repos` (`.agents/README.md` says so correctly) — `README.md:42`, `marine_autonomy/README.md:61`
- [x] (suggestion) The edited tree line still says "all 6 workspace layers"; there are 7 (`site` included, as in `config/layers.txt` and the manifest), and `project11.manifest.yaml` is missing from that tree — `.agents/README.md:33`
- [x] (suggestion) Pre-existing in the copied manifest (not introduced here, so a follow-up rather than a change to this PR): the `simulator` role resolves without `ben_gazebo` (group `gazebo` only) although `marine_simulation/package.xml` has `<exec_depend>ben_gazebo</exec_depend>`, and without `udp_bridge` (groups `[field, ui]`), which `simulator_launch.py` includes when `enable_bridge` is set; gemini also notes `drix_gazebo` without `drix_description` under `--with gazebo` — `project11.manifest.yaml:298`, `project11.manifest.yaml:141` (codex, gemini) (deferred: pre-existing role/group content; this PR delivers the manifest as in use by Jazzy systems; follow-up issue proposed for owner approval)
- [x] (suggestion) The manifest header gives the editing rule but not the `.agents/README.md` rule that the file lives on `rolling` only and is never copied to `jazzy`; one line in the header would keep the guard with the file people edit — `project11.manifest.yaml:3-7` (gemini)

## Implementation
**Status**: complete
**When**: 2026-11-30 13:34 -05:00
**By**: Claude Code Agent (claude-opus-5-5)

**Branch**: feature/issue-436 at `680eed43`
**Addressed**: Local Review (Pre-Push) at `c653ce15` (2026-11-30 13:31 -05:00)
**Commits**: d76c0f79, 680eed43

### Actions
- [x] (must-fix) `.agents/README.md` contradictions: "versioned per ROS 2 distro by branch" now scoped to the bootstrap `config/` files (manifest is one file on `rolling`); the "same `version:` as on `jazzy`" sentence replaced by "`.repos` pins on `rolling` are frozen as they are; ports recorded only in the manifest"; redundant "`.repos` pin is not changed" clause dropped; layer table made 7 layers with a `site` row — `.agents/README.md` (680eed43)
- [x] (must-fix) Spec link is the public GitHub URL — `project11.manifest.yaml:1-2` (d76c0f79)
- [x] (suggestion) Lyrical line names the grid_map and navigation2 exceptions — `project11.manifest.yaml:12-13` (d76c0f79)
- [x] (suggestion) `<url>` replaced by https://github.com/rolker/unh_marine_autonomy.git, tool source named (rolker/agent_workspace `tools/repos-manifest`), example `--role developer --distro jazzy`; `.repos` headers cut to four lines — `config/repos/*.repos:1-4`, `README.md`, `.agents/README.md`, `marine_autonomy/README.md` (680eed43)
- [x] (suggestion) CI reads only `underlay.repos` and `core.repos` — `README.md`, `marine_autonomy/README.md` (680eed43)
- [x] (suggestion) Tree line says 7 layers and lists `project11.manifest.yaml`; `README.md` "six layers" also made seven with `site` — `.agents/README.md:33,64` (680eed43)
- [x] (suggestion) simulator role missing ben_gazebo/udp_bridge, drix_gazebo without drix_description — `project11.manifest.yaml` (deferred: pre-existing role/group content; this PR delivers the manifest as in use by Jazzy systems; follow-up issue text proposed to the owner, not opened)
- [x] (suggestion) Header line: file lives on `rolling` only, never copied to `jazzy` — `project11.manifest.yaml:4` (d76c0f79)

### Checks
- `repos-manifest validate --manifest project11.manifest.yaml`: valid; developer resolves to 44/45/46 repos on jazzy/lyrical/rolling (unchanged)
- `git diff` of the manifest this round: comment lines only
- All seven `config/repos/*.repos` load as YAML; `dependencies.repos`, `upstream.repos` untouched
- Pre-commit hooks ran on every commit (no script suites apply: no scripts changed)
- Noted, not changed: the `.agents/README.md` layer table's per-layer counts are pre-existing and stale (core.repos has 7 entries, simulation.repos 3)

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-11-30 13:40 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-436 at `cb028405`
**Base**: origin/rolling
**Depth**: Deep (reason: whole-diff classification unchanged from round 1, 900 changed lines in 13 files; fix round touched comments and docs only)
**Must-fix**: 0 | **Suggestions**: 3
**Round**: 2 | **Ship**: recommended — no must-fix findings; remaining suggestions can be applied or tracked

Verified: `git diff f91555b1 HEAD -- project11.manifest.yaml` changes comment lines only (no non-comment `+`/`-` line). `repos-manifest validate`: valid for all 4 roles x 3 distros; developer 44/45/46 (jazzy/lyrical/rolling), unchanged. Lyrical header exceptions match the entries (grid_map `lyrical`, navigation2 `absent` with `rolling` only). Spec URL present on rolker/agent_workspace `main` (public). `repos-manifest init --help` accepts the documented `<url> --manifest-ref rolling --manifest-path project11.manifest.yaml --role --distro` form (argument parsing reached the confirmation prompt with a `file://` URL and `--manifest-ref feature/issue-436`; no clone run). `sync` re-reads the recorded git manifest (design.md), so "reads it from `rolling` at every sync" holds. `ros-base-docker.yml`: Jazzy job imports only underlay/core `.repos`, Rolling job none. All seven `config/repos/*.repos` load (`vcs validate`, YAML). Round 1's 2 must-fix and 6 suggestions are addressed or deferred as recorded. yamllint not installed (not run). Cross-model: gemini and codex completed; their stale-layer-count, role/group-gap, SSH-optional and Lyrical/Rolling `fastrtps` rosdep findings (the last in unh_marine_simulation, not this repo; Lyrical untested by agreement) are settled or out of scope and not carried.

### Findings
- [x] (suggestion) The notes say CI "imports `underlay.repos` and `core.repos`"; only CI's Jazzy job does (the Rolling job reads no `.repos` file, `ros-base-docker.yml:14`); say "CI's Jazzy job" — `README.md:45`, `.agents/README.md:201`, `marine_autonomy/README.md:61` (Claude adversarial) (deferred: follow-up issue 437 (owner, publish checkpoint 2026-11-30))
- [x] (suggestion) `README.md` still ends the paragraph before the new one with "See the workspace repo for setup instructions" (ros2_agent_workspace), then the new paragraph gives `repos-manifest init` as the setup path; one clause saying which a new machine should use would remove the ambiguity — `README.md:38-40` (Claude adversarial) (deferred: follow-up issue 437 (owner, publish checkpoint 2026-11-30))
- [x] (suggestion) The merge rule says to keep `rolling`'s headers when merging `jazzy` into `rolling`, but the same section says `rolling`'s `.repos` pins are frozen (some differ from `jazzy`'s, e.g. `core.repos` pins this repo at `rolling`); say to keep `rolling`'s `.repos` pins too — `.agents/README.md:227-228` (gemini, lead) (deferred: follow-up issue 437 (owner, publish checkpoint 2026-11-30))

## Checkpoint
**Status**: complete
**When**: 2026-11-30 14:07 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: publish
**Decision**: publish

Asked: "Publish now (push and open the pull request to `rolling`), leaving F1 to F3 for the next edit of these notes?" Owner's answer: "Publish (Recommended)". Earlier the same day he said of this work: "the manifest can, and will evolve as we keep working on switching to rolling and lyrical, so no need to spend too much time on making it pwerfect". Round 2's three wording suggestions are deferred to the follow-up issue, which he approved ("Open it (Recommended)") and which is opened as 437: it also holds moving CI and bootstrap to the manifest, the simulator role gaps, a CI validation job and the `local_manifest` check.

## Local Review
**Status**: complete
**When**: 2026-11-30 14:09 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**PR**: #438 at `6222477`
**Depth**: Deep (reason: cold read, cross-model only: codex, per handoff)
**Must-fix**: 0 | **Suggestions**: 1

Codex read the title, URL and diff only. Codex rated two findings must-fix. The lead recorded one as a suggestion (finding 1 below). The other restates the known `simulator` role gap: the role lacks `ben_gazebo`, which is tracked in #437, so it is not recorded as new. Codex's third point was that the `<role>`/`<distro>` placeholders in the shown command are not runnable as typed. It was dropped because the text gives a full example next to them.

### Findings
- [ ] (suggestion) A fresh Rolling (and likely Lyrical) underlay from the manifest's `grid_map` pin builds `grid_map_demos` and the `grid_map` metapackage. The existing rolling checkout skips both with untracked `COLCON_IGNORE` files (confirmed in `~/project11/rolling/underlay/src/grid_map`), and `repos-manifest build` cannot skip packages on a first build. Note the first-build exclusion next to the pin, or pin a ref that carries it. — `project11.manifest.yaml:48`

## Integrated Review
**Status**: complete
**When**: 2026-11-30 14:12 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Reviews-read**: none

**PR**: #438 at `6222477`
**Sources**: 2 (Local Review @ `6222477` (cold read, cross-model: codex), CI rollup). No hosted review and no conversation comment on the pull request. Outside reviewer: Copilot was not requested; it answered today on another of the owner's pull requests that it could not review ("insufficient remaining quota").
**Cross-source confirmations**: 0
**CI**: pending

### Findings
- [x] (suggestion, Local Review @ `6222477`) A fresh Rolling (and likely Lyrical) underlay from the manifest's `grid_map` pin builds `grid_map_demos` and the `grid_map` metapackage. The existing rolling checkout skips both with untracked `COLCON_IGNORE` files (confirmed in `~/project11/rolling/underlay/src/grid_map`), and `repos-manifest build` cannot skip packages on a first build. Note the first-build exclusion next to the pin, or pin a ref that carries it. — `project11.manifest.yaml:48` — Valid; deferred to #437 on the owner's decision (2026-11-30: "yes, merge as is and add it to 437"), recorded at https://github.com/rolker/unh_marine_autonomy/issues/437#issuecomment-7289012601.

### False positives
None.

CI: `build-and-test (jazzy)` and `build-and-test (rolling)` both pending in run 46491720065 at triage time; this pull request changes no code and CI does not read the manifest. The second pre-push round's three wording suggestions were already deferred to #437 and are not re-listed.

## Checkpoint
**Status**: complete
**When**: 2026-11-30 14:13 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: merge
**Decision**: merge

The owner answered before this checkpoint was raised. Told that the Codex cold read approved the pull request and found one new point (a fresh Rolling underlay fails on grid_map without two hand-made `COLCON_IGNORE` files), with the suggestion to merge as is and add it to the follow-up issue, he said: "yes, merge as is and add it to 437". Added to #437 as a comment. Outside reviewers: Copilot not requested (it answered "insufficient remaining quota" on another pull request the same day); Codex cold read ran and approved. CI was still running when this was recorded; `merge_pr.sh` waits for it and does not merge on a failure.
