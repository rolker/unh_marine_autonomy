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

## Plan Review
**Status**: complete
**When**: 2026-12-08 08:26 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: needs-work

**Issue**: #461 — operator_ui_launch: closing CAMP ends the launch by default (argument to keep respawn)
**Plan**: `.agent/work-plans/issue-461/progress.md` (`## Plan Authored`) at `b0be10f0`
**Branch**: `feature/issue-461`

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | One launch file, one new test and its CMake line. |
| Issue alignment | Concern | The plan drops the argument because "on_exit ... cannot be conditional". That is wrong, and a switch is trivial (finding 1). The owner should choose with the correct facts. |
| File targeting | Needs work | `marine_autonomy/CMakeLists.txt` must be changed: add an `ament_add_pytest_test` line. It is listed only as "check". A `launch`/`launch_ros` test_depend is missing from `package.xml` (finding 3). |
| Consequences | Good | The includers are named (sim_operator_launch.py, vrx_project11 operator_launch.py). Neither needs a change. |
| Principle alignment | Good | The plan has a test that fails without the fix. Serves: none, because the project keeps no goals or design document. The design picture does not change. |
| ADR compliance | Good | ADR-0013 only. |
| ROS conventions | Needs work | The test reads Node attributes that are not public (finding 2). |

### Findings

1. **[Issue alignment]**: A switch is trivial. Every launch `Action` takes `condition=`, and that includes `Shutdown` (`Shutdown(**kwargs)` → `EmitEvent` → `Action.__init__(condition=...)`). The condition is evaluated when the action is visited, which is at CAMP's exit inside the OnProcessExit handler (`launch/action.py` `visit`). One Node can therefore do both:
   `respawn=NotSubstitution(camp_ends_launch), respawn_delay=5, on_exit=[Shutdown(reason='CAMP exited', condition=IfCondition(camp_ends_launch))]`
   plus one `DeclareLaunchArgument('camp_ends_launch', default_value='true')`. That is about three changed lines, with no duplicate Node. I checked the construction on Rolling: `NotSubstitution` imports from `launch.substitutions`, and the Shutdown carries its IfCondition. `IfCondition` also parses `True`/`1`/`false` and raises on an invalid value, which answers the issue review's point 2.
   On Jazzy, if `respawn` does not take a substitution there, `respawn=True` with the conditional Shutdown also works: the Shutdown completes the shutdown future, and the respawn delay waits on that future (`execute_local.py` ~L604-620), so no respawn follows.
   The owner's rule ("If being able to switch is not trivial...") therefore points to keeping the argument. Put it to the owner. Do not decide it in the plan.
2. **[ROS conventions / test]**: `Node`/`ExecuteLocal` has no public `respawn` or `on_exit` property. They are the name-mangled `_ExecuteLocal__respawn` and `_ExecuteLocal__on_exit`. The public route to `on_exit` is `get_sub_entities()`, which returns the on_exit list. `node_name` raises `RuntimeError` before execution, so "find the Node with name='camp'" will not work through the property. camp and camp2 share package and executable, so tell them apart through `_Node__node_name` or through position. If the argument is kept, `respawn` is a substitution list: evaluate it with a `LaunchContext` that sets `camp_ends_launch`, and evaluate the Shutdown's `condition.evaluate(context)` for both values. No launch service is needed.
3. **[File targeting]**: Registration in marine_autonomy: `ament_cmake_pytest` is already a test_depend and is found, and `test_nav.py` is registered with `ament_add_pytest_test(test_nav test/test_nav.py)`. The new test needs its own `ament_add_pytest_test(test_operator_ui_launch test/test_operator_ui_launch.py)`. It is not automatic. The package does not declare `launch` or `launch_ros`; add `<test_depend>launch_ros</test_depend>` (and `launch`). The test imports the launch file by its source path (importlib), because the launch directory is not a Python module.
4. **[Ctrl-C]**: The claim is broadly right, but "ignored by the launch service" is imprecise. On Ctrl-C, CAMP's exit still fires the on_exit handler, so `Shutdown` emits a second Shutdown event. `LaunchService.__on_shutdown` only sets flags again, and `ExecuteLocal._shutdown_process` returns None once the shutdown future is done. So the second event is processed, and it does nothing. It is harmless, and no test is needed.
5. **[Record]**: Minor. The Issue Review (12:00) and Plan Authored (12:30) `**When**` times are later than the Checkpoint (08:24) and the current time (~08:26 -05:00). They look like UTC labelled -05:00. Nothing to fix in the plan.

