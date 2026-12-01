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
from rclpy.parameter import Parameter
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


def _press(button):
    """Return a Joy with only ``button`` pressed and every axis centred."""
    msg = _joy([0.0, 0.0, 1.0, 0.0, 0.0])
    msg.buttons[button] = 1
    return msg


def _commands(sent):
    """Return the piloting_mode commands sent, as strings."""
    return [msg.data for topic, msg in sent if topic == '/marine/send_command']


def _record_errors(node, monkeypatch):
    """Record every ERROR the node logs from now on; return the list."""
    errors = []
    logger = node.get_logger()
    original_error = logger.error

    def recording_error(message, *args, **kwargs):
        errors.append(message)
        return original_error(message, *args, **kwargs)

    monkeypatch.setattr(logger, 'error', recording_error)
    return errors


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


def _params_file(tmp_path, lines):
    """Write a parameter file for the test node and return its --ros-args."""
    path = tmp_path / 'joy_to_helm_params.yaml'
    path.write_text(
        '%s:\n  ros__parameters:\n' % NODE_NAME
        + ''.join('    %s\n' % line for line in lines))
    return ['--ros-args', '--params-file', str(path)]


def test_good_startup_file_is_applied(ros, sent, tmp_path):
    """Valid values from a parameter file are applied at activate."""
    node = ros(_params_file(tmp_path, [
        'throttle_axes: [1, 4]',
        'slow_mode_axis: -1',
        'full_mode_factor: 0.6',
        'manual_button: -1',
    ]))
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.SUCCESS

    assert node.throttle_axes == [1, 4]
    assert node.slow_mode_axis == -1
    assert node.full_mode_factor == 0.6
    assert node.manual_button == -1

    node.state = 'manual'
    # The right stick's Y (axis 4) is the larger push; no slow-mode axis.
    node.joystickCallback(_joy([0.0, 0.2, 1.0, 0.0, -0.5]))
    assert [topic for topic, _ in sent] == ['/helm']
    assert sent[0][1].throttle == pytest.approx(-0.5 * 0.6)


@pytest.mark.parametrize('name, value, where', [
    ('throttle_axis', -3, 'cli'),
    ('slow_mode_factor', 2.0, 'file'),
    ('full_mode_factor', -0.5, 'file'),
    ('rudder_axes', [3, -2], 'file'),
])
def test_bad_startup_value_fails_activate(
        ros, sent, tmp_path, monkeypatch, name, value, where):
    """A bad start-up value fails activate, is logged, and no helm is sent."""
    if where == 'cli':
        cli_args = ['--ros-args', '-p', '%s:=%s' % (name, value)]
    else:
        cli_args = _params_file(tmp_path, ['%s: %s' % (name, value)])
    node = ros(cli_args)
    errors = _record_errors(node, monkeypatch)

    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.FAILURE

    assert len(errors) == 1
    assert name in errors[0]
    assert repr(value) in errors[0]
    # The allowed range comes from validateParameter's reason.
    assert ('[0, 1]' in errors[0]) or ('>= 0' in errors[0])
    # The bad value was not applied.
    assert _applied(node, name) == OLD_FIXED_BEHAVIOUR[name]

    node.state = 'manual'
    node.joystickCallback(_joy([0.0, 0.8, -1.0, 0.5, 0.0]))
    assert sent == []

    # Corrected through the set-parameters callback, the node activates.
    good = OLD_FIXED_BEHAVIOUR[name]
    kind = (Parameter.Type.INTEGER_ARRAY if isinstance(good, list)
            else Parameter.Type.from_parameter_value(good))
    assert node.set_parameters([Parameter(name, kind, good)])[0].successful
    assert node.trigger_activate() == TransitionCallbackReturn.SUCCESS
    node.joystickCallback(_joy([0.0, 0.8, -1.0, 0.5, 0.0]))
    assert [topic for topic, _ in sent] == ['/helm']


def test_every_bad_startup_value_is_named(ros, sent, tmp_path, monkeypatch):
    """Two bad start-up values: both are logged, and activate fails once."""
    node = ros(_params_file(tmp_path, [
        'throttle_axis: -3',
        'full_mode_factor: 1.5',
    ]))
    errors = _record_errors(node, monkeypatch)

    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.FAILURE

    assert len(errors) == 2
    assert any('throttle_axis' in e and '-3' in e for e in errors)
    assert any('full_mode_factor' in e and '1.5' in e for e in errors)
    node.state = 'manual'
    node.joystickCallback(_joy([0.0, 0.8, -1.0, 0.5, 0.0]))
    assert sent == []


def test_default_standby_button_works_before_activate(ros, sent):
    """With defaults, the pad's standby button works on an inactive node."""
    node = ros()
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    node.state = 'manual'
    node.joystickCallback(_press(1))
    assert _commands(sent) == ['piloting_mode standby']


def test_disabled_mode_buttons_stay_disabled_after_failed_activate(
        ros, sent, tmp_path):
    """Mode buttons disabled in the file send nothing while inactive."""
    node = ros(_params_file(tmp_path, [
        'manual_button: -1',
        'standby_button: -1',
        'autonomous_button: -1',
        'slow_mode_factor: 1.5',
    ]))
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.FAILURE

    for button in (0, 1, 2):
        # A state none of the buttons asks for, so any request would be sent.
        node.state = 'unknown'
        node.joystickCallback(_press(button))
    assert sent == []


