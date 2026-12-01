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

"""Unit tests for JoyToHelm lifecycle node.

Tests cover joystick-to-helm conversion including:
- Helm mode throttle/rudder mapping with slow mode scaling
- Differential drive mode with parameterized axes
- Piloting mode state transitions (manual/autonomous/standby)
- Drive mode switching (helm/differential)
- IndexError handling for short joystick arrays
- Heartbeat callback for external state updates
- Lifecycle on_configure, on_cleanup, and on_shutdown
- Magnitude-wins merging of several axes per function (throttle_axes, ...)
- Slow-mode factors and a disabled slow-mode axis
- Disabled (NONE) mode and drive buttons, and short button arrays with them
- The set-parameters callback: validation and immediate application
"""

from unittest.mock import MagicMock, patch

from rcl_interfaces.msg import ParameterDescriptor
from rclpy.lifecycle import TransitionCallbackReturn
from rclpy.parameter import Parameter


# ---------------------------------------------------------------------------
# Helpers to build a JoyToHelm node without a live ROS2 graph
# ---------------------------------------------------------------------------

def _make_node():
    """Create a JoyToHelm with mocked ROS2 infrastructure.

    Patches rclpy.lifecycle.node.LifecycleNode.__init__ so the node can be
    instantiated without a running ROS2 context.
    """
    with patch('rclpy.lifecycle.node.LifecycleNode.__init__',
               return_value=None):
        from joy_to_helm.joy_to_helm import JoyToHelm
        node = JoyToHelm.__new__(JoyToHelm)

        node.helm_publisher = None
        node.dd_publisher = None
        node.piloting_mode_publisher = None

        node.create_lifecycle_publisher = MagicMock()
        node.create_publisher = MagicMock()
        node.create_subscription = MagicMock()
        node.declare_parameter = MagicMock()
        node.get_parameter = MagicMock()
        node.get_parameters = MagicMock(return_value=[])
        node.add_on_set_parameters_callback = MagicMock()
        node.get_logger = MagicMock()
        node.get_clock = MagicMock()
        node.destroy_publisher = MagicMock()
        node.destroy_subscription = MagicMock()

    return node


def _configure_node(node):
    """Call on_configure and return (helm_pub, dd_pub, pm_pub).

    Sets up the lifecycle publishers and subscribers via mocks.
    """
    helm_pub = MagicMock()
    dd_pub = MagicMock()
    pm_pub = MagicMock()

    pub_side_effects = [helm_pub, dd_pub]
    node.create_lifecycle_publisher.side_effect = pub_side_effects
    node.create_publisher.return_value = pm_pub

    state_mock = MagicMock()
    result = node.on_configure(state_mock)

    assert result == TransitionCallbackReturn.SUCCESS
    return helm_pub, dd_pub, pm_pub


def _activate_node(node, allow_dd=False):
    """Set up node attributes as on_activate would.

    Instead of calling on_activate (which requires lifecycle state machine
    internals via super().on_activate), this directly sets the attributes
    that on_activate would read from parameters.
    """
    node.allow_differential_drive = allow_dd
    node.throttle_axis = 1
    node.slow_mode_axis = 2
    node.rudder_axis = 3
    node.left_thrust_axis = 1
    node.right_thrust_axis = 4
    node.manual_button = 0
    node.autonomous_button = 2
    node.standby_button = 1
    node.helm_drive_button = 9
    node.differential_drive_button = 10
    node.throttle_axes = []
    node.slow_mode_axes = []
    node.rudder_axes = []
    node.slow_mode_factor = 0.35
    node.full_mode_factor = 1.0


def _manual_helm_node():
    """Return (node, helm_pub) configured, activated and in manual helm mode."""
    node = _make_node()
    helm_pub, _, _ = _configure_node(node)
    _activate_node(node)
    node.state = 'manual'
    node.get_clock.return_value.now.return_value.to_msg.return_value = (
        MagicMock())
    return node, helm_pub


def _drive(node, axes, buttons=None):
    """Send one Joy message in helm mode and return the Helm built (or None)."""
    joy = _make_joy_msg(
        axes=axes, buttons=buttons if buttons is not None else [0] * 11)
    with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
            patch('joy_to_helm.joy_to_helm.String'):
        mock_helm = MagicMock()
        MockHelm.return_value = mock_helm
        node.joystickCallback(joy)
        return mock_helm if MockHelm.called else None


def _param(name, value, kind=None):
    """Build an rclpy Parameter, guessing the type unless ``kind`` is given."""
    if kind is None:
        kind = Parameter.Type.from_parameter_value(value)
    return Parameter(name, kind, value)


def _make_joy_msg(axes=None, buttons=None):
    """Create a mock Joy message with the given axes and buttons."""
    msg = MagicMock()
    msg.axes = list(axes) if axes is not None else []
    msg.buttons = list(buttons) if buttons is not None else []
    return msg


def _make_heartbeat_msg(values):
    """Create a mock Heartbeat message with key-value pairs."""
    msg = MagicMock()
    kv_list = []
    for key, value in values:
        kv = MagicMock()
        kv.key = key
        kv.value = value
        kv_list.append(kv)
    msg.values = kv_list
    return msg


# ---------------------------------------------------------------------------
# Tests: Joystick helm mode
# ---------------------------------------------------------------------------

