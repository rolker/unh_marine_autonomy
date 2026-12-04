---
issue: 433
---

# Issue #433 — Follow-ups from the Rolling port of mission_manager: intermittent integration tests, test and CI gaps

## Issue Review
**Status**: complete
**When**: 2026-12-04 14:21 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)

**Issue**: #433

### Scope Assessment

**Well-scoped?** No, as one PR: six unrelated items. Items 1-3 are test work, 4-5 small CI/build edits, 6 a verification run.
**Right repo?** Yes, all in rolker/unh_marine_autonomy.
**Serves**: none written down; supports uma#396 milestone 3 (basic mission end to end in the ben sim on Rolling). Design section: none.
**Design picture?** No change.
**Dependencies**: Part of #415. Item 6 depends on the real navigator on Rolling (nav#127).

### Principle Alignment

| Principle | Status | Notes |
|---|---|---|
| Only what's needed | Watch | Item 2 found no actual collision today; do only if cheap. |
| Test what you change | Action needed | Item 1 is not reproduced. Add the fail-fast get_state check in setUp first so the next failure is diagnosable. |

### ADR Applicability

| ADR | Triggered | Notes |
|---|---|---|
| ADR-0013 | Yes | This entry. |

### Consequences

- Item 4's guard should copy rolker/unh_marine_simulation's workflow guard.
- Item 1 fix touches launch description and test setup; check both CI jobs.
- nav#127 observation (done_hover sent ~1 s after navigator configured, "Goal rejected", no retry) resembles item 1's on_activate/navigator timing but is on the deferred CAMP-to-mission_manager path, which #433 excludes. Not in scope.

### Recommendations

- Split: one PR for item 1, one for items 2-5, item 6 as a verification task.
- For item 1, land the fail-fast check in setUp first, then choose the fix; cover the 2 s on_activate wait and the discovery-gate gap.
- Record the done_hover "Goal rejected" observation on the deferred CAMP-to-mission_manager review, not in #433.

### Actions
- [ ] Item 1 is not reproduced. Add the fail-fast get_state check in setUp first so the next failure is diagnosable.
- [ ] Split: one PR for item 1, one for items 2-5, item 6 as a verification task.
- [ ] For item 1, land the fail-fast check in setUp first, then choose the fix; cover the 2 s on_activate wait and the discovery-gate gap.
- [ ] Record the done_hover "Goal rejected" observation on the deferred CAMP-to-mission_manager review, not in #433.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 14:21 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: proceed, no scope change. Delivered in parts within this issue: PR 1 item 1 (the flake: fail-fast get_state check in setUp first, then the activation/on_activate wait/discovery-gate fix), PR 2 items 2-5, item 6 a verification task recorded in progress. The done_hover "Goal rejected" observation stays with the deferred CAMP→mission_manager review, not here)
**After**: issue-actions
**Decision**: proceed

## Plan Authored
**Status**: complete
**When**: 2026-12-04 14:40 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Plan**: `.agent/work-plans/issue-433/plan.md` at `46139c5d`

