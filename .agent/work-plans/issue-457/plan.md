# Plan: Nightly local CI for project11: containerized Rolling and Jazzy builds, all package tests, and a ben sim smoke test

## Issue

https://github.com/rolker/unh_marine_autonomy/issues/457

## Context

The owner wants merges to stop waiting on GitHub CI. rolker/agent_workspace#694 adds the workspace's
nightly `test_suite` check for projects. Its timer runs at 02:30, and its results go under
`~/.local/state/agent_workspace/background`. The owner settled the split in Checkpoint b292c715: the
check calls a project script through a project setting, and the script runs under rootless podman
and owns everything ROS-specific.

This revision answers Plan Review 7864eaf6 and the owner's answers in Checkpoint ca674053:

- **Q1:** project11's layers only. The underlay is built with `BUILD_TESTING=OFF`.
- **Q2:** a flaky-only night fails. It keeps its own exit code, 3.
- **Q3:** Jazzy runs nightly on the simulator set, the same as Rolling.

The correction about cleanup is posted on #694 (issuecomment-7425767086).

**Settled by measurement.** All of this was tested with podman 5.7.0 here, using a scratch store or an image that was removed afterwards.

- **DDS discovery.** A pub/echo pair in one container discovered each other under `--network none`. Only `lo` exists there, without a multicast flag, and discovery worked with both LOCALHOST and SUBNET ranges.
- **`/dev/shm`.** Each container has its own.
- **Signals do not reach the container.** A TERM or KILL to the process group of `podman run` left the container running.
- **`--timeout` and `--rm` live in `conmon`.** conmon enforces both. It inherits `TEST_SUITE_RUN_MARK`, re-parents to PID 1, and the container survives if conmon is killed.
- **podman's storage moves under the check.** Under `env -i` with a throwaway HOME, podman's GraphRoot moves into that HOME.
- **Sources need no credentials.** All 18 Rolling repositories clone over public https under `env -i` with no credential helper.

## Approach

### 1. `nightly/run.sh <distro|all> <tier|all> --out DIR [--deadline EPOCH] [--jobs N] [--cache-dir PATH] [--role simulator]`

This runs on the host, from the checkout it is started in, normally #694's copy of `rolling`, which #694 copies by name. It reads that checkout's `project11.manifest.yaml`.

- **Arguments, never environment.** The check runs the script under `env -i` with a throwaway HOME, so `BG_*` variables never reach it.
  - `--out` is required. A missing or unwritable directory is an error.
  - `--deadline` defaults to now + 7200 s, the default `background_run_limit`.
  - `--jobs` defaults to 4.
  - `--cache-dir` defaults to `<home from getent passwd>/.cache/project11-nightly`. It is never taken from `HOME`.
- **The only variable passed in is `XDG_RUNTIME_DIR`.** The script uses `DBUS_SESSION_BUS_ADDRESS` if it is set, otherwise `unix:path=$XDG_RUNTIME_DIR/bus`.
- **Everything lives under the cache directory:** podman's `--root` (`<cache>/containers/storage`), its `--tmpdir` (`<cache>/containers/tmp`), the ccache and apt volumes, and the run lock (`flock` on `<cache>/lock`).
- **Every podman call** also gets `--runroot $XDG_RUNTIME_DIR/project11-nightly` and `--storage-driver overlay`. That keeps it apart from the owner's interactive store.
- **Cleanup that survives #694's stop sequence.** #694 runs `timeout --foreground -k <grace>`: it sends TERM to `run.sh`, then KILL after the grace, then reaps every process that carries the mark. The host has asked #694 for a 60 s grace.
  - Every podman call runs as `env -u TEST_SUITE_RUN_MARK podman ... & wait $!`. The TERM trap can then fire while podman runs, and the reaper never kills conmon.
  - The TERM trap runs `podman rm -f -t 10 --filter label=project11.nightly.run=$RUN_ID`, removes the per-run image, and exits 143. INT and HUP are handled the same way. On EXIT, the same removal runs.
  - Every container has `--init` and a `--timeout` of the seconds left before `--deadline`. conmon, which the reaper now leaves alone, enforces it after a KILL.
  - At start, under the lock, a sweep removes any `project11.nightly` containers and images that earlier runs left behind.

### 2. Image

`nightly/Containerfile` takes `ARG ROS_DISTRO` and `ARG RM_SHA`. It is built `FROM docker.io/library/ros:${ROS_DISTRO}-ros-base`, fully qualified, because there are no unqualified search registries here.

- It adds ros-dev-tools, ccache and git, and runs `rosdep init`.
- It installs repos-manifest with the `[vcs]` extra into `/opt/rm-venv`, from rolker/agent_workspace at `RM_SHA`.
- The tag is `p11-nightly:<distro>-<hash of Containerfile + ROS_DISTRO + RM_SHA>`. It is built with `--pull=newer`.
- Volumes, one set per distro: ccache (max 20G), `/var/cache/apt` and `/var/lib/apt/lists`.

