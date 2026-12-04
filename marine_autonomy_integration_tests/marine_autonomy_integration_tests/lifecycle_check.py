# Copyright 2026 University of New Hampshire
# SPDX-License-Identifier: BSD-3-Clause

"""Bringup checks shared by the launch tests.

The launch tests bring mission_manager up the way production does: a
``LifecycleTransition`` in the launch description requests configure and
activate. These helpers run once per test class, after the launch, and
check that the bringup actually reached ``active`` before any test runs,
so a missed activation fails with a message naming the node and its state
instead of as an unrelated assertion later on.
"""

import time

from lifecycle_msgs.msg import State
from lifecycle_msgs.srv import GetState
import rclpy

# Bounded wait for the launch-driven activation. Configure plus activate
# normally takes under 3 s (on_activate waits up to 2 s for the navigator).
# If this proves too short on a loaded runner, raise the ctest TIMEOUT of
# the launch test rather than lengthening this wait.
DEFAULT_TIMEOUT = 10.0

_POLL_INTERVAL = 0.2


def _get_state(node, client, timeout):
    """Return the node's current lifecycle State message, or None."""
    future = client.call_async(GetState.Request())
    rclpy.spin_until_future_complete(node, future, timeout_sec=timeout)
    if not future.done():
        client.remove_pending_request(future)
        return None
    response = future.result()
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


def require_active(node_name='/mission_manager', timeout=DEFAULT_TIMEOUT):
    """Wait for a launched lifecycle node to reach ``active``.

    Call once per test class, after ``rclpy.init()``. Polls
    ``<node_name>/get_state`` for up to ``timeout`` seconds and raises
    AssertionError naming the node and its state if it is not ``active``.
    """
    node = rclpy.create_node('lifecycle_check')
    try:
        client = node.create_client(GetState, f'{node_name}/get_state')
        start = time.monotonic()
        state = _poll_state(
            node, client,
            lambda s: s.id == State.PRIMARY_STATE_ACTIVE,
            start + timeout)
        elapsed = time.monotonic() - start
        if state is not None and state.id == State.PRIMARY_STATE_ACTIVE:
            node.get_logger().info(
                f'activation check: {node_name} active after {elapsed:.1f} s')
            return
        raise AssertionError(
            f'{node_name} did not reach active within {timeout:.0f} s of the '
            f'launch requesting configure and activate; its state was '
            f'{_describe(state)}')
    finally:
        node.destroy_node()