Two PRs: PR 1 (item 1) lands a fail-fast get_state check in setUp, then test-node-driven configure/activate, a wait for the mock navigator and a wider discovery gate, with before/after run counts (same family as ben_project11#35); PR 2 covers items 2-5, the CI zero-test guard as a separate commit needing the owner's yes. Item 6 is a verification task: launch the ben sim on Rolling with the real navigator once nav#127 allows, send one mission, confirm Navigator=active, and record the result here and on nav#127.

## Plan Review
**Status**: complete
**When**: 2026-12-04 14:24 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: needs-work

**Issue**: #433 — Follow-ups from the Rolling port of mission_manager: intermittent integration tests, test and CI gaps
**Plan**: `.agent/work-plans/issue-433/plan.md` at `46139c5d`
**Branch**: `feature/issue-433`

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | Two PRs plus a verification task, as the checkpoint (0840edc8) decided. |
| Issue alignment | Needs work | All six items covered and the issue review's actions are addressed. Serves: "Project goal: none written down; supports uma#396 milestone 3 (a basic mission runs end to end in the ben sim on Rolling). Design section: none." Items 3 and 5 as written would not do what the issue asks (findings 4, 5). |
| File targeting | Good | Right files; the CI file is `.github/workflows/ros-base-docker.yml`. |
| Consequences | Needs work | Missing: the production launch shares the race the test fix removes (finding 1); the domain helper interacts with launch's own node (finding 3). |
| Principle alignment | Needs work | "Test what breaks": PR 1's fix would make the tests stop exercising production's activation path. "Look for prior art": #432's list-spec loggers and Rolling's `ament_cmake_ros` isolation were not considered. |
| ADR compliance | Good | ADR-0013 only. |
| ROS conventions | Needs work | Lifecycle bringup and DDS isolation, findings 1 and 3. |

### Findings

1. **[Principle alignment / ROS conventions] PR 1 step 2 stops testing what production does.** `mission_manager/mission_manager/launch/mission_manager_launch.py` brings the node up with the same `LifecycleTransition` (configure then activate). In launch_ros (`utilities/lifecycle_event_manager.py`), configure goes out after `wait_for_service`, but activate is emitted only when the configure `StateTransition` arrives on the volatile `transition_event` topic (depth 10). So the race in item 1 is a production race, not only a test race. `LifecycleNode(autostart=True)` expands to the same `LifecycleTransition`, so the plan's named alternative fixes nothing. Moving activation into the test node would make the tests green while hiding the race a real bringup hits. Keep the launch-driven activation. In `setUp`, poll `get_state` up to a bound. If the node is still not `active`, log a distinctive marker ("launch activation missed: state=<label>"), request only the missing transitions by `change_state`, check that it reaches `active`, and fail if it does not. The missed activation is then counted and visible in the logs without failing unrelated assertions. Separately, tell the owner about the production exposure: it is a bringup issue, not the deferred CAMP command set. Also `respawn=True` plus `handle_once` handlers means a respawned production mission_manager is never reconfigured.
2. **[Approach] Activation must be idempotent and must not run per test.** `setUp` runs before every test method (4, 2, 3, 2 and 2 tests). Calling configure then activate on every `setUp` fails from the second test on, because configure from `active` is invalid. Do it once in `setUpClass`, or check the state first and request only the missing transitions.
3. **[ROS conventions] Item 2's domain helper is fragile. Domain-scoped isolation is fine under `ROS_AUTOMATIC_DISCOVERY_RANGE`.** A domain id isolates under every range (SUBNET by default, or LOCALHOST), and 1–101 is safe for Fast DDS and Cyclone. The problem is the plumbing. Setting the domain "before `rclpy.init`" in the test plus `additional_env` on each launched node leaves launch_ros's own node (`get_ros_node`, which runs the `LifecycleTransition` handlers) on whatever domain the runner process had when it initialized. If finding 1 is taken, that splits launch's node from mission_manager and activation never happens. Set it once for the whole `launch_test` process instead: a fixed `ENV ROS_DOMAIN_ID=<n>` per test, passed through `add_launch_test`'s unparsed arguments to `ament_add_test`, with five fixed values in CMakeLists.txt and no Python helper. Check that a second `ENV` merges with the macro's own `PYTHONDONTWRITEBYTECODE=1`. Rolling's `ament_cmake_ros` also offers `rmw_test_fixture` isolation (`run_test_isolated.py`), but Jazzy lacks it and both jobs run these tests, so fixed ids are simpler. If a hash is used anyway, it must not be Python's salted `hash()`.
4. **[Issue alignment] Item 3's spec source does not work and would not catch `warn`.** `mission_manager/test/conftest.py` and `test_camp_interface.py` put a `MagicMock` in `sys.modules['rclpy']`, so `rclpy.impl.rcutils_logger.RcutilsLogger` either cannot be imported or is itself a MagicMock, which accepts anything. On Jazzy the real class still has `warn` as a deprecated alias, so even a real spec would not fail there. Copy #432's form, `MagicMock(spec=['debug', 'info', 'warning', 'error', 'fatal'])`, for every logger mock in `test_camp_interface.py` (lines 105, 196, 252, 477 and the like) and `test_camp_interface_utils.py:79`. The self-test that `logger.warn` raises is fine as an extra.
5. **[Issue alignment] Item 5's target version is wrong.** CMake 4 warns for any minimum below 3.10. `mission_manager_interfaces` is already at 3.8, which is also "the version the repo's other packages use" (10 of 14). Raising "to 3.8" changes nothing there. Use 3.10 (or `3.10...3.x`) for the two packages named. Twelve other packages are below 3.10 as well; leave them, or say so in the PR.
6. **[Approach] The flake-rate measurement costs too much and shows too little.** The five launch tests have 13 test methods with 10–45 s timeouts. One passing `colcon test` of the package is roughly 1–2 min, so 100 runs take about 2–3 h and 200 take 4–6 h, doubled for before and after. The rates: CI about 3/100, local 1/12 and 0/80. At p=0.03, 0/100 happens 4.8% of the time by chance, so 0/100 after a fix is about 95% evidence the rate fell. Locally, the before series may also show 0/100, which proves nothing. Cheaper and sharper options:
   - Run only the affected test: `colcon test --packages-select marine_autonomy_integration_tests --ctest-args -R test_mission_command_flow --retest-until-fail N`, or ctest's `--repeat until-fail:N`.
   - Raise the base rate under load (`stress-ng`, or `ctest -j` running several copies at once, which needs item 2's isolation first) so the before series fails often enough to compare.
   - Rely on finding 1's marker, which counts missed activations directly even when the test passes.
   - About 50 runs under load each way should be enough.
7. **[Approach] The discovery gate covers only part of the chain.** Step 4 checks the test node's own subscription. It would also be cheap to check `count_subscribers('marine/command') > 0` (receiver up) and `count_subscribers('marine/mission_manager/command') >= 2` (mission_manager plus the test node). Graph counts still do not prove matching; say so.
8. **[Approach] Step 3 can be smaller.** If activation stays in launch, putting `mock_nav_node` before `mm_node` in each launch description and gating `setUp` on `run_tasks` is enough. The production 2 s wait stays untouched, as planned.
9. **[Item 4] The zero-test guard is a correct copy** of unh_marine_simulation's `ci.yml` step (it parses the XML, counts tests minus skipped minus errors, fails on a missing file or a count of zero, `if: always()`). #415 cause 4 was a whole package with "NO TESTS RAN", so it catches that mode. Adapt `working-directory`: `../ws` in the Rolling job and `../jazzy_ws` in the Jazzy job.
10. **[Commit order] Mostly good.** Make PR 1's steps 2–4 separate commits after the fail-fast commit, with records in their own commits as the scripts do. In PR 2, land the domain change before any parallel or load-based measurement that depends on it.

### Summary

The split and the PR 2 skeleton are sound. PR 1's central change would hide a race that production's own launch file shares, and items 3 and 5 as written would not remove the gaps they target. Revise before implementing.

### Recommended Actions

- [ ] Keep launch-driven activation. Add the bounded get_state wait plus a verifying fallback that logs a marker, run once per class, and tell the owner about the production exposure (including respawn).
- [ ] Move item 2 to per-test `ENV ROS_DOMAIN_ID` in CMakeLists.txt, covering the whole launch_test process.
- [ ] Use #432's list spec for the logger mocks, not `RcutilsLogger`.
- [ ] Raise cmake_minimum_required to 3.10, not 3.8.
- [ ] Replace the 100–200 full-package runs with a single-test `--retest-until-fail` series under load, plus the activation-missed marker count.
- [ ] Widen the discovery gate with graph counts on `marine/command` and `marine/mission_manager/command`.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 14:25 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: revise per Plan Review af02527d, all of it: keep launch-driven activation, test waits on get_state, logs a "launch activation missed" marker and requests only missing transitions (once per class), fails if not active; measure with the affected test only (-R, --retest-until-fail) ~50 runs each way counting the marker; per-test ROS_DOMAIN_ID in CMakeLists, landed before any measurement; #432's explicit logger spec list; guard working-directory per job; cmake_minimum_required 3.10; PR 1 steps as separate commits; wider discovery gate on the two command topics. The production exposure (respawned mission_manager never reconfigured) goes to the owner, not into this issue)
**After**: plan
**Decision**: revise

## Plan Authored
**Status**: complete
**When**: 2026-12-04 14:55 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Dispatch**: resumed (agent a2dbca4c18d26c974, resume 1 of 3)
**Plan**: `.agent/work-plans/issue-433/plan.md` at `68d8b55b`

Revised per Plan Review af02527d. PR 1 keeps launch-driven activation: bounded get_state wait, a "launch activation missed" marker, and a once-per-class fallback requesting only missing transitions, as separate commits (fail-fast, fallback, navigator ordering, wider discovery gate on marine/command and marine/mission_manager/command); measured with the single test, about 50 runs each way, counting the marker. PR 2 uses per-test ENV ROS_DOMAIN_ID in CMakeLists, #432's logger spec list, cmake_minimum_required 3.10, and the zero-test guard with per-job working-directory (owner question kept). The respawn exposure is noted for the owner, out of scope.

## Plan Review
**Status**: complete
**When**: 2026-12-04 14:27 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: needs-work

**Issue**: #433 — Follow-ups from the Rolling port of mission_manager: intermittent integration tests, test and CI gaps
**Plan**: `.agent/work-plans/issue-433/plan.md` at `68d8b55b`
**Branch**: `feature/issue-433`

Round 2, against Plan Review af02527d and checkpoint 962a5aa4. Two must-fix items, both small text changes; the rest are suggestions.

### Evaluation

| Dimension | Verdict | Notes |
|---|---|---|
| Scope | Good | Unchanged split. |
| Issue alignment | Good | Serves: "Project goal: none written down; supports uma#396 milestone 3 (a basic mission runs end to end in the ben sim on Rolling). Design section: none." Items 3 and 5 are now correct. |
| File targeting | Good | |
| Consequences | Good | The production exposure, including respawn, is recorded for the owner. |
| Principle alignment | Good | Launch activation stays under test. |
| ADR compliance | Good | ADR-0013 only. |
| ROS conventions | Needs work | The discovery gate's scope (M2). |

### Round 1 findings

1. Production path kept, with a fallback and a marker: closed (but see S1, S2).
2. Once per class from `setUpClass`: closed.
3. Per-test `ENV ROS_DOMAIN_ID`: closed. It does reach launch's own node. `launch_test` is one process that runs the launch service (launch_ros's internal node, which carries the `LifecycleTransition` handlers), the test cases and their node. ctest sets the environment of that process, and launched children inherit it. See S3 for the `ENV` merge.
4. Logger spec list: closed.
5. cmake 3.10: closed.
6. Measurement: not closed, M1. My round 1 suggestion of `--retest-until-fail` was itself wrong for counting.
7. Discovery gate: over-applied, M2.
8. Navigator ordering: closed. Both sides use the action name `run_tasks`.
9. Guard `working-directory`: closed.
10. Commit order: closed.

### Must-fix

- **M1 [Measurement] The command in step 5 cannot produce a rate.**
  - (a) `--ctest-args` takes every argument after it, so `--retest-until-fail 50` placed after it goes to ctest, not colcon. colcon's own options must come before `--ctest-args`.
  - (b) Even when placed correctly, `--retest-until-fail N` (and ctest's `--repeat until-fail:N`) stops at the first failure. It gives "runs to first failure", not failures out of 50.
  - (c) The marker cannot be counted "before": `rolling` has no helper, so it prints no marker.
  - Make the counted loop the primary. Run `colcon test --packages-select marine_autonomy_integration_tests --ctest-args -R test_mission_command_flow` 50 times and copy `build/marine_autonomy_integration_tests/launch_test/test_mission_command_flow.txt` after each run (it is overwritten). Count failures with `colcon test-result` per run, and grep the copies for the marker.
  - Take "before" on PR 1's first commit (fail-fast only). It then reports the failing state, which `rolling` cannot.
  - Take "after" on the full branch: failures plus the marker count.
- **M2 [Discovery gate] Step 4's "apply in each test that has a gate" would break the four navigation tests.** Neither condition can hold there:
  - nothing subscribes to `marine/command`, because there is no command bridge;
  - only mission_manager subscribes to `marine/mission_manager/command`, because the test node publishes on it, so the count is 1, not 2 or more.

  Restrict the two new conditions to `test_mission_command_flow.py`. The navigation tests already gate the test-node-to-mission_manager link with `cmd_pub.get_subscription_count() > 0`.

### Suggestions

- **S1 [Fallback logic]** Judge success by a final `get_state` read of `active`, not by the `change_state` response.
  - A delayed (not missed) `transition_event` can make launch request activate at the same moment as the fallback. One of the two requests is rejected, which is harmless.
  - If `get_state` shows a transition still in progress (`configuring` or `activating`), wait for it to finish instead of requesting.
  - An `inactive` state can also mean `on_activate` returned FAILURE (the 2 s navigator wait), not a missed event. Make the marker neutral, e.g. `activation fallback: state=<label> after <t>s`. Launch's own log line "Failed to make transition" tells the two cases apart.
- **S2 [Timeout budget]** Each launch test has ctest's default 60 s TIMEOUT. A 20 s bounded wait plus the transitions plus `test_mission_command_flow`'s four tests (roughly 20–25 s when they pass) leaves little margin on a loaded runner. A fallback run could then still time out, which defeats its purpose. Use about 10 s (configure plus activate normally takes under 3 s, including on_activate's 2 s worst case), or raise `TIMEOUT` in `add_launch_test`.
- **S3 [ENV merge]** If a second `ENV` keyword does not merge in `cmake_parse_arguments`, one of the two variables is lost silently. Fallback that avoids the question: `set_tests_properties(<target> PROPERTIES ENVIRONMENT "ROS_DOMAIN_ID=<n>")`. Do not use `APPEND_ENV`: it would turn an existing `ROS_DOMAIN_ID` into a list.
- **S4 [Ordering]** Checkpoint 962a5aa4 says the domain change lands before any measurement. The plan keeps it in PR 2 and moves it only if load or parallel runs need it. The sequential loop in M1 does not need it, so this is consistent; say so in the plan.

### Summary

The design questions are settled. Fix the measurement procedure (M1) and limit the wider gate to the command-flow test (M2); then the plan is ready.

### Recommended Actions

- [ ] M1: rewrite step 5 as a counted 50-run loop; colcon options before `--ctest-args`; take "before" on PR 1's first commit; count the marker only "after".
- [ ] M2: restrict the `marine/command` and `>= 2` conditions to `test_mission_command_flow.py`.
- [ ] S1–S4 at the implementer's discretion.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 14:27 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: revise per Plan Review c8b3de1a: M1 counted 50-run loop with per-run log copy, before on PR 1's first commit, after on the full branch; M2 wider gate only in test_mission_command_flow.py; and S1-S4 (final get_state as the success test, wait while mid-transition, neutral marker; ~10 s wait or raised TIMEOUT; set_tests_properties ENVIRONMENT fallback; say the sequential loop does not need the domain change). Second host revise in a row: a third plan checkpoint goes to the owner)
**After**: plan
**Decision**: revise

## Plan Authored
**Status**: complete
**When**: 2026-12-04 15:15 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Dispatch**: resumed (agent a2dbca4c18d26c974, resume 2 of 3)
**Plan**: `.agent/work-plans/issue-433/plan.md` at `080571b6`

Revised per Plan Review c8b3de1a: measurement is a counted 50-run loop of the single test with per-run log copies, before on the fail-fast commit and after on the full branch; wider discovery gate only in test_mission_command_flow.py; success is a final get_state of active, waiting if mid-transition, with a neutral state-naming marker; about 10 s wait or raised TIMEOUT; set_tests_properties fallback if the second ENV does not merge, with how to check; the sequential loop does not need the domain change, so it stays in PR 2.

## Plan Review
**Status**: complete
**When**: 2026-12-04 14:28 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: ready

**Issue**: #433 — Follow-ups from the Rolling port of mission_manager: intermittent integration tests, test and CI gaps
**Plan**: `.agent/work-plans/issue-433/plan.md` at `080571b6`
**Branch**: `feature/issue-433`
**Serves**: Project goal: none written down; supports uma#396 milestone 3 (a basic mission runs end to end in the ben sim on Rolling). Design section: none.

Round 3, checked against Plan Review c8b3de1a. Nothing must be fixed.

### Round 2 findings

- **M1 (measurement): closed.**
  - A counted loop of 50 runs, without `--retest-until-fail`.
  - colcon's options come before `--ctest-args`.
  - "before" runs on PR 1's first commit, "after" on the full branch.
  - Each run's log is copied out.
- **M2 (gate scope): closed.** The wider gate is in `test_mission_command_flow.py` only.
- **S1 (fallback logic): closed.**
  - The marker is neutral: `activation check: found state=<label>`.
  - It waits while a transition is in progress.
  - Success is a final `get_state` reading of `active`.
  - It runs once per class from `setUpClass`.
- **S2 (timeout): closed.** The wait is about 10 s; raise ctest's TIMEOUT rather than lengthen the wait.
- **S3 (ENV merge): closed.** Checked with `ctest -N -V`, with `set_tests_properties ... ENVIRONMENT` as the fallback.
- **S4 (ordering): closed.** The sequential loop does not need the domain change, so it stays in PR 2.

### The launch_test log path, settled from the source

`add_launch_test` (`launch_testing_ament_cmake/cmake/add_launch_test.cmake`) builds the test name from the file's path relative to the package, with `/` replaced by `_`. It passes `OUTPUT_FILE ${CMAKE_BINARY_DIR}/launch_test/<target>.txt` to `ament_add_test`, and `run_test.py` opens that file with `'wb'`, so each run overwrites it. For `test/test_mission_command_flow.py`:

- Log to copy after each run: `build/marine_autonomy_integration_tests/launch_test/test_test_mission_command_flow.py.txt`
- Result file for counting failures per run: `build/marine_autonomy_integration_tests/test_results/marine_autonomy_integration_tests/test_test_mission_command_flow.py.xunit.xml`

`-R test_mission_command_flow` matches that test name. `ctest -N` in the build directory shows the name if in doubt. The `log/latest_test/` copy is not the right file: colcon makes a new directory each run, and without `console_direct+` it does not hold the test's own output.

### Suggestions

- In the "before" series (fail-fast only) there is no fallback and so no marker. The failure message carries the state there; the marker is counted only "after". The plan's wording allows this; just report it that way.

### Summary

All round 2 findings are closed. The plan is ready for implementation.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 14:29 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner for the CI hold ("Let's hold on CI changes for now"); host for the rest (Plan Review 9ffa24ca ready, 0 must-fix; implement PR 1 now; the zero-test guard (item 4, the ci.yml commit) is held out of PR 2 until the owner lifts the hold; log paths from 9ffa24ca)
**After**: plan
**Decision**: proceed

## Implementation
**Status**: complete
**When**: 2026-12-04 14:44 -05:00
**By**: Claude Code Agent (claude-opus-5-5)

**Branch**: feature/issue-433 (PR 1 only: item 1, the flake; not pushed)
**Plan**: `.agent/work-plans/issue-433/plan.md` at `080571b6`
**Commits**, in the plan's order:
- `3ed5972a` Fail fast when mission_manager is not active before the launch tests
- `708e1bd0` Request missing lifecycle transitions when the launch activation is missed
- `7493b8db` Start the mock navigator before mission_manager in the launch tests
- `ad1b6075` Gate the command-flow test on the whole command chain being discovered

### What landed
- New `marine_autonomy_integration_tests/marine_autonomy_integration_tests/lifecycle_check.py`:
  - `require_active()` polls `/mission_manager/get_state` for up to 10 s.
  - If the node is not `active` by then, it logs `activation check: found state=<label>` and waits while a transition is in progress.
  - Otherwise it requests only the missing transitions, configure only from `unconfigured`, then activate, each at most once.
  - It passes only if a final `get_state` reads `active`. If not, it fails with a message naming the node and its state.
  - `require_action_server()` is a bounded wait for an action server.
- All five launch tests:
  - `setUpClass` waits for `run_tasks`, then runs `require_active`, once per class. On failure it shuts rclpy down and re-raises.
  - `mock_nav_node` now comes before `mm_node` in each launch description.
  - Launch-driven activation (`LifecycleTransition`) is unchanged, as is the production 2 s `wait_for_server`.
- `test_mission_command_flow.py` only: the discovery wait also requires `count_subscribers('marine/command') > 0` and `count_subscribers('marine/mission_manager/command') >= 2`.
  - The docstring and commit say that graph counts do not prove the endpoints have matched.
  - The four navigation tests keep their existing gate.
- No CI files touched (owner's hold).

### Checking the fallback by hand
On domain 118, against a standalone `mission_manager` that nothing had configured, with `timeout=3`:
- It logged `found state=unconfigured`.
- It requested configure, then activate; both answered True.
- The final reading was `active`.
- A second call found `active` in 0.3 s and requested nothing.

With no node present, it logged `found state=unknown` and raised AssertionError with "get_state did not answer". These were one-off script checks, not committed tests.

### Measurement
Setup:
- Command: `colcon test --packages-select marine_autonomy_integration_tests --ctest-args -R test_mission_command_flow`, 50 counted runs per series, run one after another.
- `ROS_DOMAIN_ID=117`. No other process held its DDS ports. Domain 118 was used only for the checks by hand, between the series.
- After each run, the launch_test `.txt` log and the `.xunit.xml` were copied out.
- Load was not added (no stress-ng).
- Runtime: each run took about 5 s, not the 1-2 min estimated, so each series took about 4 min.

| Series | Commit | Load avg at start / end (1, 5, 15 min) | Runs | Failed runs | Marker `found state=` | Activation seen at |
|---|---|---|---|---|---|---|
| before | `3ed5972a` (fail-fast only) | 1.09 1.42 1.32 / 4.59 2.60 1.78 | 50 | 0 | n/a (no fallback at this commit) | 0.5 s ×3, 0.7 s ×5, 0.8 s ×42 |
| after | `ad1b6075` (full branch) | 4.65 3.53 2.26 / 2.38 4.04 2.89 | 50 | 0 | 0 | 0.3 s ×50 |

What the counts show:
- The flake did not reproduce in 100 local runs, with or without the changes, so they cannot show that the rate fell. At the CI rate of about 3/100, 0/50 happens about 22% of the time by chance. The local rate seen before was 1/12 and then 0/80.
- No missed activation happened in 50 "after" runs (0 markers). Again, they cannot show that one cannot happen.
- One real difference: with the navigator started first, activation completes at 0.3 s every time, against 0.5-0.8 s before. This fits on_activate no longer waiting for the `run_tasks` server. The race window in that step is shorter, but launch can still miss the configure `transition_event`.
- Where this is decided: the CI rate over time, the marker count in CI logs, and the fail-fast message, which now names the state if the flake returns.
- Not done here: a loaded or parallel series. It would need PR 2's per-test domain ids first.

### Final check
- `colcon test --packages-select marine_autonomy_integration_tests mission_manager --ctest-args -LE linter` on the full branch:
  - integration tests: 18 tests, 0 errors, 0 failures;
  - mission_manager: 106 tests, 0 errors, 0 failures.
- Every launch test logged `/mission_manager active after 0.3 s`, and none logged the marker.
- Linters on the six changed files, compared with `rolling`:
  - `ament_flake8`: the same 8 findings as `rolling`, none new (existing import order and quote style).
  - `ament_pep257`: only D213. There are 23 now against 17 on `rolling`. The 6 new ones are this branch's new docstrings, written in the repo's existing style. The package has no linter tests.
  - `ament_copyright`: flags the SPDX header as an unknown license, as it does for every file in the package (including `mock_navigator.py`).

### For the PR
- Mention rolker/ben_project11#35 (same family: a discovery race at bringup).
- Check both CI jobs.
- Say in the PR that 10 s is the wait, and that the ctest TIMEOUT should be raised if it proves short on CI.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 14:47 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-433 at `72c880f0`
**Base**: origin/rolling
**Depth**: Standard (reason: ~300 code lines over 6 files, a new shared test helper; no governance or CI files)
**Must-fix**: 0 | **Suggestions**: 4
**Round**: 1 | **Ship**: recommended — no must-fix findings; remaining suggestions can be applied or tracked

Reviewed the code commits 3ed5972a, 708e1bd0, 7493b8db, ad1b6075. Specialists: static analysis, governance and plan drift (lead), cross-model codex (completed, 2 must-fix + 1 suggestion as written; judged below). No separate Claude adversarial subagent: the lead's own read covered the five points of the handoff.

- **Fallback vs launch's late LifecycleTransition**: no conflicting request is possible. Launch only ever requests configure and activate; launch_ros waits for change_state, and a rejected late request only logs "Failed to make transition" (lifecycle_event_manager.py), it does not fail the test. Success is judged by a fresh get_state. Every wait is bounded, the failure names the node and both states, and it runs once per class in setUpClass.
- **Reordering**: launch order only sets spawn order. The tests now usually start the navigator before mission_manager, while production (robot_core_launch.py: mission_manager include, navigator include after it, commented out on Rolling) does the opposite. Activation with no navigator present (the 2 s wait_for_server timeout) is now covered only by the mocked unit tests in test_mission_manager.py.
- **`>= 2` gate**: the two are CampInterface's subscriber (created in on_configure, so present once require_active passed) and the test node's own. The receiver only publishes there. A lower bound, so a later extra subscriber does not break it. Stable.
- **Measurement claims**: they do not overstate. 0/50 and 0/50 are reported as unable to show a rate change, and the 22% figure is right (0.97^50).
- **D213**: acceptable. 6 new, in the repo's existing D212 style; the package has no linter tests. flake8 shows the same 8 findings as rolling.
- **Run here**: colcon test on Rolling, ROS_DOMAIN_ID=143: 18 tests, 0 errors, 0 failures; all 5 classes logged "active after 0.3 s", no marker.

### Findings
- [x] (suggestion) When get_state first answers just after the initial 10 s, `state` is None and the fallback is skipped, so a reachable node that is only slow fails without recovery. Let the fallback wait for the get_state service and decide from its first reading (codex) — `marine_autonomy_integration_tests/marine_autonomy_integration_tests/lifecycle_check.py:175`
- [x] (suggestion) The worst case is about 40 s: 10 s action gate, 10 s poll, 10 s fallback and a fresh 10 s final read. Against the 60 s ctest default, a late fallback plus slow tests could be killed before the message is reported. Bound the final read within the fallback deadline, or short (codex) — `marine_autonomy_integration_tests/marine_autonomy_integration_tests/lifecycle_check.py:181`
- [x] (suggestion) Register `self.node.destroy_node` with addCleanup in setUp. A failed discovery gate skips tearDown and leaks the test subscriber, which a later test would count toward `>= 2`. Pre-existing pattern; matters only in a run already failing (codex) — `marine_autonomy_integration_tests/test/test_mission_command_flow.py:127`
- [x] (suggestion) Say in the PR, or in a comment by the launch description, that the tests now start the navigator first, unlike production, and that activation without a navigator is covered only by the mocked unit tests — `marine_autonomy_integration_tests/test/test_mission_command_flow.py:91`

## Checkpoint
**Status**: complete
**When**: 2026-12-04 14:48 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: approved 0/4; address all four now, each small: fallback still runs when get_state first answers after the wait; bound the final read so the worst case fits ctest's limit; addCleanup(destroy_node) in setUp; a comment and PR note that tests start the navigator first while production starts mission_manager first, so no-navigator activation is covered only by the unit tests)
**After**: publish
**Decision**: address

## Implementation
**Status**: complete
**When**: 2026-12-04 14:52 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent aa185b8b640201fa3, resume 1 of 3)

**Branch**: feature/issue-433 at `e5d09da0`
**Addressed**: Local Review (Pre-Push) at `72c880f0` (2026-12-04 14:47 -05:00)
**Commits**: `05f24157`, `ddc7c635`, `9cd21837`, `b227d753`, `e5d09da0`

### Actions
- [x] **Late first answer.** The fallback now always runs when the node is not active. It waits (bounded) for get_state to be served and decides from its first reading (`05f24157`) — `marine_autonomy_integration_tests/marine_autonomy_integration_tests/lifecycle_check.py:175`.
  - The test is its own commit (`ddc7c635`): `test/test_lifecycle_check.py`, an `ament_add_pytest_test`, adding `ament_cmake_pytest` as a test_depend.
  - It runs a plain rclpy lifecycle node on its own executor thread, with three cases:
    - created only after the first wait: it ends up active;
    - unconfigured from the start: it ends up active;
    - absent: AssertionError naming the node and "get_state did not answer".
  - Run against the previous helper, the late-node case fails ("found unknown (get_state did not answer) and the fallback did not either"). With the fix, all three pass.
- [x] **Bound the final read** (`9cd21837`) — `lifecycle_check.py:181`.
  - The fallback's own last reading is used, plus one extra read bounded to 1 s, only if that reading is not active.
  - Worst case for a failing class setup was about 40 s (10 s run_tasks gate, 10 s wait, 10 s fallback, 10 s final read). It is now about 32 s, because each wait can overrun by about 0.3 s.
  - Measured with no nodes present on domain 119: the gate took 10.1 s and `require_active` 20.3 s, 30.4 s in all. The failure message was reported well inside ctest's 60 s.
- [x] **Cleanup.** Each launch test's `setUp` registers `destroy_node` with `addCleanup`, replacing `tearDown`, which only destroyed the node and which unittest skips when setUp fails (`b227d753`) — `marine_autonomy_integration_tests/test/test_mission_command_flow.py:127` and the four navigation tests.
- [x] **Start-order note.** A comment at each of the five reordered launch descriptions (`e5d09da0`) — `marine_autonomy_integration_tests/test/test_mission_command_flow.py:91`.
  - **For the PR body:** the tests start the mock navigator first. Production differs: marine_autonomy's `robot_core_launch.py` starts mission_manager first and no navigator before it (its navigator include, after mission_manager, is commented out). So activation with no navigator present is covered only by the unit tests in mission_manager's `test_mission_manager.py`.

### Checks
- Rolling, `ROS_DOMAIN_ID=119` (private; the load average at the start was 4.66).
- `colcon test --packages-select marine_autonomy_integration_tests mission_manager --parallel-workers 1 --ctest-args -LE linter`:
  - integration tests: 22 results (16 test cases plus ctest's 6), 0 errors, 0 failures;
  - mission_manager: 106 tests, 0 errors, 0 failures.
- Every launch test logged `/mission_manager active after 0.3 s`, and none logged the marker.
- Linters on the changed files:
  - `ament_flake8`: the same 8 findings as before this pass and on `rolling` (existing import order and quote style); the new test file and the helper are clean.
  - `ament_pep257`: only D213, the repo's docstring style. The one new finding is the new test file's module docstring.
  - `ament_copyright`: flags the SPDX header, as on every file in the package.
  - `ament_xmllint` on package.xml: clean.
- No CI files touched. Not pushed.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 14:54 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-433 at `87aacde8`
**Base**: origin/rolling
**Depth**: Standard (reason: whole-branch classification as round 1; this round reviewed the delta f7bb510f..87aacde8 per handoff, no cold read per handoff)
**Must-fix**: 0 | **Suggestions**: 0
**Round**: 2 | **Ship**: recommended — no must-fix findings

All four suggestions from the round-1 review f7bb510f are addressed, and nothing is broken:
- **Late get_state answer** (05f24157): the fallback now runs whatever the state, and waits for get_state in bounded steps of at most 1 s within its deadline. ddc7c635's in-process lifecycle node test covers this case, plus an unconfigured node and a missing node.
- **Worst case** (9cd21837): the final read happens only when get_state is served, and is capped at 1 s. A failing class setup now takes about 32 s, against ctest's 60 s limit.
- **addCleanup** (b227d753): registered right after create_node in all five tests. The removed tearDowns held only destroy_node.
- **Start order** (e5d09da0): the comment matches robot_core_launch.py and test_mission_manager.py.

Checks: ament_cmake_pytest is in package.xml and found in CMake. flake8 has the same 8 findings as rolling, none new. pep257 shows only one new D213 (the accepted style). colcon test on Rolling, ROS_DOMAIN_ID=157 (its ports were checked free): 22 tests, 0 errors, 0 failures. test_lifecycle_check passed 3/3 in 4.2 s; all five launch tests logged "active after 0.3 s", with no marker.

### Findings
- [ ] No issues found. LGTM.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 14:55 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: round 2 approved 0/0; publish PR 1)
**After**: publish
**Decision**: publish

## Integrated Review
**Status**: complete
**When**: 2026-12-04 15:04 -05:00
**By**: Claude Code Agent (claude-sonnet-5-5)
**Reviews-read**: none

**PR**: #455 at `16d3524`
**Sources**: 2 (Local Review pre-push round 1 and 2, no open findings at head; CI rollup)
**Cross-source confirmations**: 0
**CI**: all-pass

### Findings
(none open)

### False positives
(none)

## Checkpoint
**Status**: complete
**When**: 2026-12-04 15:05 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner ("Merge now (Recommended)")
**After**: merge
**Decision**: merge

## Checkpoint
**Status**: complete
**When**: 2026-12-04 15:06 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: PR 1 merged (14da5a5c); the plan (080571b6) is unchanged since its review and names PR 2, not yet delivered. PR 2 is items 2, 3 and 5; item 4, the CI zero-test guard, stays out under the owner's hold on CI changes)
**After**: plan
**Decision**: proceed

## Implementation
**Status**: complete
**When**: 2026-12-04 15:12 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent aa185b8b640201fa3, resume 2 of 3)

**Branch**: feature/issue-433 at `ca867bdb` (PR 2, recreated from rolling at `14da5a5c`; not pushed)
**Plan**: `.agent/work-plans/issue-433/plan.md` at `080571b6`, items 2, 3 and 5
**Commits**, in the plan's order:
- `398edfb8` Give each integration test its own fixed ROS_DOMAIN_ID
- `4498e498` Use #432's strict logger spec in the CAMP interface tests
- `ca867bdb` Raise cmake_minimum_required to 3.10 in two packages

**Item 4, the CI zero-test guard, is not in this PR.** The owner is holding CI changes ("Let's hold on CI changes for now"). No CI files touched.

### Item 2: per-test ROS_DOMAIN_ID
- `marine_autonomy_integration_tests/CMakeLists.txt`: `ENV ROS_DOMAIN_ID=<n>` on every test, passed through to `ament_add_test`:
  - `test_lifecycle_check` (the pytest added in PR 1): 51. This is one more than the plan's five, since that test also starts nodes.
  - the five launch tests: 52-56.
- **The ENV merge works:** `CTestTestfile.cmake` shows `"--env" "PYTHONDONTWRITEBYTECODE=1" "ROS_DOMAIN_ID=<n>"` for all six tests, so the `set_tests_properties` fallback was not needed.
- **At runtime:** during a command-flow run with `ROS_DOMAIN_ID=119` in the shell, launch_test and all six launched processes carried `ROS_DOMAIN_ID=52` in `/proc/<pid>/environ`. The test passed (4/4).
- **Why 51-56:**
  - They are inside 1-101, so valid for both Fast DDS and Cyclone DDS, as the plan requires.
  - They avoid 0 (the default).
  - They avoid 60-99, the domains of ben_project11#35's harness (`dom=$((60 + n % 40))` in its plan's Appendix A). Domain 78 was in use by its series during this work.
  - They avoid 40: that harness's Zenoh ports are 17400 + domain = 17460-17499, inside DDS domain 40's port block (17400-17649).
  - No UDP ports were in use in the 51-56 blocks (20150-21649) when checked.

### Item 3: strict logger mocks
- Every logger mock in `mission_manager/mission_manager/test/test_camp_interface.py` is now `MagicMock(spec=_LOGGER_METHODS)`, with `_LOGGER_METHODS = ['debug', 'info', 'warning', 'error', 'fatal']` (#432's list). That covers the five `setUp` methods, plus the three `TestCampInterfaceInit` tests, which had relied on the free MagicMock that `mm.get_logger()` returns.
- `test_camp_interface_utils.py`: the same, for its one logger mock (formerly line 79).
- `RcutilsLogger` is not used as the spec, because rclpy is a MagicMock in `sys.modules` there.
- Each file gets `test_mock_logger_rejects_warn` (AttributeError on `.warn`).
- `camp_interface.py` calls only debug, error and info, so no existing test changed behaviour.

### Item 5: cmake_minimum_required
- Raised to 3.10 in `marine_autonomy_integration_tests` (was 3.5.1) and `mission_manager_interfaces` (was 3.8).
- A clean rebuild of both under CMake 4.2.3 shows no deprecation warning. The integration-tests package had shown "Compatibility with CMake < 3.10 will be removed" earlier today.
- Eleven other packages are still below 3.10 and are left alone; the PR should say so:
  - at 3.5.1: helm_manager and marine_autonomy;
  - at 3.8: marine_backscatter, marine_bathymetry_store, marine_contacts, marine_interfaces, marine_mbes_backscatter_store, marine_sidescan_mosaic, marine_survey_index, marine_tiled_raster_store and marine_vertical_datum.
  - The plan counted eight at 3.8; there are nine.

### Checks
- Rolling, shell `ROS_DOMAIN_ID=119`; the tests use their own 51-56. Load average 4.62 at the start, with the ben#35 series running.
- `colcon test --packages-select marine_autonomy_integration_tests mission_manager --parallel-workers 1`:
  - integration tests: all 16 test cases pass (3 lifecycle_check, 4+3+2+2+2 launch);
  - mission_manager: 108/108 pass, including its flake8, pep257 and copyright tests (106 before, plus the 2 new tests).
- Every launch test logged `/mission_manager active after 0.3 s`, and none logged the marker.
- Linters on the changed files:
  - `ament_lint_cmake` on both CMakeLists: clean.
  - `ament_flake8` on both test files: clean.
  - `ament_copyright`: clean.
  - `ament_pep257` run on its own: D213 on the two files' existing module docstrings only, unchanged here; the package's own pep257 test passes.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 15:14 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-433 at `a82ddef7`
**Base**: origin/rolling
**Depth**: Light (reason: per handoff; PR 2 is items 2, 3 and 5, 3 code commits; no cold read per handoff)
**Must-fix**: 0 | **Suggestions**: 1
**Round**: 1 | **Ship**: recommended — no must-fix findings; remaining suggestions can be applied or tracked

Reviewed 398edfb8, 4498e498, ca867bdb. Item 4 (CI guard) is out under the owner's hold.

- **Domains 51-56**: they are distinct, so ctest -j inside the package cannot collide.
  - CI runs `colcon test` over many packages in parallel. Inside this package, ctest runs one test at a time. The other packages' tests stay on domain 0, so the new domains separate this package from them.
  - In CTestTestfile.cmake, every test gets `--env PYTHONDONTWRITEBYTECODE=1 ROS_DOMAIN_ID=<n>`, so the two variables merge.
  - Ports for 51-56 (20150-21649) were free here.
- **warn rejection**: every logger path in both files now rejects `warn`. In camp_interface.py all logging goes through `mission_manager.get_logger()` or `node.get_logger()`. Every CampInterface(mm) in the test now gets a logger with the spec list, and so does parseLatLong's node. The remaining plain MagicMock()s are tasks, messages, publishers and clocks, not loggers.
- **CMake 3.10**: nothing depends on the old policies. The policies new between 3.5 and 3.10 cover visibility, try_compile, macOS RPATH, IPO and AUTOMOC. Neither package uses those (the one is Python only, the other rosidl). A clean-cache build of both packages gave no CMake warnings.
- **Run**: on Rolling, with ROS_DOMAIN_ID=163 exported. The fixed ENV overrides it, so the launch tests actually ran on 51-56.
  - marine_autonomy_integration_tests: 22 tests, 0 errors, 0 failures, and five launch tests "active after 0.3 s".
  - mission_manager: 108 tests, 0 failures (106 plus the 2 new warn tests).
  - flake8 is clean on both changed test files, as on rolling.

### Findings
- [x] (suggestion) The CMake comment says fixed domains keep "two builds on one machine" apart. They do not: two builds running the same test share its domain. The fixed ENV also overrides any ROS_DOMAIN_ID the caller exports (seen in this run), so a harness can no longer pick a private domain. Reword the comment, and state the trade-off in the PR — `marine_autonomy_integration_tests/CMakeLists.txt:17`

## Checkpoint
**Status**: complete
**When**: 2026-12-04 15:14 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: approved 0/1, but the suggestion is a real regression for this workspace, where several agents run tests at once and each exports a private ROS_DOMAIN_ID: the fixed ENV overrides it, so two concurrent runs of the same test now share a domain. Address: a caller-exported ROS_DOMAIN_ID wins; the fixed per-test domain applies only when none is set; fix the comment; state the behaviour in the PR)
**After**: publish
**Decision**: address

## Implementation
**Status**: complete
**When**: 2026-12-04 15:17 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent aa185b8b640201fa3, resume 3 of 3)

