# Copyright 2026 University of New Hampshire
# SPDX-License-Identifier: BSD-3-Clause

"""Tests for lifecycle_check.require_active's fallback.

A plain rclpy lifecycle node runs in this process on its own executor
thread, standing in for a launched mission_manager whose launch-driven
activation was missed.
"""

import os
import threading
import time

from marine_autonomy_integration_tests import lifecycle_check
from marine_autonomy_integration_tests import ros_domain
import pytest
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.lifecycle import Node as LifecycleNode

# Before rclpy.init: the per-test default domain, unless the caller
# exported ROS_DOMAIN_ID (see ros_domain.py).
ros_domain.apply_default_domain()


@pytest.fixture
def ros():
    rclpy.init()
    yield
    rclpy.shutdown()


class _LateLifecycleNode:
    """Create an unconfigured lifecycle node after a delay and spin it."""

    def __init__(self, name, delay):
        self.name = name
        self.node = None
        self._delay = delay
        self._executor = SingleThreadedExecutor()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()

    def _run(self):
        if self._stop.wait(self._delay):
            return
        self.node = LifecycleNode(self.name)
        self._executor.add_node(self.node)
        while not self._stop.is_set():
            self._executor.spin_once(timeout_sec=0.05)

    def stop(self):
        self._stop.set()
        self._thread.join(timeout=5.0)
        self._executor.shutdown()
        if self.node is not None:
            self.node.destroy_node()


def _unique_name(tag):
    return f'lifecycle_check_{tag}_{os.getpid()}'


def test_fallback_activates_a_node_that_answers_late(ros):
    """get_state first answers after the initial wait: still activate."""
    timeout = 1.0
    late = _LateLifecycleNode(_unique_name('late'), delay=timeout + 0.5)
    late.start()
    try:
        start = time.monotonic()
        lifecycle_check.require_active(f'/{late.name}', timeout=timeout)
        # The node appeared only after the first wait, so it was the
        # fallback that activated it (require_active's final get_state
        # read active, or it would have raised).
        assert time.monotonic() - start > timeout
        assert late.node is not None
    finally:
        late.stop()


def test_fallback_activates_an_unconfigured_node(ros):
    """The launch requested nothing: configure and activate."""
    node = _LateLifecycleNode(_unique_name('unconfigured'), delay=0.0)
    node.start()
    try:
        lifecycle_check.require_active(f'/{node.name}', timeout=1.0)
    finally:
        node.stop()


def test_missing_node_fails_with_its_state(ros):
    """No node at all: fail, naming the node and that get_state never answered."""
    name = f'/{_unique_name("missing")}'
    start = time.monotonic()
    with pytest.raises(AssertionError) as excinfo:
        lifecycle_check.require_active(name, timeout=0.5)
    assert name in str(excinfo.value)
    assert 'get_state did not answer' in str(excinfo.value)
    # Two waits of 0.5 s plus the bounded final read.
    assert time.monotonic() - start < 5.0


@pytest.mark.parametrize('env, expected', [
    ({'MAI_DEFAULT_DOMAIN_ID': '52'}, '52'),
    ({'MAI_DEFAULT_DOMAIN_ID': '52', 'ROS_DOMAIN_ID': '163'}, '163'),
    ({'MAI_DEFAULT_DOMAIN_ID': '52', 'ROS_DOMAIN_ID': ''}, '52'),
    ({'ROS_DOMAIN_ID': '163'}, '163'),
    ({}, None),
])
def test_apply_default_domain(env, expected):
    """An exported ROS_DOMAIN_ID wins; the default applies only if unset."""
    assert ros_domain.apply_default_domain(env) == expected
    assert (env.get('ROS_DOMAIN_ID') or None) == expected
