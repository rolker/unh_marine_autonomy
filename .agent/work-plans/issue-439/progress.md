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
