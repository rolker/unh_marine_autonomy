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
