# Plan: Add the project manifest (project11.manifest.yaml) on rolling, covering jazzy, lyrical and rolling

## Issue

https://github.com/rolker/unh_marine_autonomy/issues/436

## Context

The pins of a Project11 system live in `.repos` files carried on every distro branch and
drifted apart. The port machine holds a `repos-manifest` file in use
(`/home/roland/project11/project11.manifest.yaml`, 46 repositories, tracked nowhere; it
validates for jazzy and rolling). Owner decisions (2026-11-30): one manifest, on `rolling`
only, covering jazzy, lyrical and rolling; `.repos` files deprecated with a note, not
removed; no CI job; no copy on `jazzy`. The issue review's five actions are the steps below
(accepted at the 2026-11-30 12:34 checkpoint). Already verified by the host: for Jazzy the
manifest names all 44 repositories of the nine `.repos` files on `origin/jazzy` with the same
URL, version and layer; the only extras are navigation2 and grid_map, absent on Jazzy.

## Approach

1. **Copy the manifest** — `cp /home/roland/project11/project11.manifest.yaml project11.manifest.yaml`
   at the repository root (copy, not move; the machine keeps its own). Do not set
   `local_manifest`: the tool sets it on `init` in git form, because this repository lists itself.
2. **Add lyrical** — in the same edit: `distros: [jazzy, lyrical, rolling]`, and these
   `lyrical: {version: rolling}` entries under each repo's `distros:` (the 12 repos that have a
   `rolling` entry today): manda_coverage, marine_ais, marine_control, unh_marine_navigation,
   s57_tools, unh_marine_autonomy, ben_project11, ben_description, mru_transform,
   cube_bathymetry, unh_marine_simulation, marine_colormap.
   - **grid_map**: `lyrical: {version: lyrical}`. Upstream `git ls-remote --heads` (checked
     2026-11-30) has a `lyrical` branch, at the same commit as `rolling` and `ros2`
     (`0ece1b5`), so `lyrical` is clearly the branch for that distro and moves with it; the
     rolling entry stays `rolling`. Built from source on lyrical because it is released for
     jazzy only.
   - **navigation2**: no lyrical entry (absent there, as it is released for lyrical).
   - **Other underlay repos** (ros2launch_gui, ros2launch_session, geographic_info,
     audio_common, detection_visualizer, nmea_navsat_driver, norbit, ros2sonic, vrx): built
     from source on every distro today, so they stay as they are. Which are released as
     binaries on Lyrical is not known; nothing is guessed.
   - Extend the 2026-11-18 header comment to name lyrical and add: "lyrical is untested:
     no Lyrical build has been done; entries are the rolling ones until one is."
3. **Validate and resolve** — re-run the host's jazzy check and extend it:
   `repos-manifest validate --manifest project11.manifest.yaml`; then for each of
   distro {jazzy, lyrical, rolling} x role {robot, operator, developer, simulator}
   `repos-manifest resolve --manifest ... --role R --distro D --out <scratchpad>/out-D-R`,
   and `show` for the same pairs. Compare: jazzy developer set against the nine `.repos` files
   on `origin/jazzy` (44 repos, same URL/version/layer; navigation2 and grid_map absent);
   rolling against `config/repos/*.repos` on this branch plus navigation2 and grid_map;
   lyrical equals rolling except navigation2 absent and grid_map at `lyrical`.
   Outputs go to the session scratchpad and are removed afterwards.
4. **Reading-path check** — the tool's `init` reads the git form, resolves, prints the summary
   and asks `[y/N]` before it creates or clones anything (`init.py`: read, `summary`, `ask`,
   then `make_system_dir`/`sync_distros`); answering no gives "Nothing was created" and no
   clone of the 44 repositories. It refuses a non-terminal stdin without `--yes`, so the check
   runs under a pty: `printf 'n\n' | script -qec "repos-manifest init file://<bare>
   --manifest-ref feature/issue-436 --manifest-path project11.manifest.yaml --role developer
   --distro jazzy" /dev/null`. Setup: commit step 1-2 first, then
   `git clone --bare <worktree> <scratchpad>/m/p11.git` (holds `feature/issue-436`), run from a
   fresh directory under the scratchpad (so `.repos-manifest` is created, if at all, there and
   never in /home/roland/project11). Expect the developer/jazzy summary and no directory made.
   Repeat with `--distro rolling` and `lyrical`. Caveat: `local_manifest` is set only when
   the URL names the listed repo (`https://github.com/rolker/unh_marine_autonomy.git`); a
   `file://` URL does not, so that one line is not exercised and is stated as untested in the
   PR. `--yes` is never used (it clones).
