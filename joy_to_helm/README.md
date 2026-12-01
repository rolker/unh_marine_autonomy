# joy_to_helm

A ROS 2 lifecycle node that converts joystick input to marine helm or differential drive commands, with piloting mode management.

## Overview

`joy_to_helm` translates `sensor_msgs/Joy` messages into `marine_interfaces/Helm` or `marine_interfaces/DifferentialDrive` commands for marine vessel control. It supports two drive modes (helm and differential), three piloting modes (manual, autonomous, standby), and a slow-mode throttle limiter.

The node uses the ROS 2 lifecycle pattern: parameters are declared in `on_configure` and read in `on_activate` (the buttons already at configure, see below), and every parameter can also be changed while the node runs (see Live parameter changes). Lifecycle publishers for `helm` and `differential_drive` only publish when the node is active. The `marine/send_command` publisher is a regular publisher that works in all states.

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `throttle_axis` | int | 1 | Joystick axis index for throttle (helm mode); -1 disables (throttle 0). Used only while `throttle_axes` is empty |
| `rudder_axis` | int | 3 | Joystick axis index for rudder (helm mode); -1 disables (rudder 0). Used only while `rudder_axes` is empty |
| `slow_mode_axis` | int | 2 | Joystick axis index for the slow-mode toggle; -1 disables (always `full_mode_factor`). Used only while `slow_mode_axes` is empty |
| `throttle_axes` | int[] | [] | Axes merged for throttle: the one with the largest magnitude wins (ties: first listed; a NaN or infinite value is skipped, and throttle is 0 when every listed axis is non-finite). Non-empty replaces `throttle_axis` |
| `rudder_axes` | int[] | [] | Axes merged for rudder, largest magnitude wins (non-finite values skipped as for `throttle_axes`). Non-empty replaces `rudder_axis` |
| `slow_mode_axes` | int[] | [] | Slow-mode axes: any one with a finite value below zero gives full speed (NaN or -inf keeps slow mode). Non-empty replaces `slow_mode_axis` |
| `slow_mode_factor` | float | 0.35 | Throttle factor while no slow-mode axis has a finite value below zero; in [0, 1] |
| `full_mode_factor` | float | 1.0 | Throttle factor while a slow-mode axis has a finite value below zero, or when there is no slow-mode axis; in [0, 1] |
| `left_thrust_axis` | int | 1 | Joystick axis index for left thrust (differential mode); -1 disables (left thrust 0) |
| `right_thrust_axis` | int | 4 | Joystick axis index for right thrust (differential mode); -1 disables (right thrust 0) |
| `manual_button` | int | 0 | Joystick button index to request manual mode; -1 disables |
| `autonomous_button` | int | 2 | Joystick button index to request autonomous mode; -1 disables |
| `standby_button` | int | 1 | Joystick button index to request standby mode; -1 disables |
| `helm_drive_button` | int | 9 | Joystick button index that selects helm drive mode; -1 disables |
| `differential_drive_button` | int | 10 | Joystick button index that selects differential drive mode (needs `allow_differential_drive`); -1 disables |
| `allow_differential_drive` | bool | false | Enable switching to differential drive mode |

Write the two factors with a decimal point (`1.0`, not `1`): they are declared as doubles, so on Jazzy and Rolling an integer in a parameter file or `-p` stops the node from configuring (see Live parameter changes), and `ros2 param set` rejects one.

The defaults reproduce the node's original fixed behaviour: one axis per function, the left trigger as slow-mode toggle, buttons 0/1/2 for the piloting modes and 9/10 for the drive modes.

An index that the pad does not report is not all-or-nothing. Each `Joy` message is read in this order: the manual, autonomous and standby buttons; then the `piloting_mode` command a pressed mode button requested is sent; then the helm-drive button, the differential-drive button (read only while `allow_differential_drive` is true), and (in manual mode) the axes. Reading stops at the first **enabled** index the `buttons` or `axes` array is too short for, and what was done before it stays done:

- a missing mode button: no `piloting_mode` command is sent for that message;
- a missing drive button: the `piloting_mode` command a pressed mode button requested has already been sent, so a pad without the drive buttons still has its standby, manual and autonomous buttons; a pressed `helm_drive_button`, read before a missing `differential_drive_button`, has also already selected helm mode; only that message's `helm` or `differential_drive` is dropped;
- a missing axis: the `piloting_mode` command has already been sent (and a drive mode selected); only the `helm` or `differential_drive` message is dropped.

Before this order, a drive button the pad did not report (including button 10 on a pad with ten buttons, which was read even while differential drive was disallowed) also dropped that message's mode request, standby included.

A disabled index (-1) is never read, so a pad reporting fewer buttons still drives once every button is disabled. For an axis list, only the listed axes that are present count; a list with none present drops that message's `helm`, as a missing axis does.

### Live parameter changes

Every parameter above is validated and applied by a set-parameters callback, so a change takes effect on the next `Joy` message without a lifecycle transition:

```bash
ros2 param set /joy_to_helm throttle_axes "[1, 4]"     # either stick's Y
ros2 param set /joy_to_helm rudder_axes "[3, 0]"       # either stick's X
ros2 param set /joy_to_helm full_mode_factor 0.6       # lower the full-speed factor first
ros2 param set /joy_to_helm slow_mode_axis -1          # then no trigger: 60 % always
ros2 param set /joy_to_helm throttle_axes "[]"         # back to throttle_axis
```

Each change acts on the very next `Joy` message, also while the boat is under manual control, so a sequence of changes is driven through step by step: order it so that no step in between gives more throttle than intended. Above, lowering `full_mode_factor` first keeps throttle at or below 60 %; disabling the slow-mode axis first would give full throttle (factor 1.0) until the second command arrives.

