---
issue: 457
---

# Issue #457 — Nightly local CI for project11: containerized Rolling and Jazzy builds, all package tests, and a ben sim smoke test

## Issue Review
**Status**: complete
**When**: 2026-12-04 16:54 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)

**Issue**: #457

### Scope Assessment

**Well-scoped?** Mostly. One PR can hold the container definition, a runner script and the report format. It cannot hold the Jazzy leg and the sim smoke tier unless both are cheap. Suggest splitting: (a) Rolling tier 1, (b) Jazzy tier 1, (c) tier 2 sim smoke.
**Right repo?** Yes for the container recipe and project-specific test selection. The scheduler, runner and sit-rep stay in rolker/agent_workspace#694. The split with #694 is clean in intent but has one open seam (see Recommendations).
**Serves**: "A safeguard has to earn its cost" and less waiting for the same care (roadmap Path 3). Project design: none written; design section: none.
**Design picture?** No change to the project. It touches the workspace's background-check contract (`.agent/knowledge/background_checks.md`), which is #694's to update.
**Dependencies**: #694 (runner, scheduling, report form). rolker/ben_project11#35 (tier 2 stays known-failing). Held by the owner: CI changes, and no new work for deadpool.

### Principle Alignment

| Principle | Status | Notes |
|---|---|---|
| Put each thing at the level it applies to | Action needed | #694 as written builds the project with the adapter's `build` and `test` verbs, host-native, in a copy. #457 builds in containers. Which side owns the container call is undecided, so the check could build natively and bypass the containers. |
| Only what's needed | Watch | The Jazzy leg and the tier 2 sim are separable. A nightly Jazzy build also overlaps what GitHub CI already gives, until the owner releases the CI hold. |
| Isolation / read-only check | Watch | The container must not touch the host's /dev/shm or DDS domain, and the check's copy must stay read-only. Mount sources read-only and keep ccache in a volume. |
| Measure first | OK | The run time is called out as unmeasured. Do not size #694's `timeout` (720 s today) before it is measured. |

### ADR Applicability

| ADR | Triggered | Notes |
|---|---|---|
| ADR-0013 | Yes | Progress entries for this issue. |
| ADR-0022 | No | No part design involved. |

### Consequences

- If a container tool is added, #694's `test_command` source needs a way to run a project command, and `background_checks.md` needs to say so.
- Manifest pins for rolling and jazzy are the source. Do not read `.repos` files (deprecated).
- ci_wait is already `never`, so until the first passing nightly run nothing gates merges. Record that in the issue.

### Recommendations

