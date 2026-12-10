"""Bringup du robot réel (Jetson) : bringup TurtleBot3 officiel + chaîne de sécurité.

turtlebot3_node n'écoute plus /cmd_vel mais /cmd_vel_robot, alimenté uniquement par
cmd_vel_watchdog : toute commande passe par le chien de garde et le collision_monitor
(launch/securite.launch.py).
Prérequis : TURTLEBOT3_MODEL=burger, LDS_MODEL=LDS-02, OpenCR démarrée avec le 12 V.
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import EmitEvent, GroupAction, IncludeLaunchDescription, LogInfo, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import SetRemap


def generate_launch_description():
    tb3 = os.path.join(get_package_share_directory('turtlebot3_bringup'), 'launch', 'robot.launch.py')
    securite = os.path.join(get_package_share_directory('robot_base'), 'launch', 'securite.launch.py')
    return LaunchDescription([
        GroupAction([
            SetRemap(src='cmd_vel', dst='cmd_vel_robot'),
            IncludeLaunchDescription(PythonLaunchDescriptionSource(tb3)),
        ]),
        # Chien de garde + collision_monitor (paquets ros-humble-nav2-collision-monitor et
        # ros-humble-nav2-lifecycle-manager requis sur la Jetson).
        # facteur_rotation = voie effective 0,30 m / voie supposée par l'OpenCR 0,160 m.
        IncludeLaunchDescription(PythonLaunchDescriptionSource(securite),
                                 launch_arguments={'facteur_rotation': '1.87'}.items()),
        # Un nœud qui meurt arrête tout le launch : le service robot-bringup (Restart=always)
        # relance alors l'ensemble. Sans cela, le launch continuait sans pilote moteur
        # (essai du 07/12 : turtlebot3_node tué, rien n'était relancé).
        RegisterEventHandler(OnProcessExit(on_exit=lambda event, context: [
            LogInfo(msg=f'{event.action.name} s\'est arrêté : arrêt du bringup complet'),
            EmitEvent(event=Shutdown(reason='un nœud du bringup est mort')),
        ])),
    ])