class TestJoystickHelmMode:
    """Tests for helm mode throttle/rudder mapping."""

    def test_helm_throttle_slow_mode(self):
        """Throttle is scaled by 0.35 in slow mode (default)."""
        node = _make_node()
        helm_pub, _, _ = _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        # axes: [0]=unused, [1]=throttle=0.8, [2]=slow_mode=1.0 (>=0 = slow)
        # [3]=rudder=0.5; buttons: 11 zeros
        joy = _make_joy_msg(
            axes=[0.0, 0.8, 1.0, 0.5],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_helm = MagicMock()
            MockHelm.return_value = mock_helm
            node.joystickCallback(joy)

        assert mock_helm.throttle == 0.8 * 0.35
        helm_pub.publish.assert_called_once_with(mock_helm)

    def test_helm_throttle_full_mode(self):
        """Throttle is unscaled when slow_mode_axis < 0."""
        node = _make_node()
        helm_pub, _, _ = _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        joy = _make_joy_msg(
            axes=[0.0, 0.6, -1.0, 0.0],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_helm = MagicMock()
            MockHelm.return_value = mock_helm
            node.joystickCallback(joy)

        assert mock_helm.throttle == 0.6 * 1.0

    def test_helm_rudder_negated(self):
        """Rudder value is negated from the joystick axis."""
        node = _make_node()
        helm_pub, _, _ = _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.7],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_helm = MagicMock()
            MockHelm.return_value = mock_helm
            node.joystickCallback(joy)

        assert mock_helm.rudder == -0.7

    def test_helm_timestamp_set(self):
        """Helm message gets a timestamp from the clock."""
        node = _make_node()
        helm_pub, _, _ = _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        joy = _make_joy_msg(
            axes=[0.0, 0.5, 1.0, 0.0],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_helm = MagicMock()
            MockHelm.return_value = mock_helm
            node.joystickCallback(joy)

        assert mock_helm.header.stamp == mock_time

    def test_no_publish_when_not_manual(self):
        """No helm message is published when state is not manual."""
        node = _make_node()
        helm_pub, dd_pub, _ = _configure_node(node)
        _activate_node(node)
        node.state = 'standby'

        joy = _make_joy_msg(
            axes=[0.0, 0.5, 1.0, 0.0],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.Helm'), \
                patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)

        helm_pub.publish.assert_not_called()
        dd_pub.publish.assert_not_called()

    def test_no_publish_when_autonomous(self):
        """No helm message is published when state is autonomous."""
        node = _make_node()
        helm_pub, _, _ = _configure_node(node)
        _activate_node(node)
        node.state = 'autonomous'

        joy = _make_joy_msg(
            axes=[0.0, 0.5, 1.0, 0.0],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.Helm'), \
                patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)

        helm_pub.publish.assert_not_called()

    def test_zero_throttle_and_rudder(self):
        """Zero axes produce zero throttle and rudder."""
        node = _make_node()
        helm_pub, _, _ = _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_helm = MagicMock()
            MockHelm.return_value = mock_helm
            node.joystickCallback(joy)

        assert mock_helm.throttle == 0.0
        assert mock_helm.rudder == 0.0

    def test_negative_throttle(self):
        """Negative throttle axis is scaled correctly."""
        node = _make_node()
        helm_pub, _, _ = _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        joy = _make_joy_msg(
            axes=[0.0, -1.0, 1.0, 0.0],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_helm = MagicMock()
            MockHelm.return_value = mock_helm
            node.joystickCallback(joy)

        assert mock_helm.throttle == -1.0 * 0.35


# ---------------------------------------------------------------------------
# Tests: Joystick differential drive mode
# ---------------------------------------------------------------------------

class TestJoystickDifferentialMode:
    """Tests for differential drive mode."""

    def test_dd_uses_parameterized_axes(self):
        """Differential drive uses left_thrust_axis and right_thrust_axis."""
        node = _make_node()
        _, dd_pub, _ = _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'manual'
        node.drive_mode = 'differential'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        # axes[1]=0.5 (left_thrust_axis=1), axes[4]=0.8 (right_thrust_axis=4)
        joy = _make_joy_msg(
            axes=[0.0, 0.5, 0.0, 0.0, 0.8],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.DifferentialDrive') as MockDD, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_dd = MagicMock()
            MockDD.return_value = mock_dd
            node.joystickCallback(joy)

        assert mock_dd.left_thrust == 0.5
        assert mock_dd.right_thrust == 0.8
        dd_pub.publish.assert_called_once_with(mock_dd)

    def test_dd_custom_axes(self):
        """Differential drive respects custom axis indices."""
        node = _make_node()
        _, dd_pub, _ = _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'manual'
        node.drive_mode = 'differential'
        node.left_thrust_axis = 0
        node.right_thrust_axis = 3

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        joy = _make_joy_msg(
            axes=[0.3, 0.0, 0.0, 0.9],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.DifferentialDrive') as MockDD, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_dd = MagicMock()
            MockDD.return_value = mock_dd
            node.joystickCallback(joy)

        assert mock_dd.left_thrust == 0.3
        assert mock_dd.right_thrust == 0.9

    def test_dd_disabled_axis_gives_zero_thrust(self):
        """A thrust axis of NONE (-1) gives 0.0, not the pad's last axis."""
        node = _make_node()
        _, dd_pub, _ = _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'manual'
        node.drive_mode = 'differential'
        node.left_thrust_axis = -1
        node.right_thrust_axis = 4

        joy = _make_joy_msg(
            axes=[0.0, 0.5, 0.0, 0.0, 0.8],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.DifferentialDrive') as MockDD, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_dd = MagicMock()
            MockDD.return_value = mock_dd
            node.joystickCallback(joy)

        assert mock_dd.left_thrust == 0.0
        assert mock_dd.right_thrust == 0.8
        dd_pub.publish.assert_called_once_with(mock_dd)

    def test_dd_timestamp_uses_to_msg(self):
        """Differential drive timestamp uses .to_msg()."""
        node = _make_node()
        _, dd_pub, _ = _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'manual'
        node.drive_mode = 'differential'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        joy = _make_joy_msg(
            axes=[0.0, 0.5, 0.0, 0.0, 0.8],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.DifferentialDrive') as MockDD, \
                patch('joy_to_helm.joy_to_helm.String'):
            mock_dd = MagicMock()
            MockDD.return_value = mock_dd
            node.joystickCallback(joy)

        assert mock_dd.header.stamp == mock_time
        node.get_clock.return_value.now.return_value.to_msg.assert_called()

    def test_dd_not_published_when_not_manual(self):
        """Differential drive is not published when state is not manual."""
        node = _make_node()
        _, dd_pub, _ = _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'standby'
        node.drive_mode = 'differential'

        joy = _make_joy_msg(
            axes=[0.0, 0.5, 0.0, 0.0, 0.8],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.DifferentialDrive'), \
                patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)

        dd_pub.publish.assert_not_called()

    def test_helm_not_published_in_dd_mode(self):
        """Helm is not published when drive_mode is differential."""
        node = _make_node()
        helm_pub, dd_pub, _ = _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'manual'
        node.drive_mode = 'differential'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        joy = _make_joy_msg(
            axes=[0.0, 0.5, 0.0, 0.0, 0.8],
            buttons=[0] * 11
        )

        with patch('joy_to_helm.joy_to_helm.DifferentialDrive') as MockDD, \
                patch('joy_to_helm.joy_to_helm.String'):
            MockDD.return_value = MagicMock()
            node.joystickCallback(joy)

        helm_pub.publish.assert_not_called()
        dd_pub.publish.assert_called_once()


# ---------------------------------------------------------------------------
# Tests: Piloting mode state transitions
# ---------------------------------------------------------------------------

class TestJoystickStateTransitions:
    """Tests for manual/autonomous/standby button transitions."""

    def test_manual_button_sends_command(self):
        """Pressing manual button sends 'piloting_mode manual'."""
        node = _make_node()
        _, _, pm_pub = _configure_node(node)
        _activate_node(node)
        node.state = 'standby'

        mock_time = MagicMock()
        node.get_clock.return_value.now.return_value.to_msg.return_value = (
            mock_time)

        # buttons[0]=1 (manual_button)
        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        )

        with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
                patch('joy_to_helm.joy_to_helm.String') as MockString:
            mock_str = MagicMock()
            MockString.return_value = mock_str
            MockHelm.return_value = MagicMock()
            node.joystickCallback(joy)

        assert mock_str.data == 'piloting_mode manual'
        pm_pub.publish.assert_called_once_with(mock_str)
        assert node.state == 'manual'

    def test_autonomous_button_sends_command(self):
        """Pressing autonomous button sends 'piloting_mode autonomous'."""
        node = _make_node()
        _, _, pm_pub = _configure_node(node)
        _activate_node(node)
        node.state = 'standby'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0]
        )

        with patch('joy_to_helm.joy_to_helm.String') as MockString:
            mock_str = MagicMock()
            MockString.return_value = mock_str
            node.joystickCallback(joy)

        assert mock_str.data == 'piloting_mode autonomous'
        pm_pub.publish.assert_called_once()
        assert node.state == 'autonomous'

    def test_standby_button_sends_command(self):
        """Pressing standby button sends 'piloting_mode standby'."""
        node = _make_node()
        _, _, pm_pub = _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        )

        with patch('joy_to_helm.joy_to_helm.String') as MockString:
            mock_str = MagicMock()
            MockString.return_value = mock_str
            node.joystickCallback(joy)

        assert mock_str.data == 'piloting_mode standby'
        pm_pub.publish.assert_called_once()
        assert node.state == 'standby'

    def test_no_command_when_already_in_state(self):
        """No command is sent if already in the requested state."""
        node = _make_node()
        _, _, pm_pub = _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        )

        with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
                patch('joy_to_helm.joy_to_helm.String') as MockString:
            MockString.return_value = MagicMock()
            MockHelm.return_value = MagicMock()
            node.joystickCallback(joy)

        pm_pub.publish.assert_not_called()

    def test_last_button_wins(self):
        """When multiple state buttons pressed, last one wins."""
        node = _make_node()
        _, _, pm_pub = _configure_node(node)
        _activate_node(node)
        node.state = 'standby'

        # buttons[0]=manual, buttons[1]=standby, buttons[2]=autonomous all
        # pressed. The code checks them in order: manual, autonomous, standby.
        # standby_button=1 is checked last, so 'standby' wins.
        # Wait - actually: manual=0, autonomous=2, standby=1
        # Checked in order: buttons[0]->manual, buttons[2]->autonomous,
        # buttons[1]->standby.
        # So state_request ends up as 'standby' (last if with truthy value).
        # But the node is already in 'standby', so no command is sent.
        # Let's use a different starting state.
        node.state = 'manual'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0]
        )

        with patch('joy_to_helm.joy_to_helm.Helm') as MockHelm, \
                patch('joy_to_helm.joy_to_helm.String') as MockString:
            mock_str = MagicMock()
            MockString.return_value = mock_str
            MockHelm.return_value = MagicMock()
            node.joystickCallback(joy)

        # standby button (index 1) is checked last, so standby wins
        assert mock_str.data == 'piloting_mode standby'

    def test_no_buttons_pressed_no_command(self):
        """No command sent when no state buttons are pressed."""
        node = _make_node()
        _, _, pm_pub = _configure_node(node)
        _activate_node(node)
        node.state = 'standby'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        )

        with patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)

        pm_pub.publish.assert_not_called()


# ---------------------------------------------------------------------------
# Tests: Drive mode switching
# ---------------------------------------------------------------------------

class TestDriveModeSwitching:
    """Tests for switching between helm and differential drive modes."""

    def test_button_9_sets_helm_mode(self):
        """Button 9 switches to helm drive mode."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'standby'
        node.drive_mode = 'differential'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0]
        )

        with patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)

        assert node.drive_mode == 'helm'
        node.get_logger().info.assert_called()

    def test_button_10_sets_differential_when_allowed(self):
        """Button 10 switches to differential when allow_dd is True."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'standby'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]
        )

        with patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)

        assert node.drive_mode == 'differential'
        node.get_logger().info.assert_called()

    def test_button_10_blocked_when_not_allowed(self):
        """Button 10 does not switch to differential when allow_dd is False."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node, allow_dd=False)
        node.state = 'standby'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]
        )

        with patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)

        assert node.drive_mode == 'helm'

    def test_drive_mode_switch_logs_message(self):
        """Drive mode switch logs via get_logger().info()."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'standby'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0]
        )

        with patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)

        node.get_logger().info.assert_any_call('drive_mode %s' % 'helm')

    def test_both_drive_buttons_last_wins(self):
        """When buttons 9 and 10 both pressed, last checked wins."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node, allow_dd=True)
        node.state = 'standby'
        node.drive_mode = 'helm'

        joy = _make_joy_msg(
            axes=[0.0, 0.0, 1.0, 0.0],
            buttons=[0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1]
        )

        with patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)

        # Button 10 is checked after button 9, so differential wins
        assert node.drive_mode == 'differential'


# ---------------------------------------------------------------------------
# Tests: IndexError handling
# ---------------------------------------------------------------------------

class TestIndexErrorHandling:
    """Tests that short axes/buttons arrays don't crash."""

    def test_empty_axes_and_buttons(self):
        """Empty joy message does not raise."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        joy = _make_joy_msg(axes=[], buttons=[])

        with patch('joy_to_helm.joy_to_helm.Helm'), \
                patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)  # Should not raise

    def test_short_buttons_array(self):
        """Buttons array shorter than expected does not crash."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        joy = _make_joy_msg(axes=[0.0, 0.5, 1.0, 0.3], buttons=[1])

        with patch('joy_to_helm.joy_to_helm.Helm'), \
                patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)  # Should not raise

    def test_short_axes_array(self):
        """Axes array shorter than expected does not crash."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        # Enough buttons to pass button checks, but axes too short for helm
        joy = _make_joy_msg(
            axes=[0.0],
            buttons=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        )

        with patch('joy_to_helm.joy_to_helm.Helm'), \
                patch('joy_to_helm.joy_to_helm.String'):
            node.joystickCallback(joy)  # Should not raise


# ---------------------------------------------------------------------------
# Tests: Heartbeat callback
# ---------------------------------------------------------------------------

class TestHeartbeatCallback:
    """Tests for heartbeatCallback state updates."""

    def test_piloting_mode_updates_state(self):
        """Heartbeat with piloting_mode key updates node state."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)
        node.state = 'standby'

        msg = _make_heartbeat_msg([('piloting_mode', 'autonomous')])
        node.heartbeatCallback(msg)

        assert node.state == 'autonomous'

    def test_irrelevant_keys_ignored(self):
        """Heartbeat keys other than piloting_mode are ignored."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)
        node.state = 'manual'

        msg = _make_heartbeat_msg([
            ('battery_level', '85'),
            ('gps_status', 'fix'),
        ])
        node.heartbeatCallback(msg)

        assert node.state == 'manual'

    def test_multiple_values_piloting_mode_last(self):
        """When multiple values present, piloting_mode is still processed."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)
        node.state = 'standby'

        msg = _make_heartbeat_msg([
            ('battery_level', '85'),
            ('piloting_mode', 'manual'),
            ('gps_status', 'fix'),
        ])
        node.heartbeatCallback(msg)

        assert node.state == 'manual'


