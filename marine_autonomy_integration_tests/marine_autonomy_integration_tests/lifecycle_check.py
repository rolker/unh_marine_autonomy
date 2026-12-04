# Copyright 2026 University of New Hampshire
# SPDX-License-Identifier: BSD-3-Clause

"""Bringup checks shared by the launch tests.

The launch tests bring mission_manager up the way production does: a
``LifecycleTransition`` in the launch description requests configure and
activate. launch_ros emits activate only when the configure transition
event arrives on the volatile ``transition_event`` topic, so the launch can
miss the activation, in production as well as in these tests.

``require_active`` runs once per test class, after the launch. It waits a
bounded time for the launch to bring the node to ``active``. If it does
not, it logs a marker naming the state found (``activation check: found
state=<label>``), requests only the missing transitions itself, and checks
with a final ``get_state`` that the node is ``active``. A missed activation
is then counted in the test log without failing unrelated assertions, and
a node that cannot be activated fails with its state.
"""

import time

from lifecycle_msgs.msg import State, Transition
from lifecycle_msgs.srv import ChangeState, GetState
import rclpy
from rclpy.action import ActionClient

# Bounded wait for the launch-driven activation, and again for the
# fallback. Configure plus activate normally takes under 3 s (on_activate
# waits up to 2 s for the navigator). If this proves too short on a loaded
# runner, raise the ctest TIMEOUT of the launch test rather than
# lengthening this wait.
DEFAULT_TIMEOUT = 10.0

# The marker counted in the launch_test logs.
MARKER = 'activation check: found state='

_POLL_INTERVAL = 0.2

# Bound on the last get_state read after the fallback. With the 10 s
# run_tasks gate, the 10 s wait and the 10 s fallback, a class setup that
# fails takes at most about 32 s (each wait can overrun by about 0.3 s),
# leaving the failure message well inside ctest's default 60 s TIMEOUT.
_FINAL_READ_TIMEOUT = 1.0

# Transition states: a transition is in progress, so wait rather than
# request one.
_TRANSITIONING = (
    State.TRANSITION_STATE_CONFIGURING,
    State.TRANSITION_STATE_CLEANINGUP,
    State.TRANSITION_STATE_SHUTTINGDOWN,
    State.TRANSITION_STATE_ACTIVATING,
    State.TRANSITION_STATE_DEACTIVATING,
    State.TRANSITION_STATE_ERRORPROCESSING,
)

# The one transition that moves each primary state towards active.
_NEXT_TRANSITION = {
    State.PRIMARY_STATE_UNCONFIGURED: Transition.TRANSITION_CONFIGURE,
    State.PRIMARY_STATE_INACTIVE: Transition.TRANSITION_ACTIVATE,
}


def _call(node, client, request, timeout):
    """Call a service and return its response, or None on timeout."""
    future = client.call_async(request)
    rclpy.spin_until_future_complete(node, future, timeout_sec=timeout)
    if not future.done():
        client.remove_pending_request(future)
        return None
    return future.result()


def _get_state(node, client, timeout):
    """Return the node's current lifecycle State message, or None."""
    response = _call(node, client, GetState.Request(), timeout)
    return None if response is None else response.current_state


def _describe(state):
    """Return a label for a State message, or a note that there was none."""
    if state is None:
        return 'unknown (get_state did not answer)'
    return f'{state.label} (id {state.id})'


def _poll_state(node, client, done, deadline):
    """Poll get_state until ``done(state)`` or the deadline.

    Return the last state read, or None if get_state never answered.
    """
    state = None
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0.0:
            return state
        if client.wait_for_service(timeout_sec=min(remaining, 1.0)):
            reading = _get_state(
                node, client, max(deadline - time.monotonic(), 0.1))
            if reading is not None:
                state = reading
                if done(state):
                    return state
        rclpy.spin_once(node, timeout_sec=_POLL_INTERVAL)


def _is_active(state):
    return state is not None and state.id == State.PRIMARY_STATE_ACTIVE


