# Plan: Nightly local CI for project11: containerized Rolling and Jazzy builds, all package tests, and a ben sim smoke test

## Issue

https://github.com/rolker/unh_marine_autonomy/issues/457

## Context

The owner wants merges to stop waiting on GitHub CI. rolker/agent_workspace#694 adds the workspace's
nightly `test_suite` check for projects. The owner's Checkpoint b292c715 settled the split. #694 calls
a project script through a project setting (proposal: issuecomment-7425457632). The script runs
under rootless podman and owns everything ROS-specific. This plan is for that script. The review
(d91d425d) found no container runtime. podman 5.7.0 is now installed: rootless, cgroups v2 with
cpu, memory and pids delegated, netavark, overlay.

**Settled by smoke tests in this phase.** Each used `ros:rolling-ros-base`, and the image was
removed afterwards.
- **DDS discovery in a private network.** A pub/echo pair in one container discovered each
  other under `--network none` (only `lo`, flags 0x9, no MULTICAST) and under the default
  pasta network, with `ROS_AUTOMATIC_DISCOVERY_RANGE` set to either LOCALHOST or SUBNET.
- **A private `/dev/shm`.** Each container gets its own; `--shm-size` sets its size.
- **The caller's kill does not reach a container.** A TERM or KILL to the process group of
  `podman run` left the container `Up`. `podman run --timeout N` removed orphaned containers on
  its own when N ran out. The script therefore has to clean up for itself.
- **Under the check's environment, podman's storage moves.** #694 runs the command with
  `env -i` and HOME set to a throwaway work home. podman's GraphRoot then becomes
  `<work-home>/.local/share/containers`, so the image would be pulled again every night and then
  deleted. The script must give podman its storage location explicitly.

## Approach

1. **`nightly/run.sh <distro|all> <tier|all> --out DIR [--jobs N] [--role R] [--deadline EPOCH] [--dry-run]`**
   runs on the host. It reads the manifest from the checkout it is run from, which is the
   check's copy, never `~/project11/project11.manifest.yaml`: that copy is out of date.
   - **Defaults.** `--jobs` is 4. `--role` is `simulator`. `--deadline` comes from
     `BG_DEADLINE` when that is set.
   - **Locking and cache.** It takes `flock` on `$CACHE/lock`. `$CACHE` is
     `${P11_NIGHTLY_CACHE:-<real home from getent>/.cache/project11-nightly}`. It is not `$HOME`,
     because under the check HOME is the throwaway work home.
   - **Explicit podman paths.** Every podman call gets
     `--root $CACHE/containers/storage --runroot $XDG_RUNTIME_DIR/project11-nightly`.
     `XDG_RUNTIME_DIR` defaults to `/run/user/$UID`.
   - **Cleanup.** At start it removes leftover containers labelled `project11.nightly`, which is
     safe under the lock. It traps TERM, INT, HUP and EXIT and then runs
     `podman rm -f -t 5 --filter label=project11.nightly.run=$RUN_ID`. Every `podman run` has
     `--rm --init` and a `--timeout` set to the seconds left before the deadline, less a margin.
     That timeout is the backstop for a KILL, which no trap can catch.
2. **Image.** `nightly/Containerfile` takes `ARG ROS_DISTRO` and starts
   `FROM ros:${ROS_DISTRO}-ros-base`. It adds ros-dev-tools, ccache and git, runs rosdep
   init/update, and installs repos-manifest with its `[vcs]` extra into `/opt/rm-venv` from
   rolker/agent_workspace (public) at a pinned SHA passed as a build ARG.
   - `run.sh` runs `podman build --pull=newer` with the tag
     `p11-nightly:<distro>-<hash of Containerfile>`, so an unchanged recipe reuses the image.
   - **Volumes.** One volume per distro for ccache (`CCACHE_DIR`, max 20G), one for
     `/var/cache/apt` and one for `/var/lib/apt/lists`.
3. **Sources and build** (`nightly/in_container.sh prepare`). This runs in a container on the
   default pasta network, with `--cpus N --memory 32g --pids-limit 8192`.
   - **Sources.**
     - `repos-manifest resolve --role $ROLE --distro $D` turns the manifest into `.repos`
       files. `vcs import` then imports them, in layer order, into the scratch workspace
       `$CACHE/work/$D`, which is mounted at the fixed path `/ws` so that ccache hits from night
       to night.
     - On Rolling, the `unh_marine_autonomy` entry is replaced by `git archive HEAD` of the
       checkout the script runs from. The commit under test is then the one #694 reports, and
       the copy stays read-only.
     - Jazzy keeps the `jazzy` pin. The copy's `rolling` code is not Jazzy code.
     - `vcs export --exact` records every commit in `sources.repos`.
   - **Dependencies.** `rosdep install --from-paths src --ignore-src -y`, with no `-r`. Keys that
     are known not to resolve go in `nightly/<distro>.skip-keys`, one reason per line.
   - **Build.** `colcon build --parallel-workers N` with `MAKEFLAGS=-j2` and the ccache launcher
     through `--cmake-args`. Packages listed in `nightly/<distro>.skip-packages` (with a reason)
     get a COLCON_IGNORE file and are reported as excluded.
   - A failed build, or a failed run of rosdep or vcs, ends the run with status `error`.
