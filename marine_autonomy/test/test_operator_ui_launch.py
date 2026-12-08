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

"""Tests for operator_ui_launch.py: closing CAMP ends the launch by default.

CAMP is never started. Most tests build the launch description without
running it. The grouped-include tests run a launch service with a process
that exits at once (`true`) standing in for CAMP.
"""

import importlib.util
import os

from launch import LaunchContext
from launch import LaunchDescription
from launch import LaunchDescriptionSource
from launch import LaunchService
from launch.actions import DeclareLaunchArgument
from launch.actions import ExecuteProcess
from launch.actions import GroupAction
from launch.actions import IncludeLaunchDescription
from launch.actions import OpaqueFunction
from launch.actions import RegisterEventHandler
from launch.actions import Shutdown
from launch.actions import TimerAction
from launch.conditions import InvalidConditionExpressionError
from launch.event_handlers import OnProcessStart
from launch.event_handlers import OnShutdown
from launch.utilities.type_utils import perform_typed_substitution
from launch.utilities import normalize_to_list_of_substitutions
from launch.utilities import perform_substitutions
from launch_ros.actions import Node
from launch_ros.utilities import evaluate_parameters
import pytest

LAUNCH_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    '..', 'launch', 'operator_ui_launch.py')


@pytest.fixture(autouse=True, scope='module')
def ros_log_dir(tmp_path_factory):
    # Building Nodes and running a LaunchService write launch logs; keep them
    # out of ~/.ros/log. Launch picks its log directory once per process, so
    # this is set for the whole module, before the first test.
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv('ROS_LOG_DIR', str(tmp_path_factory.mktemp('ros_log')))
        yield


def _load_module():
    # The launch directory is not a package: load the file by path.
    spec = importlib.util.spec_from_file_location('operator_ui_launch', LAUNCH_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _launch_description():
    return _load_module().generate_launch_description()


def _context(value=None):
    context = LaunchContext()
    context.launch_configurations['namespace'] = 'operator'
    context.launch_configurations['robot_namespace'] = 'ben'
    if value is not None:
        context.launch_configurations['camp_ends_launch'] = value
    return context


def _camp_node(ld, context):
    # CAMP is built when the launch runs, by the description's one
    # OpaqueFunction. camp2 shares its package and is behind dual_camp.
    entities = [e for e in ld.entities if isinstance(e, Node)]
    for opaque in [e for e in ld.entities if isinstance(e, OpaqueFunction)]:
        entities += opaque.execute(context)
    camps = [e for e in entities
             if isinstance(e, Node) and e.node_package == 'camp'
             and e.condition is None]
    assert len(camps) == 1
    return camps[0]


# No public getters for these before the node runs; the non-public reads
# are kept here.
def _respawn(node, context):
    return perform_typed_substitution(
        context, node._ExecuteLocal__respawn, bool)


def _respawn_delay(node):
    return node._ExecuteLocal__respawn_delay


def _namespace(node, context):
    return perform_substitutions(
        context, normalize_to_list_of_substitutions(node._Node__node_namespace))


def _parameters(node, context):
    return list(evaluate_parameters(context, node._Node__parameters))


def test_argument_declared_default_true():
    ld = _launch_description()
    args = [e for e in ld.entities
            if isinstance(e, DeclareLaunchArgument) and e.name == 'camp_ends_launch']
    assert len(args) == 1
    assert args[0].default_value[0].perform(LaunchContext()) == 'true'


@pytest.mark.parametrize('value, ends_launch', [
    ('true', True), ('True', True), ('1', True),
    ('false', False), ('False', False), ('0', False),
])
def test_camp_exit_ends_launch_or_respawns(value, ends_launch):
    context = _context(value)
    camp = _camp_node(_launch_description(), context)
    on_exit = camp.get_sub_entities()
    if ends_launch:
        assert len(on_exit) == 1
        assert isinstance(on_exit[0], Shutdown)
        assert on_exit[0].condition is None
    else:
        assert on_exit == []
    assert _respawn(camp, context) is (not ends_launch)
    # The rest of CAMP's setup is unchanged by the switch.
    assert _respawn_delay(camp) == 5
    assert _namespace(camp, context) == 'operator'
    assert _parameters(camp, context) == [{'robot_namespace': 'ben'}]


@pytest.mark.parametrize('value', ['bogus', 'on', 'off', ''])
def test_invalid_value_fails_before_camp_starts(value):
    # The error comes while the launch builds CAMP, not when CAMP exits.
    with pytest.raises(InvalidConditionExpressionError):
        _camp_node(_launch_description(), _context(value))


def test_rqt_still_respawns():
    ld = _launch_description()
    rqt = [n for n in ld.entities
           if isinstance(n, Node) and n.node_package == 'rqt_gui']
    assert len(rqt) == 1
    assert _respawn(rqt[0], LaunchContext()) is True


def _stand_in(module):
    # Build CAMP (named camp-<n> by launch) as a process that exits at once.
    # Every other Node is real (rqt, rviz and camp2 are off by default and
    # never start).
    real_node = module.Node

    def node(**kwargs):
        if kwargs.get('package') != 'camp':
            return real_node(**kwargs)
        return ExecuteProcess(
            cmd=['true'], name=kwargs['name'],
            condition=kwargs.get('condition'),
            respawn=kwargs.get('respawn', False),
            respawn_delay=0.2,
            on_exit=kwargs.get('on_exit'))
    module.Node = node


def _run_grouped(launch_arguments):
    # Include operator_ui_launch the way the ben sim and vrx do: inside a
    # scoped GroupAction, so its launch configurations are dropped once the
    # include has run. The launch ends on CAMP's exit, or on its second
    # start (a respawn); the timer is only a backstop if neither happens.
    module = _load_module()
    _stand_in(module)
    starts = []
    reasons = []

    def on_start(event, context):
        starts.append(event.action.name)
        if len(starts) == 2:
            return [Shutdown(reason='CAMP started twice')]
        return None

    ld = LaunchDescription([
        RegisterEventHandler(OnProcessStart(on_start=on_start)),
        RegisterEventHandler(OnShutdown(
            on_shutdown=lambda event, context: reasons.append(event.reason))),
        GroupAction([IncludeLaunchDescription(
            LaunchDescriptionSource(module.generate_launch_description()),
            launch_arguments=launch_arguments)], scoped=True),
        TimerAction(period=30.0, actions=[Shutdown(reason='test backstop')]),
    ])
    service = LaunchService()
    service.include_launch_description(ld)
    return service.run(), starts, reasons


def test_grouped_include_default_ends_launch():
    rc, starts, reasons = _run_grouped({}.items())
    assert rc == 0
    assert len(starts) == 1
    assert starts[0].startswith('camp')
    assert reasons[0] == 'CAMP exited'


def test_grouped_include_false_respawns():
    rc, starts, reasons = _run_grouped({'camp_ends_launch': 'false'}.items())
    assert rc == 0
    assert len(starts) == 2
    assert all(name.startswith('camp') for name in starts)
    assert reasons[0] == 'CAMP started twice'