Rejected with a reason (the value stays as it was): a scalar index below -1, a list holding a negative index or a non-integer, a factor outside [0, 1], a value of the wrong type, and `ros2 param delete` of any of these parameters (set a list to `"[]"` or an index to -1 instead). An atomic request (`set_parameters_atomically`) is accepted or rejected as a whole; `ros2 param load` (and, on newer distributions, `ros2 param set` with several names) sets the parameters one at a time, so the valid ones are applied and only the bad ones are rejected. The `*_axes` lists are declared without a fixed type so that `"[]"` (which `ros2 param set` types as an empty bool array) is accepted.

A start-up value (a parameter file or `-p`) of the wrong type for a statically typed parameter (every one except the `*_axes` lists: for example `manual_button: true`, `manual_button:=1.0` or `allow_differential_drive:=1`) is refused by rclpy when the node declares it: configure returns ERROR before the `joy` subscription exists, so the pad has no standby at all until the value is fixed and the node is started again. The two paragraphs below cover start-up values of the right type.

Values given at start-up of the right type are checked by the same rules when the node activates. A bad one is logged as an error naming the parameter, its value and the allowed range, and the activate transition fails: the node stays inactive and publishes no `helm` or `differential_drive` message until the value is corrected with `ros2 param set` and the node is activated again.

The buttons act while the node is inactive (before any activate, or after a failed one): `marine/send_command` is a regular publisher, so the pad's standby button works without an activated node. Their start-up values (`manual_button`, `standby_button`, `autonomous_button`, `helm_drive_button`, `differential_drive_button`) are therefore applied at configure, checked by the same rules; an invalid one is logged as an error and **disabled** (-1), never left on its default, and activate still fails on it. So an inactive node:

- sends `piloting_mode manual/standby/autonomous` from the configured mode buttons only (a button the file disabled sends nothing, a remapped one works from its new index, the default index no longer does);
- lets the configured drive-mode buttons select helm, but not differential unless `allow_differential_drive` is set live (its start-up value is applied only at a successful activate; a live `ros2 param set` applies at once, also on an inactive node);
- publishes no `helm` or `differential_drive`; every other start-up value waits for a successful activate.

## Subscribed Topics

| Topic | Type | Description |
|-------|------|-------------|
| `joy` | `sensor_msgs/Joy` | Joystick input (axes and buttons) |
| `marine/heartbeat` | `marine_interfaces/Heartbeat` | System heartbeat; updates piloting mode from `piloting_mode` key |

## Published Topics

| Topic | Type | Description |
|-------|------|-------------|
| `helm` | `marine_interfaces/Helm` | Throttle and rudder commands (lifecycle-managed, helm mode only) |
| `differential_drive` | `marine_interfaces/DifferentialDrive` | Left/right thrust commands (lifecycle-managed, differential mode only) |
| `marine/send_command` | `std_msgs/String` | Piloting mode change requests (e.g., `piloting_mode manual`) |

## Drive Modes

The node supports two drive modes, selectable via joystick buttons:

- **Helm** (default): Publishes `Helm` messages with throttle and rudder. `helm_drive_button` (default 9) switches to helm mode.
- **Differential**: Publishes `DifferentialDrive` messages with independent left/right thrust. `differential_drive_button` (default 10) switches to differential mode, but only when `allow_differential_drive` is `true`. Setting `allow_differential_drive` to `false` while in differential mode returns the node to helm mode.

Commands are only published when the piloting mode is `manual`.

## Slow Mode

In helm mode, throttle is scaled by a limit factor set by the slow-mode axis (or axes):

- **Slow mode** (default): Throttle is multiplied by `slow_mode_factor` (default **0.35**) while no slow-mode axis has a finite value below zero (trigger released, or a NaN or -inf sample: a glitching trigger keeps slow mode).
- **Full mode**: Throttle is multiplied by `full_mode_factor` (default **1.0**) while any slow-mode axis has a finite value below zero (trigger pulled), or always when there is no slow-mode axis (`slow_mode_axis: -1` and `slow_mode_axes: []`).

Rudder is always passed through at full scale, negated from the joystick axis. Every stick's X axis on an Xbox-layout pad reports left as positive, so the same negation applies whichever listed axis wins.

## Several axes per function

`throttle_axes` and `rudder_axes` let more than one axis drive a function, for a pad where either stick should steer the boat. On each message the listed axis with the largest magnitude is used (on a tie, the first listed one), so two sticks pushed in opposite directions resolve to the harder push rather than cancelling. A NaN or infinite axis value never wins (a glitching stick cannot mask a healthy one); when every listed axis, or the single scalar axis, is non-finite the function gives 0, as a disabled axis does. The slow-mode list is different: a released trigger reports +1, so there any listed axis with a finite value below zero lifts the limit.

## Usage

**Launch with default parameters:**
```bash
ros2 launch joy_to_helm joy_to_helm_launch.py
```

**Run with parameter overrides:**
```bash
ros2 run joy_to_helm joy_to_helm --ros-args \
  -p throttle_axis:=3 \
  -p rudder_axis:=0 \
  -p allow_differential_drive:=true
```

**Either stick drives, full speed, no mode buttons** (the demo configuration):
```bash
ros2 run joy_to_helm joy_to_helm --ros-args \
  -p "throttle_axes:=[1, 4]" \
  -p "rudder_axes:=[3, 0]" \
  -p slow_mode_axis:=-1 \
  -p manual_button:=-1 -p standby_button:=-1 -p autonomous_button:=-1 \
  -p helm_drive_button:=-1 -p differential_drive_button:=-1
```

With every mode button disabled the pad cannot request manual or standby: the node publishes helm only while the piloting mode, which it follows from `marine/heartbeat`, is `manual`, so the mode must be set, and standby reached, from another operator station.