### Summary

The plan rests on one false premise, that `on_exit` cannot be conditional. A switch is a three-line change on one Node. The owner's own rule therefore favours keeping `camp_ends_launch`, and he should make that call. Either way, the test must read non-public attributes, and the CMake and package.xml registration must be planned explicitly.

### Recommended Actions

- [ ] Put finding 1 to the owner: keep `camp_ends_launch` (default true) with a conditional Shutdown and `respawn=NotSubstitution(...)`, or drop it as planned.
- [ ] Revise the test approach: use `get_sub_entities()` or `_ExecuteLocal__on_exit`, `_ExecuteLocal__respawn`, and `_Node__node_name` (not `node_name`). Evaluate the conditions with a LaunchContext for both values if the argument is kept.
- [ ] List the `ament_add_pytest_test` line in `marine_autonomy/CMakeLists.txt` and the `launch`/`launch_ros` test_depends in `package.xml` as planned changes.

## Checkpoint
**Status**: complete
**When**: 2026-12-08 08:28 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner
**After**: plan
**Decision**: revise

Owner chose "Keep the switch". Revise the plan to the one-node form from the Plan Review: DeclareLaunchArgument camp_ends_launch (default true); camp_node respawn follows the argument (NotSubstitution, or respawn=True if a distro lacks substitution support), on_exit=[Shutdown(reason='CAMP exited', condition=IfCondition(camp_ends_launch))]. Also fold in the review's other findings: test without non-public attributes where possible (get_sub_entities etc.), checking both argument values without starting a launch; add the ament_add_pytest_test line and launch/launch_ros test_depends; reword the Ctrl-C note.

## Plan Authored
**Status**: complete
**When**: 2026-12-08 08:31 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)

**Issue**: #461

Revision after the Plan Review (needs-work) and the owner's checkpoint ("Keep the switch"). This replaces the earlier plan, which dropped the argument on a wrong premise.

### Change: one node, one argument
In `marine_autonomy/launch/operator_ui_launch.py`:
- Add `DeclareLaunchArgument('camp_ends_launch', default_value='true', description=...)`: true means closing CAMP ends the launch; false keeps the old respawn.
- On `camp_node`: `respawn=NotSubstitution(LaunchConfiguration('camp_ends_launch'))`, keep `respawn_delay=5`, add `on_exit=[Shutdown(reason='CAMP exited', condition=IfCondition(LaunchConfiguration('camp_ends_launch')))]`. Import `Shutdown`, `DeclareLaunchArgument` from `launch.actions`, `NotSubstitution` from `launch.substitutions`, `IfCondition` from `launch.conditions`. No duplicate Node.
- Jazzy fallback: if `respawn` does not take a substitution there, use `respawn=True`. The conditional Shutdown still stops the respawn, because the respawn delay waits on the shutdown future. Check at port time; Rolling is confirmed.
- `rqt` keeps its respawn. `camp2_node` is unchanged.
- Argument parsing is `IfCondition`'s: `true/True/1` and `false/False/0` work, an invalid value raises at launch. No extra parsing code.

### Other findings folded in
- Includers (grep of ~/project11/rolling): `marine_simulation/launch/sim_operator_launch.py` and `vrx_project11/launch/operator_launch.py`. None in this repo. Both get the new default (CAMP ends the launch) with no change; name them in the PR. Possible separate follow-up, not part of this change: `sim_operator_launch.py` could declare `camp_ends_launch` so it shows in `--show-args`.
- Ctrl-C: when the launch is shutting down, CAMP's exit still fires `on_exit`, so a second Shutdown event is emitted. It is processed and does nothing (`LaunchService.__on_shutdown` only sets flags again; `_shutdown_process` returns once the shutdown future is done). Harmless; no test.

