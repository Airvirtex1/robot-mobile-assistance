"""Chaîne de sécurité des commandes : chien de garde + collision_monitor.

/scan -> [scan_filtre : échos du robot retirés] -> /scan_secu -> collision_monitor
[contour_secu] -> /contour_secu : forme du polygone « approach » de collision_monitor
/cmd_vel -> [chien de garde : limites] -> /cmd_vel_entree -> [collision_monitor]
         -> /cmd_vel_secu -> [chien de garde : délai 0,5 s] -> /cmd_vel_robot
Inclus par robot_bringup.launch.py (robot réel) et robot_nav/nav_sim.launch.py (simulation).
Arguments : use_sim_time (false par défaut) ; facteur_rotation (1.0 par défaut, pour une base
dont le pilote connaît la bonne voie, comme en simulation ; voir cmd_vel_watchdog.py).
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    cfg = os.path.join(get_package_share_directory('robot_base'), 'config')
    sim = ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool)
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('facteur_rotation', default_value='1.0'),
        Node(package='robot_base', executable='cmd_vel_watchdog', output='screen',
             parameters=[os.path.join(cfg, 'watchdog.yaml'),
                         {'moniteur': True, 'use_sim_time': sim,
                          'facteur_rotation': ParameterValue(
                              LaunchConfiguration('facteur_rotation'), value_type=float)}]),
        Node(package='robot_base', executable='scan_filtre', output='screen',
             parameters=[{'use_sim_time': sim}]),
        Node(package='robot_base', executable='contour_secu', output='screen',
             parameters=[os.path.join(cfg, 'collision_monitor.yaml'), {'use_sim_time': sim}]),
        Node(package='nav2_collision_monitor', executable='collision_monitor', output='screen',
             parameters=[os.path.join(cfg, 'collision_monitor.yaml'), {'use_sim_time': sim}]),
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_securite', output='screen',
             parameters=[{'node_names': ['collision_monitor'], 'autostart': True,
                          'use_sim_time': sim}]),
    ])