5. **Deprecation notes** (second commit) — each location was read first. Wording: "Deprecated:
   `project11.manifest.yaml` (branch `rolling`) replaces these files; read it with
   `repos-manifest init <url> --manifest-ref rolling --manifest-path project11.manifest.yaml
   --distro <distro>`. The `.repos` files are removed later, not in this change."
   - `.agents/README.md`: "Manifest Repo Role" (line 178, table 183-190), "Manifest branches"
     paragraph (192-210; mark the branch-per-distro model as superseded for pins), and line
     162 (`config/repos/underlay.repos` Jazzy job; add that it is deprecated, workflow
     unchanged); layout line 33 gets "(deprecated)".
   - `README.md` line 36; `marine_autonomy/README.md` line 38 (`vcs import < ...simulation.repos`).
   - A `#` header comment, placed above `repositories:`, in `config/repos/{core,platforms,
     sensors,simulation,site,ui,underlay}.repos`; `dependencies.repos` and `upstream.repos`
     already begin with a `#` header, so the note is added there. Note in those two that they
     serve CI (`upstream.repos` is read by `.agent/scripts/ci_local.sh`), and are not pin lists
     of the system; confirm by reading before wording it, and say so if the manifest does not
     replace them.
   - Readers of the `.repos` files: `vcs import` (`.github/workflows/ros-base-docker.yml`
     lines 60-61, README line 38) accepts YAML comments; `dependencies.repos` and
     `upstream.repos` already carry long comment headers and work, which is the proof. Before
     committing, grep this repository and `~/agent_workspace/.agent/scripts` for anything that
     parses them by line (`grep`/`sed`/`yq`). `vcs import` is not run (it clones); instead
     `python3 -I -c 'import yaml; yaml.safe_load(open(F))'` on each edited file.
     `config/bootstrap.yaml` untouched.
6. **Commits and PR** — commit 1: `project11.manifest.yaml`. Commit 2: deprecation notes.
   `.agent/work-plans/issue-436/` records ride in the PR. The PR targets `rolling`, body says
   `Closes #436` and records the step 3 and 4 results and the `local_manifest` note (on rolling
   the local `rolling` checkout is what `sync` reads; on jazzy no copy exists, so `rolling` at
   the recorded location is read). A PR into a non-default branch does not auto-close the
   issue (the default branch is `jazzy`): the owner closes #436 by hand. The host pushes.

## Files to Change

| File | Change |
|------|--------|
| `project11.manifest.yaml` | New: copy of the port machine's manifest plus lyrical |
| `config/repos/*.repos` (7), `dependencies.repos`, `upstream.repos` | Deprecation header comment |
| `.agents/README.md`, `README.md`, `marine_autonomy/README.md` | Deprecation note |
| `.agent/work-plans/issue-436/` | Plan and progress records |

## Prior Art

The `repos-manifest` tool and its spec (`~/agent_workspace/tools/repos-manifest/docs/`) are
used as they are; the manifest in use is copied, not rewritten. Nothing new is built.

## Serves

Project goals: none stated (no goals document consulted); design: none. Follows the tool's
`tools/repos-manifest/docs/design.md#where-the-manifest-comes-from`.

## Design Picture

No change to the design picture. `.agents/README.md` "Manifest Repo Role" is updated in step 5
because it describes the `.repos`/branch-per-distro model the manifest supersedes.

## Principles Self-Check

| Principle | Consideration |
|---|---|
| Put each thing at the level it applies to | One manifest, on `rolling`, in the repo it lists |
| Keep one current design | Docs that describe the `.repos` model get the deprecation note |
| Only what's needed | No CI job, no `.repos` removal, no jazzy copy |

## ADR Compliance

| ADR | Triggered | How addressed |
|---|---|---|
| ADR-0013 | Yes | `## Plan Authored` entry in progress.md |

## Consequences

| If we change... | Also update... | Included in plan? |
|---|---|---|
| Add the manifest | Deprecation notes in the READMEs and `.repos` files | Yes |
| Field systems read the manifest | This machine's system configuration to read the in-repo copy | No, follow-up (owner's yes needed, after the merge) |
| `.repos` removal; a Lyrical build; CI validation job | | No, follow-ups |

## Open Questions

- None blocking. The `file://` check cannot exercise `local_manifest` (see step 4).

## Estimated Scope

Single PR, two commits plus records.
