import os
from pathlib import Path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare("robo_driver_description")
    xacro_file = PathJoinSubstitution([pkg_share, "urdf", "robo_driver.urdf.xacro"])

    ws_dir = os.environ.get("ROBO_DRIVER_WS")
    if ws_dir:
        default_rviz = str(Path(ws_dir) / "src" / "robo_driver_description" / "config" / "view_robot.rviz")
    else:
        # Fallback if env var isn't set (works with normal non-symlink colcon builds)
        print("Unable to load rviz config.")
        default_rviz = ""

    rviz_config_arg = DeclareLaunchArgument(
        "rviz_config",
        default_value=default_rviz,
        description="Path to RViz config file (leave empty for default RViz window)",
    )

    robot_description = {
        "robot_description": Command([
            FindExecutable(name="xacro"),
            " ",
            xacro_file,
        ])
    }

    return LaunchDescription([
        rviz_config_arg,
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            output="screen",
            parameters=[robot_description],
        ),
        Node(
            package="joint_state_publisher_gui",
            executable="joint_state_publisher_gui",
            output="screen",
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            output="screen",
            arguments=["-d", LaunchConfiguration("rviz_config")],
        ),
    ])