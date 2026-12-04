# Copyright 2026 University of New Hampshire
# SPDX-License-Identifier: BSD-3-Clause

"""Per-test default ROS domain for the integration tests.

CMakeLists.txt gives each test a ``MAI_DEFAULT_DOMAIN_ID``. Each test
module calls ``apply_default_domain()`` at import time, before anything
initializes rclpy or starts the launch service (launch_testing executes
the test module before it builds the launch description), so the domain
reaches the test's own nodes, launch_ros's node and every launched
process, which inherit the environment.

A ``ROS_DOMAIN_ID`` the caller exported wins: a harness that runs these
tests at the same time as others picks its own private domain. The fixed
per-test default applies only when the caller set none, as on CI.
"""

import os

DEFAULT_VARIABLE = 'MAI_DEFAULT_DOMAIN_ID'


def apply_default_domain(env=None):
    """Set ROS_DOMAIN_ID from the per-test default unless already set.

    An empty ``ROS_DOMAIN_ID`` counts as unset. Returns the domain in
    effect, or None if neither variable is set.
    """
    if env is None:
        env = os.environ
    default = env.get(DEFAULT_VARIABLE)
    if default and not env.get('ROS_DOMAIN_ID'):
        env['ROS_DOMAIN_ID'] = default
    return env.get('ROS_DOMAIN_ID') or None
