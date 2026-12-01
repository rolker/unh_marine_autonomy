# Plan: Field import: unh_marine_autonomy (2026-10-21), joy_to_helm axes, slow mode and button parameters

## Issue

https://github.com/rolker/unh_marine_autonomy/issues/439

## Context

One field commit, `8c7d5f38` (parent `d9122f8f`, +837/-94, three files in `joy_to_helm`: `joy_to_helm.py`, `README.md`, `test/test_joy_to_helm.py`), is on the field git server's `jazzy` and not on GitHub. It adds `throttle_axes` / `rudder_axes` / `slow_mode_axes` (largest magnitude wins; a slow-mode axis below zero lifts the limit), `slow_mode_factor` / `full_mode_factor` (replacing 0.35 / 1.0), every button as a parameter (-1 disables, including buttons 9 and 10), and a set-parameters callback. Owner's decisions (2026-11-30, Checkpoint after the Issue Review): proceed; add one real-node test; defer the cleanup defect to a follow-up issue. The Issue Review found the merge conflict-free and 77 tests passing on Rolling.

## Approach

1. **Merge the field commit, keeping its hash.** In the package worktree: fetch `refs/remotes/gitcloud/jazzy` of the scratch bare clone (`.../scratchpad/import/unh_marine_autonomy.git`) into a temporary ref (that clone does not serve raw hashes), `git merge --no-ff 8c7d5f38` (message names the issue and `Part of #439`), delete the temporary ref. No remote is added. The merge keeps `ddf33cd9` (setup.py `extras_require`).
2. **Whole-diff review (done in `review-code`, listed here so it is not skipped).** Read the full diff, not the commit message. Points: a disabled throttle or rudder axis publishes 0.0 for that function on every joy message (`functionValue`); a disabled slow-mode axis (-1 and empty list) means `full_mode_factor` always; a listed slow-mode axis is lifted by any value below zero (a trigger resting at 0 stays slow, the safe direction); rudder negation applies to whichever axis wins; `validateParameter` rejections (index < -1, negative list entries, factors outside [0, 1], types) reject the whole request; the empty-list handling (`dynamic_typing`, bool/byte array from `ros2 param set ... "[]"`). README (65 lines): check each table row, default, the "-1 disables" claims and the three `ros2 param set` / `ros2 run` examples against the code; the "demo configuration" example disables all five mode buttons (the pad then cannot request manual/standby/autonomous).
3. **Follow-up commit: one real-node test**, `joy_to_helm/test/test_joy_to_helm_real_node.py`, run under the package's existing pytest setup (`ament_add_pytest`-style via `setup.py`/colcon; `test_depend python3-pytest` is already declared). Design below.
4. **Local verification (Rolling).** `source ../../../env.sh` (from the package worktree: `/opt/ros/rolling`, underlay, and `~/project11/rolling/core/install`, which provides `marine_interfaces`; use that, not `/home/roland/p11-rolling-test`). Put the worktree's `joy_to_helm` package dir first on `PYTHONPATH` (the core install also holds a `joy_to_helm`, which must not shadow it), then `python3 -m pytest joy_to_helm/test` (expect 77 + 1 passed, plus the existing `test_placeholder`, copyright/flake8/pep257 files) and `ament_flake8` / `ament_pep257` on the package (pep257 D213 is ignored by the package's own `test_pep257.py`). A revert check: break one default in a scratch copy and see the new test fail.
5. **Publish** (host): one pull request to `jazzy`, body starting `Part of #439` (not `Closes`: the `rolling` step remains), the carried hashes (`8c7d5f38`, the merge commit, the test commit, plan commits), a level-2 `## Decision summary` heading. Records ride in the pull request. Merge with a merge commit (`merge_pr.sh` default).
3a. **Review-driven edits (added after the plan, from the pre-push and integrated reviews; each its own commit).** In `joy_to_helm.py`: start-up values are validated at activate by the set-parameters rules, every invalid one is logged, then activate fails (the node stays inactive); the five button values are applied at configure (an invalid one is disabled, -1), since the pad's mode buttons act on an inactive node; a thrust axis of -1 gives zero thrust; `ros2 param delete` of the node's parameters is refused; a non-finite axis value is skipped (`pick_axis`; a NaN or -inf slow-mode sample counts as not pulled); disallowing differential drive while selected returns the drive mode to helm. README corrected to match (short `Joy` arrays, atomic vs one-at-a-time sets, live-change ordering, factor typing, wrongly typed start-up values, inactive-node buttons). Tests: unit tests for each, and the real-node file grew from one test to several (defaults, good and bad start-up files, inactive-node buttons, delete refusal, differential reset). Defaults and behaviour with no parameter changed are unchanged.
6. **Later step, own owner checkpoint, not in this pull request: bring it to `rolling`.** `joy_to_helm.py` is unchanged on `rolling` since the fork, so it applies verbatim: branch from `rolling`, `git cherry-pick -x 8c7d5f38 <test commit>` (the field commit by hash is reachable once merged to `jazzy`), second pull request to `rolling` saying `Part of #439` (and `Closes` only there once the owner agrees), CI as the check.