### Files to change
- `marine_autonomy/launch/operator_ui_launch.py`
- new `marine_autonomy/test/test_operator_ui_launch.py`
- `marine_autonomy/CMakeLists.txt`: add `ament_add_pytest_test(test_operator_ui_launch test/test_operator_ui_launch.py)` next to the `test_nav` line (not automatic).
- `marine_autonomy/package.xml`: add `<test_depend>launch</test_depend>` and `<test_depend>launch_ros</test_depend>`.

### Test approach (no launch service, no CAMP)
Import the launch file by source path with `importlib` (the launch directory is not a package) and call `generate_launch_description()`. Use public API where possible:
- The `DeclareLaunchArgument` named `camp_ends_launch` exists with default `true` (public `name`, `default_value`).
- Find the CAMP node among `Node` entities. camp and camp2 share package and executable, and `node_name` raises before execution, so tell them apart by position or by the `_Node__node_name` attribute (the one non-public read; keep it in a single helper).
- The Shutdown comes from `node.get_sub_entities()` (the on_exit list, public); assert it is a `Shutdown`/`EmitEvent` carrying a condition.
- With a `LaunchContext` that has `camp_ends_launch` set, for `true`, `1`, `false`: `condition.evaluate(context)` is True/True/False, and the respawn substitution (`_ExecuteLocal__respawn`, evaluated via `perform_substitution`) is the inverse. A second test checks an invalid value raises.
- The `rqt` node still respawns.
The test must fail on the current file (no argument, no on_exit).

## Plan Review
**Status**: complete
**When**: 2026-12-08 08:30 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: ready
**Dispatch**: resumed (agent a38c9e6bbcd92a0fa, resume 1 of 3)

**Issue**: #461 — operator_ui_launch: closing CAMP ends the launch by default (argument to keep respawn)
**Plan**: `.agent/work-plans/issue-461/progress.md` (revised `## Plan Authored`) at `ba47b487`
**Branch**: `feature/issue-461`

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | Four files: the launch file, a new test, and one line each in CMakeLists.txt and package.xml. |
| Issue alignment | Good | Follows the owner's checkpoint ("Keep the switch"). The default is true, so closing CAMP ends the launch, and false restores the respawn. Serves: none (the project keeps no goals or design document). |
| File targeting | Good | The `ament_add_pytest_test` line and the `launch`/`launch_ros` test_depends are now planned changes. |
| Consequences | Good | Names both includers. The `--show-args` idea for sim_operator_launch is kept out of scope as a possible follow-up. |
| Principle alignment | Good | The test must fail on the current file. Only what's needed: no duplicate Node and no parsing code of its own. |
| ADR compliance | Good | ADR-0013 only. |
| ROS conventions | Good | Uses the standard condition and substitution machinery. Two reads of attributes that are not public stay in the test; they are acceptable (see finding 2). |

### Findings

1. **[Prior findings]**: All four are taken up.
   - Finding 1: the one-node form, with the Jazzy `respawn=True` fallback.
   - Finding 2: the test uses public API where it can, and keeps the non-public reads in one helper.
   - Finding 3: the CMake line and the test_depends are planned.
   - Finding 4: the Ctrl-C note is reworded correctly.
2. **[Test approach, verified]**: I ran the planned approach against Rolling's installed launch/launch_ros (no launch service).
   - `get_sub_entities()[0].condition.evaluate(ctx)` gives True for `true`, `True` and `1`, and False for `false` and `0`.
   - The respawn value, read from `_ExecuteLocal__respawn`, is the inverse in every case.
   - `bogus` raises `InvalidConditionExpressionError`.
   - The rqt node's `_ExecuteLocal__respawn` is the plain bool `True`.
   - `_Node__node_name` gives `camp`.
   One correction: evaluate the respawn value with `launch.utilities.type_utils.perform_typed_substitution(ctx, value, bool)`, not `perform_substitution`. It is a list of substitutions for camp and a plain bool for rqt, and the typed call handles both.