### 3. Prepare and build

`in_container.sh prepare` runs on the default pasta network, with `--cpus N --memory 32g --pids-limit 8192`. The container has no `--rm`, so it can be committed.

- **Package data.** `rosdep update` runs every night.
- **Sources.**
  - `repos-manifest resolve --role simulator --distro $D` resolves the manifest.
  - `vcs import` fetches each layer into `src/<layer>/` of the scratch workspace `$CACHE/work/$D`. That workspace is mounted at the fixed `/ws`, so ccache hits.
  - On Rolling, the uma entry is replaced by `git archive HEAD` of the checkout the script runs from, so the commit under test is the sha #694 reports. Jazzy keeps its `jazzy` pin.
  - `vcs export --exact` writes `sources.repos`.
- **Dependencies and skips.**
  - `rosdep install --from-paths src --ignore-src -y` runs with no `-r`. Keys known to fail are listed with a reason in `nightly/<distro>.skip-keys`.
  - `nightly/<distro>.skip-packages`, with a reason per line, places a COLCON_IGNORE in each listed package.
  - `rolling.skip-packages` is seeded with `grid_map` (the metapackage) and `grid_map_demos`. The host's Rolling build ignores both by hand with untracked files made on 2026-11-19.
- **Build.** `--jobs N` limits the total number of compile jobs to N: `colcon build --parallel-workers N` with `MAKEFLAGS=-j1`, and the container runs with `--cpus N`. The ccache launcher is passed through `--cmake-args`.
  1. The underlay packages are built with `-DBUILD_TESTING=OFF`.
  2. The rest is built with testing on and `--packages-skip-build-finished`.
- **Hand-off to the test container.** The prepared container is committed with `podman commit` to `p11-nightly-run:<distro>-<RUN_ID>`, so the rosdep-installed packages reach the tests. The container is then removed. A failure anywhere in this step gives exit 2.

### 4. Tier 1

`in_container.sh test` runs from the per-run image with `--network none`, `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` and `--shm-size 2g`.

- **No `ROS_DOMAIN_ID` is exported.** uma's integration tests pick 51-56 only when it is unset, and marine_web_view and joy_to_helm set their own.
- **Packages are tested one at a time** (`--parallel-workers 1`), so no two packages share a domain. If the measured time is too long, the follow-up is a domain per package, but never for uma's integration tests.
- **Scope.**
  - Run 1 is `colcon test` over the packages of the core, platforms, site, sensors, simulation and ui layers, so the underlay is never tested.
  - The status of each package comes from `colcon test-result` and ctest's `LastTestsFailed.log`, so a crash or a ctest timeout with no junit still counts.
  - Packages with a failure in run 1 are rerun once.
- **Classification** by `summarize.py`, from what run 1 found:
  - a test that failed and then passed is **flaky**;
  - a test that failed again, or is missing from the rerun, is **failed**;
  - a test that passed in run 1 but failed in the rerun is **flaky**.

### 5. Outputs and the exit contract

Under `--out DIR/<distro>/`:

- **`summary.json`** has:
  - `schema: 1`;
  - the overall `status`;
  - `uma_sha`, the commit archived on Rolling, or the commit of the `jazzy` pin;
  - a status per tier;
  - counts, the failed and flaky tests, the excluded packages and keys;
  - the seconds each phase took;
  - the image ID;
  - a `repos` list from `sources.repos` and the resolved manifest: each repository's name, url, pin and resolved commit.
- **`results.tsv`** has `<pkg>\t<test>\t<status>`, for #694's comparison with the previous night.
- **The rest:** `junit/run1`, `junit/run2`, `build.log` and `test.log`.

`DIR/summary.txt` has one line per distro and tier. stdout carries one line per problem, in the form `===== FAILED: <distro>/<pkg>/<test> =====` or `===== FLAKY: ... =====`.

Exit codes:

| Code | Meaning |
|---|---|
| 0 | Pass. While tier 2 is known-failing (ben_project11#35), its result appears in the summary only and never changes the exit code. |
| 1 | Tests failed. |
| 2 | A setup or build error. |
| 3 | Flaky only. It counts as failed (owner, Q2). |
| 124 | The `--deadline` was reached. |

For `all all`, the worst code wins: 124 > 2 > 1 > 3 > 0. The scratch workspace is removed at the end with `podman unshare rm -rf`.

### 6. Unit tests

`nightly/COLCON_IGNORE` keeps colcon out of the directory. The tests are run by hand; the owner holds CI changes.

- **`nightly/tests/test_summarize.py`** (pytest) covers:
  - a pass;
  - fail then pass, which is flaky;
  - fail twice;
  - a test missing from the rerun;
  - a test that passed and then failed;
  - a package with a ctest failure and no xml;
  - a skipped test;
  - the precedence of the exit code.
- **`nightly/tests/test_run_sh.sh`** (`chmod +x`) uses `--dry-run` and checks:
  - the errors for a missing `--out` and for bad arguments;
  - the default deadline;
  - in every podman command line: `--root` and `--tmpdir` under `--cache-dir`, `--storage-driver overlay`, `env -u TEST_SUITE_RUN_MARK`, the label and `--timeout`;
  - a default `--cache-dir` taken from getent even when `HOME` is a throwaway directory;
  - for the test step: `--network none` and no `ROS_DOMAIN_ID`;
  - the job bound: `--parallel-workers N`, `MAKEFLAGS=-j1` and `--cpus N`;
  - the TERM trap exits 143.

### 7. By hand in PR 1

- A cold run and a warm run of `nightly/run.sh rolling 1 --out <tmp>`, each timed per phase.
- Compare the built packages with the host's 122.
- Run under `env -i PATH=... HOME=$(mktemp -d) XDG_RUNTIME_DIR=/run/user/$UID`, and read `/sys/fs/cgroup/memory.max` inside the container.
- **The kill test copies #694's stop sequence:**
  1. Start `run.sh` with a `TEST_SUITE_RUN_MARK` in its environment.
  2. TERM the `run.sh` PID only.
  3. KILL it after the grace: 60 s as requested, and also 10 s, today's value.
  4. KILL every process carrying the mark.
  5. `podman ps -a --filter label=project11.nightly` must come back empty, either after the trap (exit 143) or within `--timeout` when a KILL is sent first and the trap is skipped.

## Delivery

- **Part 1, which is PR 1:** Rolling tier 1, steps 1–7, with `nightly/README.md`. The README says that a run by hand tests the committed HEAD, not uncommitted changes, and it gives the measured times.
- **Part 2:** Jazzy tier 1, nightly, on the simulator set. navigation2 and grid_map are absent there and come from apt. This part adds `jazzy.skip-*` and a measured run.
- **Part 3:** tier 2, `nightly/sim_smoke.sh`, in its own `--network none` container.
  - It runs `ros2 launch marine_simulation simulator_launch.py` headless.
  - It waits for the Nav2 lifecycle nodes and mission_manager to be active, then runs one short mission, with a 300 s limit.
  - Its status is `known-failing`, linked to rolker/ben_project11#35 through `nightly/known_failing.yaml`. An unexpected pass is reported too.

## Package closure

The manifest's `simulator` role, the same as `~/project11/rolling` uses. On Rolling it gives 18 repositories:

- every ported repository;
- navigation2 at pin `9113449e`, and grid_map, both from source and not tested;
- three repositories with no `rolling` entry and no group (ros2launch_gui, ros2launch_session, geographic_info), taken at their default pins, as the host does. geographic_info is built whole, so CI's geodesy-only workaround is not needed.

The developer role's ui, field, sonar-drivers, gazebo and hardware groups are off, and they are not ported. A package inside an included repository that needs a driver goes in `skip-packages` with its reason, rather than widening the role.

## Files to Change

| File | Change |
|------|--------|
| `nightly/run.sh` (new, `chmod +x`) | The host entry point: arguments, lock, podman options, background-and-wait, trap, sweep, exit precedence |
| `nightly/in_container.sh` (new, `chmod +x`) | `prepare` (rosdep update, resolve, import, rosdep install, two-stage build) and `test` (run 1 and the rerun, junit, ctest status) |
| `nightly/Containerfile` (new) | The image for one distro, from a fully qualified base |
| `nightly/summarize.py` (new) | Writes `summary.json` (schema 1), `results.tsv`, the FAILED and FLAKY lines, and the exit code |
| `nightly/rolling.skip-packages` (new) | `grid_map`, `grid_map_demos`, with the reason |
| `nightly/rolling.skip-keys` (new) | Empty, or filled from the first run with reasons |
| `nightly/tests/test_summarize.py`, `nightly/tests/test_run_sh.sh` (new) | The unit tests |
| `nightly/COLCON_IGNORE`, `nightly/README.md` (new) | Keep colcon out of the directory; how to run it by hand, the outputs, the exit contract, the measured times |
| `.github/workflows/ros-base-docker.yml` | **Not changed** (owner's hold) |

## Prior Art

- **From `ros-base-docker.yml`:** taken: strict rosdep and the separate `colcon test-result`. Not needed: its package lists and geodesy workaround, since the manifest's closure covers both.
- **`.agents/ci_local_upstream_extra.sh`:** an old pruning hook. Not applicable.
- **industrial_ci:** it tests a single repository. Rejected.
- **colcon `--retest-until-pass`:** ctest only. Rejected for the package-level rerun.
- **repos-manifest `resolve`:** used as is.

## Serves

Workspace Path 3, less waiting for the same care ("A project's tests run the same way; project11 is the first"). Project goals and design: none set. Principle: Simulation-First Validation (tier 2).

## Design Picture

No change to the design picture; project11 has no design document. On the workspace side, the `background_checks.md` contract is #694's to update.

## Principles Self-Check

| Principle | Consideration |
|---|---|
| Put each thing at the level it applies to | Containers, distros and the closure are here. The schedule, the night-to-night comparison and the sit-rep are in #694. |
| Know whether it works | The kill test copies #694's real TERM, KILL and reap sequence. The cgroup limits are checked under `env -i`. |
| Bounded parallel build | At most N compile jobs (`--parallel-workers N`, `-j1`, `--cpus N`); tests run serially. |
| Only what's needed | The underlay is not tested (owner, Q1). Three parts, each usable on its own. |
| Test what breaks | The flaky rule, the exit precedence and the podman options are unit-tested. |

## ADR Compliance

| ADR | Triggered | How addressed |
|---|---|---|
| Workspace 0003 | Yes | No ROS or container logic in the workspace. |
| Workspace 0011 | Yes | The adapter is unchanged; #694 adds a setting. |
| Workspace 0009 | Yes | repos-manifest goes in a venv in the image; nothing is pip-installed on the host. |
| Workspace 0013 | Yes | A Plan Authored entry. |

## Consequences

| If we change... | Also update... | Included in plan? |
|---|---|---|
| Cleanup ownership | #694's proposal said the check's cleanup reaches the containers | Done: issuecomment-7425767086 |
| The exit codes or `summary.json` | #694's mapping (2 and 124 are not "tests failed"; 3 is failed) | The contract is in the README; the mapping is #694's |
| A manifest pin | Nothing: the manifest is read from the copy each night | Yes |
| ben_project11#35 fixed | `known_failing.yaml` | Part 3 |

## What #694 needs

- **The call.** `nightly/run.sh all all --out "$OUT" --deadline "$EPOCH" --jobs N [--cache-dir PATH]`.
  - The cwd is the root of #694's copy of `rolling`.
  - The environment is `env -i`, plus `XDG_RUNTIME_DIR`.
- **Stopping it.** TERM `run.sh` and allow a 60 s grace (requested). The trap removes the containers with `rm -f -t 10` and exits 143. Podman runs without `TEST_SUITE_RUN_MARK`, so the reaper leaves conmon alone.
- **Reading the result.** Use the exit codes and precedence in step 5, and `summary.json` (schema 1, `uma_sha`). The FAILED and FLAKY lines can feed the finding summary.
- **Runtime.** Not yet measured. The estimates:

  | Run | Estimate |
  |---|---|
  | Rolling, cold, 4 jobs | about 60–90 min |
  | Rolling, warm ccache | about 15–25 min to build, plus about 10–20 min of serial tests |
  | Jazzy | less than Rolling, since it builds no Nav2 |

  The 720 s timeout cannot fit. Set it after PR 1's measurement; both distros may need most of the 7200 s limit.

## Host decisions (owner may veto)

These are the contract answers the host gave the #694 session (agent-workspace-47) on 2026-12-04. #694's formal contract, still to come, may change the details.

1. **Environment.** The script runs under `env -i` with only `XDG_RUNTIME_DIR` passed in, and gets the DBus address from it. `--cache-dir` (default from getent) holds the podman root, tmpdir, volumes and lock.
2. **TERM.** The trap removes the containers by label (`rm -f -t 10`) and exits 143. A 60 s grace has been asked of #694. A sweep at the next start, under the lock, catches leftovers.
3. **Jobs.** `--jobs N` limits the total compile jobs: `--parallel-workers N`, `MAKEFLAGS=-j1`, `--cpus N`.
4. **Branch.** #694 copies `rolling` by name.
5. **Tier 2.** While it is known-failing, it never changes the exit code; it shows in the summary only.
6. **`summary.json`.** For each distro, every repository's name, url, pin and resolved commit, plus the archived uma commit.

## Open Questions

- **The pin for repos-manifest.** Is pinning it to an agent_workspace SHA inside the image acceptable, or should `run.sh` resolve the manifest on the host with the workspace's own copy?
- **A long serial test run.** If the serial run is too long, is a domain per package acceptable, given that uma's integration tests stay on their 51-56 defaults?

## Estimated Scope

Three PRs:

- **PR 1:** Part 1, about 10 new files under `nightly/`.
- **PRs 2 and 3:** Parts 2 and 3, both small.

The plan is longer than usual because it carries #694's contract.
