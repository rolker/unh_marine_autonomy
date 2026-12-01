---
issue: 439
---

# Issue #439 — Field import: unh_marine_autonomy (2026-10-21), joy_to_helm axes, slow mode and button parameters

## Issue Review
**Status**: complete
**When**: 2026-11-30 15:00 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)

**Issue**: #439

### Scope Assessment

**Well-scoped?** Yes — one package (`joy_to_helm`), 3 files (+837/-94: `joy_to_helm.py`, `README.md`, `test_joy_to_helm.py`), one commit (`8c7d5f38`, parent `d9122f8f`); reviewable as a whole in one pull request.
**Right repo?** Yes — the code lives in `rolker/unh_marine_autonomy`; the field commit is not on GitHub.
**Serves**: none written down for this project (no goals or design document consulted); operationally it keeps the operator's pad bridge usable for the demo pad mapping.
**Design picture?** No change — the node keeps its topics, lifecycle and package layout; only parameters are added.
**Dependencies**: none identified. Upstream `joy_to_helm` has changed once since the fork point: `setup.py` `tests_require` to `extras_require` (`ddf33cd9` on jazzy, `83ceede6` on rolling). The field commit does not touch `setup.py`; `git merge-tree` of the field commit onto the current `jazzy` is clean (no conflicts). `joy_to_helm.py` is unchanged on both branches since the fork, so the move to `rolling` is a verbatim apply.

### Principle Alignment

| Principle | Status | Notes |
|---|---|---|
| Test what you change | Watch | 77 tests pass here on Rolling, but every test builds the node from mocks (`declare_parameter`, `get_parameters`, `add_on_set_parameters_callback` are `MagicMock`, and `_activate_node` sets the attributes by hand). Nothing in the commit exercises real parameter declaration, `dynamic_typing` on the empty lists, or `ros2 param set`. I ran a real lifecycle node on Rolling (configure, activate, set-parameters): lists, -1 and rejections behave as the commit says. |
| Only what's needed | Watch | Large feature surface for a demo (lists, factors, every button, live parameters); each piece is in the commit message's stated purpose and defaults are unchanged, so not blocking. |

### ADR Applicability

| ADR | Triggered | Notes |
|---|---|---|
| ADR-0013 (progress timeline) | Yes | Plan and review entries ride in the pull request, as the owner decided. |
| Others | No | No workspace infrastructure touched. |

### Consequences

- `README.md` of `joy_to_helm` is updated by the commit (65 lines); not read in detail here, left to the whole-diff review.
- The move to `rolling` is by hand; nothing in `joy_to_helm.py` differs between branches, so the same three files apply.

### Recommendations

- Local check that works: source `/opt/ros/rolling` and the `marine_interfaces` install, then plain `python3 -m pytest` on `test_joy_to_helm.py` with the module on `PYTHONPATH`. Result on the field commit: 77 passed; `ament_flake8` clean; `ament_pep257` clean apart from D213, which the package's own `test_pep257.py` ignores. Jazzy remains verified by CI only (`joy_to_helm` is in the build and test lists of the jazzy job).
- "The defaults reproduce the old behaviour" is pinned, in two ways: `test_all_parameters_declared_with_defaults` fixes every declared default (0.35, 1.0, axes 1/2/3/1/4, buttons 0/2/1/9/10, empty lists), and the 38 original tests pass unchanged against the new code (the two new mock lines for `add_on_set_parameters_callback` and `get_parameters` were the only harness change needed; without them they fail on a missing attribute, not on behaviour). Remaining gap: nothing runs the real `on_activate` with real declared parameters, so the "declared default equals applied default" step is only covered by mocks; add one real-node test or accept the gap knowingly at review.
- The known issue (set-parameters callback added in `on_configure`, not removed in `on_cleanup`): in practice it is moot today, because `on_configure` re-declares parameters that `on_cleanup` never undeclares, so a configure after cleanup returns ERROR with `ParameterAlreadyDeclaredException` on Rolling, the same as before the commit (the old code declared in `on_configure` too). Either fix both together (`remove_on_set_parameters_callback` and `undeclare_parameter` in `on_cleanup`) in this pull request with a test, or record both as a follow-up issue; do not fix only the callback.
- Reviewer points for the whole-diff pass on the vessel command path: a disabled throttle or rudder axis publishes 0.0 for that function on every joy message; a disabled slow-mode axis (-1, empty list) means full speed always (`full_mode_factor`), so check the demo launch files that set it; a listed slow-mode axis is lifted by any value below zero, so a trigger that rests at 0 stays slow (safe direction).
- Merge the field commit (not cherry-pick) on the current `jazzy` head; the merge is conflict-free, and `ddf33cd9` only needs to stay in the merge result.

### Actions
- [ ] Local check that works: source `/opt/ros/rolling` and the `marine_interfaces` install, then plain `python3 -m pytest` on `test_joy_to_helm.py` with the module on `PYTHONPATH`. Result on the field commit: 77 passed; `ament_flake8` clean; `ament_pep257` clean apart from D213, which the package's own `test_pep257.py` ignores. Jazzy remains verified by CI only (`joy_to_helm` is in the build and test lists of the jazzy job).
- [ ] "The defaults reproduce the old behaviour" is pinned, in two ways: `test_all_parameters_declared_with_defaults` fixes every declared default (0.35, 1.0, axes 1/2/3/1/4, buttons 0/2/1/9/10, empty lists), and the 38 original tests pass unchanged against the new code (the two new mock lines for `add_on_set_parameters_callback` and `get_parameters` were the only harness change needed; without them they fail on a missing attribute, not on behaviour). Remaining gap: nothing runs the real `on_activate` with real declared parameters, so the "declared default equals applied default" step is only covered by mocks; add one real-node test or accept the gap knowingly at review.
- [ ] The known issue (set-parameters callback added in `on_configure`, not removed in `on_cleanup`): in practice it is moot today, because `on_configure` re-declares parameters that `on_cleanup` never undeclares, so a configure after cleanup returns ERROR with `ParameterAlreadyDeclaredException` on Rolling, the same as before the commit (the old code declared in `on_configure` too). Either fix both together (`remove_on_set_parameters_callback` and `undeclare_parameter` in `on_cleanup`) in this pull request with a test, or record both as a follow-up issue; do not fix only the callback.
- [ ] Reviewer points for the whole-diff pass on the vessel command path: a disabled throttle or rudder axis publishes 0.0 for that function on every joy message; a disabled slow-mode axis (-1, empty list) means full speed always (`full_mode_factor`), so check the demo launch files that set it; a listed slow-mode axis is lifted by any value below zero, so a trigger that rests at 0 stays slow (safe direction).
- [ ] Merge the field commit (not cherry-pick) on the current `jazzy` head; the merge is conflict-free, and `ddf33cd9` only needs to stay in the merge result.