3. **[Non-public reads]**: These are acceptable in a test. A rename in launch would fail loudly with AttributeError, never pass silently, and the plan keeps the reads in one helper.
   - `_Node__node_name` can be avoided: camp is the only Node whose `get_sub_entities()` is non-empty, and camp2 has a public `condition` (IfCondition on dual_camp) where camp has None.
   - `_ExecuteLocal__respawn` has no public getter. The only way around it is to run a launch service, which the plan rightly avoids. Keep it.

### Summary

The revision is right and complete. I checked the one-node form and the test approach on Rolling. The plan is ready for implementation, with the small `perform_typed_substitution` correction.

### Recommended Actions

- [ ] In the test, evaluate the respawn value with `perform_typed_substitution(ctx, value, bool)`.
- [ ] Optional: find camp by its non-empty `get_sub_entities()` rather than `_Node__node_name`.

## Checkpoint
**Status**: complete
**When**: 2026-12-08 08:32 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner
**After**: plan
**Decision**: proceed

Owner chose "Approve, implement" on the revised plan (Plan Review ready, 67b13e31). Implementer takes up the review's note: evaluate respawn with launch.utilities.type_utils.perform_typed_substitution(ctx, value, bool); _Node__node_name may be avoided (camp is the Node with non-empty get_sub_entities(), condition None).

## Implementation
**Status**: complete
**When**: 2026-12-08 08:34 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Branch**: feature/issue-461 at `aee00d65`

- `marine_autonomy/launch/operator_ui_launch.py`: new `camp_ends_launch` argument (default `true`), with a short comment. On `camp_node`: `respawn=NotSubstitution(camp_ends_launch)`, `respawn_delay=5` kept, `on_exit=[Shutdown(reason='CAMP exited', condition=IfCondition(camp_ends_launch))]`. rqt keeps its respawn; camp2 is unchanged.
- New `marine_autonomy/test/test_operator_ui_launch.py` (9 cases). It builds the launch description without running it. It finds camp as the Node with non-empty `get_sub_entities()` and no condition, so no `_Node__node_name` read. Respawn is evaluated with `perform_typed_substitution(ctx, value, bool)`; `_ExecuteLocal__respawn` is read in one helper. It checks the default `true`, true/True/1/false/False/0 against the Shutdown condition and the inverse respawn, that `bogus` raises `InvalidConditionExpressionError`, and that rqt still respawns. On the old launch file, 8 of 9 fail (only the rqt case passes).
- `marine_autonomy/CMakeLists.txt`: `ament_add_pytest_test(test_operator_ui_launch ...)` next to `test_nav`.
- `marine_autonomy/package.xml`: `<test_depend>launch</test_depend>`, `<test_depend>launch_ros</test_depend>`.
- Docs: no README or doc in this repo describes operator_ui_launch.py's arguments or CAMP respawn (grep), so none changed. No pre-commit config in the repo.
- Build/test in core_ws: `--packages-select` failed on missing `marine_interfaces` (in core_ws), so I built with `--packages-up-to marine_autonomy` (2 packages). `colcon test-result`: 172 tests, 0 errors, 0 failures, 17 skipped; test_operator_ui_launch 9/9 passed.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-08 08:38 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: changes-requested

**Branch**: feature/issue-461 at `341de4b5`
**Base**: origin/rolling
**Depth**: Deep (reason: 392 changed lines, 255 of them this progress.md; the code alone, 137 lines in 4 files, would be Standard and dispatches the same)
**Must-fix**: 2 | **Suggestions**: 2
**Round**: 1 | **Ship**: continue — round 1: 2 must-fix; first round always re-reviews after fixes