**Branch**: feature/issue-433 at `defa1d9a`
**Addressed**: Local Review (Pre-Push) at `a82ddef7` (2026-12-04 15:14 -05:00)
**Commits**: `defa1d9a`

### Actions
- [x] An exported `ROS_DOMAIN_ID` now wins over the per-test domain, and the CMake comment is fixed — `marine_autonomy_integration_tests/CMakeLists.txt:17`.
  - **What changed:**
    - CMake sets `ENV MAI_DEFAULT_DOMAIN_ID=<n>` (51-56, the same values and reasons as before) in place of `ROS_DOMAIN_ID`.
    - The new `marine_autonomy_integration_tests/ros_domain.py` has `apply_default_domain()`. It sets `ROS_DOMAIN_ID` from the default only when the caller set none; an empty value counts as unset.
    - The five launch tests and `test_lifecycle_check.py` call it at module level.
  - **Why module level works:** launch_testing executes the test module (`launch_test.py`, `_load_python_file_as_module`) before the runner builds the launch description and starts the launch service. So the value reaches launch_ros's own node, the test's nodes and every launched process, which inherit the environment.
  - **No domain exported** (command-flow test):
    - all five launched processes carried 52;
    - `ros2 node list` on domain 52 mid-run showed every node, including `/launch_ros_<launch_test pid>` and `/integration_test_node`, which live inside the launch_test process;
    - 4/4 passed.
    - launch_test's own `/proc/<pid>/environ` shows no value because the domain is set in-process, so the node list is the proof for that process.
  - **163 exported:**
    - launch_test and all five launched processes carried 163;
    - every node was listed on domain 163;
    - 4/4 passed.
  - `test_lifecycle_check.py` gains a parametrized `test_apply_default_domain` with five cases: default only, exported wins, empty counts as unset, exported only, neither.
  - **For the PR body:** each integration test runs on its own default ROS domain (51-56) when the caller exports none, as on CI. An exported `ROS_DOMAIN_ID` always wins, so concurrent local runs stay apart by each exporting a private domain.