## Checkpoint
**Status**: complete
**When**: 2026-11-30 15:52 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: issue-actions
**Decision**: proceed

Asked: "Accept the review and go on to the plan, and how should the plan treat F2 and F3?" (F2: nothing runs the real `on_activate` with real declared parameters; F3: the set-parameters callback is not removed in `on_cleanup`, and `on_configure` re-declares parameters `on_cleanup` never undeclares, so a configure after cleanup fails as it did before the commit). Owner's answer: "Proceed; add the real-node test, defer cleanup (Recommended)". So the plan adds one test that runs a real node through activation, and the configure-after-cleanup defect goes to a follow-up issue whose text is shown to him; it is not fixed here.

## Plan Authored
**Status**: complete
**When**: 2026-11-30 15:54 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Plan**: `.agent/work-plans/issue-439/plan.md` at `f94b20da`

Merge field commit 8c7d5f38 by hash to jazzy (one pull request, `Part of #439`), then one follow-up commit: a real-node `joy_to_helm` test (configure and activate with real declared parameters, defaults equal applied equal the old fixed values, fixture-scoped domain 102 with discovery off). The configure-after-cleanup defect is drafted as a follow-up issue for owner approval, not fixed; the `rolling` port is a later step with its own checkpoint. The plan also records the vessel-command-path review points, what the project's launch and parameter files set (none sets a new parameter), and what CI runs for a pull request to jazzy.

## Plan Review
**Status**: complete
**When**: 2026-11-30 15:58 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: ready

**Issue**: #439 — Field import: unh_marine_autonomy (2026-10-21), joy_to_helm axes, slow mode and button parameters
**Plan**: `.agent/work-plans/issue-439/plan.md` at `f94b20da`
**Branch**: `feature/issue-439`

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | One merge of `8c7d5f38` (3 files, one package) plus one new test file; the `rolling` port is a named later pull request. |
| Issue alignment | Good | Every Issue Review action is addressed: merge not cherry-pick, keep `ddf33cd9`, the real-node test (F2), the cleanup defect drafted as a follow-up issue (F3), the vessel-command-path review points carried into step 2. Serves: "None written down for this project (the Issue Review found no goals or design document); operationally, keeping the operator's pad bridge on the vessel command path usable and its field changes reviewed and on GitHub." Checked: no goals or design document for this project; no stated rule broken. |
| File targeting | Good | Field files arrive unedited; one new test file. No other consumer reads these parameters (spot-checked, below). |
| Consequences | Good | README arrives with the commit; `demo_params.yaml` needs no change; `rolling` is step 6. Finding 3 on the scope of the "no file sets them" search. |
| Principle alignment | Good | The test closes the Issue Review's gap and has a revert check; no edits to field code; design picture unchanged and said so; prior art named with what was taken and rejected. |
| ADR compliance | Good | ADR-0013 only; records ride in the pull request. |
| ROS conventions | Good | Lifecycle node driven by `trigger_configure`/`trigger_activate`; domain and discovery isolation by fixture. Findings 1 and 2 are review-checklist points on parameter handling in the field code. |

Checks run for this review (Rolling, field file in a scratch dir, removed afterwards):
- A real `JoyToHelm` with `ROS_DOMAIN_ID` set in `os.environ` after `import rclpy` and before `rclpy.init()` (shell had `ROS_DOMAIN_ID=0`): the context reports domain 102, so the plan's `monkeypatch.setenv` before `rclpy.init()` takes effect. `trigger_configure()`/`trigger_activate()` both SUCCESS; `throttle_axes` declares as an empty byte array, value `[]`. `trigger_configure`/`trigger_activate` exist in `rclpy.lifecycle` since Humble and `ROS_AUTOMATIC_DISCOVERY_RANGE` since Iron, so both are on Jazzy.
- Import resolution: after `env.sh`, `joy_to_helm` resolves to `~/project11/rolling/core/build/joy_to_helm/...` (a develop install whose build dir is on `PYTHONPATH`); with the worktree's `joy_to_helm/` prepended after sourcing, it resolves to the worktree's file. The plan's step 4 tests the worktree's code, provided the prepend happens after `env.sh`.
- Spot-check of the parameter-file claim: no file under `~/project11/rolling/*/src` outside `joy_to_helm` names any new parameter; `unh_marine_simulation/marine_simulation/config/demo_params.yaml` pins `throttle_axis 1`, `slow_mode_axis 2`, `rudder_axis 3`, buttons 0/1/2: equal to the defaults, as the plan says.
- Default-path reading: with default parameters the new `helmFromAxes` reproduces the old code (single index lists, missing axis drops the message as the old `IndexError` did, 0.35/1.0, rudder negated; buttons 9/10 still read, so a pad with fewer than 11 buttons is still ignored whole). The one behaviour change reachable without setting a new parameter is that a `ros2 param set` of an old parameter (e.g. `throttle_axis`) now applies at once instead of at the next activate. The 38 original tests plus the planned real-node test cover the default path; the non-default paths are in step 2's checklist.