def test_remapped_standby_button_after_failed_activate(ros, sent, tmp_path):
    """A remapped standby button works while inactive; its old one does not."""
    node = ros(_params_file(tmp_path, [
        'standby_button: 5',
        'full_mode_factor: -0.5',
    ]))
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.FAILURE

    node.state = 'manual'
    node.joystickCallback(_press(1))
    assert sent == []
    node.joystickCallback(_press(5))
    assert _commands(sent) == ['piloting_mode standby']
    assert [topic for topic, _ in sent] == ['/marine/send_command']


def test_invalid_startup_button_is_disabled_and_logged(
        ros, sent, tmp_path, monkeypatch):
    """An invalid start-up button is disabled (not left on its default)."""
    node = ros(_params_file(tmp_path, ['autonomous_button: -4']))
    errors = _record_errors(node, monkeypatch)

    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.autonomous_button == -1
    assert len(errors) == 1
    assert 'autonomous_button' in errors[0]
    assert 'disabled' in errors[0]

    node.state = 'manual'
    node.joystickCallback(_press(2))
    assert sent == []

    # Activate still refuses the bad value.
    assert node.trigger_activate() == TransitionCallbackReturn.FAILURE
    assert len(errors) == 2
    node.joystickCallback(_press(2))
    assert sent == []


@pytest.mark.parametrize('name', ['throttle_axes', 'slow_mode_axes'])
def test_axis_list_cannot_be_deleted(ros, sent, name):
    """A delete is refused; the list stays declared and activate works."""
    node = ros()
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.set_parameters(
        [Parameter(name, Parameter.Type.INTEGER_ARRAY, [1, 4])])[0].successful

    result = node.set_parameters(
        [Parameter(name, Parameter.Type.NOT_SET, None)])[0]
    assert not result.successful
    assert node.has_parameter(name)
    assert _applied(node, name) == [1, 4]

    # An empty list set later (typed as an empty bool array) is accepted.
    assert node.set_parameters(
        [Parameter(name, Parameter.Type.BOOL_ARRAY, [])])[0].successful
    assert _applied(node, name) == []
    assert node.trigger_activate() == TransitionCallbackReturn.SUCCESS


def test_disallowing_differential_returns_to_helm(ros, sent, tmp_path):
    """allow_differential_drive set false live while differential: helm."""
    node = ros(_params_file(tmp_path, [
        'allow_differential_drive: true',
        'helm_drive_button: -1',
    ]))
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.SUCCESS
    node.state = 'manual'
    node.joystickCallback(_press(10))
    assert node.drive_mode == 'differential'
    assert [topic for topic, _ in sent] == ['/differential_drive']

    assert node.set_parameters(
        [Parameter('allow_differential_drive', Parameter.Type.BOOL,
                   False)])[0].successful
    assert node.drive_mode == 'helm'
    node.joystickCallback(_joy([0.0, 0.8, 1.0, 0.5, 0.0]))
    assert [topic for topic, _ in sent] == ['/differential_drive', '/helm']


def _short_pad_press(button, count=9):
    """Return a Joy from a pad reporting ``count`` buttons, ``button`` held."""
    msg = _joy([0.0, 0.0, 1.0, 0.0, 0.0])
    msg.buttons = [0] * count
    msg.buttons[button] = 1
    return msg


@pytest.mark.parametrize('allow_differential', [False, True])
@pytest.mark.parametrize('button, start, mode', [
    (1, 'manual', 'standby'),
    (0, 'standby', 'manual'),
    (2, 'manual', 'autonomous'),
])
def test_mode_press_sent_on_pad_without_drive_buttons(
        ros, sent, tmp_path, allow_differential, button, start, mode):
    """A pad lacking buttons 9 and 10 still sends the mode it requests."""
    node = ros(_params_file(tmp_path, [
        'allow_differential_drive: %s' % str(allow_differential).lower(),
    ]))
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.SUCCESS
    node.state = start
    node.joystickCallback(_short_pad_press(button))
    assert _commands(sent) == ['piloting_mode ' + mode]
    assert node.state == mode
    # The missing helm-drive button still ends the message: no helm sent.
    assert [topic for topic, _ in sent] == ['/marine/send_command']


def test_disallowed_differential_button_is_not_read(ros, sent):
    """A pad with button 9 but not 10 drives helm while 10 is disallowed."""
    node = ros()
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.SUCCESS
    node.state = 'standby'
    msg = _short_pad_press(0, count=10)
    msg.axes = [0.0, 0.8, 1.0, 0.5, 0.0]
    node.joystickCallback(msg)
    assert [topic for topic, _ in sent] == ['/marine/send_command', '/helm']
    assert _commands(sent) == ['piloting_mode manual']
    assert sent[1][1].throttle == pytest.approx(0.8 * 0.35)


def test_full_pad_mode_and_drive_buttons_unchanged(ros, sent, tmp_path):
    """A pad reporting every default button behaves as before."""
    node = ros(_params_file(tmp_path, ['allow_differential_drive: true']))
    assert node.trigger_configure() == TransitionCallbackReturn.SUCCESS
    assert node.trigger_activate() == TransitionCallbackReturn.SUCCESS
    node.state = 'standby'
    msg = _press(0)
    msg.buttons[10] = 1
    node.joystickCallback(msg)
    assert node.drive_mode == 'differential'
    assert [topic for topic, _ in sent] == [
        '/marine/send_command', '/differential_drive']
    node.joystickCallback(_press(9))
    assert node.drive_mode == 'helm'
    node.joystickCallback(_press(1))
    assert _commands(sent) == ['piloting_mode manual', 'piloting_mode standby']
    assert [topic for topic, _ in sent] == [
        '/marine/send_command', '/differential_drive', '/helm',
        '/marine/send_command']
