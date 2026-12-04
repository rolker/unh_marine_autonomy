# Plan: Follow-ups from the Rolling port of mission_manager: intermittent integration tests, test and CI gaps

## Issue

https://github.com/rolker/unh_marine_autonomy/issues/433

## Context

Six follow-ups from #419/#432 (part of #415). The issue review (ae6cc18e) and host checkpoint (0840edc8) split delivery within this issue: PR 1 is item 1 (the flake), PR 2 is items 2-5, item 6 is a verification task recorded in progress.md. The done_hover "Goal rejected" observation and CAMP-to-mission_manager command handling stay with the deferred review; they are not touched here.

## Approach

**PR 1: item 1, the intermittent integration tests.** Launch-driven activation stays: `mission_manager_launch.py` uses the same `LifecycleTransition` (activate is emitted only when the configure `StateTransition` arrives on the volatile `transition_event` topic), so the race is a production race too and the tests must keep exercising it (Plan Review af02527d, finding 1). Steps 1-4 are separate commits in this order; records are their own commits.

1. **Fail-fast check, first commit.** A shared helper in `marine_autonomy_integration_tests/marine_autonomy_integration_tests/lifecycle_check.py`: poll `/mission_manager/get_state` for a bounded time of about 10 s (the launch has already requested configure and activate before the test starts; if 10 s proves too short on a loaded CI runner, raise the ctest TIMEOUT instead of lengthening the wait, and say so in the PR). If not `active`, fail with a message naming the node and its state. No other behaviour change; the next flake is then diagnosable.
2. **Verifying fallback, second commit.** Extend the helper: when the bounded wait ends with the node not `active`, log a neutral marker that names the state the node was found in (`activation check: found state=<label>`), then request only the missing transitions by `change_state` (configure only if `unconfigured`, then activate). If the node is mid-transition (`configuring`, `activating`), wait rather than request. Success is a final `get_state` reading of `active`, not the `change_state` response; fail if it is not. Run it once per class from `setUpClass` (never configure in every `setUp`; setUp runs before each of the 13 test methods and configure from `active` is invalid). A missed activation is then counted in the logs without failing unrelated assertions.
3. **Navigator ordering, third commit.** Put `mock_nav_node` before `mm_node` in each launch description and gate the class setup on the `run_tasks` action server being available. The production 2 s `wait_for_server` in `mission_manager.py` is untouched.
4. **Wider discovery gate, fourth commit.** In `test_mission_command_flow.py` only, `_wait_for_discovery` also requires `count_subscribers('marine/command') > 0` (receiver up) and `count_subscribers('marine/mission_manager/command') >= 2` (mission_manager plus the test node). Graph counts do not prove matching; the PR says so. The four navigation tests keep their existing gate.
5. **Measurement.** A counted loop of 50 runs of `colcon test --packages-select marine_autonomy_integration_tests --ctest-args -R test_mission_command_flow` (no `--retest-until-fail`). After each run, copy that test's launch_test log (the next run overwrites it; the implementer finds it under the package's `log/latest_test/` or `build/marine_autonomy_integration_tests/` output) to a numbered file, then count failures and the `activation check: found state=` marker (any state other than `active`) across the copies. Take "before" on PR 1's first commit (the fail-fast check only, so the failure message names the state) and "after" on the full branch; report run counts, failures and marker counts in the PR. State plainly: CI rate about 3/100, local 1/12 and 0/80, so the "before" series may show nothing (at 3%, 0/50 happens about 22% of the time); the marker count is the sharper signal. The sequential loop does not need the domain change, so DDS isolation stays in PR 2; load (`stress-ng`) is optional, and parallel copies would need item 2 first. Link rolker/ben_project11#35 (same family, discovery race at bringup); do not repeat its measurements. Check both CI jobs on the PR.

**PR 2: items 2-5, one commit per item, in this order.**

