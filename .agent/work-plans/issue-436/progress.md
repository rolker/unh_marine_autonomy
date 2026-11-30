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
