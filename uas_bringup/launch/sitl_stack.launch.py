from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, TimerAction
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory
import os


def _profile_file(name: str) -> str:
    return os.path.join(
        get_package_share_directory("uas_bringup"),
        "config",
        "sitl",
        name,
    )


def _node(package: str, executable: str, name: str, config_name: str, extra=None) -> Node:
    parameters = [_profile_file(config_name)]
    if extra:
        parameters.append(extra)
    return Node(
        package=package,
        executable=executable,
        name=name,
        output="screen",
        parameters=parameters,
    )


def generate_launch_description() -> LaunchDescription:
    start_mavros = LaunchConfiguration("start_mavros")
    mavros_fcu_url = LaunchConfiguration("mavros_fcu_url")
    mavros_gcs_url = LaunchConfiguration("mavros_gcs_url")
    gateway_connection_url = LaunchConfiguration("gateway_connection_url")
    command_output_enabled = ParameterValue(
        LaunchConfiguration("command_output_enabled"), value_type=bool
    )
    allow_attitude_commands = ParameterValue(
        LaunchConfiguration("allow_attitude_commands"), value_type=bool
    )

    mavros = Node(
        package="mavros",
        executable="mavros_node",
        name="mavros",
        output="screen",
        condition=IfCondition(start_mavros),
        parameters=[{
            "fcu_url": mavros_fcu_url,
            "gcs_url": mavros_gcs_url,
        }],
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            "start_mavros",
            default_value="false",
            description="Start a basic mavros_node wrapper. Prefer your known working MAVROS launch/config.",
        ),
        DeclareLaunchArgument(
            "mavros_fcu_url",
            default_value="udp://:14540@127.0.0.1:14550",
        ),
        DeclareLaunchArgument("mavros_gcs_url", default_value=""),
        DeclareLaunchArgument(
            "gateway_connection_url",
            default_value="udpin:0.0.0.0:14600",
            description="MAVLink Router UDP endpoint consumed by the PyMAVLink gateway.",
        ),
        DeclareLaunchArgument(
            "command_output_enabled",
            default_value="false",
            description="Final gateway transmit interlock. Keep false for baseline SITL.",
        ),
        DeclareLaunchArgument(
            "allow_attitude_commands",
            default_value="false",
            description="Keep false until ENU-to-MAVLink attitude conversion is verified in SITL.",
        ),
        LogInfo(msg="Starting UAS autonomy SITL stack in fail-closed mode."),
        mavros,
        TimerAction(period=0.0, actions=[
            _node(
                "uas_mavros_state_adapter",
                "state_adapter",
                "uas_mavros_state_adapter",
                "state_adapter.yaml",
            ),
        ]),
        TimerAction(period=0.25, actions=[
            _node(
                "uas_safety_supervisor",
                "safety_supervisor",
                "uas_safety_supervisor",
                "safety_supervisor.yaml",
            ),
        ]),
        TimerAction(period=0.50, actions=[
            _node(
                "uas_mission_manager",
                "uas_mission_manager",
                "uas_mission_manager",
                "mission_manager.yaml",
            ),
        ]),
        TimerAction(period=0.75, actions=[
            _node(
                "uas_planner",
                "uas_planner",
                "uas_planner",
                "planner.yaml",
            ),
        ]),
        TimerAction(period=1.00, actions=[
            _node(
                "uas_guidance",
                "uas_guidance",
                "uas_guidance",
                "guidance.yaml",
            ),
        ]),
        TimerAction(period=1.25, actions=[
            _node(
                "uas_command_arbiter",
                "uas_command_arbiter",
                "uas_command_arbiter",
                "command_arbiter.yaml",
            ),
        ]),
        TimerAction(period=1.50, actions=[
            _node(
                "uas_pymavlink_command_gateway",
                "pymavlink_command_gateway",
                "uas_pymavlink_command_gateway",
                "command_gateway.yaml",
                extra={
                    "connection_url": gateway_connection_url,
                    "command_output_enabled": command_output_enabled,
                    "allow_attitude_commands": allow_attitude_commands,
                },
            ),
        ]),
    ])