# ---------------------------------------------------------------------------
# Tests: Lifecycle on_configure
# ---------------------------------------------------------------------------

class TestLifecycleOnConfigure:
    """Tests for the on_configure lifecycle callback."""

    def test_on_configure_returns_success(self):
        """on_configure returns TransitionCallbackReturn.SUCCESS."""
        node = _make_node()
        result = _configure_node(node)
        # _configure_node already asserts SUCCESS; this test is explicit
        assert result is not None

    def test_on_configure_initializes_state(self):
        """on_configure sets state to standby and drive_mode to helm."""
        node = _make_node()
        _configure_node(node)

        assert node.state == 'standby'
        assert node.drive_mode == 'helm'

    def test_on_configure_creates_publishers(self):
        """on_configure creates helm, dd, and piloting_mode publishers."""
        node = _make_node()
        _configure_node(node)

        assert node.create_lifecycle_publisher.call_count == 2
        assert node.create_publisher.call_count == 1

    def test_on_configure_creates_subscribers(self):
        """on_configure creates joy and heartbeat subscribers."""
        node = _make_node()
        _configure_node(node)

        assert node.create_subscription.call_count == 2


# ---------------------------------------------------------------------------
# Tests: Lifecycle cleanup and shutdown
# ---------------------------------------------------------------------------

