"""Navigation Nav2 en simulation : Gazebo (turtlebot3_world) + Nav2 (nos paramètres) + RViz.

Même chaîne de commande que le robot réel : Nav2 -> /cmd_vel -> chien de garde +
collision_monitor (robot_base/securite.launch.py) -> /cmd_vel_robot -> Burger simulé
(copie du modèle TurtleBot3 dont l'entraînement écoute /cmd_vel_robot).

Usage (conteneur en mode SIMULATION, jamais ROBOT=1) :
  ros2 launch robot_nav nav_sim.launch.py                    # avec fenêtres Gazebo et RViz
  ros2 launch robot_nav nav_sim.launch.py gui:=false rviz:=false   # sans fenêtre (tests)
Puis, dans RViz : « 2D Pose Estimate » sur le robot, puis « Nav2 Goal ».
Tests automatiques : ros2 run robot_nav test_nav_sim · ros2 run robot_nav test_securite_sim
"""
import os
import tempfile
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# Position de départ du robot dans turtlebot3_world (valeurs par défaut de TurtleBot3).
X0, Y0 = '-2.0', '-0.5'


def modele_burger():
    """Copie du Burger de TurtleBot3 dont l'entraînement différentiel écoute /cmd_vel_robot."""
    src = os.path.join(get_package_share_directory('turtlebot3_gazebo'),
                       'models', 'turtlebot3_burger', 'model.sdf')
    sdf = open(src).read()
    i = sdf.index('<ros>', sdf.index('libgazebo_ros_diff_drive.so')) + len('<ros>')
    sdf = sdf[:i] + '<remapping>cmd_vel:=cmd_vel_robot</remapping>' + sdf[i:]
    dst = os.path.join(tempfile.gettempdir(), 'burger_cmd_vel_robot.sdf')
    with open(dst, 'w') as f:
        f.write(sdf)
    return dst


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
        Node(package='gazebo_ros', executable='spawn_entity.py', output='screen',
             arguments=['-entity', 'burger', '-file', modele_burger(),
                        '-x', X0, '-y', Y0, '-z', '0.01']),
        # Chaîne de sécurité, identique au robot réel
        inclure(os.path.join(get_package_share_directory('robot_base'), 'launch',
                             'securite.launch.py'), {'use_sim_time': 'true'}),
        # Navigation : carte fournie + AMCL + Nav2 complet
        inclure(os.path.join(nav2, 'launch', 'bringup_launch.py'),
                {'map': carte, 'params_file': params, 'use_sim_time': 'true'}),
        Node(package='rviz2', executable='rviz2', output='log',
             arguments=['-d', os.path.join(nav2, 'rviz', 'nav2_default_view.rviz')],
             parameters=[{'use_sim_time': True}],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
