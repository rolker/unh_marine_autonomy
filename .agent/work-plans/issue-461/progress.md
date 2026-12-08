---
issue: 461
---

# Issue #461 — operator_ui_launch: closing CAMP ends the launch by default (argument to keep respawn)

## Issue Review
**Status**: complete
**When**: 2026-12-08 12:00 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)

**Issue**: #461

### Scope Assessment

**Well-scoped?** Yes. One launch file, one argument, one test.
**Right repo?** Yes. The file is in unh_marine_autonomy. Declaring the argument in `sim_operator_launch.py` is correctly left as a separate change in unh_marine_simulation.
**Serves**: none (the project has no goals or design document that the issue names). The owner's request is the driver.
**Design picture?** No change. This is launch behaviour only.
**Dependencies**: none identified.

### Principle Alignment

| Principle | Status | Notes |
|---|---|---|
| Only what's needed | OK | One argument covering the two behaviours the owner named. |
| Test what you change | Watch | A test is "if practical". It is practical: the generated launch description can be inspected without launching CAMP. |
| Capture decisions | Watch | The default flip changes behaviour for every includer of this file. The issue says so. |

### ADR Applicability

| ADR | Triggered | Notes |
|---|---|---|
| ADR-0013 (progress timeline) | Yes | This review is recorded as an entry. |
| Others | No | |

### Consequences

- Other launch files or scripts that include `operator_ui_launch.py` (field and demo launches, in other repos) get the new default. The issue notes this but does not list them. A grep in this repo finds no includer.

### Recommendations

- State in the plan how one `camp_node` gets both behaviours. `Node(respawn=...)` takes a substitution only in newer launch_ros, and `on_exit` takes an action list, not a condition. Check that the ROS distro in use (Rolling and Jazzy) accepts `respawn=LaunchConfiguration(...)`. Otherwise use two CAMP nodes with `IfCondition` / `UnlessCondition` on the argument, or an `OnProcessExit` handler with a condition.
- Say that `camp_ends_launch` must be parsed as a boolean, so that values such as `False` and `1` behave the same as `false` and `true`. Decide what happens on an invalid value.
- Make the acceptance test check the generated launch description for both settings (respawn set versus a Shutdown on exit). Do not start CAMP.
- List the other includers of `operator_ui_launch.py` across the workspace (grep the sim and the field launches) before the default flips, and name them in the PR.
- Decide whether a CAMP exit that is itself caused by the launch shutting down (Ctrl-C) can trigger a second Shutdown. It is harmless, but confirm it.

### Actions
- [ ] State in the plan how one `camp_node` gets both behaviours. `Node(respawn=...)` takes a substitution only in newer launch_ros, and `on_exit` takes an action list, not a condition. Check that the ROS distro in use (Rolling and Jazzy) accepts `respawn=LaunchConfiguration(...)`. Otherwise use two CAMP nodes with `IfCondition` / `UnlessCondition` on the argument, or an `OnProcessExit` handler with a condition.
- [ ] Say that `camp_ends_launch` must be parsed as a boolean, so that values such as `False` and `1` behave the same as `false` and `true`. Decide what happens on an invalid value.
- [ ] Make the acceptance test check the generated launch description for both settings (respawn set versus a Shutdown on exit). Do not start CAMP.
- [ ] List the other includers of `operator_ui_launch.py` across the workspace (grep the sim and the field launches) before the default flips, and name them in the PR.
- [ ] Decide whether a CAMP exit that is itself caused by the launch shutting down (Ctrl-C) can trigger a second Shutdown. It is harmless, but confirm it.

## Checkpoint
**Status**: complete
**When**: 2026-12-08 08:24 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner
**After**: issue-actions
**Decision**: proceed

Owner: "If being able to switch is not trivial, then just close the launch on exit. It's not worth overcomplicating this." The plan keeps the camp_ends_launch argument only if switching is trivial (a small, readable change, e.g. two Node actions under IfCondition/UnlessCondition); otherwise it drops the argument and simply makes CAMP not respawn and end the launch on exit. The review's 5 points are for the plan, scaled to that choice.

## Plan Authored
**Status**: complete
**When**: 2026-12-08 12:30 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)

**Issue**: #461

### Choice: drop `camp_ends_launch`; CAMP does not respawn and ends the launch on exit

Switching is not trivial. On Rolling, `respawn` accepts a substitution (`execute_local.py`: `respawn: Union[bool, SomeSubstitutionsType]`), but ending the launch is `on_exit=[Shutdown()]`, an action list that cannot be conditional. A switch therefore needs two near-identical `camp` Node actions under `IfCondition` / `UnlessCondition`, about 15 duplicated lines. Per the owner's checkpoint ("not worth overcomplicating this"), the argument is dropped.

### Change
In `marine_autonomy/launch/operator_ui_launch.py`, on `camp_node`: remove `respawn=True` and `respawn_delay=5`, add `on_exit=[Shutdown(reason='CAMP exited')]` (import `Shutdown` from `launch.actions`). The rqt node keeps its respawn. `camp2_node` is left alone (it never respawned, and a second window closing should not end the launch). Add a one-line comment on why CAMP ends the launch.

### Review points, as far as they apply
1. Respawn substitution: checked, Rolling accepts it, but it does not help because on_exit cannot be conditional. Two nodes is the only switch, hence dropped. (Jazzy not checked; not needed for this choice.)
2. Boolean parsing / invalid value: not applicable, no argument.
3. Test: see below.
4. Includers found by grep of ~/project11/rolling: `simulation/src/unh_marine_simulation/marine_simulation/launch/sim_operator_launch.py` and `vrx_project11/launch/operator_launch.py` (the install copy is a build artifact). None in this repo. Both get the new behaviour with no change needed; name them in the PR.
5. Ctrl-C double Shutdown: `OnProcessExit`-style `on_exit` handlers run when CAMP exits while the launch is already shutting down; a Shutdown while already shutting down is ignored by the launch service. Harmless; confirm by reading `launch/actions/shutdown_action.py` during implementation, no test needed.

### Files to change
- `marine_autonomy/launch/operator_ui_launch.py`
- new `marine_autonomy/test/test_operator_ui_launch.py` (pytest; check `marine_autonomy/CMakeLists.txt` / `package.xml` register Python tests, add if not)

### Test approach
Call `generate_launch_description()` and find the `Node` with `name='camp'`. Assert it is not respawning (the `respawn` property is false) and that `on_exit` contains a `Shutdown` action. Assert the `rqt` node still respawns. Do not start CAMP or the launch service.