class TestLifecycleCleanupShutdown:
    """Tests for on_cleanup and on_shutdown lifecycle callbacks."""

    def test_on_cleanup_destroys_publishers(self):
        """on_cleanup destroys all publishers."""
        node = _make_node()
        helm_pub, dd_pub, pm_pub = _configure_node(node)
        _activate_node(node)

        state_mock = MagicMock()
        result = node.on_cleanup(state_mock)

        assert result == TransitionCallbackReturn.SUCCESS
        assert node.destroy_publisher.call_count == 3

    def test_on_cleanup_destroys_subscribers(self):
        """on_cleanup destroys all subscribers."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        state_mock = MagicMock()
        node.on_cleanup(state_mock)

        assert node.destroy_subscription.call_count == 2

    def test_on_shutdown_destroys_publishers(self):
        """on_shutdown destroys all publishers."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        state_mock = MagicMock()
        result = node.on_shutdown(state_mock)

        assert result == TransitionCallbackReturn.SUCCESS
        assert node.destroy_publisher.call_count == 3

    def test_on_shutdown_destroys_subscribers(self):
        """on_shutdown destroys all subscribers."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        state_mock = MagicMock()
        node.on_shutdown(state_mock)

        assert node.destroy_subscription.call_count == 2


# ---------------------------------------------------------------------------
# Tests: parameter declaration and the set-parameters callback
# ---------------------------------------------------------------------------

class TestParameterDeclaration:
    """Tests that on_configure declares every parameter and registers the callback."""

    def test_all_parameters_declared_with_defaults(self):
        """Every parameter is declared, and the defaults are today's behaviour."""
        node = _make_node()
        _configure_node(node)

        declared = {c.args[0]: c.args[1]
                    for c in node.declare_parameter.call_args_list}
        assert declared == {
            'allow_differential_drive': False,
            'throttle_axis': 1, 'slow_mode_axis': 2, 'rudder_axis': 3,
            'left_thrust_axis': 1, 'right_thrust_axis': 4,
            'manual_button': 0, 'autonomous_button': 2, 'standby_button': 1,
            'helm_drive_button': 9, 'differential_drive_button': 10,
            'throttle_axes': [], 'slow_mode_axes': [], 'rudder_axes': [],
            'slow_mode_factor': 0.35, 'full_mode_factor': 1.0,
        }

    def test_axis_lists_are_dynamically_typed(self):
        """The *_axes lists are declared without a fixed type (empty list)."""
        node = _make_node()
        _configure_node(node)

        for c in node.declare_parameter.call_args_list:
            name = c.args[0]
            if name.endswith('_axes'):
                assert len(c.args) == 3, name
                assert isinstance(c.args[2], ParameterDescriptor)
                assert c.args[2].dynamic_typing is True
            else:
                assert len(c.args) == 2, name

    def test_callback_registered(self):
        """on_configure registers parametersCallback for live changes."""
        node = _make_node()
        _configure_node(node)

        node.add_on_set_parameters_callback.assert_called_once_with(
            node.parametersCallback)

    def test_on_activate_reads_every_parameter(self):
        """on_activate applies the values given at start (file / -p)."""
        node = _make_node()
        _configure_node(node)
        node.get_parameters.return_value = [
            _param('throttle_axes', [1, 4]),
            _param('slow_mode_axis', -1),
            _param('full_mode_factor', 0.6),
            _param('manual_button', -1),
        ]
        with patch('rclpy.lifecycle.node.LifecycleNode.on_activate',
                   return_value=TransitionCallbackReturn.SUCCESS):
            result = node.on_activate(MagicMock())

        assert result == TransitionCallbackReturn.SUCCESS
        assert node.throttle_axes == [1, 4]
        assert node.slow_mode_axis == -1
        assert node.full_mode_factor == 0.6
        assert node.manual_button == -1
        requested = node.get_parameters.call_args.args[0]
        assert set(requested) >= {
            'allow_differential_drive', 'throttle_axis', 'throttle_axes',
            'rudder_axes', 'slow_mode_axes', 'slow_mode_factor',
            'full_mode_factor', 'helm_drive_button',
            'differential_drive_button'}


