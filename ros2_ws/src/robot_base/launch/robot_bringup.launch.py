"""Bringup du robot réel (Jetson) : bringup TurtleBot3 officiel + chien de garde de /cmd_vel.

turtlebot3_node n'écoute plus /cmd_vel mais /cmd_vel_robot, alimenté uniquement par
cmd_vel_watchdog : toute commande passe par le chien de garde.
Prérequis : TURTLEBOT3_MODEL=burger, LDS_MODEL=LDS-02, OpenCR démarrée avec le 12 V.
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import GroupAction, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node, SetRemap


def generate_launch_description():
    tb3 = os.path.join(get_package_share_directory('turtlebot3_bringup'), 'launch', 'robot.launch.py')
    params = os.path.join(get_package_share_directory('robot_base'), 'config', 'watchdog.yaml')
    return LaunchDescription([
        GroupAction([
            SetRemap(src='cmd_vel', dst='cmd_vel_robot'),
            IncludeLaunchDescription(PythonLaunchDescriptionSource(tb3)),
        ]),
        Node(package='robot_base', executable='cmd_vel_watchdog', parameters=[params], output='screen'),
    ])