### Findings

1. **[ROS conventions] (minor, review checklist)** — The factor parameters are declared as doubles with fixed type, so an integer value never reaches `validateParameter`'s integer branch (dead code): `ros2 param set /joy_to_helm slow_mode_factor 1` is rejected by rclpy ("Wrong parameter type, expected '3' got '2'"), and a parameter file or `-p full_mode_factor:=1` makes `on_configure` fail (verified on Rolling: `trigger_configure()` returns ERROR with an integer override). The README's examples use `0.6` and so work, but an operator writing `1` gets a node that will not configure. Add to step 2's checklist; no change to the field code here (owner's scope), but note it for the review-code entry or the follow-up issue.
2. **[ROS conventions] (minor, review checklist)** — Values from a parameter file or `-p` are applied in `on_activate` by `applyParameters` without `validateParameter` (the callback exists only for later sets), so `slow_mode_factor: 2.0` or `throttle_axis: -3` at start-up are applied unchecked. A `throttle_axis` below -1 makes `pick_axis` skip it, so every helm message is silently dropped (the old code read Python's negative index instead). Add to step 2's checklist alongside finding 1.
3. **[Consequences] (minor)** — The "no launch or parameter file sets any new parameter" search covered this repository and `~/project11/rolling/*/src` only. The field commit was written for a field demo (Ocean Discovery Day); a field parameter or launch file on the field server's `jazzy` branches of other repositories could set these parameters (or the demo config with all mode buttons -1). Either check the field server's other repositories or state the search's scope in the pull request body.
4. **[Principle alignment] (nit)** — Step 4: record the imported module's path in the verification (e.g. `python3 -c "import joy_to_helm.joy_to_helm as m; print(m.__file__)"` with the same `PYTHONPATH`), since the installed copy is a develop install whose build dir is also on `PYTHONPATH`; the prepend must come after `source env.sh`.

### Summary

The plan is ready. The real-node test closes the gap the Issue Review named (real declaration, real `on_activate`, declared = applied = old literal values, plus default behaviour on the publisher), and its isolation and Jazzy compatibility hold up. The findings add checklist points for the whole-diff review and a scope note; none blocks implementation.

### Recommended Actions

- [ ] Add findings 1 and 2 (integer factor rejected / configure fails; start-up values not validated) to the step 2 review checklist, and carry them to the follow-up issue or the review-code entry.
- [ ] Check the field server's other repositories for files setting the new parameters, or state the search's scope in the pull request body.
- [ ] In step 4, print the imported module's path to show the worktree's code is under test.

## Checkpoint
**Status**: complete
**When**: 2026-11-30 19:08 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: plan
**Decision**: proceed

Asked: "Proceed to implementation, and should F1 and F2 be fixed in this pull request?" (F1: an integer value for a factor parameter makes `on_configure` fail; F2: values from a parameter file or `-p` are applied in `on_activate` without `validateParameter`, so a bad start-up value is applied unchecked, and a `throttle_axis` below -1 silently drops every helm message). Owner's answer: "Proceed; fix F2, document F1 (Recommended)". So start-up values go through the same validation as later sets and a bad one makes the node refuse to activate with a clear error, with a test; F1 gets a README line; the pull request states the scope of the parameter-file search (this repository and `~/project11/rolling/*/src`, not the field server's other repositories); the verification prints the imported module's path.

## Implementation
**Status**: complete
**When**: 2026-11-30 19:15 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Branch**: feature/issue-439 at `a45467a1`