### Checks
- Rolling, with `ROS_DOMAIN_ID=171` exported (no ports in its block in use; load average 5.13 at the start, with the ben#35 series running).
- `colcon test --packages-select marine_autonomy_integration_tests mission_manager --parallel-workers 1`:
  - integration tests: all 21 test cases pass (8 in test_lifecycle_check, 4+3+2+2+2 launch);
  - mission_manager: 108/108 pass.
- Every launch test logged `/mission_manager active after 0.3 s`, and none logged the marker.
- Linters on the changed files:
  - `ament_lint_cmake`: clean.
  - `ament_flake8`: the same 8 old findings, none new.
  - `ament_pep257`: D213 only, in the repo's docstring style. The two new ones are on `ros_domain.py`.
  - `ament_copyright`: flags the SPDX header, as on every file in the package.
- No CI files touched. Not pushed.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 15:21 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-433 at `c2862f6b`
**Base**: origin/rolling
**Depth**: Light (reason: per handoff; delta 9d44a70e..c2862f6b, one code commit defa1d9a; no cold read per handoff)
**Must-fix**: 0 | **Suggestions**: 0
**Round**: 2 | **Ship**: recommended — no must-fix findings

defa1d9a addresses the round-1 suggestion: an exported ROS_DOMAIN_ID now wins over the per-test default, and the CMake comment is accurate.

- **Ordering**: launch_testing's `run()` loads the test module, which makes the module-level `apply_default_domain()` call, before it builds LaunchTestRunner. The LaunchService, and the LaunchContext's copy of os.environ, are created only in `runner.run()`. So the domain reaches launch_ros's node, the test's own rclpy context and every launched process. In test_lifecycle_check.py the call runs at collection, before the `ros` fixture's `rclpy.init`.
- **Nothing earlier**: the imports above the call (rclpy, launch_ros, lifecycle_check) create no context. launch_testing's own rclpy.init is only in launch_testing_ros's WaitForTopics, which these tests do not use.
- **Installed**: `ament_python_install_package` installs ros_domain.py next to lifecycle_check.py (checked in install/).
- **Unit test**: the 5 cases pass plain dicts and do not touch os.environ.
- **Runs on Rolling**: before each run, the ports of the domain to be used were free.
  - With ROS_DOMAIN_ID=163 exported: 27 tests, 0 failures, and five launch tests "active after 0.3 s". A UDP port sampler saw this run's traffic on domain 163 and none on 51-56.
  - Unset: 27 tests, 0 failures. Traffic was on domains 51-56.
- **flake8**: nothing new.

### Findings
- [ ] No issues found. LGTM.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 15:21 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: round 2 approved 0/0; publish PR 2)
**After**: publish
**Decision**: publish

