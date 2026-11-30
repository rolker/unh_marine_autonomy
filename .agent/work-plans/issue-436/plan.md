# Plan: Add the project manifest (project11.manifest.yaml) on rolling, covering jazzy, lyrical and rolling

## Issue

https://github.com/rolker/unh_marine_autonomy/issues/436

## Context

The pins of a Project11 system live in `.repos` files carried on every distro branch and
drifted apart. The port machine holds a `repos-manifest` file in use
(`/home/roland/project11/project11.manifest.yaml`, 46 repositories, tracked nowhere; it
validates for jazzy and rolling). Owner decisions (2026-11-30): one manifest, on `rolling`
only, covering jazzy, lyrical and rolling; `.repos` files get a note on the seven
`config/repos` files, not removed; no CI job; no copy on `jazzy`. The issue review's five actions are the steps below
(accepted at the 2026-11-30 12:34 checkpoint). Already verified by the host: for Jazzy the
manifest names all 44 repositories of the nine `.repos` files on `origin/jazzy` with the same
URL, version and layer; the only extras are navigation2 and grid_map, absent on Jazzy.

## Approach

What the tool does today (verified against `~/agent_workspace/tools/repos-manifest`:
`grep -rn local_manifest src` finds nothing; design.md says `local_manifest` is "Not read in
this part" and `sync` "reads the location `manifest` records"): every system, on every distro,
reads the manifest from the URL and ref it was given at `init`, on each `sync`, `status` and
`show`. A system set up against this repository's `rolling` therefore reads `rolling` at every
sync, Jazzy systems included. Nothing here relies on `local_manifest`. Future hazard: once it
is built, a copy of this file reaching the `jazzy` branch (hand backport, whole-file copy)
would become what Jazzy systems read.

1. **Copy the manifest** and add the editing-rule header. `cp
   /home/roland/project11/project11.manifest.yaml project11.manifest.yaml` at the repository
   root (copy, not move). `local_manifest` is not set. Header comment (extending the existing
   2026-11-18 one): "The default `version:` of each repository is its Jazzy pin, and Jazzy
   systems read this file from `rolling` at every sync. A Rolling or Lyrical change goes under
   that repository's `distros:` and never changes the default. Any other field, and adding or
   removing a repository, changes every distro and is reviewed as a Jazzy change. A newly
   ported repository gets `rolling:` and `lyrical:` entries."
2. **Add lyrical** (same edit): `distros: [jazzy, lyrical, rolling]`, and
   `lyrical: {version: rolling}` under each `distros:` of the 12 repos that have a `rolling`
   entry: manda_coverage, marine_ais, marine_control, unh_marine_navigation, s57_tools,
   unh_marine_autonomy, ben_project11, ben_description, mru_transform, cube_bathymetry,
   unh_marine_simulation, marine_colormap. (Confirmed correct by the plan review.)
   - **grid_map**: `lyrical: {version: lyrical}` (upstream `lyrical`, `rolling`, `ros2` all at
     `0ece1b5`; rolling entry stays `rolling`; built from source as released for jazzy only).
   - **navigation2**: no lyrical entry (absent there; released for lyrical).
   - **Other underlay repos** (ros2launch_gui, ros2launch_session, geographic_info,
     audio_common, detection_visualizer, nmea_navsat_driver, norbit, ros2sonic, vrx): unchanged.
   - Header also says: "lyrical is untested: no Lyrical build has been done; entries are the
     rolling ones until one is."
3. **Validate and resolve** — `repos-manifest validate --manifest project11.manifest.yaml`;
   for each distro {jazzy, lyrical, rolling} x role {robot, operator, developer, simulator}:
   `repos-manifest resolve --manifest project11.manifest.yaml --role R --distro D --out
   <scratchpad>/out-D-R` and `repos-manifest show project11.manifest.yaml --role R --distro D`
   (the manifest is positional for `show`). Expectations:
   - jazzy developer vs the nine `.repos` files on `origin/jazzy`: 44 repos, same
     URL/version/layer; navigation2 and grid_map absent.
   - rolling vs `config/repos/*.repos` on this branch: the manifest pins 12 repositories at
     `rolling` where the `.repos` files pin 4 (marine_ais, marine_control,
     unh_marine_navigation, unh_marine_autonomy). The 8 expected differences are
     manda_coverage, s57_tools, ben_project11, ben_description, mru_transform,
     cube_bathymetry, unh_marine_simulation, marine_colormap (all have a `rolling` branch
     upstream), plus navigation2 and grid_map being extra. The manifest is authoritative;
     report any difference beyond these.
   - lyrical equals rolling except navigation2 absent and grid_map at `lyrical`.
   Outputs go to the scratchpad and are removed afterwards.
4. **Reading-path check** — `init` reads the git form, resolves, prints the summary and asks
   `[y/N]` before it creates or clones anything; it refuses a non-terminal stdin without
   `--yes`, so run under a pty: `printf 'n\n' | script -qec "repos-manifest init file://<bare>
   --manifest-ref feature/issue-436 --manifest-path project11.manifest.yaml --role developer
   --distro jazzy" /dev/null`, with `git clone --bare <worktree> <scratchpad>/m/p11.git` after
   committing steps 1-2, run from a fresh scratchpad directory (never /home/roland/project11).
   Expect the developer/jazzy summary and no directory made; repeat for `rolling` and
   `lyrical`. `--yes` is never used. This is the command form people will be told to run
   (with `--role`).
   - **What it shows**: the git-form read (shallow bare clone, file at an exact path), that
     the committed file passes `init`'s parse and distro checks and resolves to a summary, and
     that answering "n" creates nothing.
   - **What it does not show**: an https or ssh transport and GitHub auth; the ref `rolling`
     (it reads `feature/issue-436`; `rolling` has no file until merge); anything after "y"
     (directory creation, the 44 clones including the optional `git@github.com:CCOMJHC/...`
     repository, rosdep, the build). The PR states these limits.
   - **Second check, the host's step after it pushes the branch** (not run by the
     implementer): the same "n" check against `https://github.com/rolker/unh_marine_autonomy.git
     --manifest-ref feature/issue-436 --manifest-path project11.manifest.yaml --role developer
     --distro jazzy`, which covers the https transport cheaply.