class TestParametersCallback:
    """Tests for validation and immediate application of parameter changes."""

    def test_accepts_axis_list_and_applies_it(self):
        """A valid integer list is accepted and takes effect at once."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        result = node.parametersCallback([_param('throttle_axes', [1, 4])])

        assert result.successful is True
        assert node.throttle_axes == [1, 4]

    def test_accepts_empty_list_in_any_array_type(self):
        """An empty list from ros2 param set arrives as a bool array: accepted."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)
        node.rudder_axes = [3, 0]

        result = node.parametersCallback(
            [_param('rudder_axes', [], Parameter.Type.BOOL_ARRAY)])

        assert result.successful is True
        assert node.rudder_axes == []

    def test_not_set_valid_at_start_up_but_refused_as_a_set(self):
        """NOT_SET: a start-up `[]` in a file (valid), or a delete (refused)."""
        from joy_to_helm.joy_to_helm import JoyToHelm
        node = _make_node()
        _configure_node(node)
        _activate_node(node)
        node.throttle_axes = [1, 4]
        not_set = _param('throttle_axes', None, Parameter.Type.NOT_SET)

        # on_activate reads a file's `[]` as NOT_SET: an empty list.
        assert JoyToHelm.validateParameter(not_set) is None
        # Through the callback it can only be `ros2 param delete`.
        result = node.parametersCallback([not_set])

        assert result.successful is False
        assert 'deleted' in result.reason
        assert node.throttle_axes == [1, 4]

    def test_rejects_non_integer_list(self):
        """A list of the wrong element type is rejected with a reason."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        result = node.parametersCallback([_param('throttle_axes', [1.5])])

        assert result.successful is False
        assert 'throttle_axes' in result.reason
        assert node.throttle_axes == []

    def test_rejects_negative_index_in_list(self):
        """A list may not hold a negative axis index."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        result = node.parametersCallback([_param('rudder_axes', [3, -1])])

        assert result.successful is False
        assert node.rudder_axes == []

    def test_scalar_axis_accepts_none_and_rejects_below(self):
        """A scalar index may be -1 (disabled) but nothing lower."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        assert node.parametersCallback(
            [_param('slow_mode_axis', -1)]).successful is True
        assert node.slow_mode_axis == -1
        result = node.parametersCallback([_param('slow_mode_axis', -2)])
        assert result.successful is False
        assert node.slow_mode_axis == -1

    def test_scalar_axis_rejects_wrong_type(self):
        """A scalar index must be an integer."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        result = node.parametersCallback([_param('throttle_axis', 1.0)])

        assert result.successful is False
        assert node.throttle_axis == 1

    def test_factor_range(self):
        """Factors are accepted in [0, 1] (int or float) and rejected outside.

        The integer case only exercises validateParameter's INTEGER branch: on
        a real node a factor is a static double and rclpy refuses an integer
        before this callback runs.
        """
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        assert node.parametersCallback(
            [_param('slow_mode_factor', 0.6)]).successful is True
        assert node.slow_mode_factor == 0.6
        assert node.parametersCallback(
            [_param('full_mode_factor', 1)]).successful is True
        assert node.full_mode_factor == 1.0
        assert node.parametersCallback(
            [_param('slow_mode_factor', 1.5)]).successful is False
        assert node.slow_mode_factor == 0.6
        assert node.parametersCallback(
            [_param('full_mode_factor', -0.1)]).successful is False
        assert node.full_mode_factor == 1.0

    def test_button_none_and_below(self):
        """A button may be -1 (disabled); -2 is rejected."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        assert node.parametersCallback(
            [_param('manual_button', -1)]).successful is True
        assert node.manual_button == -1
        assert node.parametersCallback(
            [_param('manual_button', -2)]).successful is False

    def test_rejected_batch_applies_nothing(self):
        """One bad value in a request leaves every value of it unapplied."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        result = node.parametersCallback([
            _param('throttle_axes', [1, 4]),
            _param('slow_mode_factor', 2.0),
        ])

        assert result.successful is False
        assert node.throttle_axes == []
        assert node.slow_mode_factor == 0.35

    def test_unknown_parameter_passes_through(self):
        """A parameter this node does not own (use_sim_time) is not rejected."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        result = node.parametersCallback([_param('use_sim_time', True)])

        assert result.successful is True

    def test_bool_parameter(self):
        """allow_differential_drive takes a bool and rejects anything else."""
        node = _make_node()
        _configure_node(node)
        _activate_node(node)

        assert node.parametersCallback(
            [_param('allow_differential_drive', True)]).successful is True
        assert node.allow_differential_drive is True
        assert node.parametersCallback(
            [_param('allow_differential_drive', 1)]).successful is False


# ---------------------------------------------------------------------------
# Tests: magnitude-wins axis lists
# ---------------------------------------------------------------------------

class TestAxisLists:
    """Tests for throttle_axes / rudder_axes / slow_mode_axes merging."""

    def test_pick_axis_largest_magnitude(self):
        """The listed axis with the largest |value| wins, whatever its sign."""
        from joy_to_helm.joy_to_helm import pick_axis
        assert pick_axis([0.2, -0.9, 0.5], [0, 1, 2]) == -0.9
        assert pick_axis([0.2, 0.3, 0.5], [0, 1, 2]) == 0.5

    def test_pick_axis_tie_first_listed_wins(self):
        """Equal and opposite deflections resolve to the first listed axis."""
        from joy_to_helm.joy_to_helm import pick_axis
        assert pick_axis([0.0, 0.7, 0.0, 0.0, -0.7], [1, 4]) == 0.7
        assert pick_axis([0.0, 0.7, 0.0, 0.0, -0.7], [4, 1]) == -0.7

    def test_pick_axis_skips_missing_and_none(self):
        """An index past the end, or -1, is skipped; nothing present gives None."""
        from joy_to_helm.joy_to_helm import pick_axis
        assert pick_axis([0.0, 0.4], [7, 1]) == 0.4
        assert pick_axis([0.0, 0.4], [-1, 1]) == 0.4
        assert pick_axis([0.0, 0.4], [7, 9]) is None
        assert pick_axis([0.0, 0.4], []) is None

    def test_pick_axis_skips_non_finite(self):
        """A NaN or inf axis never wins; all non-finite gives 0.0."""
        from joy_to_helm.joy_to_helm import pick_axis
        nan, inf = float('nan'), float('inf')
        assert pick_axis([0.0, nan, 0.0, 0.0, 0.6], [1, 4]) == 0.6
        assert pick_axis([0.0, -inf, 0.0, 0.0, -0.3], [1, 4]) == -0.3
        assert pick_axis([0.0, nan, 0.0, 0.0, inf], [1, 4]) == 0.0
        assert pick_axis([nan], [0]) == 0.0
        assert pick_axis([nan], [3]) is None

    def test_nan_stick_does_not_mask_healthy_one(self):
        """A NaN on the first listed stick: the second one drives."""
        node, _ = _manual_helm_node()
        node.throttle_axes = [1, 4]
        helm = _drive(node, [0.0, float('nan'), -1.0, 0.0, 0.5])
        assert helm is not None
        assert helm.throttle == 0.5

    def test_throttle_from_either_stick(self):
        """throttle_axes [1, 4]: the stick pushed further sets the throttle."""
        node, helm_pub = _manual_helm_node()
        node.throttle_axes = [1, 4]
        node.slow_mode_axis = -1

        helm = _drive(node, [0.0, 0.3, 0.0, 0.0, 0.8])
        assert helm.throttle == 0.8
        helm = _drive(node, [0.0, 0.9, 0.0, 0.0, 0.8])
        assert helm.throttle == 0.9
        assert helm_pub.publish.call_count == 2

    def test_opposing_sticks_harder_push_wins(self):
        """Opposite throttle on the two sticks: the larger magnitude wins."""
        node, _ = _manual_helm_node()
        node.throttle_axes = [1, 4]
        node.slow_mode_axis = -1

        helm = _drive(node, [0.0, 0.5, 0.0, 0.0, -0.8])
        assert helm.throttle == -0.8

    def test_rudder_from_either_stick_negated(self):
        """rudder_axes [3, 0]: the winning stick's X is negated like before."""
        node, _ = _manual_helm_node()
        node.rudder_axes = [3, 0]

        helm = _drive(node, [0.6, 0.0, 1.0, 0.2])
        assert helm.rudder == -0.6
        helm = _drive(node, [-0.1, 0.0, 1.0, 0.7])
        assert helm.rudder == -0.7

    def test_list_overrides_scalar(self):
        """A non-empty list is used instead of the scalar axis."""
        node, _ = _manual_helm_node()
        node.throttle_axis = 1
        node.throttle_axes = [4]

        helm = _drive(node, [0.0, 0.9, -1.0, 0.0, 0.2])
        assert helm.throttle == 0.2

    def test_empty_list_falls_back_to_scalar(self):
        """An empty list means the scalar axis, exactly as before."""
        node, _ = _manual_helm_node()
        node.throttle_axes = []
        node.rudder_axes = []
        node.slow_mode_axes = []

        helm = _drive(node, [0.0, 0.8, 1.0, 0.5])
        assert helm.throttle == 0.8 * 0.35
        assert helm.rudder == -0.5

    def test_slow_mode_from_either_trigger(self):
        """slow_mode_axes [2, 5]: either trigger pulled gives full speed.

        A released trigger reports +1.0, so this is not magnitude-wins (the
        released one would tie and win): any listed axis below zero lifts
        the limit.
        """
        node, _ = _manual_helm_node()
        node.slow_mode_axes = [2, 5]

        helm = _drive(node, [0.0, 0.8, 1.0, 0.0, 0.0, -1.0])
        assert helm.throttle == 0.8
        helm = _drive(node, [0.0, 0.8, -0.2, 0.0, 0.0, 1.0])
        assert helm.throttle == 0.8
        helm = _drive(node, [0.0, 0.8, 1.0, 0.0, 0.0, 1.0])
        assert helm.throttle == 0.8 * 0.35

    def test_slow_mode_list_partly_present(self):
        """A slow-mode list with one present axis uses that axis."""
        node, _ = _manual_helm_node()
        node.slow_mode_axes = [5, 2]

        assert _drive(node, [0.0, 0.8, -1.0, 0.0]).throttle == 0.8
        assert _drive(node, [0.0, 0.8, 1.0, 0.0]).throttle == 0.8 * 0.35

    def test_any_axis_negative(self):
        """any_axis_negative: True on any negative, False if none, None if absent."""
        from joy_to_helm.joy_to_helm import any_axis_negative
        assert any_axis_negative([1.0, -0.1], [0, 1]) is True
        assert any_axis_negative([1.0, 0.0], [0, 1]) is False
        assert any_axis_negative([1.0, 0.0], [5, -1]) is None
        assert any_axis_negative([1.0, 0.0], []) is None

    def test_any_axis_negative_skips_non_finite(self):
        """A NaN or -inf slow-mode value is present but not pulled."""
        from joy_to_helm.joy_to_helm import any_axis_negative
        nan, inf = float('nan'), float('inf')
        assert any_axis_negative([-inf], [0]) is False
        assert any_axis_negative([nan], [0]) is False
        assert any_axis_negative([-inf, -0.5], [0, 1]) is True

    def test_negative_inf_slow_mode_axis_keeps_slow_mode(self):
        """A -inf slow-mode sample does not lift the limit to full_mode_factor."""
        node, _ = _manual_helm_node()
        assert _drive(node, [0.0, 0.8, float('-inf'), 0.0]).throttle == (
            0.8 * 0.35)

    def test_all_listed_axes_missing_ignores_message(self):
        """A list with no present axis makes the message unusable: no helm."""
        node, helm_pub = _manual_helm_node()
        node.throttle_axes = [6, 7]

        assert _drive(node, [0.0, 0.8, 1.0, 0.5]) is None
        helm_pub.publish.assert_not_called()

    def test_disabled_throttle_axis_gives_zero(self):
        """throttle_axis -1 with no list: throttle 0.0, rudder still works."""
        node, _ = _manual_helm_node()
        node.throttle_axis = -1

        helm = _drive(node, [0.0, 0.8, 1.0, 0.5])
        assert helm.throttle == 0.0
        assert helm.rudder == -0.5