## Integrated Review
**Status**: complete
**When**: 2026-12-04 15:33 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Reviews-read**: none

**PR**: #456 at `4f1d0cfe`
**Sources**: 2 (Local Review (Pre-Push) @ `c2862f6b` (covers 4f1d0cfe via bookkeeping), 0 open findings; CI rollup run 47417780477)
**Cross-source confirmations**: 0
**CI**: failures-noted

No pull-request reviews or comments. The local review has no open findings. The only open item is the Jazzy CI failure: `test_mission_navigation_override.py` setUp, "Timed out waiting for Navigator=done heartbeat during activation settle." Rolling passed.

**Cause: a race in the tests. Not a defect in PR 2.**
- mission_manager publishes `marine/status/mission_manager` only on navigator events (`CampInterface.navigatorFeedback` / `navigatorDone`, `camp_interface.py`). QoS is depth 10, volatile, reliable. Nothing is published on a timer. `Navigator=done` for the activation goal (the `done_hover` goal that `on_activate` → `updateNavigator` sends) goes out **once**. After that the node is silent until the next command.
- `_wait_for_idle` (override and failure tests) waits for that one message. If the test's subscription is not matched before that message goes out, the message is lost. No later heartbeat comes, so the wait always runs out after 15 s.
- `_wait_for_discovery` checks `heartbeat_sub.get_publisher_count() > 0`. That is the subscriber's view of the graph. It does not prove that mission_manager's writer has matched the reader, and it is checked only after the subscription exists.
- Jazzy, run 47417780477: setUp started at 29.02. `navigator done` was logged at 30.95. The assertion fired at 47.18, so the 15 s wait began at about 32.18. Discovery finished about 1.2 s **after** the done heartbeat, which was therefore lost. The runner was busy: marine_sidescan_mosaic gtests were running in parallel.
- Run 47415020167 (Rolling, failure test) and run 47175980779 (Rolling, failure test, before PR 1): `navigator done` was logged 2.5 s and about 17 s before the failure (38.25 vs a fail at 55.26) respectively. In 47415020167 it came **before** `activation check ... active`, so before setUp had created the subscription. Run 47414933221 (Rolling, override test) shows the same pattern.
- PR 1 did not cause this. Run 47175980779 failed in the same way before PR 1 existed. PR 1 probably made it **more frequent**, for two reasons. 7493b8db starts the navigator first, so `wait_for_server` returns at once and the activation goal is sent, and finishes, sooner after activation. It also adds `require_action_server` + `require_active` to setUpClass, which delays the creation of the subscription. Either way the gap grows between the one-shot done and the moment the test listens. This rests on four failures in four runs, a small sample.
- Not reproduced locally. The log timestamps settle the cause, and the ben_project11#35 series is running on this machine.

