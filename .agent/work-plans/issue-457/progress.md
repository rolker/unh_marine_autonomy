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