Specialists: static analysis (xmllint clean; flake8 is excluded by the package and its new-line hits match the file's existing style), governance, plan drift (none: the four planned files, as planned), Claude adversarial, cross-model gemini and codex (both completed). Build `--packages-up-to marine_autonomy` and `test_operator_ui_launch` 9/9 pass.

Both must-fix were reproduced on Rolling launch with a `/bin/true` process standing in for CAMP (no CAMP, no sim). Default `camp_ends_launch` inside `GroupAction(scoped=True)`: the process exits, then `[ERROR] launch configuration 'camp_ends_launch' does not exist`, launch rc 1. Same file unscoped: clean "was required: shutting down", rc 0. `camp_ends_launch:=off`: respawn is enabled, then the exit handler raises `invalid condition expression`, rc 1. The ben sim is affected: `marine_simulation/launch/simulator_launch.py` includes `sim_operator_launch.py` (which includes this file) inside a scoped `GroupAction`, and `vrx_project11/launch/operator_launch.py` does the same.

Not taken up: shutting down on a crash as well as on a clean close (gemini). The issue says "for any reason or exit code". camp2 behaviour, the private `_ExecuteLocal__respawn` read and the includer list were settled at plan time.

### Findings
- [x] (must-fix) The on_exit `IfCondition(camp_ends_launch)` is evaluated when CAMP exits, after an enclosing scoped GroupAction has restored its launch configurations. In the ben sim, the default case (and the vrx operator launch) then raises SubstitutionFailure and the launch exits 1 instead of shutting down cleanly. A `camp_ends_launch:=false` given as an include argument inside a group ends the launch instead of respawning. Fix: resolve the flag once while the include's scope is active, for example in an OpaqueFunction that builds camp_node with a plain bool for respawn and for on_exit. Add a scoped-GroupAction case to the test. — `marine_autonomy/launch/operator_ui_launch.py:122-125`
- [x] (must-fix) Respawn and the exit condition parse the value differently: `NotSubstitution` accepts `on`/`off`, but `IfCondition` rejects them. `camp_ends_launch:=off` enables respawn, and then the exit handler raises and ends the launch. Parse once, at startup, with one parser, so that an unsupported value fails before CAMP starts. The fix above covers this. — `marine_autonomy/launch/operator_ui_launch.py:122`
- [x] (suggestion) The invalid-value test checks only the exit condition. After the fix it should assert that a bad value fails when the node is built or started, which is what users will see. — `marine_autonomy/test/test_operator_ui_launch.py:106-109`
- [x] (suggestion) `_camp_node` selects CAMP by having an on_exit, which is the property under test. Select it by `node_package == 'camp' and condition is None` instead, as the rqt test does. — `marine_autonomy/test/test_operator_ui_launch.py:62-68`

## Implementation
**Status**: complete
**When**: 2026-12-08 08:40 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent ad63203fcac353ef7, resume 1 of 3)

**Branch**: feature/issue-461 at `feb2d8c2`
**Addressed**: Local Review (Pre-Push) at `341de4b5` (2026-12-08 08:38 -05:00)
**Commits**: feb2d8c2

All four findings are in one commit. The launch fix and the test rework touch the same lines, so splitting them would leave a commit whose tests fail.

### Actions
- [x] (must-fix) Flag read at CAMP exit, after a scoped GroupAction drops it. CAMP is now built by an `OpaqueFunction` that reads `camp_ends_launch` once, while the include is in scope. It passes a plain bool `respawn` and, when true, an unconditional `on_exit=[Shutdown(reason='CAMP exited')]`; when false, no on_exit. Two grouped-include tests run a `LaunchService` with `GroupAction(scoped=True)` around the include and a `true` process standing in for CAMP (CAMP is never started): the default shuts down with reason `CAMP exited`, rc 0, one start; `camp_ends_launch:=false` respawns (two or more starts) until a test timer stops it. On the previous launch file both fail with the reviewer's `launch configuration 'camp_ends_launch' does not exist`, rc 1. — `marine_autonomy/launch/operator_ui_launch.py:110-134`
- [x] (must-fix) Two parsers. The value is now parsed once with `launch.conditions.evaluate_condition_expression`, IfCondition's own parser (true/false/1/0, any case). Anything else, `on`/`off` included, raises while CAMP is built. — `marine_autonomy/launch/operator_ui_launch.py:117`
- [x] (suggestion) The invalid-value test now asserts `InvalidConditionExpressionError` when the OpaqueFunction builds CAMP, for `bogus`, `on`, `off` and the empty string. — `marine_autonomy/test/test_operator_ui_launch.py`
- [x] (suggestion) The test finds CAMP by `node_package == 'camp'` and `condition is None`, among the description's Nodes and what its OpaqueFunction returns. — `marine_autonomy/test/test_operator_ui_launch.py`