6. **Item 2, DDS isolation.** A fixed `ENV ROS_DOMAIN_ID=<n>` per launch test in `CMakeLists.txt`, passed through `add_launch_test` to `ament_add_test`, five distinct values in 1-101, no Python helper (it covers the whole `launch_test` process, including launch_ros's own node that runs the `LifecycleTransition` handlers). Check that the second `ENV` merges with the macro's own `PYTHONDONTWRITEBYTECODE=1`: after configuring, run `ctest -N -V` (or read the test's `ENVIRONMENT` property from `CTestTestfile.cmake`) and confirm both variables appear. If only one does, fall back to `set_tests_properties(<test> PROPERTIES ENVIRONMENT "ROS_DOMAIN_ID=<n>;PYTHONDONTWRITEBYTECODE=1")` (names as the macro defines them). Lands before any load-based or parallel measurement; PR 1's sequential measurement does not need it. Rolling's `rmw_test_fixture` isolation is not used because Jazzy lacks it.
7. **Item 3, strict mock loggers.** Use #432's explicit list: `MagicMock(spec=['debug', 'info', 'warning', 'error', 'fatal'])` for every logger mock in `mission_manager/mission_manager/test/test_camp_interface.py` (lines 105, 196, 252, 477 and the like) and `test_camp_interface_utils.py:79`. Not `RcutilsLogger`: `rclpy` is a MagicMock in `sys.modules` there. Add a test that `logger.warn` raises AttributeError.
8. **Item 5, cmake_minimum_required.** Set 3.10 in `marine_autonomy_integration_tests/CMakeLists.txt` (3.5.1) and `mission_manager/mission_manager_interfaces/CMakeLists.txt` (3.8); CMake 4 warns below 3.10. Other packages (marine_autonomy, helm_manager at 3.5.1; eight more at 3.8) stay and the PR says so. Build both on Rolling to confirm the warning is gone.
9. **Item 4, zero-test guard, last and separate commit (owner's yes needed).** Copy the "Python tests ran" step from rolker/unh_marine_simulation `ci.yml` (parses the pytest.xml, counts tests minus skipped minus errors, fails on a missing file or zero, `if: always()`), pointed at `mission_manager`'s `build/mission_manager/pytest.xml`. Adapt `working-directory` per job: `../ws` in the Rolling job, `../jazzy_ws` in the Jazzy job. Edits `.github/workflows/ros-base-docker.yml`.

**Item 6, verification task (no code).** After PR 1 and once nav#127 gives a working real navigator on Rolling: launch the ben sim on Rolling with the real navigator and `mission_manager`, send one mission through CAMP or `marine/mission_manager/command`, confirm the navigator accepts the goal and the heartbeat shows `Navigator=active`. Record the result in progress.md and on nav#127 / ben_project11#35. No PR.

## Files to Change

| File | Change |
|------|--------|
| `marine_autonomy_integration_tests/marine_autonomy_integration_tests/lifecycle_check.py` | New: bounded `get_state` wait, marker, missing-transition fallback |
| `marine_autonomy_integration_tests/test/test_mission_*.py` (5) | setUpClass check, navigator ordering, wider discovery gate |
| `marine_autonomy_integration_tests/CMakeLists.txt` | Per-test `ENV ROS_DOMAIN_ID`; cmake_minimum_required 3.10 |
| `mission_manager/mission_manager_interfaces/CMakeLists.txt` | cmake_minimum_required 3.10 |
| `mission_manager/mission_manager/test/test_camp_interface*.py` | Strict logger spec list |
| `.github/workflows/ros-base-docker.yml` | Zero-test guard step (needs owner yes) |

## Prior Art

rolker/unh_marine_simulation's workflow zero-test guard is copied for item 4. rolker/ben_project11#35 is the same kind of discovery race at bringup; its findings inform item 1 and its measurements are not repeated. `unittest.mock.create_autospec`/`spec=` is the standard way to get a strict mock. Nothing else new is being built.

## Serves

Project goal: none written down; supports uma#396 milestone 3 (a basic mission runs end to end in the ben sim on Rolling). Design section: none.

## Design Picture

No change to the design picture.

## Principles Self-Check

| Principle | Consideration |
|---|---|
| Test what you change | Fail-fast check lands first; launch activation stays under test; the missed-activation marker is counted |
| Only what's needed | Item 2 has no current collision; kept small and droppable |
| Small, focused changes | Two PRs plus a verification task; the CI change is its own commit |

## ADR Compliance

| ADR | Triggered | How addressed |
|---|---|---|
| ADR-0013 | Yes | Plan Authored entry in progress.md |
| Others | No | Project-level test and CI work |

## Consequences

| If we change... | Also update... | Included in plan? |
|---|---|---|
| Launch-driven activation kept | Tests keep exercising production's path | Yes |
| Five launch tests | All five get the setup, ordering and gate changes | Yes |
| CI workflow guard | Rolling and Jazzy `working-directory` differ | Yes |
| mission_manager.py `on_activate` wait | Production path, deferred CAMP review | No, out of scope |
| Production launch shares the race | See observation below | No, for the owner |

## Open Questions

- Owner: yes to the zero-test guard (item 4), and in which jobs (Rolling only, or both)?

## Observation for the owner (out of scope here)

The production `mission_manager_launch.py` uses the same `LifecycleTransition` handlers, so it shares the missed-activation race. Also, with `respawn=True` and one-shot (`handle_once`) launch handlers, a respawned mission_manager is never reconfigured. This is a bringup question related to the launch manager design, not the deferred CAMP command set; it is not fixed or filed here.

## Estimated Scope

Two PRs (PR 1 item 1; PR 2 items 2-5) plus a recorded verification task for item 6.
