#!/usr/bin/env python3

# Copyright 2016-2020 Roland Arsenault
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
#    * Neither the name of the Roland Arsenault nor the names of its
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

import math
from typing import List, Optional

from marine_interfaces.msg import DifferentialDrive
from marine_interfaces.msg import Heartbeat
from marine_interfaces.msg import Helm
from rcl_interfaces.msg import ParameterDescriptor
from rcl_interfaces.msg import ParameterType
from rcl_interfaces.msg import SetParametersResult
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.executors import SingleThreadedExecutor
from rclpy.lifecycle import Node
from rclpy.lifecycle import Publisher
from rclpy.lifecycle import State
from rclpy.lifecycle import TransitionCallbackReturn
from rclpy.parameter import Parameter
from sensor_msgs.msg import Joy
from std_msgs.msg import String

# A button or axis index of NONE (-1) disables that function.
NONE = -1

# Integer parameters: name -> attribute (same name). NONE disables the button or
# the axis; a scalar axis is only read while the matching *_axes list is empty.
_INT_PARAMS = (
    'throttle_axis', 'slow_mode_axis', 'rudder_axis',
    'left_thrust_axis', 'right_thrust_axis',
    'manual_button', 'autonomous_button', 'standby_button',
    'helm_drive_button', 'differential_drive_button',
)
# Integer-list parameters: a non-empty list replaces the scalar axis of the same
# function. For throttle and rudder the listed axis with the largest magnitude
# is the one used; for slow mode any listed axis pulled below zero gives full
# speed (a released trigger reports +1, so magnitude would let it win).
_INT_LIST_PARAMS = ('throttle_axes', 'slow_mode_axes', 'rudder_axes')
# Throttle factors, each in [0, 1].
_FACTOR_PARAMS = ('slow_mode_factor', 'full_mode_factor')
_BOOL_PARAMS = ('allow_differential_drive',)
# The buttons, which act while the node is inactive too: marine/send_command is
# a plain publisher (the pad's standby works without an activated node) and the
# drive-mode buttons latch drive_mode. Their start-up values are applied at
# configure; every other value waits for a successful activate.
_BUTTON_PARAMS = (
    'manual_button', 'autonomous_button', 'standby_button',
    'helm_drive_button', 'differential_drive_button',
)

_OWN_PARAMS = (_BOOL_PARAMS + _INT_PARAMS + _INT_LIST_PARAMS
               + _FACTOR_PARAMS)

# Array parameter types an *_axes value may arrive as: the integer array itself,
# or an EMPTY array that `ros2 param set node throttle_axes "[]"` types as a bool
# array (every element of an empty list is a bool) and that rclpy declares as a
# byte array. A `[]` in a parameter FILE loads as "not set", also an empty list.
_ARRAY_TYPES = (
    ParameterType.PARAMETER_INTEGER_ARRAY,
    ParameterType.PARAMETER_BOOL_ARRAY,
    ParameterType.PARAMETER_BYTE_ARRAY,
    ParameterType.PARAMETER_DOUBLE_ARRAY,
    ParameterType.PARAMETER_STRING_ARRAY,
)


def _int_list(value) -> Optional[List[int]]:
    """Return the ints of an integer array ParameterValue, [] for an empty array.

    Returns None when the value is not an array of integers (a non-empty array
    of another type, or a scalar), so the caller can reject it with a reason.
    """
    if value.type == ParameterType.PARAMETER_INTEGER_ARRAY:
        return [int(v) for v in value.integer_array_value]
    if value.type == ParameterType.PARAMETER_NOT_SET:
        return []
    if value.type in _ARRAY_TYPES:
        for field in ('bool_array_value', 'byte_array_value',
                      'double_array_value', 'string_array_value'):
            if len(getattr(value, field)) > 0:
                return None
        return []
    return None


def pick_axis(axes, indices) -> Optional[float]:
    """Return the value of the listed axis with the largest magnitude.

    ``indices`` lists axis indices in priority order; an index that is not
    present in ``axes`` (or is NONE) is skipped. On a tie the first listed axis
    wins, so opposing sticks of equal deflection resolve deterministically.
    A non-finite value (NaN, inf) is skipped: NaN compares false, so it would
    otherwise win over a healthy second stick. Returns None when none of the
    listed axes is present, and 0.0 (as for a disabled axis) when every
    present one is non-finite.
    """
    best = None
    present = False
    for i in indices:
        if i < 0 or i >= len(axes):
            continue
        present = True
        v = float(axes[i])
        if not math.isfinite(v):
            continue
        if best is None or abs(v) > abs(best):
            best = v
    if best is None and present:
        return 0.0
    return best