4. **Tier 1, all packages' tests** (`in_container.sh test`). This runs in a second container with
   `--network none`, `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`, `--shm-size 2g`, and the same
   cpu and memory limits.
   - The first run is `colcon test --parallel-workers N`. Its junit is moved to `junit/run1/`.
   - Packages with a failure are tested once more with `colcon test --packages-select ...`, into
     `junit/run2/`.
   - `nightly/summarize.py` compares the two runs per test:
     - failed in run 1 and passed in run 2: **flaky**;
     - failed in run 2, or missing from run 2: **failed**.
5. **Outputs** under `--out DIR/<distro>/`:
   - `summary.json`: status per tier (`pass`, `fail`, `flaky`, `known-failing` or `error`),
     counts, the failed and flaky tests, excluded packages, seconds per phase, the image ID and
     the `sources.repos` commits;
   - `results.tsv` (`<pkg>\t<test>\t<status>`), so #694 can diff one night against the last;
   - `junit/`, plus `build.log` and `test.log`.

   `DIR/summary.txt` holds one line per distro and tier. The script exits:
   - **0:** every tier passed, or tier 2 is known-failing;
   - **1:** tests failed;
   - **2:** setup or build error;
   - **3:** flaky only, which is non-zero so that a flaky result is never reported as a pass;
   - **124:** the deadline was reached.

   The scratch workspace is removed at the end with `podman unshare rm -rf`.