rqt and camp2 are unchanged.

Build/test in core_ws (`--packages-up-to marine_autonomy`, `--parallel-workers 2`): `colcon test-result` gives 177 tests, 0 errors, 0 failures, 17 skipped. test_operator_ui_launch passes 14 of 14; on the previous launch file 12 of 14 fail. The repo has no pre-commit config and no shell suites apply.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-08 08:44 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent a938fae2b350ab578, resume 1 of 3)
**Verdict**: approved

**Branch**: feature/issue-461 at `9f7e8197`
**Base**: origin/rolling
**Depth**: Deep (reason: whole-branch diff over 200 lines, most of it progress.md; the code alone would be Standard, which dispatches the same)
**Must-fix**: 0 | **Suggestions**: 3
**Round**: 2 | **Ship**: recommended — no must-fix findings; remaining suggestions can be applied or tracked

Specialists: static analysis (flake8 is excluded by the package; gemini's 101-character comment line at test:142 is therefore not enforced and is dropped), governance, plan drift (the OpaqueFunction is a change of mechanism inside the planned files, and it was asked for by round 1), Claude adversarial, and cross-model gemini and codex (both completed). Build `--packages-up-to marine_autonomy`: 177 tests, 0 failures, 17 skipped. test_operator_ui_launch passes 14 of 14.

All four round-1 findings are fixed:
- **Scoped GroupAction:** camp_ends_launch is read once, inside an OpaqueFunction, while the include is still in scope. The two grouped-include tests run a LaunchService with a `true` process standing in for CAMP. One checks the clean "CAMP exited" shutdown with rc 0; the other checks the respawn when the value is false.
- **One parser:** `evaluate_condition_expression` is the only parser now. `bogus`, `on`, `off` and the empty string fail when CAMP is built.
- **Invalid-value test:** it now checks the failure when CAMP is built.
- **CAMP selection:** the test finds CAMP by package and the absence of a condition.

Checked against the rewrite:
- `namespace` and `robot_namespace` are still substitutions, and they resolve inside the include's scope.
- `respawn_delay=5` is kept.
- The action order is unchanged: the OpaqueFunction sits in camp_node's old slot.
- camp2 and rqt are unchanged.
- `evaluate_condition_expression` is public (`launch.conditions.__all__`). It is confirmed on Rolling; Jazzy was not checked, so deadpool should confirm it at backport.

Not taken up:
- Shutting down only on a clean close (gemini). The issue says "for any reason or exit code".
- A spawn failure that emits no ProcessExited (codex). Rare, and the old respawn did not cover it either.
- The includer list and camp2 / dual_camp wording (gemini). Both were settled at plan time.

### Findings
- [x] (suggestion) The respawn test needs at least 2 starts within a fixed 1.5 s window, and could flake on a loaded runner. Shut down on the second CAMP ProcessStarted instead, and keep a longer timer as a watchdog. Raised by gemini, codex and the Claude adversarial agent. — `marine_autonomy/test/test_operator_ui_launch.py:189-195`
- [x] (suggestion) No test checks that the CAMP Node built by the OpaqueFunction still carries `respawn_delay=5`, `namespace` and the `robot_namespace` parameter. The stand-in drops them. Assert them on the built Node in `test_camp_exit_ends_launch_or_respawns`. — `marine_autonomy/test/test_operator_ui_launch.py:141-154`
- [x] (suggestion) The grouped tests run a LaunchService, which writes under `~/.ros/log`. `ament_add_pytest_test` does not set `ROS_LOG_DIR`, so a CI with an unwritable HOME could fail. Set `ROS_LOG_DIR` to a temporary directory in those tests. — `marine_autonomy/test/test_operator_ui_launch.py:158-178`

## Checkpoint
**Status**: complete
**When**: 2026-12-08 08:46 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner
**After**: publish
**Decision**: address

Owner chose "Fix S1-S3, then publish": the three test-only suggestions of the round-2 pre-push review (f270905f) are fixed in one round, re-reviewed, then published.

## Implementation
**Status**: complete
**When**: 2026-12-08 08:47 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent ad63203fcac353ef7, resume 2 of 3)