5. **Deprecation notes** (second commit; owner's decision 2026-11-30). Note text for the
   `.repos` files and README text, with the command in its working form:
   "`project11.manifest.yaml` (branch `rolling`) is the source of pins for setting up a
   system: `repos-manifest init <url> --manifest-ref rolling --manifest-path
   project11.manifest.yaml --role <role> --distro <distro>`. CI (`ros-base-docker.yml`) and
   the bootstrap consumers (`setup_layers.sh`, `manifest_fallback.sh`, the agent_workspace
   adapter) still read this file; it is not kept in step with the manifest." The READMEs say
   the same and do not claim the files are replaced where they are still read.
   - Header `#` comment above `repositories:` in the seven `config/repos/{core,platforms,
     sensors,simulation,site,ui,underlay}.repos` only. `dependencies.repos` and
     `upstream.repos` are untouched (CI source-dependency lists, not system pins).
   - `.agents/README.md`: "Manifest Repo Role" (line 178, table 183-190) gets the note; layout
     line 33 "(superseded for pins, still read)"; line 162 (`underlay.repos` Jazzy CI job)
     notes it is still read. **Rewrite the port rule** in "Manifest branches" (192-210): the
     last sentences ("Once a repository's port has landed, `rolling` pins it at its `rolling`
     branch") become: a port is recorded in `project11.manifest.yaml` by adding `rolling:` and
     `lyrical:` entries under that repository's `distros:`, never by changing its default
     `version:` (the Jazzy pin, read by Jazzy systems from `rolling`); the `.repos` pin on
     rolling is not changed for this. Add one line: keep rolling's headers on merges of `jazzy`
     into `rolling`; never copy `project11.manifest.yaml` (or rolling's `.repos` headers) to
     `jazzy`.
   - `README.md` line 36 and `marine_autonomy/README.md` line 38: the note, wording as above.
   - Safety: `vcs import` accepts YAML comments, and `dependencies.repos`/`upstream.repos`
     already carry comment headers and work. Before committing, grep this repository and
     `~/agent_workspace/.agent/scripts` for line-based parsers of the seven files
     (`grep`/`sed`/`yq`); validate each edited file with
     `python3 -I -c 'import yaml; yaml.safe_load(open(F))'`. `config/bootstrap.yaml` untouched.
6. **Commits and PR** — commit 1: manifest. Commit 2: deprecation notes. Records ride in the
   PR. The PR targets `rolling`, says `Closes #436`, records the step 3 and 4 results and
   limits, the future `local_manifest` hazard, and tells the owner the second-machine command
   needs `--role developer` (or his role). A PR into a non-default branch does not auto-close
   the issue (default is `jazzy`): the owner closes #436 by hand. The host pushes.

### Follow-up issue (draft for the owner's approval; not opened)

Title: Move CI and bootstrap consumers from config/repos to project11.manifest.yaml

Body: `project11.manifest.yaml` (branch `rolling`, #436) is the source of pins for setting up a
system, but `.github/workflows/ros-base-docker.yml` (imports `config/repos/underlay.repos` and
`core.repos`) and the `config/bootstrap.yaml` consumers (`setup_layers.sh`,
`manifest_fallback.sh`, the agent_workspace adapter) still read the seven `config/repos/*.repos`
files, which are therefore not kept in step with the manifest and drift. Move these consumers
to the manifest (resolve with `repos-manifest`, per distro and role), then remove the
`config/repos/*.repos` pin files. Decide separately whether `dependencies.repos` and
`upstream.repos` (CI source-dependency lists) stay. Also: when `repos-manifest` implements
`local_manifest`, review that no copy of the manifest exists on `jazzy`.

## Files to Change

| File | Change |
|------|--------|
| `project11.manifest.yaml` | New: copy of the port machine's manifest plus lyrical and the editing-rule header |
| `config/repos/*.repos` (7 only) | Header note: manifest is the source of pins; CI and bootstrap still read these; not kept in step |
| `.agents/README.md`, `README.md`, `marine_autonomy/README.md` | Note; `.agents/README.md` port rule rewritten |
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
| Jazzy systems read `rolling` at each sync | Header comment and `.agents/README.md` port rule | Yes |
| CI and bootstrap still read `.repos` | Follow-up issue (draft in Approach) | No, follow-up |
| `.repos` removal; a Lyrical build; CI validation job | | No, follow-ups |

## Open Questions

- None blocking. The follow-up issue's text awaits the owner's approval.

## Estimated Scope

Single PR, two commits plus records.