6. **Tests of the script logic** (no ROS and no podman needed). The directory gets a
   `nightly/COLCON_IGNORE`.
   - `nightly/tests/test_summarize.py` (pytest) uses junit fixtures for: pass; fail then pass
     (flaky); fail twice; missing from the rerun; skipped; a package that produced no xml.
   - `nightly/tests/test_run_sh.sh` (`chmod +x`) runs `run.sh --dry-run`. It checks the
     argument errors and the podman commands printed: `--network none` for the test phase,
     `--timeout`, `--root`, the run label, `--shm-size`, and the job count.
   - Both are run by hand. GitHub CI stays untouched (owner's hold).
7. **By hand, for PR 1.**
   - A cold `nightly/run.sh rolling 1 --out <tmp>`, then a warm one. Both are timed per phase
     and the times are recorded in the README and the PR.
   - One run under `env -i PATH=... HOME=$(mktemp -d)`, to imitate the check.
   - A kill test: TERM to the group, then KILL to the group. After each, `podman ps` with the
     run's label filter must come back empty, after the trap or after `--timeout`.

**Delivery.**
- **Part 1, which is PR 1:** Rolling, tier 1, steps 1–7, `--role simulator`.
- **Part 2:** Jazzy, tier 1. On Jazzy, navigation2 and grid_map are absent and Nav2 comes from
  apt. This needs only the skip lists and a measured run.
- **Part 3:** tier 2.
  - `nightly/sim_smoke.sh` runs inside the test container:
    `ros2 launch marine_simulation simulator_launch.py` headless.
  - It waits until the Nav2 lifecycle nodes and mission_manager are active, sends one short
    mission and waits for it to finish. Hard limit: 300 s.
  - It is reported as `known-failing` with a link to rolker/ben_project11#35, using
    `nightly/known_failing.yaml`, until that issue is fixed. A pass while it is marked
    known-failing is reported too.

**Package closure.** The manifest's `simulator` role, the same role this machine's
`~/project11/rolling` uses, checked with `repos-manifest show`.
- **Rolling:** 18 repositories, among them navigation2 at the manifest pin `9113449e` and
  grid_map built from source.
- **Repositories with no `rolling` entry:** the role picks only those with no group:
  ros2launch_gui, ros2launch_session and geographic_info. They are taken at their default pin,
  as the host's Rolling build already does. geographic_info is built whole, so CI's
  geodesy-only workaround is not needed.
- **Repositories of the developer role** (ui, field, sonar-drivers, gazebo and the hardware
  groups): left out on Rolling, because they are not ported. Their hardware and driver groups
  are off under this role, so packages that need drivers are not in the closure. A package
  inside an included repository that cannot build without a driver goes in
  `<distro>.skip-packages` with its reason, rather than widening the role.

## Files to Change

| File | Change |
|------|--------|
| `nightly/run.sh` (new, `chmod +x`) | Host entry: arguments, lock, podman paths, image, containers, cleanup, exit code |
| `nightly/in_container.sh` (new, `chmod +x`) | `prepare` (resolve, import, rosdep, build) and `test` (two runs, junit) |
| `nightly/Containerfile` (new) | Image for each distro |
| `nightly/summarize.py` (new) | junit → `summary.json`, `results.tsv`, flaky classification |
| `nightly/rolling.skip-keys`, `nightly/rolling.skip-packages` (new) | Empty, or filled from the first run, with a reason per line |
| `nightly/tests/test_summarize.py`, `nightly/tests/test_run_sh.sh` (new) | Unit tests of the logic |
| `nightly/COLCON_IGNORE` (new) | Keeps colcon out of `nightly/` |
| `nightly/README.md` (new) | Running it by hand, outputs, exit codes, measured times, the #694 contract |
| `.github/workflows/ros-base-docker.yml` | **Not changed** (owner's hold); read only as a reference |

## Prior Art

- **Taken from `ros-base-docker.yml`:** its strict rosdep (no `-r`) and its separate
  `colcon test-result`.
- **Not needed:** its hand-written package lists and its geodesy workaround. The manifest's
  closure replaces both.
- **`.agents/ci_local_upstream_extra.sh`:** a pruning hook from an older local CI. It does not
  apply, because the whole closure is built here.
- **industrial_ci:** it tests a single repository with docker. A project made of many
  repositories needs the manifest's closure, so it was rejected.
- **colcon `--retest-until-pass`:** it covers ctest only. The package-level rerun used here
  covers pytest and launch_testing as well.
- **repos-manifest `resolve`:** used as is, so no second reader of the manifest is written.

## Serves

Workspace: Path 3, less waiting for the same care ("A project's tests run the same way;
project11 is the first"). Project: goals and design document not set (none). Principle:
Simulation-First Validation (tier 2).

## Design Picture

No change to project11's design picture; it has no design document. On the workspace side,
`background_checks.md`, the project setting is #694's to document.

## Principles Self-Check

| Principle | Consideration |
|---|---|
| Put each thing at the level it applies to | Containers, distros and the closure live in this repository. The schedule, the night-over-night diff and the sit-rep stay in #694. |
| Only what's needed / small steps | Three parts; each one stands alone. |
| Know whether it works / verify before claiming | Discovery, `/dev/shm` and the kill behaviour were tested; the kill and `env -i` tests are repeated by hand in PR 1. |
| Test what breaks | The flaky classification and the podman flags are unit-tested. |
| Leave a trail | `summary.json` records the image and every source commit. |

## ADR Compliance

| ADR | Triggered | How addressed |
|---|---|---|
| Workspace 0003 (infrastructure is project-agnostic) | Yes | No ROS or container logic goes into the workspace. |
| Workspace 0011 (adapter contract) | Yes | The adapter is not changed; #694 adds a setting instead. |
| Workspace 0009 (Python packages) | Yes | repos-manifest is installed in a venv inside the image. Nothing is installed with pip on the host. |
| Workspace 0013 | Yes | Plan Authored entry. |

## Consequences

| If we change... | Also update... | Included in plan? |
|---|---|---|
| #694 calls a project command | `background_checks.md`, the timeout for project11 | No: #694 |
| A manifest pin | Nothing: it is read from the copy each night | Yes |
| A package's test is flaky | Its fix: report it, don't skip it | Reported only |
| ben_project11#35 fixed | Remove the entry from `known_failing.yaml` | Part 3 |

## What #694 needs

- **Command:** `nightly/run.sh all all --out "$OUT" --jobs <machine setting>`, run from the
  copy's root.
- **Assumptions.**
  - The setting names a command and its arguments, with the cwd at the copy's root.
  - The output directory is passed in. If it is not, `run.sh` falls back to
    `$BG_OUT/project11-nightly`.
  - `BG_DEADLINE` is honoured: no tier starts that cannot finish.
- **Reading the result.** Exit 0 means pass and non-zero means fail. The detail is in
  `summary.txt` and `summary.json`.
- **Cleanup.** The script stops its own containers and does not rely on `TEST_SUITE_RUN_MARK`.
- **Coupling.** A different calling convention is absorbed in `run.sh`'s argument parsing.
- **Runtime: not yet measured.** Estimates:
  - Rolling, cold, navigation2 included, at 4 jobs: about 60–90 min.
  - With a warm ccache: about 20–30 min, plus 10–20 min of tests.
  - Jazzy: less than Rolling, with no Nav2 built from source.
- **Timeout.** The current 720 s cannot fit. It is set after PR 1's measurement; both distros
  may need most of the 7200 s run limit.

## Open Questions

- **Flaky-only exit status.** The plan uses 3, which is non-zero, so a flaky run fails the gate.
  Should a flaky-only night gate merges at all, or show in the sit-rep without gating?
- **Jazzy role.** Should Jazzy test the wider `developer` role with the hardware groups off,
  which is the field system's code, rather than `simulator`?
- **Scope.** Both distros every night, or Jazzy weekly to save time?
- **Pins.** Is pinning repos-manifest to an agent_workspace SHA inside the image acceptable, or
  should `run.sh` resolve on the host with the workspace's own copy?

## Estimated Scope

Three PRs. PR 1 is Part 1 (Rolling, tier 1, plus the tests and the measurement). Parts 2 and 3
are small follow-ups. The plan is longer than usual because it carries the contract for #694.
