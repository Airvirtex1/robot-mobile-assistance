"""Navigation Nav2 en simulation : Gazebo (turtlebot3_world) + Nav2 (nos paramètres) + RViz.

Usage (conteneur en mode SIMULATION, jamais ROBOT=1) :
  ros2 launch robot_nav nav_sim.launch.py                    # avec fenêtres Gazebo et RViz
  ros2 launch robot_nav nav_sim.launch.py gui:=false rviz:=false   # sans fenêtre (tests)
Puis, dans RViz : « 2D Pose Estimate » sur le robot, puis « Nav2 Goal ».
Test automatique : ros2 run robot_nav test_nav_sim
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# Position de départ du robot dans turtlebot3_world (valeurs par défaut de TurtleBot3).
X0, Y0 = '-2.0', '-0.5'


def generate_launch_description():
    gz_ros = get_package_share_directory('gazebo_ros')
    tb3_gz = get_package_share_directory('turtlebot3_gazebo')
    nav2 = get_package_share_directory('nav2_bringup')
    params = os.path.join(get_package_share_directory('robot_nav'), 'config', 'nav2_params.yaml')
    carte = os.path.join(get_package_share_directory('turtlebot3_navigation2'), 'map', 'map.yaml')
    world = os.path.join(tb3_gz, 'worlds', 'turtlebot3_world.world')

    def inclure(chemin, args=None):
        return IncludeLaunchDescription(PythonLaunchDescriptionSource(chemin),
                                        launch_arguments=(args or {}).items())

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', description='Fenêtre Gazebo'),
        DeclareLaunchArgument('rviz', default_value='true', description='Fenêtre RViz'),
        # Simulation
        inclure(os.path.join(gz_ros, 'launch', 'gzserver.launch.py'), {'world': world}),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gz_ros, 'launch', 'gzclient.launch.py')),
            condition=IfCondition(LaunchConfiguration('gui'))),
        inclure(os.path.join(tb3_gz, 'launch', 'robot_state_publisher.launch.py'),
                {'use_sim_time': 'true'}),
        inclure(os.path.join(tb3_gz, 'launch', 'spawn_turtlebot3.launch.py'),
                {'x_pose': X0, 'y_pose': Y0}),
        # Navigation : carte fournie + AMCL + Nav2 complet
        inclure(os.path.join(nav2, 'launch', 'bringup_launch.py'),
                {'map': carte, 'params_file': params, 'use_sim_time': 'true'}),
        Node(package='rviz2', executable='rviz2', output='log',
             arguments=['-d', os.path.join(nav2, 'rviz', 'nav2_default_view.rviz')],
             parameters=[{'use_sim_time': True}],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
