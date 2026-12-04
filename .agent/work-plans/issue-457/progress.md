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
