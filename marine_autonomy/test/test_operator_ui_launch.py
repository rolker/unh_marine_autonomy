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

The launch description is built but never run: no launch service, no CAMP.
"""

import importlib.util
import os

from launch import LaunchContext
from launch.actions import DeclareLaunchArgument
from launch.actions import Shutdown
from launch.conditions import InvalidConditionExpressionError
from launch.utilities.type_utils import perform_typed_substitution
from launch_ros.actions import Node
import pytest

LAUNCH_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    '..', 'launch', 'operator_ui_launch.py')


def _launch_description():
    # The launch directory is not a package: load the file by path.
    spec = importlib.util.spec_from_file_location('operator_ui_launch', LAUNCH_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.generate_launch_description()


def _nodes(ld):
    return [e for e in ld.entities if isinstance(e, Node)]


def _camp_node(ld):
    # camp and camp2 share package and executable. camp is the one with an
    # on_exit action and no condition (camp2 is behind dual_camp).
    camps = [n for n in _nodes(ld)
             if n.get_sub_entities() and n.condition is None]
    assert len(camps) == 1
    return camps[0]


def _respawn(node, context):
    # No public getter for respawn; this is the one non-public read.
    return perform_typed_substitution(
        context, node._ExecuteLocal__respawn, bool)


def _context(value):
    context = LaunchContext()
    context.launch_configurations['camp_ends_launch'] = value
    return context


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
    camp = _camp_node(_launch_description())
    on_exit = camp.get_sub_entities()
    assert len(on_exit) == 1
    shutdown = on_exit[0]
    assert isinstance(shutdown, Shutdown)
    context = _context(value)
    assert shutdown.condition.evaluate(context) is ends_launch
    assert _respawn(camp, context) is (not ends_launch)


def test_invalid_value_raises():
    camp = _camp_node(_launch_description())
    with pytest.raises(InvalidConditionExpressionError):
        camp.get_sub_entities()[0].condition.evaluate(_context('bogus'))


def test_rqt_still_respawns():
    ld = _launch_description()
    rqt = [n for n in _nodes(ld)
           if n.node_package == 'rqt_gui']
    assert len(rqt) == 1
    assert _respawn(rqt[0], LaunchContext()) is True