## The real-node test

- **Shape**: one test function, one `JoyToHelm` built for real (no `patch` of `Node.__init__`, no `MagicMock` parameters), driven with `trigger_configure()` then `trigger_activate()` and both asserted `SUCCESS`. (Prototyped against the field file on Rolling in a scratch directory: both transitions succeed and the parameters log as declared.)
- **Asserts**: (a) for every name in the field file's parameter tuples, `node.get_parameter(name).value` (the real declared value) equals the attribute `on_activate` applied (lists compared as `list(...)`, so the dynamically typed empty lists are covered); (b) both equal a literal table of the old fixed behaviour (axes 1/2/3, thrust axes 1/4, buttons 0/2/1/9/10, factors 0.35 / 1.0, empty lists, `allow_differential_drive` False), written in the test and not imported from the module, so a drifting default fails; (c) behaviour: in `manual` state, a `Joy` with the trigger released gives throttle `axes[1] * 0.35` and rudder `-axes[3]`, and with `axes[2] < 0` gives full throttle (the old fixed behaviour), captured by wrapping the real lifecycle publisher's `publish` and calling `joystickCallback`, so no second node, executor or discovery is needed.
- **Fixture**: function-scoped; `rclpy.init()`, node, `yield`, `destroy_node()`, `rclpy.shutdown()` in `finally`, as `marine_web_view`'s tests do with `rclpy.init`/`shutdown`.
- **No collision with other tests**: the node name is unique (`joy_to_helm_real_node_test`); `monkeypatch.setenv` in the fixture sets `ROS_DOMAIN_ID=102` (101 is `marine_web_view`'s; nothing else in the repository sets one) and `ROS_AUTOMATIC_DISCOVERY_RANGE=OFF` before `rclpy.init()`, restored when the test ends. This differs from `marine_web_view`, which writes `os.environ` at module import with no restore (the hidden session-wide coupling flagged in the #351 review); the fixture form is kept so the existing mocked tests and ament lint tests in the same pytest process see no change. colcon runs one pytest per package, so nothing else in `joy_to_helm` runs concurrently. Works on Jazzy and Rolling alike (only `rclpy`, `rclpy.lifecycle`, `sensor_msgs`).
- **Not tested here** (deferred with the follow-up): configure after cleanup; `ros2 param set` through a client.

## Files to Change

| File | Change |
|------|--------|
| `joy_to_helm/joy_to_helm/joy_to_helm.py`, `joy_to_helm/README.md`, `joy_to_helm/test/test_joy_to_helm.py` | Arrive by the merge of `8c7d5f38`, then the review-driven edits of step 3a |
| `joy_to_helm/test/test_joy_to_helm_real_node.py` | New: the real-node test (follow-up commit), extended by step 3a to several real-node cases |

## Prior Art

Looked at: the package's own tests (all mock `declare_parameter`/`get_parameters`/`add_on_set_parameters_callback`, `_activate_node` sets attributes by hand); `marine_web_view/test/test_ais_renderer.py` and two siblings (real `rclpy.init`/`shutdown`, `ROS_DOMAIN_ID=101`, discovery OFF at import); `command_bridge` tests (mocked `Node.__init__`). Taken: init/shutdown and the domain plus discovery-off treatment. Rejected: setting `os.environ` at import (see above); a launch_testing test with a `Joy` publisher and subscriber (heavier, discovery-dependent, and the owner asked for one test).

Launch and parameter files in the project that touch the new parameters (read-only search of this repository and `~/project11/rolling/*/src/*`): none sets any of the new parameters. `joy_to_helm/launch/joy_to_helm_launch.py` (also included by `marine_autonomy/launch/operator_core_launch.py` and by `unh_marine_simulation`'s `demo_boats_launch.py`) starts `joy_to_helm` as a `LifecycleNode` with `respawn=True`, no parameters, then CONFIGURE and ACTIVATE. `unh_marine_simulation/marine_simulation/config/demo_params.yaml` (`/**/joy_to_helm`) pins `throttle_axis: 1`, `slow_mode_axis: 2`, `rudder_axis: 3` and buttons 0/1/2, i.e. the defaults, so the simulator demo keeps the old behaviour (35 % throttle unless the left trigger is below zero; its README and comments say the same) and buttons 9/10 stay as before. The "demo configuration" of the field commit (both sticks, `slow_mode_axis:=-1`, all mode buttons -1) exists only as the README's `ros2 run` example and the commit message, in no launch or YAML file. `remote_operator.launch` (ROS 1 syntax, `joy_to_helm.py`) is stale and unaffected.

## Serves

None written down for this project (the Issue Review found no goals or design document); operationally, keeping the operator's pad bridge on the vessel command path usable and its field changes reviewed and on GitHub.

## Design Picture

No change to the design picture; the project keeps no design document touched here. Topics, lifecycle and package layout are unchanged.

## Principles Self-Check

| Principle | Consideration |
|---|---|
| Test what you change | The real-node test closes the gap that every existing test mocks parameter declaration; the revert check shows it can fail. |
| Only what's needed | No edits to the field code; cleanup defect deferred by the owner's choice. |
| A change includes its consequences | Docs arrive with the commit (README); the `rolling` port is a named later step. |

## ADR Compliance

| ADR | Triggered | How addressed |
|---|---|---|
| ADR-0013 (progress timeline) | Yes | Plan Authored entry here; reviews and checkpoints ride in the pull request. |
| Others | No | No workspace infrastructure touched. |

## Consequences

| If we change... | Also update... | Included in plan? |
|---|---|---|
| `joy_to_helm` parameters | Package README | Yes (arrives with the commit) |
| `jazzy` only | `rolling` copy | No, later step 6 with its own checkpoint |
| Defaults | `unh_marine_simulation` `demo_params.yaml` | No change needed: it pins the old values, equal to the defaults |

## CI (pull request to `jazzy`)

`.github/workflows/ros-base-docker.yml` (`docker-ros-core`) runs on `pull_request` to `jazzy` or `rolling`. For a pull request to `jazzy` only the job `build-and-test (jazzy)` runs (the rolling job is skipped by `github.base_ref != 'jazzy'`): `ros:jazzy-ros-core`, vcs-imports `underlay.repos` and `core.repos`, rosdep, `colcon build --packages-up-to` the list including `joy_to_helm`, then `colcon test --packages-select` the list including `joy_to_helm` (its pytest, flake8, pep257, copyright; the new test runs there). Time: about 5 to 12 minutes (recent `jazzy` push runs 5 to 11 min; pull request runs on `rolling`-targeted branches 7 to 18 min with both jobs). Known flake: the Rolling job's `mission_manager` launch test `test_test_mission_command_flow.py` failed once on 2026-11-30 and passed on a re-run; it does not run on a pull request to `jazzy`, but would on the later `rolling` pull request, where a failure of that test alone is a re-run, not a regression.

## Deferred follow-up issue (draft for owner approval; not opened)

**Title**: joy_to_helm: configure after cleanup fails (parameters re-declared; set-parameters callback never removed)

**Body**: `joy_to_helm.on_configure` declares every parameter and adds the set-parameters callback, but `on_cleanup` neither undeclares the parameters nor removes the callback. On Rolling, a configure after a cleanup returns ERROR with `ParameterAlreadyDeclaredException`, so a node that is cleaned up cannot be configured again; the old code (declaring in `on_configure`) did the same, so this is not new with the field commit (`8c7d5f38`, #439), which only adds the callback to what is leaked. Observed during the #439 issue review on Rolling with a real lifecycle node (configure, activate, set parameters worked; configure after cleanup did not). The launch file's `respawn=True` restarts the whole process, so the demo and boat bring-up do not hit it. Fix both together: `remove_on_set_parameters_callback` and `undeclare_parameter` for each declared name in `on_cleanup` (or declare once in `__init__`), with a real-node test that runs configure, activate, deactivate, cleanup, configure, activate and checks the parameters again. Not fixing only the callback: it would leave the node unable to reconfigure.

## Open Questions

- None blocking. Owner approval of the follow-up issue text above, and a checkpoint before the `rolling` pull request (step 6).

## Estimated Scope

Single pull request to `jazzy` (merge commit, one test commit, plan/progress commits); a second small pull request to `rolling` later.
