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

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import OpaqueFunction
from launch.actions import Shutdown
from launch.conditions import IfCondition
from launch.conditions import evaluate_condition_expression
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    namespace = LaunchConfiguration('namespace')
    robot_namespace = LaunchConfiguration('robot_namespace')
    rqt = LaunchConfiguration('rqt')
    rqt_perspective = LaunchConfiguration('rqt_perspective')
    rviz = LaunchConfiguration('rviz')
    rviz_configuration = LaunchConfiguration('rviz_configuration')
    dual_camp = LaunchConfiguration('dual_camp')

    namespace_arg = DeclareLaunchArgument(
        "namespace", default_value="operator"
    )
    robot_namespace_arg = DeclareLaunchArgument(
        "robot_namespace", default_value="ben"
    )
    rqt_arg = DeclareLaunchArgument(
        "rqt", default_value="false"
    )

    rqt_perspective_arg = DeclareLaunchArgument(
        "rqt_perspective",
        default_value="default"
    )

    rviz_arg = DeclareLaunchArgument(
        "rviz", default_value="false"
    )

    rviz_configuration_arg = DeclareLaunchArgument(
        "rviz_configuration", default_value=""
    )

    dual_camp_arg = DeclareLaunchArgument(
        "dual_camp", default_value="false"
    )

    # Closing the main CAMP window ends the whole launch by default, so the
    # operator does not have to Ctrl-C a CAMP that keeps coming back.
    # camp_ends_launch:=false restores the old behaviour: CAMP respawns
    # after 5 s and the launch keeps running.
    camp_ends_launch_arg = DeclareLaunchArgument(
        "camp_ends_launch", default_value="true",
        description="true: closing CAMP ends the launch. "
                    "false: CAMP respawns after 5 s."
    )

    rqt_node = Node(
        package='rqt_gui',
        executable='rqt_gui',
        name='rqt',
        arguments=['-p', rqt_perspective],
        condition=IfCondition(rqt),
        respawn=True,
        respawn_delay=5,
        emulate_tty=True
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        namespace=robot_namespace,
        condition=IfCondition(rviz),
        arguments=['-d', rviz_configuration],
        emulate_tty=True,
        # remappings=[
        #     ('/tf', 'tf'),
        #     ('/tf_static', 'tf_static')
        # ]
    )   

    def camp_node(context):
        # Read camp_ends_launch once, here, while this file's launch
        # configurations are in scope: an includer may wrap this file in a
        # scoped GroupAction, whose configurations are gone by the time CAMP
        # exits. Parsed as IfCondition parses: true/false/1/0, any case;
        # anything else fails here, before CAMP starts.
        ends_launch = evaluate_condition_expression(
            context, [LaunchConfiguration('camp_ends_launch')])
        return [Node(
            package='camp',
            executable='CCOMAutonomousMissionPlanner',
            name='camp',
            # Workspace directory only. CAMP no longer needs a background
            # raster supplied at launch: it carries an OpenStreetMap backdrop,
            # and charts are app state it persists and restores itself. The
            # 13283 raster this used to force is obsolete.
            arguments=[
               PathJoinSubstitution([ FindPackageShare('camp'), 'workspace/'])],
            namespace=namespace,
            parameters=[{'robot_namespace': robot_namespace}],
            respawn=not ends_launch,
            respawn_delay=5,
            on_exit=[Shutdown(reason='CAMP exited')] if ends_launch else None,
            emulate_tty=True
        )]

    camp2_node = Node(
        package='camp',
        executable='CCOMAutonomousMissionPlanner',
        name='camp2',
        arguments=[
           PathJoinSubstitution([ FindPackageShare('camp'), 'workspace/'])],
        namespace=namespace,
        parameters=[{'robot_namespace': robot_namespace}],
        condition=IfCondition(dual_camp),
        emulate_tty=True
    )

    return LaunchDescription([
        namespace_arg,
        robot_namespace_arg,
        rqt_arg,
        rqt_perspective_arg,
        rviz_arg,
        rviz_configuration_arg,
        dual_camp_arg,
        camp_ends_launch_arg,
        rqt_node,
        rviz_node,
        OpaqueFunction(function=camp_node),
        camp2_node,
    ])