- Settle with #694 who owns the container call. Options: a per-project test command setting that the check runs from the copy (a container wrapper script in this repo), or the adapter's `test` verb running in a container. The ros2_colcon adapter says "colcon owns build and test" and refuses a `test` setting, so a command setting is not available for this type today.
- Verify docker access before planning: the user is not in the `docker` group on this machine (the socket is root:docker, `docker info` is permission denied) and podman is absent, so no container can run until the owner adds access or installs rootless podman.
- Split the work into Rolling tier 1, then Jazzy, then the sim smoke tier, and measure the clean build time and full test time first, before setting #694's timeout.
- Keep GitHub CI and `ros-base-docker.yml` untouched (owner's hold). Reuse its package lists and the pinned geodesy workaround as the reference for the closure, but take sources from the manifest.


### Actions
- [ ] #694 as written builds the project with the adapter's `build` and `test` verbs, host-native, in a copy. #457 builds in containers. Which side owns the container call is undecided, so the check could build natively and bypass the containers.
- [ ] Settle with #694 who owns the container call. Options: a per-project test command setting that the check runs from the copy (a container wrapper script in this repo), or the adapter's `test` verb running in a container. The ros2_colcon adapter says "colcon owns build and test" and refuses a `test` setting, so a command setting is not available for this type today.
- [ ] Verify docker access before planning: the user is not in the `docker` group on this machine (the socket is root:docker, `docker info` is permission denied) and podman is absent, so no container can run until the owner adds access or installs rootless podman.
- [ ] Split the work into Rolling tier 1, then Jazzy, then the sim smoke tier, and measure the clean build time and full test time first, before setting #694's timeout.
- [ ] Keep GitHub CI and `ros-base-docker.yml` untouched (owner's hold). Reuse its package lists and the pinned geodesy workaround as the reference for the closure, but take sources from the manifest.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 17:02 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner (runtime: rootless podman, installed 2026-12-04 ("podman installed"); container ownership: a project script that #694's test_suite check calls via a project setting; proposal posted on rolker/agent_workspace#694 with his go-ahead ("go ahead and comment on 694"), issuecomment-7425457632). Standing: CI changes held (ros-base-docker.yml untouched); deadpool not burdened; "start 457 now, don't wait for 35"
**After**: issue-actions
**Decision**: proceed

## Plan Authored
**Status**: complete
**When**: 2026-12-04 17:09 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Plan**: `.agent/work-plans/issue-457/plan.md` at `eb5c2c34`

`nightly/run.sh <distro|all> <tier|all> --out DIR` under rootless podman: the manifest's simulator-role closure resolved and imported per distro into a scratch workspace, build on the pasta network with ccache/apt volumes and explicit podman storage, tests in a `--network none` container with LOCALHOST discovery and a private /dev/shm, a once-rerun flaky classification, junit + summary.json + results.tsv, and a trap plus `podman run --timeout` for cleanup. PR 1 is Part 1 (Rolling tier 1, with unit tests of the logic and a measured cold/warm run); Jazzy and the ben sim smoke (known-failing on ben_project11#35) follow.

## Plan Review
**Status**: complete
**When**: 2026-12-04 17:12 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: needs-work

**Issue**: #457 — Nightly local CI for project11: containerized Rolling and Jazzy builds, all package tests, and a ben sim smoke test
**Plan**: `.agent/work-plans/issue-457/plan.md` at `eb5c2c34`
**Branch**: `feature/issue-457`
**Serves**: Workspace: Path 3, less waiting for the same care ("A project's tests run the same way; project11 is the first"). Project: goals and design document not set (none). Principle: Simulation-First Validation (tier 2). Checked: fits; no project rule broken.

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | Three parts; PR 1 (Rolling tier 1) is about 10 new files under `nightly/`. |
| Issue alignment | Needs work | The review's actions are covered: runtime, ownership, the split, the CI hold. But two things are open. The tier 1 scope ("whole closure" includes the navigation2 tests) is not decided. And the contract with #694 does not hold in three places (findings 1, 5, 6). |
| File targeting | Good | All new files are under `nightly/`, and `ros-base-docker.yml` is untouched. |
| Consequences | Needs work | Nothing corrects #694's proposal, which says "the check's time limit and process cleanup reach the containers"; the plan's own test shows it does not. The skip lists also miss what the host build already excludes (finding 4). |
| Principle alignment | Needs work | "Know whether it works": the kill test does not reproduce #694's real signal sequence (finding 1). "Never an uncounted parallel build": 4 workers × `-j2` is 8 jobs on `--cpus 4` (finding 9). |
| ADR compliance | Good | Workspace ADRs 0003, 0009, 0011 and 0013 are handled as stated. |
| ROS conventions | Needs work | DDS isolation is right between the container and the host, but not between parallel test packages inside the one test container (finding 7). |

### Findings

1. **[Principle alignment, must-fix] Cleanup against #694's real stop sequence.** Measured here with podman 5.7.0, in a scratch store, now removed.
   - `conmon` inherits `TEST_SUITE_RUN_MARK` from the `podman run` that starts it, re-parents to PID 1, and outlives the run. The container's own processes do not carry the mark.
   - When `conmon` is KILLed, the container stays `Up`. Nothing then enforces `--timeout` or `--rm`, because conmon is what enforces both.
   - #694 runs `timeout --foreground -k 10`, which TERMs `run.sh` alone, not its group. bash runs a trap only after the foreground child (`podman run`) returns, so the trap does not fire. KILL follows 10 s later. #694's reaper then KILLs every marked process, conmon included, and the container is left running with no backstop until the next night's sweep.

   Fix:
   - Run every `podman run` as `cmd & wait $!`, so the trap fires on TERM.
   - Start podman under `env -u TEST_SUITE_RUN_MARK`, so the reaper cannot kill conmon and `--timeout` stays the backstop. Say so in the #694 contract.
   - Change step 7's kill test to imitate #694: TERM to the `run.sh` PID only, wait 10 s, KILL it, then KILL every process carrying a test mark. `podman ps` with the run's label must then come back empty, within `--timeout`.
2. **[Issue alignment, must-fix] Dependencies are lost between the two containers.** `rosdep install` runs in the `prepare` container, which has `--rm`. The test container starts again from the image, without those apt packages, so runtime dependencies are missing at test time. Fix: `podman commit` the prepared container to a per-night image that the tests run from, or run rosdep install again in the test container (it has no network) before the network is cut. Separately, `rosdep update` is baked into an image that is reused while the recipe hash is unchanged, so its rosdep database goes stale. Run `rosdep update` nightly in `prepare`.
3. **[File targeting, must-fix] Image tag.** The tag hashes only the Containerfile. The repos-manifest SHA, passed as a build ARG, is not in the hash, so changing it does not rebuild the image. Hash the build args too. Also use the fully qualified `docker.io/library/ros:${ROS_DISTRO}-ros-base`: `/etc/containers` here has no `unqualified-search-registries` and no `ros` short-name alias.
4. **[Consequences, must-fix] Closure versus the host.** The checkout's manifest gives exactly the 18 repositories that `~/project11/rolling` has, and every repository with a `distros` (ported) entry is in the `simulator` role, so nothing the owner has ported is missing. But the host's 122-package build relies on two untracked, hand-made files: `underlay/src/grid_map/grid_map/COLCON_IGNORE` and `grid_map_demos/COLCON_IGNORE` (2026-11-19). Seed `rolling.skip-packages` with those two and their reason. Also compare the container's package list against the host's 122 in PR 1.
5. **[Issue alignment, must-fix] The deadline and output under `env -i`.**
   - #694's sandbox passes only PATH, LANG, HOME, TMPDIR, the XDG dirs and the git config. `BG_DEADLINE` and `BG_OUT` never reach `run.sh`, so "defaults from `BG_DEADLINE`" and the `$BG_OUT/project11-nightly` fallback are dead.
   - Require `--out`, and either require `--deadline` (and put it in the #694 contract) or define a default: no deadline means `--timeout` equals a fixed maximum.
   - Today #694 also reads 124 or 137 as a cut only when its own timer has run out. Any other non-zero exit, including `run.sh`'s own 2 and 124, becomes a "tests failed" finding. List the exit codes #694 must map, and give a precedence for `all all` with mixed results (for example 124 > 2 > 1 > 3 > 0).
6. **[Issue alignment, suggestion] What the sit-rep can read.** #694 builds its finding summary by grepping the log for `===== FAILED: ` and `run_script_tests:`.
   - Either print one `===== FAILED: <distro>/<pkg>/<test>` line per failure, or name `summary.json` as the source in the contract.
   - Give `summary.json` a `schema` version, an overall `status`, and the unh_marine_autonomy sha that was archived, so #694 can match it to the sha it reports.
7. **[ROS conventions, must-fix] DDS inside the test container.** All test packages share one network namespace and one `/dev/shm`, and `--parallel-workers 4` runs packages at once. `--network none` with LOCALHOST discovery is fine for unit and launch tests: no test or sim here needs SUBNET or multicast, and some tests set `OFF` themselves. The risk is cross-talk between packages left in domain 0, such as the navigation2 tests.
   - Do not export `ROS_DOMAIN_ID` in the test container. uma's integration tests choose 51-56 only when it is unset, and marine_web_view and joy_to_helm set their own.
   - Either test with `--parallel-workers 1`, or give each package its own domain. One way is `colcon test --ctest-args` per package; another is a wrapper that sets `ROS_DOMAIN_ID` from a counter.
   - Tier 2 alone in its container needs no fixed domain.
8. **[Issue alignment, must-fix: owner decision] Tier 1 test scope.** `colcon test` over the whole closure runs navigation2's and grid_map's own test suites, and `nav2_system_tests` is built on the host. That is upstream's CI: it is long, partly simulator-based, and likely to bury project11's own results.
   - Recommend building the underlay layer with `-DBUILD_TESTING=OFF` and testing only the core, platforms, sensors, simulation and ui layers.
   - Put this as an open question to the owner before PR 1. As written, the plan follows the issue's "whole closure".
9. **[Principle alignment, suggestion] Job count.** `--parallel-workers N` with `MAKEFLAGS=-j2` gives 2N compile jobs under `--cpus N`. Either use `-j1`, or call the total 2N and document it as the bound.
10. **[Consequences, suggestion] Podman storage.**
   - An explicit `--root` and `--runroot` is supported for rootless overlay. Volumes follow the root, and `~/.config/containers` does not exist here, so there is no storage.conf conflict today.
   - But libpod's `--tmpdir`, which holds the `alive` refresh marker after a reboot and the pause process, defaults to `/run/user/1000/libpod/tmp`. That is shared with the owner's interactive podman. Add `--tmpdir $XDG_RUNTIME_DIR/project11-nightly/tmp` and `--storage-driver overlay` to every call, so neither store skips its post-reboot refresh and a later storage.conf cannot cause a driver mismatch.
   - Under `env -i`, podman still found `/run/user/1000` and the systemd cgroup manager here, and Linger is set. Still, export `XDG_RUNTIME_DIR` explicitly.
   - In PR 1, check `/sys/fs/cgroup/memory.max` inside the container under `env -i`, to confirm the limits apply.
11. **[Flaky rule, suggestion]** The rerun is per package, so it also reruns tests that passed in run 1. Classify only the tests that failed in run 1: pass then pass is flaky, fail then fail is failed. A test that passed in run 1 and failed in run 2 is reported as flaky, not failed. Also take each package's ctest or `colcon test-result` status, so a test that writes no junit (a crash or ctest timeout) still counts.
12. **[Sources, OK]** On Rolling, `git archive HEAD` for uma is right: #694's copy is detached at the default branch's head, so it is the sha #694 reports, and the result is the same as the manifest's `rolling` pin without a race. The README should say that a run by hand from a worktree tests HEAD, not uncommitted changes. Jazzy taking the `jazzy` pin is right.

### Summary

The design is sound and well researched, and the closure matches the host's 18 repositories. The cleanup has a hole: #694's mark reaper kills conmon, and bash defers its trap while `podman run` runs in the foreground. rosdep dependencies are lost between the build and test containers. The `BG_*` contract variables never reach the script. Fix those, settle the tier 1 test scope, and the plan is ready.

### Recommended Actions

- [ ] Background-and-wait for podman calls; podman started without `TEST_SUITE_RUN_MARK`; a kill test that imitates #694's TERM, KILL and reap sequence (finding 1)
- [ ] Carry the rosdep-installed packages into the test container; run `rosdep update` nightly (finding 2)
- [ ] Hash the build args into the image tag; fully qualified base image (finding 3)
- [ ] Seed `rolling.skip-packages` with `grid_map` and `grid_map_demos`; compare against the host's 122 packages (finding 4)
- [ ] Require `--out`; require or default `--deadline`; list the exit codes and their precedence for #694 (finding 5)
- [ ] Don't export `ROS_DOMAIN_ID`; serialize test packages or give each one a domain (finding 7)
- [ ] Ask the owner: underlay tests on or off (finding 8)
- [ ] Add a consequence: correct #694's proposal on how far the check's process cleanup reaches

## Checkpoint
**Status**: complete
**When**: 2026-12-04 17:17 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner (Q1 "project11's layers only": underlay built with BUILD_TESTING=OFF, test core..ui; Q2 flaky-only night "Fail" (keep exit 3 as a failure); Q3 "Nightly, simulator set" for Jazzy; Q4 post a correction on #694). Host: revise per Plan Review 7864eaf6, all must-fix and suggestions
**After**: plan
**Decision**: revise

## Plan Authored
**Status**: complete
**When**: 2026-12-04 17:20 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent a5ac19564f421b951, resume 1 of 3)
**Plan**: `.agent/work-plans/issue-457/plan.md` at `1f653346`

Revision answering Plan Review 7864eaf6 (all must-fixes and suggestions) and Checkpoint ca674053 (underlay BUILD_TESTING=OFF; flaky-only exits 3 and counts as failed; Jazzy nightly on the simulator set). Cleanup: podman started under `env -u TEST_SUITE_RUN_MARK` as `& wait $!`, TERM trap `podman rm -f -t 10` by label then exit 143, `--timeout` backstop, sweep under lock; rosdep'd packages carried to the test container by `podman commit`, `rosdep update` nightly; tests serial with no ROS_DOMAIN_ID exported; `--out` required, `--deadline` defaulted, `--cache-dir` from getent; exit precedence 124 > 2 > 1 > 3 > 0; summary.json schema 1 with per-repo pins/commits and the uma sha. The host's contract answers to #694 are recorded as host decisions for the owner's veto.

## Plan Review
**Status**: complete
**When**: 2026-12-04 17:22 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent ab697499d51eacbfa, resume 1 of 3)
**Verdict**: ready

**Issue**: #457 — Nightly local CI for project11: containerized Rolling and Jazzy builds, all package tests, and a ben sim smoke test
**Plan**: `.agent/work-plans/issue-457/plan.md` at `1f653346`
**Branch**: `feature/issue-457`
**Serves**: Workspace Path 3, less waiting for the same care ("A project's tests run the same way; project11 is the first"). Project goals and design: none set. Principle: Simulation-First Validation (tier 2). Checked: fits.

Round 2. This round reviews the revision only, against Plan Review 7864eaf6, Checkpoint ca674053 and the plan's "Host decisions" section.

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | Unchanged: three PRs, PR 1 about 10 files under `nightly/`. |
| Issue alignment | Good | All must-fixes of 7864eaf6 are addressed. Checkpoint ca674053's answers are applied: Q1, the underlay is built with `BUILD_TESTING=OFF` and tests cover core to ui; Q2, a flaky-only night exits 3, a failure; Q3, Jazzy runs nightly on the simulator set; Q4, the correction is posted on #694. |
| File targeting | Good | `rolling.skip-packages` is seeded with `grid_map` and `grid_map_demos`. `ros-base-docker.yml` is untouched. |
| Consequences | Good | The #694 correction is done (issuecomment-7425767086). #694's exit-code mapping is named as #694's work. |
| Principle alignment | Good | The kill test now copies #694's TERM, KILL and reap sequence. At most N compile jobs (`-j1` with N workers). Tests run serially. |
| ADR compliance | Good | Unchanged. |
| ROS conventions | Good | No `ROS_DOMAIN_ID` is exported, and tests run serially. The host's decision on a domain per package, with uma keeping 51-56, is sound. |

### Verification

1. **Cleanup against #694's stop.** I re-ran the scratch test, because the revision changes what it tests. The store was removed afterwards, and no conmon or catatonit process was left.
   - The test script ran with `TEST_SUITE_RUN_MARK` set and started podman as `env -u TEST_SUITE_RUN_MARK podman ... & wait $!`, with a separate `--root`, `--runroot` and `--tmpdir` and `--storage-driver overlay`.
   - **Under `timeout --foreground -k 60 5`:** the TERM trap ran its label `rm -f -t 10`. The run ended at 5 s with no container left.
   - **KILL first, then the reaper:** no process carried the mark. conmon survived the KILL, and it removed the container when `--timeout` (25 s) expired.
   - The sequence is sound with both today's 10 s grace and the 60 s grace the host asked for.
2. **`podman commit`.** The commit is sound. The prepare container has no `--rm`. rosdep installs into the container layer under `/usr`, which the commit keeps. `/ws`, ccache and the apt directories are mounts, so they stay out of the image, as intended. The test container has to mount `/ws` again from `$CACHE/work/$D`; that is implied, not stated.
3. **The tag.** The hash covers the Containerfile, `ROS_DISTRO` and `RM_SHA`, so a new repos-manifest pin rebuilds the image. `--pull=newer` with a build every night picks up a new base image. The base image is fully qualified.

### Findings (suggestions only)

1. **[Consequences]** Say how `in_container.sh`, the uma archive and the manifest reach the container: a read-only bind mount, I assume. If any of them is copied into the image instead, it must be part of the tag's hash.
2. **[Issue alignment]** The trap removes containers by label. A `podman build` or `podman commit` that is running when TERM arrives is not a labelled container, and with the mark removed the reaper will not stop it. The trap should also TERM the podman child it is waiting on (`$!`) before it runs `rm -f`.
3. **[Issue alignment]** `--timeout` is now the whole time left before `--deadline`, with no margin. If #694 passes `BG_DEADLINE` itself, the containers can outlive the check's own end, which is KEEP (60 s) earlier. The contract should say that `--deadline` is the moment #694 will send TERM, or `run.sh` should subtract a margin. Its own exit 124 should come a margin earlier still.
4. **[Consequences]** The correction on #694 (issuecomment-7425767086) lists codes 0, 1, 2 and 124, with "flaky counts as failed" folded into 1. The plan uses 3. Add 3 when #694's formal contract is written.

### Summary

All must-fixes from 7864eaf6 are resolved, and the owner's answers are applied. The cleanup design held up in a scratch test of #694's real stop sequence, with both grace periods. The commit hand-off and the tag hashing are sound. The four suggestions can be taken during implementation. The plan is ready.

### Recommended Actions

- [ ] State the read-only mounts for the script, the archive and the manifest, or hash anything copied into the image (suggestion 1)
- [ ] TERM the in-flight podman child in the trap (suggestion 2)
- [ ] Fix what `--deadline` means and the margins around it (suggestion 3)
- [ ] Add exit code 3 to #694's contract (suggestion 4)

## Checkpoint
**Status**: complete
**When**: 2026-12-04 17:22 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: Plan Review 98e26f48 ready; implement PR 1 (Part 1, Rolling tier 1) folding in its four suggestions: read-only bind mounts (or tag-hash what is copied); the trap also TERMs the waited podman child; --deadline means the moment #694 sends TERM, with run.sh's own 124 and container --timeout ending a margin before it; exit 3 goes in #694's formal contract (the workspace session already has it by message). Owner: "start 457 now, don't wait for 35" — the build overlaps the ben_project11#35 series; keep -j 4)
**After**: plan
**Decision**: proceed

## Implementation
**Status**: complete
**When**: 2026-12-04 19:53 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Plan**: `.agent/work-plans/issue-457/plan.md` at `1f653346`, with Plan Review 98e26f48's four suggestions (Checkpoint 7337d56a)
**Commits**: `fd6e4dbc`..`9eebc6e1` (8 commits on `feature/issue-457`, not pushed)

PR 1, Part 1 (Rolling tier 1): `nightly/run.sh`, `in_container.sh`, `Containerfile`, `summarize.py`, `rolling.skip-packages`, `rolling.skip-keys`, `COLCON_IGNORE`, `README.md`, and the unit tests `tests/test_summarize.py` (30 pytest cases) and `tests/test_run_sh.sh` (67 checks). All pass. `bash -n` is clean; shellcheck is not installed here. `.github/workflows` is untouched.

### The contract built to (#694's draft, then rolker/agent_workspace PR 708)

- **Call:** `nightly/run.sh all all --out DIR --deadline EPOCH --jobs 4`, with the getent default cache `~/.cache/project11-nightly`. `all all` works now: Jazzy and tier 2 come out as `result: "skipped"`.
- **`--deadline`:** the moment #694 sends TERM. Containers get `--timeout` = deadline − 120 s − now. run.sh exits 124 after its cleanup, before the deadline (measured: 118 s early).
- **Environment:** `env -i`, plus the system PATH, LANG, a sandbox HOME, TMPDIR and XDG_*, and XDG_RUNTIME_DIR. The bus address is always derived as `unix:path=$XDG_RUNTIME_DIR/bus`. Without that socket, run.sh adds `--cgroup-manager=cgroupfs`. An unusable XDG_RUNTIME_DIR or podman exits 4.
- **Stop:** TERM goes to the process group. The trap TERMs the waited podman child, runs `podman rm -f -t 10` by run label, removes the per-run image and exits 143. Every podman call runs as `env -u TEST_SUITE_RUN_MARK podman … & wait`, so the reaper leaves conmon alone and the containers' `--timeout` still holds after a KILL. The 143 summary is not written; #694 does not read one.
- **Exit codes:** 0 pass, 1 fail, 3 flaky only, 2 the branch, 4 the environment or runner, 124 deadline, 143 TERM. Precedence: 124 > 4 > 2 > 1 > 3 > 0.
  - **Exit 4 cases:** lock held, podman or store broken, cache dir, bad arguments, apt or rosdep update, an unreachable git remote, image build.
  - **Exit 2 cases:** manifest resolve, a pin to a missing ref (every remote answers `ls-remote`), an unresolvable rosdep key (`rosdep install --simulate`), colcon build.
- **`summary.json` (schema 1):**
  - `status`, `exit_code`;
  - a one-line top-level `reason` for exit 4, with no distro names. It is written even when run.sh fails before any distro runs.
  - `distros[]` with `name`, `result` (one of `pass|fail|flaky|error|deadline|skipped`), `failed[]`, `flaky[]`, `repos[]` (name, layer, url, pin, commit), `tiers[]` (name, `gating`, `result` as a string), `uma_sha`, `seconds` per stage, `counts`, `excluded_packages`, `excluded_keys`, `image_id`.
- **README:** the timeout floor (more than 2 × grace + 50 s = 170 s). Builds and caches stay under the cache dir, never in the copy.

### Departures from the plan, with reasons

- **`--tmpdir` location.** It is `$XDG_RUNTIME_DIR/project11-nightly/<hash of cache dir>/tmp`, not under the cache dir. On a persistent disk, the `alive` marker would survive a reboot, so podman would skip its post-reboot refresh. That was Plan Review 7864eaf6's finding 10. The `--root` stays under the cache dir.
- **The pause process.** The rootless pause process is the user's, shared by every store (`$XDG_RUNTIME_DIR/libpod/tmp/pause.pid`). run.sh leaves it alone, and the kill test does not count it.
- **The prepare container after a KILL.** It has no `--rm`, because it must survive to be committed. After a KILL with no TERM first, `--timeout` stops it and it stays Exited until the next run's sweep.
- **Suggestion 1 (inputs).** `nightly/` is bind-mounted read-only, and so is `input/`, which holds the `git archive HEAD`, the HEAD manifest and the uma sha. Nothing is copied into the image.
- **Suggestion 2 (in-flight podman child).** The trap TERMs `$!` before the label `rm`. The trap writes to run.sh's own stderr (fd 8), not to the log of the podman call it interrupted.
- **Suggestions 3 and 4.** Done as above: `--deadline` margins, and exit 3 in the contract and README.
- **Stdout cap.** At most 100 FAILED and 100 FLAKY lines are printed, then one "N more" line. summary.json and results.tsv keep everything.

### Defects found and fixed in the script by the real runs

1. `layers.txt` starts with `#` lines, which were read as layers.
2. **ament_xmllint downloads `package_format3.xsd`.** Under `--network none`, 15 package.xml checks failed.
   - The image now carries the schemas.
   - A catalog of their own (`XML_CATALOG_FILES`) maps the URL to them. A package that rosdep installs rewrites `/etc/xml/catalog`, which defeated the first fix.
   - Checked offline in the image. The first nightly will confirm it.
3. The trap's message landed in build.log (see suggestion 2 above).

### Skip lists filled from the first run

`rolling.skip-keys` lists 5 keys, each an exec_depend, found with one `rosdep resolve` pass:
- `ben_gazebo`, `fastrtps`, `rqt_coverage` and `rqt_ping_profile`, all from marine_simulation;
- `slam_toolbox`, from nav2_bringup.

marine_simulation's package.xml exec-depends on packages outside the simulator role, and on `fastrtps`, which has no Rolling key. That is unh_marine_simulation's to fix. It is not filed here.

### Measurements

Measured with the scratch cache on disk, not tmpfs: /tmp is a 31 GB tmpfs, and the store reached 8.5 GB while the ben_project11#35 series was running. One build at a time, `--jobs 4`. Seconds:

| Stage | Cold | Warm |
|---|---|---|
| image | 22 | 18 (rebuilt) |
| rosdep update + sources | 13 | 12 |
| rosdep install | 387 | 291 |
| build underlay | 982 | 121 |
| build project | 829 | 410 |
| commit | 20 | 23 |
| tests run 1 / rerun | 1284 / 68 | 1274 / 69 |
| whole run | 3590 | 2223 |

- **Build.** 122 packages built, the same set as the host. ccache hit 99.95 % warm.
- **Tests: exit 1, both runs.** 8539 pass, 3483 fail, 0 flaky, 627 skipped. Every failure is a linter:
  - cpplint 2937, copyright 172, flake8 136, uncrustify 120, pep257 101, lint_cmake 2;
  - xmllint 15 (network, fixed since);
  - mostly manda_coverage and the marine_nav_* packages.
  - No functional test failed. Nothing was flaky.
- **Slowest packages.** launch_manager_proto (5 min 30 s) and cube_bathymetry (5 min 13 s).
- **`env -i` run.** Inside the container, the cgroup limits applied: memory.max 34359738368, cpu.max 400000 100000, pids.max 8192.

The timed reruns were stopped at the owner's direction ("put the scripts and settings in place now, … let the 21:00 run take care of measuring times"). The one in progress was the `env -i` run with the scratch cache. It doubled as the kill test:
- TERM went to its process group during the underlay build; run.sh was gone in 2 s.
- Afterwards there were no containers, per-run images or conmon in the store.
- The scratch store and cache (8.5 GB) were then removed.

The measured times for `all all` with the default cache are left to tonight's 21:00 run.

### Quick check for tonight

A fresh clone of `feature/issue-457` at `9eebc6e1` was run under `env -i`, with the system PATH, `LANG=C.UTF-8`, a sandbox HOME, TMPDIR and XDG_*, XDG_RUNTIME_DIR, the default cache dir and a 13-minute `--deadline`:
- It got past the lock, the podman store, the image build (22 s), the manifest resolve and vcs import (10 s) and rosdep (393 s), and into colcon build.
- It exited 124 at 662 s.
- Afterwards no container, per-run image, conmon or workspace was left.
- `summary.json`: `schema` 1, `status` deadline; rolling `deadline`; jazzy `skipped`; tier 2 `gating: false`, `skipped`; every result a string.
- Kept in `~/.cache/project11-nightly`: the image `p11-nightly:rolling-d207112aff88`, the base image, and the apt and ccache volumes. The ccache holds only complete underlay objects, so nothing there is partial junk.

Nothing of this work is running.

Results are kept in `/tmp/claude-1000/s/872134685308/scratchpad/i457.pLvn/results/`: the cold, warm and quick summaries, results.tsv, timings, the cgroup reading and the kill-test script.

### For #694 and the owner

- **`test_suite_timeout`.** 3600 s does not fit even a cold Rolling run (3590 s plus margin). Use 7200 s once Jazzy is added: about 1 h warm, up to about 1 h 45 min cold.
- **Lint failures.** Tonight will exit 1 on lint alone (about 3468 lint findings). The owner may want to decide whether linters gate the nightly.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 19:52 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: changes-requested

**Branch**: feature/issue-457 at `7109e99e`
**Base**: origin/rolling
**Depth**: Standard, run at Light-to-Standard per handoff (reason: 2369 added lines, new runner scripts; deadline 21:06; no cross-model or Codex cold read, under time pressure)
**Must-fix**: 2 | **Suggestions**: 3
**Round**: 1 | **Ship**: continue. Round 1 has 2 must-fix; both are contained to summarize.py and in_container.sh.

### Findings
- [ ] (must-fix) Owner decision, "Report, don't gate": linter tests must be reported but must not change the exit code. Today the 3483 ament_lint failures make every night exit 1. Fix: tag linter tests in the container and classify them apart in summarize.py. Report them in summary.json as their own `lint` counts, list and result, and in summary.txt. Exclude them from `test_result()` and from the rerun list (`failing`), so that only functional tests gate. How to tell them apart, most reliable first:
  (1) For CMake packages, use the ctest label `linter`. Every ament_cmake_* linter sets `LABELS "<name>;linter"` (checked: ament_cpplint.cmake:89 on rolling). In test_run, run `ctest --show-only=json-v1 -L linter` in each `build/<pkg>` and write those names to `/out/junit/run<N>/<pkg>/linters.txt`. A junit file is a linter's when its stem before the first `.` is in that list (`cpplint.xunit.xml` gives `cpplint`). A `ctest/<name>` entry is a linter's when `<name>` is in it.
  (2) For ament_python packages, use the pytest marker `linter`, which ament's test templates put on test_flake8, test_pep257, test_copyright and test_xmllint. It is not in pytest.xml, so collect it with `python3 -m pytest --collect-only -q -m linter` in the package source, or match the test file names those templates use as a fallback.
  Do not use bare test-name matching for CMake packages; the labels are exact.
- [ ] (must-fix) The flaky rule loses ctest and colcon pseudo-tests. A `ctest/<name>` (crash or ctest timeout with no junit), `colcon/rc=N` or `colcon/not-run` failure in run 1 that passes cleanly in the rerun is classified as fail, not flaky. The rerun has no such id, and "missing from the rerun" means fail. Reproduced: classify({p:{ctest/t:fail}}, {p:{t/s.c:pass}}) returns fail. These are exactly the integration-test timeouts most likely to be flaky. Fix: in classify, a pseudo-id (`ctest/`, `colcon/`) that is missing from a rerun package which has its own rc entry and no failure of that test is flaky. Add a test case. — `nightly/summarize.py:186-199`
- [ ] (suggestion) On exit 124 the scratch workspace is removed (`podman unshare rm -rf` of a full build tree) before finish_distro and the top summary are written. If that rm eats the 120 s margin, the check's TERM lands first: exit 143 and no summary.json for a run that reached its deadline. Write both summaries before the rm, or defer the rm to the EXIT path. — `nightly/run.sh:393-399`
- [ ] (suggestion) `podman build --pull=newer` has no time bound. A hung base-image pull or apt rebuild runs until the check's TERM (exit 143, no summary) instead of exit 124 or 4. Wrap it in `timeout "$(container_timeout)"`. — `nightly/run.sh:292`
- [ ] (suggestion) The TERM trap's label `rm` does not cover buildah's intermediate build containers from an interrupted `podman build`. They are not shown by `podman ps`. Add `podman rm --all --external` to the start-of-run sweep (under the lock) so that the store does not leak. — `nightly/run.sh:227`

Checked: everything changed is under `nightly/` plus the issue's plan files, and `.github/workflows` is untouched. The lock, cache store, env -i, deadline margins and the TERM trap need no must-fix. The exit-4 reason, schema 1, string results, `skipped` and the precedence 124>4>2>1>3>0 match the contract. Rerun scope is first-run-failing packages only, and it uses ctest LastTestsFailed. Unit tests: 30/30 pytest and 67/67 test_run_sh pass. shellcheck is not installed here.

## Implementation
**Status**: complete
**When**: 2026-12-04 20:02 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent ab39506c1fb6ab336, resume 2 of 3)
**Addresses**: Local Review a18c6f91 (2 must-fix, 3 suggestions, all done)
**Commits**: `004200cf`..`05fc95bc` (6 commits on `feature/issue-457`, not pushed)

- [x] **(must-fix) Linters report, don't gate** (owner). `004200cf`
  - The test step writes each CMake package's ctest tests labelled `linter` to `linters.txt`, using `ctest --test-dir build/<pkg> --show-only=json-v1 -L linter`.
  - pytest results, and packages without that file, fall back to ament's standard linter names (cpplint, uncrustify, flake8, pep257, copyright, xmllint, lint_cmake, …).
  - Linter results are reported in four places:
    - a `lint` block in summary.json (`gating: false`, `result`, `counts`, `packages_failing`, `failed`);
    - `lint-<status>` in results.tsv;
    - one `===== LINT (not gating): … =====` line on stdout;
    - a lint count in summary.txt.
  - They are excluded from the exit code, `failed[]` and the rerun list.
  - The colcon pseudo-test is now `colcon/rc`, so its id is the same across runs.
  - README updated.
- [x] **(must-fix) Pseudo-tests in the flaky rule.** `7a811fc4`
  - A `ctest/…`, `colcon/rc` or `colcon/not-run` failure in run 1 that is missing from the rerun is now flaky when the rerun package has no functional failure. It stays fail when the package has one.
  - Three tests cover it: ctest timeout then a clean rerun (flaky), colcon rc then a clean rerun (flaky), and a crash then a real failure in the rerun (fail).
- [x] **(suggestion) Summaries before the workspace removal.** `01b2a227`
  - finish_distro runs before the `podman unshare rm`.
  - On a deadline exit the workspace is not removed; the next run clears it before it starts.
- [x] **(suggestion) The image build has a time limit.** `68ea87a9`
  - It runs under `timeout --foreground --kill-after=10 <container timeout>`. `--foreground` keeps it in run.sh's process group, so #694's group TERM and KILL still reach it.
  - A build that runs out of time reports 124.
  - A dry-run test checks the bound.
- [x] **(suggestion) Sweep buildah's containers.** `0049453b`
  - The sweep at the start, under the lock, removes `podman ps -a --external` containers too. The store belongs to the script alone.
- `05fc95bc`: summary.txt shows the lint count only when there are linter results, and puts a `; ` before the reason.

### Checks

- **Unit tests:** pytest 37 of 37, test_run_sh.sh 68 of 68. `bash -n` is clean. shellcheck is not installed.
- **`env -i` re-check.** A fresh clone at `0049453b`, run with the system PATH, `LANG=C.UTF-8`, a sandbox HOME, TMPDIR and XDG_*, XDG_RUNTIME_DIR, the default cache dir and a 300 s `--deadline`.
  - It started cleanly: the cached image (1 s), rosdep update and sources (13 s), then rosdep install.
  - It exited 124 at 182 s, 118 s before the deadline.
  - summary.json: schema 1, status `deadline`; rolling `deadline`; jazzy `skipped`.
- **What remains.** No container is left (external ones included), no per-run image and no conmon. The workspace was removed afterwards by hand.
- **Kept in `~/.cache/project11-nightly`:** the image `p11-nightly:rolling-d207112aff88`, the base image, and the ccache, apt-cache and apt-lists volumes.
- Nothing is running.

### Not yet run on real results

The linter split is unit-tested but has not been run on real results. The `ctest -L linter` lists are first produced by tonight's 21:00 run. Expected: the 3468 lint findings of the earlier runs move to `lint`, and Rolling's tier-1 result is pass (no functional test failed in either measured run).

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 20:03 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-457 at `07dbc2b4`
**Base**: origin/rolling
**Depth**: Light, per handoff (reason: round 2, the delta since a18c6f91 only: 004200cf..05fc95bc and entry 07dbc2b4; deadline 21:06)
**Must-fix**: 0 | **Suggestions**: 2
**Round**: 2 | **Ship**: recommended. No must-fix is left; both from a18c6f91 are resolved.

### Findings
- [ ] (suggestion) The pytest fallback matches any dotted part of the test id, so a functional test *function* named exactly `test_flake8`, `test_copyright` or the like in a non-linter module counts as a linter. Checked: `pytest/test.test_parse.test_flake8` returns True. Match the module part of the classname only. Unlikely in practice. — `nightly/summarize.py:75-77`
- [ ] (suggestion) `ctest -L linter` is a regex: a label containing "linter" as a substring would match. ament's label is exactly `linter`, so `-L '^linter$'` is stricter. results.tsv now carries `lint-<status>` values; tell #694 if its night-to-night comparison keys on status strings. — `nightly/in_container.sh:210`, `nightly/summarize.py:411`

Verified:
- **Linters cannot gate.** The exit code comes from functional results only. `failing_packages` uses functional failures only, so a linter alone never causes a rerun. Linter ids from both runs are excluded, including linters re-run inside a package that is rerun for a functional failure. `colcon/` ids are never linters.
- **Pseudo-test rule.** A pseudo-test that is missing from the rerun is flaky only when the rerun package has no functional failure.
- **timeout --foreground.** It keeps timeout in run.sh's process group: without --foreground, timeout makes its own group. So the check's group TERM reaches both timeout and podman build, and the trap's `kill $CHILD` reaches timeout, which forwards TERM. Its 124 at the margin is reported as deadline by stage_failed.
- **Summaries first on deadline.** On 124 both summaries are written before the workspace is removed, and the removal is skipped; the next run removes it.
- **Sweep.** The `--external` sweep runs under the lock, in the script's own store.
- **Tests and scope.** Unit tests pass: 37/37 pytest and 68/68 test_run_sh. Nothing changed outside `nightly/` and the issue's plan files.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 20:02 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: round 2 approved 0 must-fix; publish PR 1 for the owner's merge before the 21:06 timer. Two suggestions deferred to Part 2: Python linter fallback by module name only; ctest -L '^linter$'. results.tsv 'lint-' statuses told to #694)
**After**: publish
**Decision**: publish

## Integrated Review
**Status**: complete
**When**: 2026-12-04 20:03 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Reviews-read**: none

**PR**: #459 at `9852d7a`
**Sources**: 2 (Local Review (Pre-Push) @ `07dbc2b` covers head via bookkeeping, CI rollup)
**Cross-source confirmations**: 0
**CI**: pending

### Findings
- [ ] (suggestion, Local Review (Pre-Push) @ 07dbc2b; deferred to Part 2 by host) Python linter fallback matches any dotted part of the test id, not the module only — `nightly/summarize.py`
- [ ] (suggestion, Local Review (Pre-Push) @ 07dbc2b; deferred to Part 2 by host) use `ctest -L '^linter$'` instead of the substring regex `linter` — `nightly/in_container.sh`

### False positives
- (none) No PR reviews or comments exist; round 1 findings (a18c6f91, 5 of 5) are fixed and round 2 (4afca099) approved with 0 must-fix.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 20:04 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner ("Merge now, defer the 2"); the two suggestions (Python linter fallback by module name; ctest -L '^linter$') deferred to Part 2. CI pending at merge (ci_wait=never)
**After**: findings
**Decision**: merge

## Checkpoint
**Status**: complete
**When**: 2026-12-04 20:09 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner ("Can you work on part 2?"). PR 1 (#459) merged as 4bd6eb0a; the issue stays open for Parts 2 and 3. plan.md unchanged since Plan Review 98e26f48 (plan 1f653346), and Part 2 (Jazzy tier 1) is not yet delivered.
**After**: plan
**Decision**: proceed

## Implementation
**Status**: complete
**When**: 2026-12-04 23:33 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Branch**: feature/issue-457 at `8cfe8bbf`
**Plan**: `.agent/work-plans/issue-457/plan.md` at `1f653346`, Part 2 (Checkpoint f45d33f2)
**Commits**: `1a08f491`..`8cfe8bbf` (5 commits on `feature/issue-457`, not pushed)

Part 2, Jazzy tier 1, plus the two deferred PR 1 review suggestions and one host decision.

- **Jazzy runs.** `run.sh` now supports `rolling jazzy`; `all` runs Jazzy instead of reporting it `skipped`. Tier 2 stays `skipped` (Part 3). `75bd94e9`
  - Jazzy builds the simulator set from the manifest's `jazzy` pins: 16 repositories in underlay, core, platforms, sensors, simulation and ui (no site layer). navigation2 and grid_map come from apt, so there is no Jazzy `skip-packages` file.
  - `nightly/jazzy.skip-keys`: `ben_gazebo`, `rqt_coverage`, `rqt_ping_profile`, all marine_simulation exec_depends outside the simulator role (gazebo and ui groups). Unlike Rolling, `fastrtps` resolves on Jazzy and `slam_toolbox` comes with apt's nav2_bringup. Found one at a time: rosdep names only the first unresolvable key per package.
- **(suggestion, PR 1 review) pytest linters by module only.** `is_linter` drops the test name (after cutting its `[params]`) and matches only the module path, so a functional `test_flake8` function in `test_parse.py` gates. 9 new cases. `1a08f491`
- **(suggestion, PR 1 review) `ctest -L '^linter$'`.** Anchored; a run_sh test checks it. `5f179a69`
- **(host decision, 2026-12-04 evening) lint list capped.** The `lint` block lists at most 50 entries in `failed` and adds `failed_truncated`; counts and `packages_failing` stay whole, results.tsv keeps every finding. The stdout LINT line now gives the total and points to results.tsv. Jazzy's summary.json is 11 KB with 3548 lint findings. `e6a25db9`
- **Defect found by the measured run: Jazzy's `uma_sha`.** It was the worktree's HEAD, but Jazzy tests the `jazzy` pin. summarize.py now takes the unh_marine_autonomy commit from `repos.json` (Rolling's entry there is the archived HEAD anyway); on a non-Rolling distro that fails before the sources it is `null`. Re-checked on the real warm output: `d62c4bbe`. 2 new tests. `8cfe8bbf`
- **README:** the distro table, the Jazzy pin, the linter rules, the cap, `uma_sha`, and the Jazzy times.

### Checks

pytest 50 of 50, `test_run_sh.sh` 101 of 101 (the dry run now expects 4 containers for `all all`, Jazzy's image, tag, volumes and committed image).

### Measured, Jazzy tier 1, `--jobs 4`

Both runs started only after tonight's nightly ended (22:18; watched with `pgrep -f 'nightly/run[.]sh'`), in my own cache `~/.cache/p11-457-meas`, one after the other. Seconds:

| Stage | Cold | Warm |
|---|---|---|
| image | 23 | 0 |
| rosdep update + sources | 15 | 13 |
| rosdep install | 299 | 249 |
| build underlay | 40 | 14 |
| build project | 873 | 452 |
| commit | 14 | 13 |
| tests run 1 (55 packages; no rerun) | 1135 | 1136 |
| whole run | 2405 | 1883 |

- 63 packages built. Both exit 0: 7175 pass, 0 fail, 0 flaky, 72 skipped. Lint, not gating: 3548 findings in 10 packages (manda_coverage, eight marine_nav_*, portsmouth_nh_gazebo). ccache hit 91 % warm.
- The cold run's summary was written by summarize.py at `e6a25db9` (the cap) while its archive was `75bd94e9`; the scripts are mounted live. Nothing else differs.
- **`all all` estimate:** about 1 h 25 min warm (tonight's Rolling 54 min + Jazzy 31 min), up to about 1 h 40 min cold. It fits 7200 s, with little margin on a cold night.

A discovery run before 20:55 (its own cache, deadline 20:52) found the skip keys and built all 63 packages; the deadline cut its tests at 45 of 55 packages (exit 124, as designed, no containers left).

### Cleanup

Both scratch stores (`~/.cache/p11-457-disc`, `~/.cache/p11-457-meas`) and their runtime dirs are removed. `~/.cache/project11-nightly` was never touched. Nothing of this work is running. Kept: the cold and warm summaries, timings, results.tsv and logs in `/tmp/claude-1000/s/872134685308/scratchpad/p2.gSqH/results/`.

### For the owner

- **Time limit.** `all all` cold is close to 100 min of the 120 min limit. If Part 3's sim smoke test adds much, the 7200 s limit will need raising, or Jazzy's tests a domain per package.
- **Lint on Jazzy** is about the same as on Rolling (3548 vs 3468), in the same packages.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 23:37 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: changes-requested

**Branch**: feature/issue-457 at `6ba86b8c`
**Base**: origin/rolling
**Depth**: Standard (reason: 8 files, +208/-26, runner logic for two distros; Part 2 commits 1a08f491..8cfe8bbf plus 6ba86b8c)
**Must-fix**: 1 | **Suggestions**: 4
**Round**: 1 | **Ship**: continue — round 1: 1 must-fix; first round always re-reviews after fixes

Checked: pytest 50/50, test_run_sh.sh 101/101 (dry run; no build run). Cross-model: codex complete. Claude adversarial complete. Fine: the 50 cap and `failed_truncated` (counts and `packages_failing` stay whole, no off-by-one); `-L '^linter$'`; the shared deadline (Jazzy gets 124 "before this distro started"); no Rolling-only input in Jazzy (uma.tar extracted only on Rolling, `uma_sha` from the jazzy pin's commit); `jazzy.skip-keys` is justified (three marine_simulation exec_depends in the gazebo and ui groups, outside the simulator role; fastrtps and slam_toolbox resolve on Jazzy).

### Findings
- [ ] (must-fix) Both distros name the prepare container `p11n-$RUN_ID-prepare`, created without `--rm` and removed only after a successful commit. When Rolling's prepare or commit fails (a build failure, exit 2), the exited container stays, Jazzy's `podman run --name` fails with "name in use" (125), and Jazzy is reported as error 4 without building. The overall code becomes 4 instead of 2. Put `$d` in the container names (prepare and test), or `pod_fg rm -f` the prepare container on every return path. Codex and Claude adversarial found it independently. — `nightly/run.sh:339,346,351,352`
- [ ] (suggestion) A collection error in a linter module (junit `classname=""`, `name="test.test_flake8"`) is no longer counted as a linter, so it now gates. Before this change it was lint. Keep the last component when the testcase has no classname, or decide that gating it is intended and test it. — `nightly/summarize.py:84-85`
- [ ] (suggestion) Any component of the module path still matches, so a functional test under a directory named `test_flake8/` (`pytest/test_flake8.test_parse.test_x`) counts as lint. Match the module's own name (the last lowercase component) only. Unlikely in practice. — `nightly/summarize.py:85`
- [ ] (suggestion) `$OUT/<distro>` is never cleared. With a reused `--out`, a distro that fails before its sources picks up the old `repos.json` (a stale Jazzy `uma_sha`) and the old `reason.txt`. Clear the distro's output directory at the start of `run_tier1`. — `nightly/run.sh:284-289`, `nightly/summarize.py:378-386`
- [ ] (suggestion) No test of `top` with two real distros, for example Rolling 1 and Jazzy 4: the exit code is 4, both entries are kept in `distros[]`, and the top-level `reason` is Jazzy's but does not name the distro. — `nightly/tests/test_summarize.py:241`

## Implementation
**Status**: complete
**When**: 2026-12-04 23:41 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Branch**: feature/issue-457 at `f4bcff07`
**Dispatch**: resumed (agent a71c2ba7989ba5e2d, resume 1 of 3)
**Addresses**: Local Review 0bbf6f00 (1 must-fix, 4 suggestions, all done)
**Commits**: `7381a575`..`f4bcff07` (6 commits on `feature/issue-457`, not pushed)

- [x] **(must-fix) Prepare container left after a failed distro.** `7381a575`
  - The prepare and test containers are named `p11n-<run>-<distro>-prepare` and `-test`; the committed image already carried the distro.
  - After each distro, whatever the outcome, run.sh removes its prepare container (`rm -f -t 10`) and its per-run image.
  - New fake-podman test: the fake keeps a name until `rm` and refuses one in use (125, as podman does). Rolling's prepare fails with 2. Checked: exit 2 (not 4), Jazzy's prepare and tests ran, no "in use", Rolling's prepare removed, Rolling reported as error 2 and Jazzy not as an error.
- [x] **(suggestion) pytest collection error in a linter module stays lint.** `0a29b910` read_junit now records each test's module: the classname's, or for a testcase with no classname, its name's (pytest names a collection error by the module's dotted path). Two tests: `test.test_flake8` collection error is lint (exit 0); `test.test_parse` collection error gates (exit 1).
- [x] **(suggestion) Module's own name only.** `504cd10d` The module is the last non-capitalized component (classes dropped), so `test_flake8/` as a directory no longer matches. Two more parametrized cases.
- [x] **(suggestion) Stale files in a reused `--out`.** `7ef4396f` run_tier1 clears `$OUT/<distro>` before the distro starts, with a `podman unshare` fallback. The fake-podman test seeds a stale Jazzy `repos.json` and a stale Rolling `reason.txt`. It fails with the clearing disabled (checked) and passes with it.
- [x] **(suggestion) `top` with two real distros.** `fe3ea839` Four pairs: Rolling 1 + Jazzy 4 → 4; Rolling 2 + Jazzy 0 → 2; 0 + 3 → 3; 124 + 1 → 124. Each checks both entries in order, the top-level reason (exit 4 only: Jazzy's, without the distro name) and summary.txt.
- README: the linter rule and the cleared `<distro>/` directory. `f4bcff07`

### Checks

pytest 58 of 58, `test_run_sh.sh` 109 of 109, `bash -n` clean. No build and no real run: the fake-podman tests cover the changed paths. Nothing is running, and `~/.cache/project11-nightly` was not touched.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 23:43 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-457 at `88ce678f`
**Base**: origin/rolling
**Depth**: Light (reason: per handoff; round 2 fix check of 7381a575..f4bcff07 plus 88ce678f against 0bbf6f00's findings, no cold read)
**Must-fix**: 0 | **Suggestions**: 0
**Round**: 2 | **Ship**: recommended — no must-fix findings; remaining suggestions can be applied or tracked

Checked: pytest 58/58, test_run_sh.sh 109/109 (dry run plus a fake podman; no build run). All five findings of 0bbf6f00 are fixed. The container names carry the distro, and the prepare container is removed after each distro (`7381a575`); the new fake-podman test shows that a failed Rolling prepare exits 2 while Jazzy still runs. The module's own name decides now, so classes and directories on the path are dropped (`504cd10d`). A collection error is judged by its name (`0a29b910`). `$OUT/<distro>` is cleared (`7ef4396f`). `top` is tested with two distros (`fe3ea839`). No regressions: the sweeps, the TERM trap and cleanup_run select by label, which the prepare container (`common`) and the committed run image (`LABEL $RUN_LABEL`) both carry, and the `--timeout` backstop is unchanged. The cleanup after each distro removes only `p11-nightly-run:$d-$RUN_ID`, never the other distro's image or the base `p11-nightly:$d-<hash>`. The clearing is `rm -rf -- "$OUT/$d"`: `$OUT` is absolute and `$d` comes from KNOWN_DISTROS, so nothing outside `--out/<distro>` and not the top-level summary.json can be removed.

### Findings
- [ ] No issues found. LGTM.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 23:42 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: Part 2 round 2 approved 0/0; publish for the owner's merge)
**After**: publish
**Decision**: publish

## Integrated Review
**Status**: complete
**When**: 2026-12-04 23:43 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Reviews-read**: none

**PR**: #460 at `11fdb1d`
**Sources**: 2 (Local Review (Pre-Push) 0bbf6f00 round 1 at `6ba86b8`, all 5 findings fixed; Local Review 6df86a44 round 2, approved, 0 findings; CI rollup; Codex cold read ran in round 1)
**Cross-source confirmations**: 0
**CI**: pending

### Findings

### False positives

## Checkpoint
**Status**: complete
**When**: 2026-12-05 04:04 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner ("Merge now (Recommended)"); CI pending at merge (ci_wait=never)
**After**: merge
**Decision**: merge
