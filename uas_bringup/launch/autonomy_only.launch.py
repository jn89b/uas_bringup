from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def _config(name: str) -> str:
    return os.path.join(
        get_package_share_directory("uas_bringup"),
        "config",
        "sitl",
        name,
    )


def generate_launch_description() -> LaunchDescription:
    """Launch autonomy logic when MAVROS/state adapter run elsewhere.

    This uses the SITL profile by design. For hardware, use
    hardware_stack.launch.py or launch nodes explicitly with your reviewed
    hardware profile.
    """
    return LaunchDescription([
        DeclareLaunchArgument(
            "gateway_connection_url",
            default_value="udpin:127.0.0.1:14600",
        ),
        LogInfo(msg="Starting autonomy-only stack; expecting /vehicle/* from an external state adapter."),
        TimerAction(period=0.0, actions=[
            Node(
                package="uas_safety_supervisor",
                executable="uas_safety_supervisor",
                name="uas_safety_supervisor",
                output="screen",
                parameters=[_config("safety_supervisor.yaml")],
            )
        ]),
        TimerAction(period=0.25, actions=[
            Node(
                package="uas_mission_manager",
                executable="uas_mission_manager",
                name="uas_mission_manager",
                output="screen",
                parameters=[_config("mission_manager.yaml")],
            )
        ]),
        TimerAction(period=0.50, actions=[
            Node(
                package="uas_planner",
                executable="uas_planner",
                name="uas_planner",
                output="screen",
                parameters=[_config("planner.yaml")],
            )
        ]),
        TimerAction(period=0.75, actions=[
            Node(
                package="uas_guidance",
                executable="uas_guidance",
                name="uas_guidance",
                output="screen",
                parameters=[_config("guidance.yaml")],
            )
        ]),
        TimerAction(period=1.00, actions=[
            Node(
                package="uas_command_arbiter",
                executable="uas_command_arbiter",
                name="uas_command_arbiter",
                output="screen",
                parameters=[_config("command_arbiter.yaml")],
            )
        ]),
        TimerAction(period=1.25, actions=[
            Node(
                package="uas_pymavlink_command_gateway",
                executable="uas_pymavlink_command_gateway",
                name="uas_pymavlink_command_gateway",
                output="screen",
                parameters=[
                    _config("command_gateway.yaml"),
                    {"connection_url": LaunchConfiguration("gateway_connection_url")},
                ],
            )
        ]),
    ])