**Branch**: feature/issue-461 at `eedd9820`
**Addressed**: Local Review (Pre-Push) at `9f7e8197` (2026-12-08 08:44 -05:00)
**Commits**: eedd9820

Test file only (`marine_autonomy/test/test_operator_ui_launch.py`); the launch file is unchanged.

### Actions
- [x] (suggestion) Respawn case timing. An `OnProcessStart` handler now returns `Shutdown(reason='CAMP started twice')` on the stand-in's second start, and the test asserts exactly two starts and that reason. A 30 s timer stays only as a failure backstop.
- [x] (suggestion) CAMP setup. `test_camp_exit_ends_launch_or_respawns` now asserts, for every value, that the built CAMP keeps `respawn_delay` 5, namespace `operator`, and parameters `[{'robot_namespace': 'ben'}]`. The values are evaluated with `perform_substitutions` and `launch_ros.utilities.evaluate_parameters`. The non-public reads (`_ExecuteLocal__respawn_delay`, `_Node__node_namespace`, `_Node__parameters`) sit together with `_respawn` in one block of helpers.
- [x] (suggestion) Log directory. A module-scoped autouse fixture sets `ROS_LOG_DIR` to a `tmp_path_factory` directory. It is module-wide rather than per grouped test because building Nodes in the earlier tests already sets launch's log directory, which is fixed once per process. Checked: a full run adds nothing under `~/.ros/log`, where before it added one directory.

Build/test in core_ws (`--packages-up-to marine_autonomy`, `--parallel-workers 2`): `colcon test-result` gives 177 tests, 0 errors, 0 failures, 17 skipped. test_operator_ui_launch passes 14 of 14 in about 0.5 s.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-08 08:52 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent a938fae2b350ab578, resume 2 of 3)
**Verdict**: approved

**Branch**: feature/issue-461 at `8e248bb2`
**Base**: origin/rolling
**Depth**: Deep (reason: whole-branch diff over 200 lines, most of it progress.md; the code alone would be Standard, which dispatches the same. The handoff did not ask for a round-3 convergence check, so all reviewers ran)
**Must-fix**: 0 | **Suggestions**: 2
**Round**: 3 | **Ship**: recommended — no must-fix findings; remaining suggestions can be applied or tracked

Specialists: static analysis (only the test file changed; the package does not run flake8), governance, plan drift (none), a Claude adversarial agent, and gemini and codex (both completed). The build passes, and so do the tests: 177, 0 failures; test_operator_ui_launch 14 of 14 in 0.49 s.

All three round-2 suggestions are fixed.
- **S1:** the respawn case ends on CAMP's second start, with a 30 s backstop. The adversarial agent ran it 8 times in parallel under CPU load, and all runs passed.
- **S2:** respawn_delay 5, namespace and robot_namespace are now asserted for every value.
- **S3:** the module-scoped autouse fixture does take effect before launch caches its log dir. I ran pytest with HOME set to a read-only directory and ROS_LOG_DIR unset: 14 passed, and launch.log was written under the pytest basetemp. A single test run alone with `-k` also logs there.

Not taken up (repeats, or settled earlier):
- shutdown on a crash, the includer audit and a spawn failure (gemini, codex);
- flake8 import order (not enforced);
- a third respawn if the event loop stalls for more than 0.2 s (not seen under load);
- the fixture in a shared pytest session (ament runs each test file in its own process);
- rqt/rviz starting before an invalid value fails (that launch ends at once anyway).

### Findings
- [ ] (suggestion) The S2 asserts set namespace 'operator' and robot_namespace 'ben' in the context. Those are the launch file's own defaults, so the asserts check the wiring but cannot catch a hard-coded `namespace='operator'`. Use values that are not the defaults (or apply the declared defaults) to make the intent unambiguous. — `marine_autonomy/test/test_operator_ui_launch.py:90-91,155-156`
- [ ] (suggestion) The issue says the launch ends whatever CAMP's exit code is, but the stand-in always exits 0. A grouped-include case with `false` as the stand-in command would cover a non-zero exit. — `marine_autonomy/test/test_operator_ui_launch.py:185`

