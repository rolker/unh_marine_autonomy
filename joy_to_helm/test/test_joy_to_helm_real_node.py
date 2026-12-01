# Copyright 2026 University of New Hampshire
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
#    * Redistributions of source code must retain the above copyright
#      notice, this list of conditions and the following disclaimer.
#
#    * Redistributions in binary form must reproduce the above copyright
#      notice, this list of conditions and the following disclaimer in the
#      documentation and/or other materials provided with the distribution.
#
#    * Neither the name of the University of New Hampshire nor the names of its
#      contributors may be used to endorse or promote products derived from
#      this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.

"""Tests of a real JoyToHelm lifecycle node (no mocked rclpy).

The tests in test_joy_to_helm.py mock parameter declaration; these build the
node for real, drive it through configure and activate, and check that the
declared parameters, the values on_activate applies and the old fixed
behaviour all agree. Messages are observed by wrapping the real publish (the
call still goes through), so no second node, executor or discovery is needed.

Isolation: each test runs its own rclpy.init()/shutdown() with
ROS_DOMAIN_ID=102 and discovery OFF, set through monkeypatch so the variables
are restored when the test ends and the other tests in this pytest process
see no change.
"""

import pytest
import rclpy
from rclpy.lifecycle import TransitionCallbackReturn
import rclpy.publisher
from sensor_msgs.msg import Joy

NODE_NAME = 'joy_to_helm_real_node_test'
NODE_TOPICS = ('/helm', '/differential_drive', '/marine/send_command')

# The node's original fixed behaviour, written out here (not imported from the
# module) so that a drifting default fails this test.
OLD_FIXED_BEHAVIOUR = {
    'allow_differential_drive': False,
    'throttle_axis': 1,
    'slow_mode_axis': 2,
    'rudder_axis': 3,
    'left_thrust_axis': 1,
    'right_thrust_axis': 4,
    'manual_button': 0,
    'autonomous_button': 2,
    'standby_button': 1,
    'helm_drive_button': 9,
    'differential_drive_button': 10,
    'throttle_axes': [],
    'slow_mode_axes': [],
    'rudder_axes': [],
    'slow_mode_factor': 0.35,
    'full_mode_factor': 1.0,
}

# The class whose publish() a message reaches only when it is really sent: a
# lifecycle publisher calls it only while activated. Rolling (Kilted on) has
# BasePublisher under Publisher; Jazzy has Publisher alone.
_SENDING_PUBLISHER = getattr(
    rclpy.publisher, 'BasePublisher', rclpy.publisher.Publisher)


@pytest.fixture
def ros(monkeypatch):
    """Init rclpy on an isolated domain; yield a node factory; clean up."""
    monkeypatch.setenv('ROS_DOMAIN_ID', '102')
    monkeypatch.setenv('ROS_AUTOMATIC_DISCOVERY_RANGE', 'OFF')
    rclpy.init()
    nodes = []
    try:
        def make_node(cli_args=None):
            from joy_to_helm.joy_to_helm import JoyToHelm
            node = JoyToHelm(NODE_NAME, cli_args=cli_args)
            nodes.append(node)
            return node
        yield make_node
    finally:
        for node in nodes:
            node.destroy_node()
        rclpy.shutdown()


@pytest.fixture
def sent(monkeypatch):
    """Record every message the node really publishes, as (topic, msg)."""
    records = []
    original = _SENDING_PUBLISHER.publish

    def recording_publish(self, msg):
        # Parameter and transition events also pass through here.
        if self.topic_name in NODE_TOPICS:
            records.append((self.topic_name, msg))
        original(self, msg)

    monkeypatch.setattr(_SENDING_PUBLISHER, 'publish', recording_publish)
    return records


def _joy(axes):
    msg = Joy()
    msg.axes = [float(a) for a in axes]
    msg.buttons = [0] * 11
    return msg


def _applied(node, name):
    value = getattr(node, name)
    return list(value) if isinstance(value, list) else value


def _declared(node, name):
    value = node.get_parameter(name).value
    # The *_axes lists are dynamically typed and an empty one is declared as
    # a byte (or bool) array; compare every list as a plain list.
    return list(value) if not isinstance(value, (bool, int, float)) else value


def test_defaults_declared_applied_and_old_behaviour(ros, sent):
    """Declared = applied = old fixed values; default helm output unchanged."""
    node = ros()
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.SUCCESS

    declared = {name: _declared(node, name) for name in OLD_FIXED_BEHAVIOUR}
    applied = {name: _applied(node, name) for name in OLD_FIXED_BEHAVIOUR}
    assert declared == OLD_FIXED_BEHAVIOUR
    assert applied == OLD_FIXED_BEHAVIOUR

    node.state = 'manual'
    # Trigger released (+1): slow mode, throttle scaled by 0.35.
    node.joystickCallback(_joy([0.0, 0.8, 1.0, 0.5, 0.0]))
    # Trigger pulled (-1): full throttle.
    node.joystickCallback(_joy([0.0, 0.8, -1.0, -0.25, 0.0]))

    assert [topic for topic, _ in sent] == ['/helm', '/helm']
    helms = [msg for _, msg in sent]
    assert helms[0].throttle == pytest.approx(0.8 * 0.35)
    assert helms[0].rudder == pytest.approx(-0.5)
    assert helms[1].throttle == pytest.approx(0.8)
    assert helms[1].rudder == pytest.approx(0.25)