# ---------------------------------------------------------------------------
# Tests: slow-mode factors
# ---------------------------------------------------------------------------

class TestSlowModeFactors:
    """Tests for slow_mode_factor / full_mode_factor and a disabled slow axis."""

    def test_custom_factors(self):
        """The two factors are read from the parameters, not hard-coded."""
        node, _ = _manual_helm_node()
        node.slow_mode_factor = 0.5
        node.full_mode_factor = 0.8

        assert _drive(node, [0.0, 1.0, 1.0, 0.0]).throttle == 0.5
        assert _drive(node, [0.0, 1.0, -1.0, 0.0]).throttle == 0.8

    def test_slow_axis_disabled_always_full_factor(self):
        """slow_mode_axis -1 and an empty list: full_mode_factor, no trigger."""
        node, _ = _manual_helm_node()
        node.slow_mode_axis = -1
        node.full_mode_factor = 1.0

        # Axis 2 at +1 (trigger released) no longer limits the throttle.
        assert _drive(node, [0.0, 1.0, 1.0, 0.0]).throttle == 1.0
        # The slow-mode axis need not even be present (rudder moved to 0).
        node.rudder_axis = 0
        assert _drive(node, [0.0, 0.6]).throttle == 0.6

    def test_slow_axis_disabled_in_between_factor(self):
        """Always-on 0.6 (no trigger) is one parameter: full_mode_factor."""
        node, _ = _manual_helm_node()
        node.slow_mode_axis = -1
        node.full_mode_factor = 0.6

        assert _drive(node, [0.0, 1.0, 1.0, 0.0]).throttle == 0.6

    def test_slow_axis_missing_ignores_message(self):
        """An enabled slow-mode axis the pad lacks: no helm, as before."""
        node, helm_pub = _manual_helm_node()
        node.slow_mode_axis = 2

        assert _drive(node, [0.0, 0.6]) is None
        helm_pub.publish.assert_not_called()

    def test_zero_factor_allowed(self):
        """A factor of 0 is valid and parks the boat in that mode."""
        node, _ = _manual_helm_node()
        node.slow_mode_factor = 0.0

        assert _drive(node, [0.0, 1.0, 1.0, 0.0]).throttle == 0.0