## Checkpoint
**Status**: complete
**When**: 2026-12-08 08:53 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner
**After**: publish
**Decision**: publish

Owner's earlier answer "Fix S1-S3, then publish" covers this: S1-S3 are fixed and round 3 approved (0c45facf, ship recommended). Its two new test-only suggestions are left open for triage and the merge question.

## Integrated Review
**Status**: complete
**When**: 2026-12-08 08:53 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Reviews-read**: none

**PR**: #463 at `427d73e`
**Sources**: 2 (Local Review (Pre-Push) @ `8e248bb` covers head via bookkeeping, CI rollup)
**Cross-source confirmations**: 0
**CI**: pending

### Findings
- [x] (suggestion, Local Review Pre-Push @ 8e248bb) S2 asserts use the launch file's default namespaces; use non-default values so a hard-coded namespace is caught — `marine_autonomy/test/test_operator_ui_launch.py` (deferred: owner chose Merge, leave F1-F2 (optional test-only))
- [x] (suggestion, Local Review Pre-Push @ 8e248bb) Add a grouped-include case with a non-zero-exit stand-in (`false`) — `marine_autonomy/test/test_operator_ui_launch.py` (deferred: owner chose Merge, leave F1-F2 (optional test-only))

### False positives
- (none)

## Checkpoint
**Status**: complete
**When**: 2026-12-08 09:13 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner
**After**: findings
**Decision**: merge

Owner chose "Merge, leave F1-F2": both optional test-only suggestions (non-default namespace values; non-zero-exit stand-in) are deferred. The cold read runs before the merge. CI at the time: build-and-test (rolling) and (jazzy) pending on 427d73e; ci_wait=never.

## Local Review
**Status**: complete
**When**: 2026-12-08 09:13 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**PR**: #463 at `5a625ae`
**Depth**: Standard (reason: cold read, cross-model only: codex, per handoff)
**Must-fix**: 0 | **Suggestions**: 1

### Findings
- [ ] (suggestion) CAMP's exit ends the launch with the same reason whatever its exit code; put the return code in the Shutdown reason (or the log) so a crash is told apart from a window close. The behaviour itself is the owner's decision (any exit ends the launch) — `marine_autonomy/launch/operator_ui_launch.py:132`

Codex (cold read of the final diff, title and URL only) found no must-fix issues and confirmed camp_ends_launch is resolved before CAMP starts, so scoped includes are safe. Dropped by the lead: a test that a sibling process stops on Shutdown (that is launch's own behaviour, not this change's).

## Integrated Review
**Status**: complete
**When**: 2026-12-08 09:17 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Dispatch**: resumed (agent afbbdfa6aa7bd58cf, resume 1 of 3)
**Reviews-read**: none

**PR**: #463 at `5a625ae`
**Sources**: 2 (Local Review @ `5a625ae` cold read, codex only; CI rollup). The two test suggestions from the earlier Integrated Review were deferred by the owner's Checkpoint ("Merge, leave F1-F2") and are not re-listed.
**Cross-source confirmations**: 0
**CI**: pending

### Findings
- [x] (suggestion, Local Review @ 5a625ae) Put CAMP's return code in the Shutdown reason so a crash is distinguishable from a window close in the log. Log wording only; the owner's any-exit-ends-the-launch decision stands — `marine_autonomy/launch/operator_ui_launch.py` (deferred: owner chose Merge now, leave F1 (log wording only))

### False positives
- (none)

## Checkpoint
**Status**: complete
**When**: 2026-12-08 09:18 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner
**After**: findings
**Decision**: merge

Owner chose "Merge now, leave F1": the cold read's suggestion (CAMP's return code in the Shutdown reason) is deferred. CI at the time: build-and-test (rolling) and (jazzy) pending on 5a625ae; ci_wait=never.