- `2c30e92b`: merge of field commit `8c7d5f38` by hash (`--no-ff`, conflict-free; temporary ref deleted, no remote added).
- `0ec87c7c`: `joy_to_helm/test/test_joy_to_helm_real_node.py`, a real `JoyToHelm` through `trigger_configure()`/`trigger_activate()`: declared = applied = a literal table of the old fixed behaviour; default helm output (0.35 slow, full with trigger pulled, rudder negated) seen on the real publisher. Per-test `rclpy.init`/`shutdown`, `ROS_DOMAIN_ID=102` and discovery OFF via `monkeypatch.setenv`. Revert check: a changed default fails it.
- `f1350d41` (owner's F2 decision): `on_activate` validates every start-up value with `validateParameter` before applying any; on a bad one it logs an ERROR (parameter, value, allowed range) and returns FAILURE, so the node stays inactive and publishes no helm/differential_drive until corrected with `ros2 param set` and re-activated. In `on_activate` because that is where the values are read and applied, and a failed activate is recoverable while a failed configure is not (deferred re-declare defect). Real-node tests: a good parameter file applies and drives; `throttle_axis=-3` (`-p`), `slow_mode_factor: 2.0`, `full_mode_factor: -0.5`, `rudder_axes: [3, -2]` (file) fail activate, publish nothing, then activate once corrected. These fail on the field code. README updated.
- `c079e9ea` (F1, docs only): README line to write factors as `1.0`; verified on Rolling (`-p` and file with `1` make configure return ERROR; a set to `1` is rejected).
- `f1cc6ee8` (review finding): `left_thrust_axis`/`right_thrust_axis` of -1 passed validation but read the pad's last axis; now 0.0 thrust on that side, mocked test, README rows.
- `a45467a1` (review finding): README notes the demo configuration leaves no standby button on the pad.
- Verified on Rolling: 88 passed (worktree module imported), `ament_flake8` and `ament_pep257` clean. Jazzy is left to CI.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-11-30 19:21 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: changes-requested

**Branch**: feature/issue-439 at `4c7f5a5f`
**Base**: origin/jazzy
**Depth**: Deep (reason: ~1360 lines on the vessel command path (joystick to helm and piloting_mode); lifecycle failure path added)
**Must-fix**: 1 | **Suggestions**: 7
**Round**: 1 | **Ship**: continue — round 1: 1 must-fix; first round always re-reviews after fixes

Ran on Rolling: 88 passed (worktree module imported); ament_flake8 clean. Real-node probes: defaults give the old helm output; a file with the three mode buttons at -1 plus `slow_mode_factor: 1.5` gives configure SUCCESS, activate FAILURE (one ERROR line), then button 2 publishes `piloting_mode autonomous`. Jazzy rclpy read (`jazzy` branch): `LifecyclePublisher.publish` calls `Publisher.publish(self, msg)` through the class, `Publisher.topic_name` exists, `trigger_activate` returns the callback code, so the test's send hook patches `Publisher.publish` and records real sends on Jazzy as on Rolling. No defaults-only behaviour change found (throttle, rudder, slow mode, mode buttons, differential, short arrays). Bring-up with a bad value: the launch's one-shot configure/activate leaves the node inactive with one ERROR, no retry and no loop (respawn needs a process exit); no helm from the pad until `ros2 param set` and a manual activate. Running on defaults instead would drive with settings the operator did not choose; that choice is the owner's. Cross-model: gemini and codex complete.

### Findings
- [x] (must-fix) After a failed start-up activate (and before any activate), the joy subscription and the plain `marine/send_command` publisher are live with the `on_configure` default buttons 0/1/2, so a pad whose file disables or remaps the mode buttons sends `piloting_mode manual/standby/autonomous` from buttons 0/1/2 (probe: button 2 sent `piloting_mode autonomous`); the README and test claim "publishes nothing" but the test presses no button. Gate mode commands until a successful activate, or apply the valid start-up values at configure; add a real-node test pressing a mode button after the failed activate — `joy_to_helm/joy_to_helm/joy_to_helm.py:207-231,338-362`, `joy_to_helm/test/test_joy_to_helm_real_node.py:229-231`, `joy_to_helm/README.md:52`
- [x] (suggestion) `ros2 param delete` of a `*_axes` list is accepted as `[]` (NOT_SET) and rclpy undeclares the parameter; the next activate raises on `get_parameters`. Reject NOT_SET in `parametersCallback` (start-up `[]` does not pass through it; a file reloaded with `ros2 param load` sends a bool array, checked) — `joy_to_helm/joy_to_helm/joy_to_helm.py:89-92,300-306`
- [x] (suggestion) Setting `allow_differential_drive` false live while in differential mode keeps publishing `differential_drive` (and `helm_drive_button: -1` leaves no way back); reset `drive_mode` to helm when differential is disallowed, with a test — `joy_to_helm/joy_to_helm/joy_to_helm.py:288-289,351-380`
- [x] (suggestion) README live-change example sets `slow_mode_axis -1` before `full_mode_factor 0.6`: in between, throttle under manual control jumps from 0.35x to 1.0x (probe: 0.28 -> 0.8 -> 0.48). Put the factor first and note that live changes act on the next Joy message under manual control — `joy_to_helm/README.md:43-47`
- [x] (suggestion) README "one rejected value rejects the whole request" holds only for atomic sets; `ros2 param set` with several names / `ros2 param load` apply the good ones and reject the bad (callback called per parameter) — `joy_to_helm/README.md:50`
- [x] (suggestion) README "ignored as a whole (no helm, no mode change)" is not what the code does: a piloting_mode command is published before the axes are read, and `helm_drive_button` changes drive mode before a missing differential button raises (old behaviour, now documented wrongly) — `joy_to_helm/README.md:36`, `joy_to_helm/joy_to_helm/joy_to_helm.py:341-362`
- [x] (suggestion) `pick_axis` lets a NaN first axis win over a healthy second stick (comparisons with NaN are false); skip non-finite values — `joy_to_helm/joy_to_helm/joy_to_helm.py:110-117`
- [x] (suggestion) The INTEGER branch for factors in `validateParameter` cannot be reached on a real node (declared static double) and its unit test asserts an unreachable path; drop it or note it. Applying values inside the on-set callback (not a post-set callback) would desync if another on-set callback were added later — `joy_to_helm/joy_to_helm/joy_to_helm.py:273-278,307`

## Implementation
**Status**: complete
**When**: 2026-11-30 19:27 -05:00
**By**: Claude Code Agent (claude-opus-5-5)

**Branch**: feature/issue-439 at `ed1a11aa`
**Addressed**: Local Review (Pre-Push) at `4c7f5a5f` (2026-11-30 19:21 -05:00)
**Commits**: `7f2fdfad`, `a03a7ba6`, `82a52d53`, `3b928a26`, `7df77e89`, `6c524667`, `b4db8523`, `ed1a11aa`

### Actions
- [x] (must-fix) Inactive node sent piloting_mode from default buttons 0/1/2 — `7f2fdfad`, `joy_to_helm/joy_to_helm/joy_to_helm.py` (`applyStartupButtons`). **Host's design choice, for the owner to confirm at the publish checkpoint**: the five button parameters (`manual_button`, `autonomous_button`, `standby_button`, `helm_drive_button`, `differential_drive_button`) are applied at the end of `on_configure`, validated by `validateParameter`; an invalid one is DISABLED (-1) with an ERROR naming it. Configure still returns SUCCESS; `on_activate` still validates everything and fails on any bad value. The alternative (gate all mode commands until a successful activate) was not taken: it would take the pad's standby button away from an inactive node, a safety function that works by design. What else `joystickCallback` does while inactive: the drive-mode buttons latch `drive_mode` (now the configured buttons; differential cannot be selected before a successful activate because `allow_differential_drive` is applied only at activate), and applying the drive buttons at configure also stops a default 9/10 on a short pad from raising IndexError before a mode request is sent; helm/differential_drive are built but the lifecycle publishers drop them. Real-node tests: three mode buttons -1 + `slow_mode_factor: 1.5` -> configure SUCCESS, activate FAILURE, buttons 0/1/2 publish nothing; `standby_button: 5` + `full_mode_factor: -0.5` -> after the failed activate button 5 sends `piloting_mode standby`, button 1 nothing; `autonomous_button: -4` -> disabled, one ERROR, activate still fails; defaults: standby button 1 works before activate. The three new failure tests fail on the previous code. README corrected ("publishes nothing" -> what an inactive node does).
- [x] (suggestion) `ros2 param delete` of a list undeclared it — `a03a7ba6`: callback refuses NOT_SET for the node's own parameters; `validateParameter` still accepts NOT_SET (start-up `[]`); empty bool-array set still accepted. Real-node test (fails on previous code), unit test updated, README.
- [x] (suggestion) Disallowing differential kept differential_drive — `82a52d53`: applying `allow_differential_drive` false returns `drive_mode` to helm (logged). Real-node test with `helm_drive_button: -1` (fails on previous code), README.
- [x] (suggestion) README live-change order — `3b928a26`: factor first, note that each change acts on the next Joy message under manual control.
- [x] (suggestion) README atomic-request wording — `7df77e89`.
- [x] (suggestion) README "ignored as a whole" — `6c524667`: describes the read order and what stays done; `buttonPressed` docstring corrected. Behaviour unchanged.
- [x] (suggestion) `pick_axis` NaN — `b4db8523`: non-finite values skipped; all present non-finite gives 0.0 like a disabled axis (also for a single scalar axis); unit tests; README rows and section. `any_axis_negative` treats NaN as not pulled (slow mode), unchanged; the differential axes are not filtered (out of scope).
- [x] (suggestion) INTEGER factor branch — `ed1a11aa`: one-line comment (unreachable on a real node; owner chose not to accept integers), unit-test docstring note, code kept. On-set versus post-set callback: known limitation, no change (values are applied inside the on-set callback, which would desync if another on-set callback were added later and rejected).

### Verification (Rolling, this machine)
- Module imported: `.../worktrees/issue-project11-rolker-unh_marine_autonomy-439/core_ws/src/unh_marine_autonomy/joy_to_helm/joy_to_helm/joy_to_helm.py`
- `python3 -m pytest -p no:cacheprovider test`: `97 passed`; real-node file `13 passed`, including `test_defaults_declared_applied_and_old_behaviour PASSED` (defaults unchanged).
- `ament_flake8`: `10 files checked`, `No problems found`; `ament_pep257 . test --add-ignore D213`: `No problems found`.
- Jazzy left to CI; only rclpy APIs already used on Jazzy (`get_parameters`, `set_parameters`, `Parameter.Type.NOT_SET`, `has_parameter`).

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-11-30 19:35 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-439 at `28a07b9f`
**Base**: origin/jazzy
**Depth**: Deep (reason: ~1650 lines on the vessel command path (joystick to helm and piloting_mode); lifecycle failure path; whole-diff classification, fix round not lowered)
**Must-fix**: 0 | **Suggestions**: 6
**Round**: 2 | **Ship**: recommended — no must-fix findings; remaining suggestions can be applied or tracked

Ran on Rolling: `97 passed in 0.87s` (worktree module imported); `ament_flake8`: `No problems found`. Real-node probes: a live `standby_button` set to 7 while inactive works at once (button 1 no longer sends), and so does a live set to 3 while active; deactivate then activate keeps the live values, nothing is published on `helm` while inactive; a file with `autonomous_button: -4` + `standby_button: 5` gives -1/5 at configure, activate FAILURE, then after the fix the activate succeeds with 6/5 and button 6 sends `piloting_mode autonomous`; a file with `allow_differential_drive: true` + bad factor gives no differential after the failed activate (helm stays). Must-fix of round 1 confirmed fixed by the existing real-node tests (three mode buttons -1, remapped standby, invalid button). Defaults compared with `origin/jazzy`: identical commands for every finite input (factors 0.35/1.0, rudder negation, buttons 0/1/2/9/10, dropped messages on short arrays; an 8-button pad on defaults sends no standby, as before); only NaN/inf throttle or rudder now gives 0. Jazzy rclpy `_set_parameters_atomically_common` read (`jazzy` branch): on-set callbacks run before a NOT_SET undeclare, as on Rolling, so the delete-refusal test holds there. Cross-model: gemini and codex complete; their differential-NaN and cleanup/re-configure findings are known or deferred, their on-set/post-set finding is the known limitation.

### Findings
- [ ] (suggestion) README says an inactive node cannot select differential before a successful activate, but `allow_differential_drive` set live on an inactive node is applied at once and button 10 then selects differential (probe: drive_mode `differential` while inactive, `differential_drive` published right after activate). Harmless (lifecycle publisher drops while inactive, the operator set it); reword as "not unless `allow_differential_drive` is set live" — `joy_to_helm/README.md:64`
- [ ] (suggestion) "`ros2 param set` with several names" does not exist on Jazzy, the target branch: ros2cli `jazzy` `ros2param/verb/set.py` takes one `parameter_name` and `value`. Say "`ros2 param load` (and, on newer distributions, `ros2 param set` with several names)" or drop it — `joy_to_helm/README.md:57`
- [ ] (suggestion) A wrongly typed start-up value of any statically typed parameter (`manual_button: true`, `manual_button:=1.0`, `allow_differential_drive:=1`) makes configure return ERROR before the joy subscription exists, so the pad has no standby at all; the "checked by the same rules" / "invalid one is disabled" paragraphs cover only values of the right type, and the factor note's "on Rolling" undersells it (static typing rejects on Jazzy too). Same as the old code, so documentation only — `joy_to_helm/README.md:32,59,61`
- [ ] (suggestion) `any_axis_negative` lets a `-inf` slow-mode sample lift the limit to `full_mode_factor` (gemini, codex), unlike `pick_axis`'s non-finite skip; the old code did the same and a joy driver reports [-1, 1], so not a regression; consider `math.isfinite(v) and v < 0` with a unit test — `joy_to_helm/joy_to_helm/joy_to_helm.py:151`
- [ ] (suggestion) `on_activate` returns on the first invalid start-up value, so an operator with several bad entries finds them one activate at a time; log every invalid value, then fail (gemini) — `joy_to_helm/joy_to_helm/joy_to_helm.py:242-248`
- [ ] (suggestion) plan.md still says the node, README and unit tests arrive by the merge unedited and lists one real-node test; the review-driven edits (validation at activate, buttons at configure, thrust -1, delete refusal, NaN skip) are on the timeline only. Update Files to Change/Approach so the plan matches (repo AGENTS.md) — `.agent/work-plans/issue-439/plan.md:28-33`

## Checkpoint
**Status**: complete
**When**: 2026-11-30 19:57 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: publish
**Decision**: publish

Asked: "Publish now (push and open the pull request to `jazzy`), with the mode-button design as it is and F1 to F6 fixed in one round after CI?", with the design stated (on an inactive node the mode buttons are the configured ones, or disabled if invalid; the alternative, blocking all mode commands until activation, would remove the pad's standby on an inactive node). Owner's answer: "Publish; F1 to F6 after CI (Recommended)". So the design stands, and round 2's six suggestions (three README corrections, `-inf` on the slow-mode axis, logging every invalid start-up value before failing, bringing plan.md up to date) are fixed in the first round after CI. Also asked whether to open the configure-after-cleanup follow-up issue; owner's answer: "Open it (Recommended)". Opened as 440.

## Integrated Review
**Status**: complete
**When**: 2026-11-30 20:05 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Reviews-read**: none

**PR**: #441 at `7c879b2`
**Sources**: 2 (Local Review (Pre-Push) @ `28a07b9` (covers 7c879b2 via bookkeeping), CI rollup)
**Cross-source confirmations**: 0
**CI**: all-pass

No hosted review and no conversation comment on the pull request (no Copilot review requested yet). CI: `build-and-test (jazzy)` passed (run 46549390368, first run of this code on Jazzy); `build-and-test (rolling)` skipped by design on a pull request to `jazzy`. All six pre-push suggestions re-checked against the head and still apply; the owner's publish checkpoint decided all six are fixed in the first round after CI.

### Findings
- [x] (suggestion, Local Review (Pre-Push) @ 28a07b9) README says an inactive node cannot select differential before a successful activate, but `allow_differential_drive` set live on an inactive node is applied at once and button 10 then selects differential; reword as "not unless `allow_differential_drive` is set live" — `joy_to_helm/README.md:64`
- [x] (suggestion, Local Review (Pre-Push) @ 28a07b9) "`ros2 param set` with several names" does not exist on Jazzy (ros2cli `jazzy` `set` takes one name and value); say "`ros2 param load` (and, on newer distributions, `ros2 param set` with several names)" or drop it — `joy_to_helm/README.md:57`
- [x] (suggestion, Local Review (Pre-Push) @ 28a07b9) A wrongly typed start-up value of a statically typed parameter makes configure return ERROR before the joy subscription exists (no standby at all); the "checked by the same rules" / "invalid one is disabled" paragraphs cover only values of the right type, and the factor note's "on Rolling" undersells it (Jazzy rejects too). Documentation only — `joy_to_helm/README.md:32,59,61`
- [x] (suggestion, Local Review (Pre-Push) @ 28a07b9) `any_axis_negative` lets a `-inf` slow-mode sample lift the limit to `full_mode_factor`, unlike `pick_axis`'s non-finite skip; use `math.isfinite(v) and v < 0` with a unit test — `joy_to_helm/joy_to_helm/joy_to_helm.py:151`
- [x] (suggestion, Local Review (Pre-Push) @ 28a07b9) `on_activate` returns on the first invalid start-up value, so several bad entries are found one activate at a time; log every invalid value, then fail — `joy_to_helm/joy_to_helm/joy_to_helm.py:242-248`
- [x] (suggestion, Local Review (Pre-Push) @ 28a07b9) plan.md still says the node, README and unit tests arrive by the merge unedited and lists one real-node test; update Files to Change/Approach for the review-driven edits (validation at activate, buttons at configure, thrust -1, delete refusal, NaN skip) — `.agent/work-plans/issue-439/plan.md:28-33`

### False positives

## Checkpoint
**Status**: complete
**When**: 2026-11-30 20:06 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: findings
**Decision**: address

Not asked again: the owner answered this at the publish checkpoint, before the pull request existed. Asked then: "Publish now (push and open the pull request to `jazzy`), with the mode-button design as it is and F1 to F6 fixed in one round after CI?" His answer: "Publish; F1 to F6 after CI (Recommended)". CI has since passed on `7c879b2` (joy_to_helm: 97 passed on Jazzy; 2207 tests, 0 failures). The six open boxes of the Integrated Review are those six.

## Implementation
**Status**: complete
**When**: 2026-11-30 20:08 -05:00
**By**: Claude Code Agent (claude-opus-5-5)

**PR**: #441 at `404b22a`
**Addressed**: Integrated Review at `7c879b2` (2026-11-30 20:05 -05:00)
**Commits**: 452d616, 3cc3fdc, b2cf796, ab4b601, 6b547d5, 404b22a

### Actions
- [x] README: an inactive node selects differential once `allow_differential_drive` is set live — `joy_to_helm/README.md` (452d616)
- [x] README: multi-name `ros2 param set` named only for newer distributions; `ros2 param load` for Jazzy — `joy_to_helm/README.md` (3cc3fdc)
- [x] README: a wrongly typed start-up value of a statically typed parameter fails configure (no joy subscription, no standby); the validation paragraphs now say they cover values of the right type; factor note says "on Jazzy and Rolling" (checked rclpy `jazzy` branch: `declare_parameters` raises `InvalidParameterTypeException` on a wrongly typed override of a static parameter) — `joy_to_helm/README.md` (b2cf796)
- [x] `any_axis_negative` skips non-finite values (`math.isfinite(v) and v < 0`), so a `-inf` slow-mode sample keeps slow mode; two unit tests — `joy_to_helm/joy_to_helm/joy_to_helm.py:141` (ab4b601)
- [x] `on_activate` logs every invalid start-up value, then fails once; real-node test with two bad values names both (the existing one-bad-value test still sees exactly one ERROR line) — `joy_to_helm/joy_to_helm/joy_to_helm.py:242` (6b547d5)
- [x] plan.md Approach (new step 3a) and Files to Change brought up to date with the review-driven edits — `.agent/work-plans/issue-439/plan.md` (404b22a)

### Verification (Rolling, this machine)
- Module imported from the worktree (`.../joy_to_helm/joy_to_helm/joy_to_helm.py`).
- `python3 -m pytest -p no:cacheprovider test`: 100 passed in 0.86s (97 before + 3 new).
- Real-node default test re-run: `test_defaults_declared_applied_and_old_behaviour` 1 passed.
- `ament_flake8`: 10 files checked, No problems found. `ament_pep257 . test --add-ignore D213`: rc 0.
- Jazzy is checked by CI after the host's push.

## Local Review
**Status**: complete
**When**: 2026-11-30 20:19 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: changes-requested

**PR**: #441 at `596bb94a`
**Depth**: Deep (reason: cold read, cross-model only: codex, per handoff)
**Must-fix**: 1 | **Suggestions**: 2
**CI**: build-and-test (jazzy) pass (10m45s); build-and-test (rolling) skipping
**Local tests (Rolling, worktree code)**: 100 passed in 0.87s

Codex ran (title, URL and diff only). Its findings 1 (wrong-typed start-up factor fails configure) and 3 (configure after cleanup fails) restate known items tracked in #440 and are not counted. The lead judged finding 2 a must-fix: the behavior is the same as before the change with the default buttons (the base read buttons 9 and 10 before publishing), but the buttons are now configurable and the fix is a mechanical reorder.

### Findings
- [x] (must-fix) A drive-mode button index the pad does not report (e.g. differential_drive_button beyond msg.buttons, read even while differential drive is disallowed) raises IndexError before the piloting_mode publish, so a standby/manual/autonomous press in the same message is dropped; publish the state request before reading the drive-mode buttons (or guard them), and add a test — `joy_to_helm/joy_to_helm/joy_to_helm.py:426`
- [x] (suggestion) The node now imports rcl_interfaces (ParameterDescriptor, ParameterType, SetParametersResult) but package.xml has no `<depend>rcl_interfaces</depend>` — `joy_to_helm/package.xml:12`
- [x] (suggestion) README says any slow-mode axis below zero gives full speed; the code needs a finite negative value (-inf keeps slow mode); say so in the table and the Slow Mode section — `joy_to_helm/README.md:20`

## Implementation
**Status**: complete
**When**: 2026-11-30 20:23 -05:00
**By**: Claude Code Agent (claude-opus-5-5)

**PR**: #441 at `39549d2f`
**Addressed**: Local Review at `596bb94a` (2026-11-30 20:19 -05:00)
**Commits**: ea8a593a, c3a7a365, 39549d2f

### Old behaviour on `origin/jazzy` for a short pad
The old `joystickCallback` read `msg.buttons[manual]`, `[autonomous]`, `[standby]`, then `msg.buttons[9]`, then `msg.buttons[10] and self.allow_differential_drive` (button 10 read first, so even while differential drive was disallowed), and only then published `piloting_mode`; the whole body sat in `try/except IndexError: pass`. A pad reporting 10 or fewer buttons therefore raised IndexError on button 10 (or 9) before the publish, and its standby, manual and autonomous presses were silently dropped on every message, and no helm was ever sent. So item 1 fixes old behaviour that this change carried over (and made reachable through other indices), not something this change introduced.

### Actions
- [x] (must-fix) Mode request dispatched before the drive buttons are read; the differential-drive button is read only while `allow_differential_drive` is true (`and` order swapped). The rule for a missing enabled index is unchanged (reading stops there, what came before stays done); only the order moved. Now, with a pad lacking buttons 9 and 10: standby, manual and autonomous are published (that message's helm is still dropped by the missing helm-drive button); with a 10-button pad and differential disallowed, the mode is sent and helm is driven. Real-node tests: 6 parametrised short-pad cases (standby/manual/autonomous x differential allowed/disallowed), the 10-button disallowed case, and a full-pad case showing mode and drive buttons unchanged. README read-order paragraph rewritten to the new order — `joy_to_helm/joy_to_helm/joy_to_helm.py:417`, `joy_to_helm/README.md:36` (ea8a593a)
- [x] (suggestion) `<depend>rcl_interfaces</depend>` added, same tag kind as rclpy and sensor_msgs — `joy_to_helm/package.xml:13` (c3a7a365)
- [x] (suggestion) README table rows (`slow_mode_axes`, both factors), the Slow Mode section and the axis-list paragraph now say a finite value below zero is needed; NaN or -inf keeps slow mode — `joy_to_helm/README.md:20` (39549d2f)

### Verification
- `source .../issue-project11-rolker-unh_marine_autonomy-439/env.sh`; `export PYTHONPATH=$PWD/joy_to_helm:$PYTHONPATH`; module path: `.../core_ws/src/unh_marine_autonomy/joy_to_helm/joy_to_helm/joy_to_helm.py`
- `cd joy_to_helm && python3 -m pytest -p no:cacheprovider test`: `108 passed` (100 before, 8 new); real-node default test `test_defaults_declared_applied_and_old_behaviour`: `1 passed`
- `ament_flake8`: `10 files checked / No problems found`; `ament_pep257 . test --add-ignore D213`: `No problems found`

## Local Review
**Status**: complete
**When**: 2026-11-30 20:30 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**PR**: #441 at `f56806a9`
**Depth**: Deep (reason: whole-diff classification, ~1900 lines on the vessel command path; fix round ea8a593a, c3a7a365, 39549d2f reviewed in depth, cross-model gemini+codex over the whole PR)
**Must-fix**: 0 | **Suggestions**: 4

Verified: 108 passed (Rolling, real node); ament_flake8 clean; xmllint clean; differential probe old (596bb94a) vs new callback on 160 random 200-message sequences (11/12-button pads, differential allowed/disallowed, held buttons): published topics, content, order, state and drive_mode identical; CI build-and-test (jazzy) pass at f56806a9 (2218 tests, 0 failures; rolling job skipped). Cross-model: codex and gemini complete; their differential-NaN, cleanup/re-configure, on-set-callback, inactive mode-button and integer-factor items are settled; gemini's "[] in ros2 param load arrives NOT_SET" is false (rclpy parameter_dict_from_yaml_file types [] as a bool array).

### Findings
- [ ] (suggestion) A manual or autonomous button index the pad does not report still ends the message before standby is read (pre-existing order, documented); reading each mode button tolerantly, or standby first, would keep standby on a short or mis-indexed pad, the reasoning ea8a593a applied to the drive buttons (codex and gemini both raised it) — `joy_to_helm/joy_to_helm/joy_to_helm.py:420`
- [ ] (suggestion) A pad short of helm_drive_button can now switch to manual while every helm is dropped with nothing logged; a throttled warning naming the missing index would tell the operator — `joy_to_helm/joy_to_helm/joy_to_helm.py:464`
- [ ] (suggestion) std_msgs is imported (String) but not declared in package.xml, the same gap c3a7a365 closed for rcl_interfaces (pre-existing) — `joy_to_helm/package.xml:13`
- [ ] (suggestion) slow_mode_factor and full_mode_factor are validated independently, so slow above full is accepted and releasing the trigger then raises throttle (codex); an operator configuration, not ordinary input — `joy_to_helm/joy_to_helm/joy_to_helm.py:337`

## Integrated Review
**Status**: complete
**When**: 2026-11-30 20:32 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Reviews-read**: none

**PR**: #441 at `f56806a9`
**Sources**: 2 (Local Review @ `f56806a` (covers d78dce1 via bookkeeping), CI rollup)
**Cross-source confirmations**: 0
**CI**: all-pass

Second triage. No hosted review and no conversation comment on the pull request. Copilot was not requested: it answered today on another of the owner's pull requests that it could not review ("insufficient remaining quota"). CI at `f56806a9`: `build-and-test (jazzy)` passed in 7m25s (2218 tests, 0 errors, 0 failures, 180 skipped); `build-and-test (rolling)` skipped by design on a pull request to `jazzy`. The first triage's six findings were fixed, and the cold read's must-fix and two suggestions answered (`ea8a593a`, `c3a7a365`, `39549d2f`); the PR-mode Local Review at `f56806a9` approved with four suggestions, each re-checked against the code below and still applying. All four are valid; the owner decides at the next checkpoint whether each is fixed here or carried to #440 (which holds the lifecycle and wrong-type start-up items).

### Findings
- [x] (suggestion, Local Review @ f56806a) A manual or autonomous button index the pad does not report still ends the message before standby is read (pre-existing order, documented): `buttonPressed` raises IndexError on the manual/autonomous read and `joystickCallback` swallows it before the standby read; reading each mode button tolerantly, or standby first, would keep standby on a short or mis-indexed pad — `joy_to_helm/joy_to_helm/joy_to_helm.py:420` (deferred: carried to issue 440 (owner, merge answer 2026-11-30))
- [x] (suggestion, Local Review @ f56806a) A pad short of `helm_drive_button` can switch to manual (the mode request now goes out first) while every helm is then dropped by the swallowed IndexError with nothing logged; a throttled warning naming the missing index would tell the operator — `joy_to_helm/joy_to_helm/joy_to_helm.py:464` (deferred: carried to issue 440 (owner, merge answer 2026-11-30))
- [x] (suggestion, Local Review @ f56806a) `std_msgs` is imported (`String`, line 49) but not declared in package.xml, the same gap `c3a7a365` closed for `rcl_interfaces` (pre-existing); add `<depend>std_msgs</depend>` — `joy_to_helm/package.xml:13` (deferred: carried to issue 440 (owner, merge answer 2026-11-30))
- [x] (suggestion, Local Review @ f56806a) `slow_mode_factor` and `full_mode_factor` are validated independently (each in [0, 1]), so slow above full is accepted and releasing the slow-mode trigger then raises throttle; an operator configuration, not ordinary input, but nothing prevents it in the field; reject or warn when slow > full — `joy_to_helm/joy_to_helm/joy_to_helm.py:337` (deferred: carried to issue 440 (owner, merge answer 2026-11-30))

### False positives

## Checkpoint
**Status**: complete
**When**: 2026-11-30 20:41 -05:00
**By**: Claude Code Agent (claude-fable-5-2)
**Decided-by**: owner
**After**: findings
**Decision**: merge

Asked: "Merge pull request 441 into `jazzy` with a merge commit, with F1 to F4 added to follow-up issue 440 as a comment?" (F1: a manual or autonomous button index the pad lacks ends the message before standby is read; F2: a pad short of `helm_drive_button` drops every helm with nothing logged; F3: `std_msgs` not declared in package.xml; F4: slow factor above full factor is accepted), with CI passing on `f56806a9`, Copilot not requested (out of quota that day), and the Codex cold read done, its must-fix fixed and re-reviewed. Owner's answer: "Merge; carry F1 to F4 to issue 440 (Recommended)". Posted on issue 440 as a comment. Issue 439 stays open for the `rolling` pull request.