# ---------------------------------------------------------------------------
# Tests: disabled buttons
# ---------------------------------------------------------------------------

class TestDisabledButtons:
    """Tests for NONE (-1) mode and drive buttons."""

    def test_disabled_mode_buttons_never_change_state(self):
        """With every mode button -1, pressing everything sends no command."""
        node, helm_pub = _manual_helm_node()
        _, _, pm_pub = node.create_lifecycle_publisher, None, (
            node.create_publisher.return_value)
        node.manual_button = -1
        node.autonomous_button = -1
        node.standby_button = -1

        helm = _drive(node, [0.0, 0.5, 1.0, 0.0], buttons=[1] * 11)

        pm_pub.publish.assert_not_called()
        assert node.state == 'manual'
        assert helm is not None
        helm_pub.publish.assert_called_once()

    def test_disabled_drive_buttons_keep_helm_mode(self):
        """With both drive buttons -1, buttons 9/10 do nothing."""
        node, helm_pub = _manual_helm_node()
        node.allow_differential_drive = True
        node.helm_drive_button = -1
        node.differential_drive_button = -1

        _drive(node, [0.0, 0.5, 1.0, 0.0, 0.0],
               buttons=[0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1])

        assert node.drive_mode == 'helm'
        helm_pub.publish.assert_called_once()

    def test_drive_buttons_are_parameters(self):
        """The drive buttons are no longer fixed at 9 and 10."""
        node, _ = _manual_helm_node()
        node.allow_differential_drive = True
        node.helm_drive_button = 4
        node.differential_drive_button = 5

        _drive(node, [0.0, 0.5, 1.0, 0.0, 0.0],
               buttons=[0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0])
        assert node.drive_mode == 'differential'
        _drive(node, [0.0, 0.5, 1.0, 0.0, 0.0],
               buttons=[0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0])
        assert node.drive_mode == 'helm'

    def test_short_button_array_drives_when_buttons_disabled(self):
        """A pad reporting no buttons still drives once no button is enabled."""
        node, helm_pub = _manual_helm_node()
        for name in ('manual_button', 'autonomous_button', 'standby_button',
                     'helm_drive_button', 'differential_drive_button'):
            setattr(node, name, -1)

        helm = _drive(node, [0.0, 0.5, 1.0, 0.2], buttons=[])

        assert helm.throttle == 0.5 * 0.35
        assert helm.rudder == -0.2
        helm_pub.publish.assert_called_once()

    def test_short_button_array_still_ignored_when_a_button_is_enabled(self):
        """An enabled button the pad lacks still ignores the message."""
        node, helm_pub = _manual_helm_node()
        node.manual_button = -1
        node.autonomous_button = -1
        node.standby_button = -1
        node.helm_drive_button = 9
        node.differential_drive_button = -1

        assert _drive(node, [0.0, 0.5, 1.0, 0.2], buttons=[0] * 9) is None
        helm_pub.publish.assert_not_called()