def any_axis_negative(axes, indices) -> Optional[bool]:
    """Return whether any listed, present axis is below zero.

    A non-finite value (NaN, -inf) counts as present but not pulled, so a
    glitching trigger leaves slow mode on rather than lifting the limit.
    Returns None when none of the listed axes is present in ``axes``.
    """
    present = False
    for i in indices:
        if i < 0 or i >= len(axes):
            continue
        present = True
        v = float(axes[i])
        if math.isfinite(v) and v < 0:
            return True
    return False if present else None


class JoyToHelm(Node):

    def __init__(self, node_name, **kwargs):
        super().__init__(node_name, **kwargs)

        self.helm_publisher: Optional[Publisher] = None
        self.dd_publisher: Optional[Publisher] = None
        self.piloting_mode_publisher: Optional[Publisher] = None

    def on_configure(self, state: State) -> TransitionCallbackReturn:
        self.state = 'standby'
        self.drive_mode = 'helm'
        self.allow_differential_drive = False

        # Scalar axes (the pre-list interface, still the default): throttle is
        # the left stick up/down, rudder the right stick left/right, slow mode
        # the left trigger. Each is used only while its *_axes list is empty.
        self.throttle_axis = 1
        self.slow_mode_axis = 2
        self.rudder_axis = 3
        # Lists of axes merged by magnitude; empty = use the scalar above.
        self.throttle_axes: List[int] = []
        self.slow_mode_axes: List[int] = []
        self.rudder_axes: List[int] = []

        # Throttle is scaled by slow_mode_factor unless a slow-mode axis is
        # pulled below zero, which gives full_mode_factor. With no slow-mode
        # axis at all (NONE and an empty list) full_mode_factor always applies.
        self.slow_mode_factor = 0.35
        self.full_mode_factor = 1.0

        # Buttons; NONE disables one.
        self.manual_button = 0
        self.autonomous_button = 2
        self.standby_button = 1
        self.helm_drive_button = 9
        self.differential_drive_button = 10

        self.left_thrust_axis = 1
        self.right_thrust_axis = 4

        self.declare_parameter('allow_differential_drive', False)
        for name in _INT_PARAMS:
            self.declare_parameter(name, getattr(self, name))
        # An empty list has no element type, so these are declared without a
        # fixed type: `ros2 param set` can then hand over "[1, 4]" and "[]".
        for name in _INT_LIST_PARAMS:
            self.declare_parameter(
                name, getattr(self, name),
                ParameterDescriptor(dynamic_typing=True))
        for name in _FACTOR_PARAMS:
            self.declare_parameter(name, getattr(self, name))

        self.add_on_set_parameters_callback(self.parametersCallback)

        self.helm_publisher = self.create_lifecycle_publisher(
            Helm, 'helm', 10)

        self.dd_publisher = self.create_lifecycle_publisher(
            DifferentialDrive, 'differential_drive', 10)

        self.piloting_mode_publisher = self.create_publisher(
            String, 'marine/send_command', 10)

        self.joy_subscriber = self.create_subscription(
            Joy, 'joy', self.joystickCallback, 10)

        self.heartbeat_subscriber = self.create_subscription(
            Heartbeat, 'marine/heartbeat',
            self.heartbeatCallback, 10)

        self.applyStartupButtons()
        return TransitionCallbackReturn.SUCCESS

    def on_activate(self, state: State) -> TransitionCallbackReturn:
        # Values given at start (parameter file, -p) were set before the
        # callback existed, so read everything once here; later changes
        # arrive through parametersCallback and apply at once.
        params = self.get_parameters(
            list(_BOOL_PARAMS + _INT_PARAMS + _INT_LIST_PARAMS
                 + _FACTOR_PARAMS))
        # Start-up values bypassed parametersCallback, so check them by the
        # same rules here. A bad one fails the transition: the node stays
        # inactive (no helm or differential_drive; the buttons applied at
        # configure still send piloting_mode) until the value is corrected
        # with `ros2 param set` and the node is activated again. Every bad
        # value is logged before failing, so a file with several is fixed in
        # one round rather than one activate at a time.
        invalid = False
        for param in params:
            reason = self.validateParameter(param)
            if reason is not None:
                invalid = True
                self.get_logger().error(
                    'start-up parameter %s = %r rejected: %s; not activating'
                    % (param.name, param.value, reason))
        if invalid:
            return TransitionCallbackReturn.FAILURE
        self.applyParameters(params)

        for name in (_BOOL_PARAMS + _INT_PARAMS + _INT_LIST_PARAMS
                     + _FACTOR_PARAMS):
            self.get_logger().info('%s: %s' % (name, getattr(self, name)))

        return super().on_activate(state)

    def applyStartupButtons(self) -> None:
        """Apply the start-up button values, disabling any invalid one.

        The joy subscription and the marine/send_command publisher are live
        from configure on, so without this an inactive node (before any
        activate, or after a failed one) would send piloting_mode commands
        from the default buttons 0/1/2 even when the operator's parameter
        file disabled or moved them. A button whose start-up value is invalid
        is DISABLED (NONE), never left on its default; on_activate still
        fails on it until it is corrected. Configure itself still succeeds:
        a failed configure cannot be retried (the parameters are already
        declared).
        """
        for param in self.get_parameters(list(_BUTTON_PARAMS)):
            reason = self.validateParameter(param)
            if reason is None:
                self.applyParameters([param])
            else:
                setattr(self, param.name, NONE)
                self.get_logger().error(
                    'start-up parameter %s = %r rejected: %s; button '
                    'disabled until corrected' % (
                        param.name, param.value, reason))

    def on_deactivate(self, state: State) -> TransitionCallbackReturn:
        return super().on_deactivate(state)

    def on_cleanup(self, state: State) -> TransitionCallbackReturn:
        self.destroy_publisher(self.helm_publisher)
        self.destroy_publisher(self.dd_publisher)
        self.destroy_publisher(self.piloting_mode_publisher)
        self.destroy_subscription(self.joy_subscriber)
        self.destroy_subscription(self.heartbeat_subscriber)
        return TransitionCallbackReturn.SUCCESS

    def on_shutdown(self, state: State) -> TransitionCallbackReturn:
        self.destroy_publisher(self.helm_publisher)
        self.destroy_publisher(self.dd_publisher)
        self.destroy_publisher(self.piloting_mode_publisher)
        self.destroy_subscription(self.joy_subscriber)
        self.destroy_subscription(self.heartbeat_subscriber)
        return TransitionCallbackReturn.SUCCESS

    @staticmethod
    def validateParameter(param: Parameter) -> Optional[str]:
        """Return why ``param`` is not acceptable, or None when it is."""
        name = param.name
        value = param.get_parameter_value()
        if name in _BOOL_PARAMS:
            if value.type != ParameterType.PARAMETER_BOOL:
                return '%s must be a bool' % name
        elif name in _INT_PARAMS:
            if value.type != ParameterType.PARAMETER_INTEGER:
                return '%s must be an integer' % name
            if value.integer_value < NONE:
                return '%s must be an index >= 0, or %d to disable it' % (
                    name, NONE)
        elif name in _INT_LIST_PARAMS:
            indices = _int_list(value)
            if indices is None:
                return '%s must be a list of integers (or empty)' % name
            if any(i < 0 for i in indices):
                return '%s must list axis indices >= 0' % name
        elif name in _FACTOR_PARAMS:
            # INTEGER is unreachable on a real node (factors are declared as
            # static doubles; the owner chose not to accept integers).
            if value.type not in (ParameterType.PARAMETER_DOUBLE,
                                  ParameterType.PARAMETER_INTEGER):
                return '%s must be a number' % name
            factor = (value.double_value
                      if value.type == ParameterType.PARAMETER_DOUBLE
                      else float(value.integer_value))
            if not 0.0 <= factor <= 1.0:
                return '%s must be in [0, 1]' % name
        return None

    def applyParameters(self, params) -> None:
        """Copy already-validated parameter values onto the node."""
        for param in params:
            name = param.name
            value = param.get_parameter_value()
            if name in _BOOL_PARAMS:
                setattr(self, name, bool(value.bool_value))
                # Differential drive disallowed while selected: back to helm,
                # or the node would keep publishing differential_drive (and
                # with helm_drive_button -1 the pad has no way back).
                if (name == 'allow_differential_drive'
                        and not self.allow_differential_drive
                        and self.drive_mode == 'differential'):
                    self.drive_mode = 'helm'
                    self.get_logger().info(
                        'drive_mode %s (differential drive disallowed)'
                        % self.drive_mode)
            elif name in _INT_PARAMS:
                setattr(self, name, int(value.integer_value))
            elif name in _INT_LIST_PARAMS:
                setattr(self, name, _int_list(value))
            elif name in _FACTOR_PARAMS:
                setattr(self, name, (
                    float(value.double_value)
                    if value.type == ParameterType.PARAMETER_DOUBLE
                    else float(value.integer_value)))

    def parametersCallback(self, params) -> SetParametersResult:
        """Validate a set-parameters request and apply it immediately."""
        for param in params:
            # `ros2 param delete` arrives here as NOT_SET, and rclpy would
            # undeclare the parameter, so the next activate's get_parameters
            # would raise. A start-up `[]` in a file (also NOT_SET) does not
            # pass through here, and an empty list set or reloaded later
            # arrives as an empty array, so only a delete is refused.
            if (param.name in _OWN_PARAMS
                    and param.type_ == Parameter.Type.NOT_SET):
                reason = ('%s cannot be deleted; set it to [] (a list) or '
                          '%d (an index) instead' % (param.name, NONE))
            else:
                reason = self.validateParameter(param)
            if reason is not None:
                self.get_logger().warning('rejected parameter: %s' % reason)
                return SetParametersResult(successful=False, reason=reason)
        self.applyParameters(params)
        for param in params:
            if param.name in (_BOOL_PARAMS + _INT_PARAMS + _INT_LIST_PARAMS
                              + _FACTOR_PARAMS):
                self.get_logger().info(
                    '%s: %s' % (param.name, getattr(self, param.name)))
        return SetParametersResult(successful=True)

    def axisIndices(self, function: str) -> List[int]:
        """Return the axis indices read for ``function`` (throttle, ...)."""
        listed = getattr(self, function + '_axes')
        if listed:
            return list(listed)
        scalar = getattr(self, function + '_axis')
        return [] if scalar == NONE else [scalar]

    def buttonPressed(self, msg, index: int) -> bool:
        """Return whether button ``index`` is pressed; NONE is never pressed.

        An enabled button that the pad does not report raises IndexError,
        which ends joystickCallback for that message: what was done before
        it, such as a piloting_mode command sent, stays done.
        """
        if index == NONE:
            return False
        return bool(msg.buttons[index])

    def heartbeatCallback(self, msg):
        for kv in msg.values:
            if kv.key == 'piloting_mode':
                self.state = kv.value

    def joystickCallback(self, msg):
        state_request = None
        try:
            if self.buttonPressed(msg, self.manual_button):
                state_request = 'manual'
            if self.buttonPressed(msg, self.autonomous_button):
                state_request = 'autonomous'
            if self.buttonPressed(msg, self.standby_button):
                state_request = 'standby'
            # The mode request is sent before the drive buttons are read, so
            # a drive button the pad does not report cannot drop it.
            if state_request is not None and state_request != self.state:
                piloting_mode_command = String()
                piloting_mode_command.data = (
                    'piloting_mode ' + state_request)
                self.piloting_mode_publisher.publish(
                    piloting_mode_command)
                self.state = state_request
            if self.buttonPressed(msg, self.helm_drive_button):
                self.drive_mode = 'helm'
                self.get_logger().info(
                    'drive_mode %s' % self.drive_mode)
            # Not read at all while differential drive is disallowed.
            if (self.allow_differential_drive
                    and self.buttonPressed(
                        msg, self.differential_drive_button)):
                self.drive_mode = 'differential'
                self.get_logger().info(
                    'drive_mode %s' % self.drive_mode)

            if self.state == 'manual':
                if self.drive_mode == 'helm':
                    helm = self.helmFromAxes(msg.axes)
                    if helm is not None:
                        self.helm_publisher.publish(helm)
                if self.drive_mode == 'differential':
                    d = DifferentialDrive()
                    d.header.stamp = self.get_clock().now().to_msg()
                    # NONE gives no thrust on that side; indexing with it
                    # would read the pad's last axis.
                    d.left_thrust = (
                        0.0 if self.left_thrust_axis == NONE
                        else msg.axes[self.left_thrust_axis])
                    d.right_thrust = (
                        0.0 if self.right_thrust_axis == NONE
                        else msg.axes[self.right_thrust_axis])
                    self.dd_publisher.publish(d)
        except IndexError:
            pass

    def helmFromAxes(self, axes) -> Optional[Helm]:
        """Return the Helm for ``axes``, or None when a needed axis is absent.

        Throttle and rudder each come from the configured axis (or the listed
        axis of largest magnitude); slow mode is lifted when any configured
        slow-mode axis is below zero. A function with no present axis makes
        the whole message unusable, as a missing axis always did. A disabled
        function (NONE, no list) contributes 0.0 (throttle, rudder) or full
        speed (slow mode). Rudder is negated: every stick's X axis reports
        left as positive, so the same sign applies to whichever stick wins.
        """
        throttle = self.functionValue(axes, 'throttle')
        rudder = self.functionValue(axes, 'rudder')
        if throttle is None or rudder is None:
            return None
        slow_indices = self.axisIndices('slow_mode')
        limit_factor = self.full_mode_factor
        if slow_indices:
            full = any_axis_negative(axes, slow_indices)
            if full is None:
                return None
            if not full:
                limit_factor = self.slow_mode_factor
        helm = Helm()
        helm.header.stamp = self.get_clock().now().to_msg()
        helm.throttle = throttle * limit_factor
        helm.rudder = -rudder
        return helm

    def functionValue(self, axes, function: str) -> Optional[float]:
        """Return the axis value for ``function``: 0.0 if disabled, None if absent."""
        indices = self.axisIndices(function)
        if not indices:
            return 0.0
        return pick_axis(axes, indices)


def main(args=None):
    rclpy.init()
    executor = SingleThreadedExecutor()
    joy_to_helm = JoyToHelm('joy_to_helm')
    executor.add_node(joy_to_helm)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
