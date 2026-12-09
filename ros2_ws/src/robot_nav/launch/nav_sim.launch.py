"""Navigation Nav2 en simulation : Gazebo + Nav2 (nos paramètres) + RViz.

Deux mondes (argument monde) : tb3 = turtlebot3_world et sa carte ; labo = monde généré
depuis la carte du labo (worlds/labo.world, voir carte_vers_monde) et cette même carte.
La pose initiale d'AMCL est réglée sur la pose d'apparition du robot : pas besoin de
« 2D Pose Estimate ».

Même chaîne de commande que le robot réel : Nav2 -> /cmd_vel -> chien de garde +
collision_monitor (robot_base/securite.launch.py) -> /cmd_vel_robot -> Burger simulé
(copie du modèle TurtleBot3 dont l'entraînement écoute /cmd_vel_robot).

Usage (conteneur en mode SIMULATION, jamais ROBOT=1) :
  ros2 launch robot_nav nav_sim.launch.py                    # tb3, fenêtres Gazebo et RViz
  ros2 launch robot_nav nav_sim.launch.py monde:=labo        # carte du labo
  ros2 launch robot_nav nav_sim.launch.py gui:=false rviz:=false   # sans fenêtre (tests)
Puis, dans RViz : « Nav2 Goal ».
Tests automatiques : ros2 run robot_nav test_nav_sim · ros2 run robot_nav test_securite_sim
"""
import os
import tempfile

import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# Par monde : fichier .world, carte, pose d'apparition (x, y, lacet) dans le repère map.
# tb3 : valeurs par défaut de TurtleBot3. labo : point libre sur 0,5 m autour, au centre
# de la pièce ((0, 0), départ du SLAM, n'est libre que sur 0,2 m).
MONDES = {
    'tb3': (('turtlebot3_gazebo', 'worlds/turtlebot3_world.world'),
            ('turtlebot3_navigation2', 'map/map.yaml'), (-2.0, -0.5, 0.0)),
    'labo': (('robot_nav', 'worlds/labo.world'),
             (None, 'labo_2026-12-04.yaml'), (3.21, -3.0, 0.0)),
}
# Cartes du dépôt (maps/) : montées dans le conteneur en /root/maps (docker/run.sh).
DOSSIER_CARTES = os.environ.get('ROBOT_MAPS', '/root/maps')


def chemin(paquet, fichier):
    base = get_package_share_directory(paquet) if paquet else DOSSIER_CARTES
    return os.path.join(base, fichier)


def params_avec_pose(params, pose):
    """Copie de nav2_params.yaml où AMCL démarre sur la pose d'apparition du robot."""
    with open(params) as f:
        p = yaml.safe_load(f)
    x, y, yaw = pose
    p['amcl']['ros__parameters'].update(
        set_initial_pose=True, initial_pose={'x': x, 'y': y, 'z': 0.0, 'yaw': yaw})
    dst = os.path.join(tempfile.gettempdir(), 'nav2_params_sim.yaml')
    with open(dst, 'w') as f:
        yaml.safe_dump(p, f)
    return dst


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


def inclure(chemin_launch, args=None):
    return IncludeLaunchDescription(PythonLaunchDescriptionSource(chemin_launch),
                                    launch_arguments=(args or {}).items())


def lancement(context):
    nom = LaunchConfiguration('monde').perform(context)
    if nom not in MONDES:
        raise ValueError(f"monde '{nom}' inconnu (choix : {', '.join(MONDES)})")
    world, carte, (x0, y0, yaw0) = MONDES[nom]
    gz_ros = get_package_share_directory('gazebo_ros')
    tb3_gz = get_package_share_directory('turtlebot3_gazebo')
    nav2 = get_package_share_directory('nav2_bringup')
    params = params_avec_pose(
        os.path.join(get_package_share_directory('robot_nav'), 'config', 'nav2_params.yaml'),
        (x0, y0, yaw0))
    return [
        # Simulation
        inclure(os.path.join(gz_ros, 'launch', 'gzserver.launch.py'), {'world': chemin(*world)}),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gz_ros, 'launch', 'gzclient.launch.py')),
            condition=IfCondition(LaunchConfiguration('gui'))),
        inclure(os.path.join(tb3_gz, 'launch', 'robot_state_publisher.launch.py'),
                {'use_sim_time': 'true'}),
        Node(package='gazebo_ros', executable='spawn_entity.py', output='screen',
             arguments=['-entity', 'burger', '-file', modele_burger(),
                        '-x', str(x0), '-y', str(y0), '-z', '0.01', '-Y', str(yaw0)]),
        # Chaîne de sécurité, identique au robot réel
        inclure(os.path.join(get_package_share_directory('robot_base'), 'launch',
                             'securite.launch.py'), {'use_sim_time': 'true'}),
        # Navigation : carte fournie + AMCL (pose initiale réglée) + Nav2 complet
        inclure(os.path.join(nav2, 'launch', 'bringup_launch.py'),
                {'map': chemin(*carte), 'params_file': params, 'use_sim_time': 'true'}),
        Node(package='rviz2', executable='rviz2', output='log',
             arguments=['-d', os.path.join(nav2, 'rviz', 'nav2_default_view.rviz')],
             parameters=[{'use_sim_time': True}],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('monde', default_value='tb3', description='tb3 ou labo'),
        DeclareLaunchArgument('gui', default_value='true', description='Fenêtre Gazebo'),
        DeclareLaunchArgument('rviz', default_value='true', description='Fenêtre RViz'),
        OpaqueFunction(function=lancement),
    ])
