# Plan: Follow-ups from the Rolling port of mission_manager: intermittent integration tests, test and CI gaps

## Issue

https://github.com/rolker/unh_marine_autonomy/issues/433

## Context

Six follow-ups from #419/#432 (part of #415). The issue review (ae6cc18e) and host checkpoint (0840edc8) split delivery within this issue: PR 1 is item 1 (the flake), PR 2 is items 2-5, item 6 is a verification task recorded in progress.md. The done_hover "Goal rejected" observation and CAMP-to-mission_manager command handling stay with the deferred review; they are not touched here.

## Approach

**PR 1: item 1, the intermittent integration tests** (five launch tests under `marine_autonomy_integration_tests/test/`)

1. **Fail-fast `get_state` check in `setUp`, its own first commit.** Add a shared helper in `marine_autonomy_integration_tests/marine_autonomy_integration_tests/` (e.g. `lifecycle_check.py`) that calls `/mission_manager/get_state` and returns the state label. Each test's `setUp` calls it after discovery and fails with a message naming the node and its state ("mission_manager is 'inactive', expected 'active': activate was not requested or failed"). No behaviour change yet; this makes the next flake diagnosable and is evidence for choosing the fix.
2. **Fix the activation.** Replace the launch-side `LifecycleTransition` driven by the volatile `transition_event` topic with the test node requesting configure then activate by `change_state` service call in `setUp`, waiting for each result (services are acknowledged, so a missed discovery shows as a timeout, not a silent skip). Remove `LifecycleTransition` from the five launch descriptions. If the owner prefers to keep launch-driven activation, the alternative is `LifecycleNode` with `autostart`-style events; the service-call route is the plan because it needs no matching of a volatile topic.
3. **The 2 s `on_activate` wait.** `updateNavigator()` calls `navigator_client.wait_for_server(timeout_sec=2.0)` in `on_activate`, and the mock navigator is launched after the transition. In the tests, make the activate request wait until the mock navigator's `run_tasks` action server is up (`ActionClient.wait_for_server` from the test node before calling activate). Do not change `mission_manager.py`'s wait: that is the production command path and belongs to the deferred review.
4. **Discovery-gate gap.** In `test_mission_command_flow.py` the gate checks `send_command_pub` has a subscriber (sender) and the heartbeat has a publisher, but not the sender-to-receiver-to-test-node link. Add: the `marine/mission_manager/command` subscription has a publisher (receiver is up). Apply the equivalent per-test gate where the other four tests rely on one.
5. **Show the flake rate, before and after.** A small script in the scratchpad (not committed) runs `colcon test --packages-select marine_autonomy_integration_tests` N times and counts failures. Before: baseline on `rolling` at N=100 (issue figures were 1/12 and 0/80 locally, ~3/100 in Jazzy CI, so 100 runs is only weakly informative; use 200 if time allows). After: the same N on the fixed branch, with a run count and failure count in the PR description. A count of 0/N after is evidence, not proof; the PR says so. Also report the step-1 check's output for any failure. This is the same family as rolker/ben_project11#35 (a discovery race at bringup); link it in the PR and take its mechanism hints, but do not duplicate its measurements or fix its Nav2 bringup.
6. Both CI jobs (Jazzy, Rolling) run these tests; check both go green on the PR.

**PR 2: items 2-5** (one commit per item)

7. **Item 2, DDS isolation.** Give each launch test its own `ROS_DOMAIN_ID` (via a small helper that picks a domain from the test name, set before `rclpy.init`, and passed to launched nodes with `additional_env`). Keep it small; no collision exists today, so the value is protection against future ones. Domains must stay within the safe range (0-101) and avoid the default 0. Drop this item if the helper grows past ~20 lines.
8. **Item 3, strict mock loggers.** In `mission_manager/mission_manager/test/test_camp_interface.py` and `test_camp_interface_utils.py`, replace `MagicMock()` loggers with `MagicMock(spec=<rclpy RcutilsLogger>)` (`rclpy.impl.rcutils_logger.RcutilsLogger`), so a call to a removed method raises. Add one test that asserts the strict mock rejects `logger.warn`.
9. **Item 5, cmake_minimum_required.** Raise `marine_autonomy_integration_tests/CMakeLists.txt` (3.5.1) and `mission_manager_interfaces/CMakeLists.txt` (3.8) to the version the repo's other packages use (check with grep; 3.8 or higher). Build both on Rolling to confirm the warning is gone.
10. **Item 4, zero-test guard (workflow change, separate final commit).** Copy the "Python tests ran" step from rolker/unh_marine_simulation `.github/workflows/ci.yml` (lines ~131-160 and ~238-265): a python3 snippet that parses `build/<pkg>/pytest.xml`, counts tests minus skipped minus errors, and fails on 0. Point it at `build/mission_manager/pytest.xml`, in the Rolling job (and Jazzy if the owner wants). Kept as its own commit so it can be dropped or split off.

**Item 6, verification task (no code)**

11. Record in progress.md, once PR 1 is merged and nav#127 gives a working real navigator on Rolling: launch the ben sim on Rolling with the real navigator and `mission_manager`, send one mission through CAMP or `marine/mission_manager/command`, and confirm the navigator accepts the goal and the heartbeat shows `Navigator=active`. Note the result (and any rejection) in progress.md and on ben_project11#35 / nav#127; no PR. Not blocking items 1-5.

## Files to Change

| File | Change |
|------|--------|
| `marine_autonomy_integration_tests/marine_autonomy_integration_tests/lifecycle_check.py` | New: `get_state` check and configure/activate helper |
| `marine_autonomy_integration_tests/test/test_mission_*.py` (5) | setUp check, service-driven activation, wait for navigator, discovery gate, domain id |
| `marine_autonomy_integration_tests/CMakeLists.txt` | cmake_minimum_required |
| `mission_manager_interfaces/CMakeLists.txt` | cmake_minimum_required |
| `mission_manager/mission_manager/test/test_camp_interface*.py` | Strict logger mocks |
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
| Test what you change | Fail-fast check lands first; the fix is judged by before/after run counts |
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
| Activation moves into the tests | All five launch tests, not only command_flow | Yes |
| CI workflow guard | Both jobs' step lists | Yes (Rolling; Jazzy by owner choice) |
| mission_manager.py `on_activate` wait | Production path, deferred CAMP review | No, out of scope |

## Open Questions

- Owner yes needed for the CI workflow change (item 4): add the guard to the Rolling job only, or both jobs?
- Does the owner accept test-node-driven configure/activate (step 2) over keeping launch-driven activation?
- Local baseline of 100-200 colcon runs takes time and needs the Rolling layers rebuilt; run when they are back.

## Estimated Scope

Two PRs (PR 1 item 1; PR 2 items 2-5) plus a recorded verification task for item 6.