**Scope**: in #433's scope. Item 1 is "intermittent integration tests", and this is the same kind of bringup discovery race that PR 1 targeted (ben_project11#35 is the same family). It affects `test_mission_navigation_override.py` and `test_mission_navigation_failure.py`. Plan Review af02527d finding 1 rules out the test driving activation itself, because launch-driven activation must stay.

### Findings
- [x] (major, CI rollup) Fix option A, recommended: do not depend on the lost one-shot. After discovery, have `_wait_for_idle` send a known command that sends a fresh goal, for example `clear_tasks`, which calls `updateNavigator` with only `done_hover`. Then wait for **that** goal's `Navigator=done`. Retry the command once if no `Navigator=active` or `done` arrives within about 2 s, which covers an unmatched writer. Apply this to both tests. Only the tests change; launch-driven activation and production code stay as they are. — `marine_autonomy_integration_tests/test/test_mission_navigation_override.py`, `marine_autonomy_integration_tests/test/test_mission_navigation_failure.py`
- [x] (major, CI rollup) Fix option B, alternative to A: accept idle without the done message. After discovery, pass if `Navigator=done` is seen **or** a quiet window passes with no `Navigator=active` heartbeat. The window must exceed the mock's feedback interval by a margin, for example 3 × `feedback_interval`. This is simpler, but it is a weaker proof of idle: a heartbeat lost to an unmatched writer looks the same as idle. — same files (deferred: not taken: host chose A with C (Checkpoint 15:33), B is a weaker proof of idle)
- [x] (minor, CI rollup) Fix option C, with A or B: make the discovery gate check both directions. Also require a matched event on the subscription (`SubscriptionEventCallbacks(matched=...)`, available on Jazzy and Rolling), or spin a short fixed time after the graph count. — same files, `_wait_for_discovery`
- [x] (defer, not #433) Fix option D, in production: make the mission_manager Heartbeat periodic, or keep the last state (re-publish the last state at 1 Hz, or use TRANSIENT_LOCAL depth 1). `camp_interface.py`'s own comment says it uses a "periodic cadence" that survives the UDP bridge, yet the heartbeat stops when idle. This touches CAMP↔mission_manager, which the owner has reserved for the later review (plan line 9). Raise it there; do not fix it here. — `mission_manager/mission_manager/mission_manager/camp_interface.py` (deferred: out of #433: mission_manager heartbeat semantics wait for the owner's CAMP-mission_manager review)
- [x] (process) Record in port-handoff.md that PR 1 (#455, 14da5a5c) merged while its last heads (be5bd612, f99abb35) were red on this failure. — `.agent/work-plans/issue-433/progress.md` (deferred: done by the host in port-handoff.md (Checkpoint 15:33))

### False positives

## Checkpoint
**Status**: complete
**When**: 2026-12-04 15:33 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: in #433 item 1's scope, test-only. Address options A and C in the two affected tests (test_mission_navigation_override, test_mission_navigation_failure): after a two-way match check, drive a fresh goal and wait for its own done instead of the one-shot activation done. B is not taken (weaker proof). D stays out (mission_manager heartbeat semantics belong to the owner's CAMP-mission_manager review). The process item is done (port-handoff.md). Launch-driven activation stays (Plan Review af02527d))
**After**: findings
**Decision**: address

## Implementation
**Status**: complete
**When**: 2026-12-04 15:50 -05:00
**By**: Claude Code Agent (claude-opus-5-5)

**PR**: #456 at `42d8c2f8`
**Addressed**: Integrated Review at `4f1d0cfe` (2026-12-04 15:33 -05:00), per the host's Checkpoint (2026-12-04 15:33 -05:00): options A and C only
**Commits**: 00e106ab (C), 42d8c2f8 (A)

### Actions
- [x] A: `_wait_for_idle` no longer waits for the one-shot activation done. It sends `clear_tasks` (CampInterface.commandCallback → MissionManager.clearTasks: task list reset to `done_hover` alone, the state activation leaves, then fresh goals; idempotent), clears heartbeats first, resends once if no heartbeat answers within 2 s, and takes idle as a Navigator=done followed by 2 s with no heartbeat (clearTasks sends two goals; the activation goal may still run). Launch-driven activation unchanged. — `marine_autonomy_integration_tests/test/test_mission_navigation_{override,failure}.py` `_wait_for_idle`
- [x] B — (deferred: not taken, host decision)
- [x] C: `_wait_for_discovery` keeps the DDS match counts of both own endpoints (`get_subscription_count` / `get_publisher_count`, both rmw-matched counts, on Jazzy and Rolling) and now also requires the graph (`get_{subscriptions,publishers}_info_by_topic`, present since Foxy) to name `mission_manager` on the far end of both topics. rclpy cannot observe mission_manager's own endpoints' match state; the heartbeat that answers `clear_tasks` (A) proves that direction end to end. — same files, `_wait_for_discovery`
- [x] D — (deferred: CAMP↔mission_manager review, out of #433)
- [x] Process item — (deferred: done by the host in port-handoff.md)

### Proof
- Race shown (Rolling, ROS_DOMAIN_ID=163, scratch copies with a 5 s sleep before the heartbeat subscription is created): old override and old failure both FAILED with "Timed out waiting for Navigator=done heartbeat during activation settle." (the CI message); new override OK (27.8 s), new failure OK (10.3 s). Retry path: new failure with the first `clear_tasks` dropped: OK (12.3 s).
- Series (Rolling, ROS_DOMAIN_ID=161, checked free, `launch_test` directly, sequential): override 20/20 pass (mean 26.4 s, max 26.6 s); failure 20/20 pass (mean 7.4 s, max 7.8 s).
- Package: `colcon test --packages-select marine_autonomy_integration_tests --parallel-workers 1`, ROS_DOMAIN_ID=161: 27 tests, 0 errors, 0 failures.
- Not run on Jazzy (none on this machine); CI's Jazzy job is the check there. ament_flake8 on both files: only the pre-existing I100 import-order finding.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 15:59 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-433 at `ff404890`
**Base**: origin/feature/issue-433
**Depth**: Light (reason: per handoff; 2 test files, ~130 lines, no cold read)
**Must-fix**: 0 | **Suggestions**: 1
**Round**: 3 | **Ship**: recommended — no must-fix findings; remaining suggestions can be applied or tracked

Checked: (1) Timing: override measured as launch ~1.5 s, discovery <1 s, idle ~8 s (activation goal tail + two serialized clear_tasks goals at 2.2 s each + 2 s quiet), body ~15.5 s, shutdown ~1 s; all but startup/discovery are fixed mock sleeps, so a slow runner (Jazzy CI spent ~5 s before the old 15 s wait) lands near 30-33 s, plus 2 s with the clear_tasks retry: well under 60 s. Only failing runs sum their timeouts past 60 s (pre-existing body timeouts). (2) Quiet window: clearTasks() sends both goals synchronously in one callback; mock_navigator's single-threaded spin runs goals back to back (logs: done and next accept in the same ms) with feedback heartbeats every 0.5 s (override) / 0.3 s (failure); no goal can start after 2 s quiet. (3) TopicEndpointInfo.node_name and get_{publishers,subscriptions}_info_by_topic exist in Jazzy rclpy (topic_endpoint_info.py, since Foxy); names match the launch (root namespace). (4) clear_tasks leaves tasks=[done_hover], as activation; override_task_id is None in a fresh process; one test per file. Runs: Rolling, ROS_DOMAIN_ID=172 (checked free), FASTDDS_BUILTIN_TRANSPORTS=UDPv4: failure 5/5 (7.2-7.5 s), override 5/5 (26.2-26.5 s). ament_flake8: only the pre-existing I100.

### Findings
- [x] (suggestion) The docstring overstates the proof: when the activation goal is still running at clear_tasks (seen in override runs: activation accepted 0.5 s before clear_tasks), its feedback heartbeat satisfies the "answer" check, so mission_manager's command reader is not proven matched; the outcome is still a correct idle. Soften the wording, or note it. — `marine_autonomy_integration_tests/test/test_mission_navigation_override.py:152`, `marine_autonomy_integration_tests/test/test_mission_navigation_failure.py:152`

## Checkpoint
**Status**: complete
**When**: 2026-12-04 16:00 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: approved 0/1; the suggestion corrects a docstring that overstates what the test proves, so address it before pushing)
**After**: publish
**Decision**: address

## Implementation
**Status**: complete
**When**: 2026-12-04 16:01 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Dispatch**: resumed (agent a5d0883e464d582c8, resume 1 of 3)

**PR**: #456 at `c1c7e8e5`
**Addressed**: Local Review (Pre-Push) at `ff404890` (2026-12-04 15:59 -05:00)
**Commits**: c1c7e8e5

### Actions
- [x] Docstrings no longer overstate the proof. `_wait_for_discovery` says mission_manager's own match is not proven, here or by `_wait_for_idle`. `_wait_for_idle` says a heartbeat after clear_tasks may be the activation goal's feedback, so it does not prove the command subscription matched. What the test guarantees instead is a correct idle state (done_hover alone), whether or not the first clear_tasks gets through. The fail message is now "No heartbeat within 2 s of clear_tasks, sent twice." Only docstrings and that message changed. — `marine_autonomy_integration_tests/test/test_mission_navigation_{override,failure}.py` (`_wait_for_discovery` ~line 150, `_wait_for_idle`)

### Checks
- ament_flake8 on both files: only the existing I100 import-order finding. ament_pep257: only D213, the accepted style.
- Rolling, ROS_DOMAIN_ID=165 (its port block was checked free), one `launch_test` run each: override OK (24.9 s), failure OK (5.7 s). Neither run hung, so FASTDDS_BUILTIN_TRANSPORTS was not set.

## Local Review (Pre-Push)
**Status**: complete
**When**: 2026-12-04 16:01 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Verdict**: approved

**Branch**: feature/issue-433 at `7d9c07e6`
**Base**: origin/feature/issue-433
**Depth**: Light (reason: round 4 convergence check per handoff: wording fix c1c7e8e5 and entry 7d9c07e6 only; no cross-model reviewers, tests not rerun per handoff)
**Must-fix**: 0 | **Suggestions**: 0
**Round**: 4 | **Ship**: recommended — no must-fix findings

Checked: `git diff 73d1cf94..c1c7e8e5 -- '*.py'` changes only the docstrings of `_wait_for_discovery` and `_wait_for_idle` and the `self.fail` message, identically in both files; no code line changed. The new wording matches the round 3 finding: a heartbeat after clear_tasks can be the activation goal's feedback, so it does not prove mission_manager's command subscription matched, and the end state is a correct idle (done_hover alone) either way.

### Findings
- [ ] No issues found. LGTM.

## Checkpoint
**Status**: complete
**When**: 2026-12-04 16:02 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: host (orchestrator: round 4 approved 0/0; push the race fix)
**After**: publish
**Decision**: publish

## Integrated Review
**Status**: complete
**When**: 2026-12-04 16:10 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Reviews-read**: none
**Dispatch**: resumed (agent a880bf56a1ea6f128, resume 1 of 3)

**PR**: #456 at `672157c0`
**Sources**: 2 (Local Review (Pre-Push) @ `7d9c07e6`, covering 672157c0 through bookkeeping-only commits, approved with 0 must-fix and 0 suggestions; CI rollup, run 47424578138)
**Cross-source confirmations**: 0
**CI**: all-pass

The pull request on GitHub has no reviews and no conversation comments.

CI is green at 672157c0. Jazzy passed in 7m46s and Rolling in 6m24s. The navigation tests passed on both jobs: override in 30.0 s and 27.4 s, failure in 8.2 s and 7.4 s.

This entry closes the findings of the previous Integrated Review (at 4f1d0cfe):
- **Fixed:**
  - A, reaching idle with a fresh goal sent by `clear_tasks`: 00e106ab and 42d8c2f8.
  - C, checking discovery in both directions: same commits.
  - Docstrings: c1c7e8e5.
  - Local reviews 73d1cf94 and e99f3c1c approved these commits.
- **Deferred by the host:**
  - B, counting a quiet window as idle: superseded by A.
  - D, a periodic or latched Heartbeat in mission_manager: belongs to the CAMP↔mission_manager review.
- **Done:** the process note about #455 merging while red.

No open findings.

### Findings

### False positives

## Checkpoint
**Status**: complete
**When**: 2026-12-04 16:16 -05:00
**By**: Claude Code Agent (claude-opus-5-5)
**Decided-by**: owner ("Merge now, --no-wait"); CI green at the last code head 672157c0, records-only head 1fae02a1 still running at merge
**After**: merge
**Decision**: merge