def _activate_missing(node, node_name, get_client, change_client, deadline):
    """Request only the transitions still missing to reach ``active``.

    Waits for get_state to be served (a slow node may answer only now)
    and while a transition is in progress. Each transition is requested
    at most once; a rejected request (the launch may have requested the
    same transition at the same moment) is harmless, because success is
    judged by reading the state again, never by the change_state response.
    Return the last state read, or None if get_state never answered.
    """
    requested = set()
    state = None
    while time.monotonic() < deadline:
        if not get_client.wait_for_service(
                timeout_sec=min(max(deadline - time.monotonic(), 0.1), 1.0)):
            continue
        reading = _get_state(
            node, get_client, max(deadline - time.monotonic(), 0.1))
        if reading is not None:
            state = reading
            if _is_active(state):
                return state
            if state.id in _TRANSITIONING:
                rclpy.spin_once(node, timeout_sec=_POLL_INTERVAL)
                continue
            transition = _NEXT_TRANSITION.get(state.id)
            if transition is None or transition in requested:
                # finalized, or a transition we requested left the node
                # where it was (its callback failed): give up.
                return state
            requested.add(transition)
            if not change_client.wait_for_service(
                    timeout_sec=max(deadline - time.monotonic(), 0.1)):
                return state
            request = ChangeState.Request()
            request.transition.id = transition
            response = _call(
                node, change_client, request,
                max(deadline - time.monotonic(), 0.1))
            node.get_logger().info(
                f'activation check: requested transition {transition} '
                f'on {node_name} from {state.label}; change_state '
                f'answered '
                f'{"nothing" if response is None else response.success}')
            continue
        rclpy.spin_once(node, timeout_sec=_POLL_INTERVAL)
    return state


def require_active(node_name='/mission_manager', timeout=DEFAULT_TIMEOUT):
    """Make sure a launched lifecycle node is ``active`` before the tests.

    Call once per test class, after ``rclpy.init()``; never per test, since
    configure is invalid from ``active``. Polls ``<node_name>/get_state``
    for up to ``timeout`` seconds. If the node is not ``active`` by then,
    logs ``activation check: found state=<label>``, requests only the
    missing transitions for up to another ``timeout`` seconds, and raises
    AssertionError naming the node and its state unless a final
    ``get_state`` reads ``active``. Worst case about ``2 * timeout + 1.6``
    seconds.
    """
    node = rclpy.create_node('lifecycle_check')
    try:
        get_client = node.create_client(GetState, f'{node_name}/get_state')
        start = time.monotonic()
        state = _poll_state(node, get_client, _is_active, start + timeout)
        elapsed = time.monotonic() - start
        if _is_active(state):
            node.get_logger().info(
                f'activation check: {node_name} active after {elapsed:.1f} s')
            return
        label = 'unknown' if state is None else state.label
        node.get_logger().warning(
            f'{MARKER}{label} on {node_name} after {elapsed:.1f} s; '
            f'requesting the missing transitions')
        # Run the fallback even if get_state has not answered yet: a node
        # that is only slow to come up may answer within this second wait.
        change_client = node.create_client(
            ChangeState, f'{node_name}/change_state')
        final = _activate_missing(
            node, node_name, get_client, change_client,
            time.monotonic() + timeout)
        if not _is_active(final) and get_client.service_is_ready():
            # One more short read, in case a transition finished at the
            # deadline. Bounded so that the failure is reported well
            # inside ctest's 60 s limit.
            reading = _get_state(node, get_client, _FINAL_READ_TIMEOUT)
            final = reading if reading is not None else final
        if _is_active(final):
            node.get_logger().info(
                f'activation check: {node_name} active after the fallback')
            return
        raise AssertionError(
            f'{node_name} is not active: the launch did not activate it '
            f'within {timeout:.0f} s (found {_describe(state)}) and the '
            f'fallback did not either; its state is {_describe(final)}')
    finally:
        node.destroy_node()


def require_action_server(action_type, action_name, timeout=DEFAULT_TIMEOUT):
    """Wait for an action server to be available before the tests.

    Call once per test class, after ``rclpy.init()``. Raises AssertionError
    naming the action if no server is available within ``timeout`` seconds.
    """
    node = rclpy.create_node('action_server_check')
    try:
        client = ActionClient(node, action_type, action_name)
        try:
            if not client.wait_for_server(timeout_sec=timeout):
                raise AssertionError(
                    f'no {action_name} action server within {timeout:.0f} s')
        finally:
            client.destroy()
    finally:
        node.destroy_node()
