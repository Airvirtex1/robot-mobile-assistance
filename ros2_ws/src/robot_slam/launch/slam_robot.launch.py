"""SLAM sur le robot réel : scan_fixe (/scan -> /scan_fixe) + slam_toolbox (online async) + RViz.

Usage (PC, conteneur en mode robot) : ros2 launch robot_slam slam_robot.launch.py [rviz:=false]
Sauvegarde : ros2 run nav2_map_server map_saver_cli -f /root/maps/<nom>
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    params = os.path.join(get_package_share_directory('robot_slam'), 'config', 'slam_robot.yaml')
    slam = os.path.join(get_package_share_directory('slam_toolbox'), 'launch', 'online_async_launch.py')
    rviz_cfg = os.path.join(get_package_share_directory('turtlebot3_cartographer'), 'rviz', 'tb3_cartographer.rviz')
    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true'),
        Node(package='robot_slam', executable='scan_fixe', output='screen'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(slam),
                                 launch_arguments={'use_sim_time': 'false', 'slam_params_file': params}.items()),
        Node(package='rviz2', executable='rviz2', arguments=['-d', rviz_cfg],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
