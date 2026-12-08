#!/usr/bin/env python3
"""Test du collision_monitor en simulation : le robot est poussé tout droit vers un pilier.

1. Nav2 place le robot face au pilier (-1,1 ; 0) de turtlebot3_world (rayon 0,15 m).
2. Le test publie /cmd_vel = 0,15 m/s en ligne droite (comme une téléop), sans Nav2.
3. Il mesure sur /cmd_vel_robot (sortie de la chaîne de sécurité) le ralentissement puis
   l'arrêt, et au LiDAR la distance restante entre l'avant du robot et le pilier.
4. Robot arrêté contre le pilier, il publie un recul : il doit passer (essai du 07/12 : la
   zone « stop » bloquait aussi le recul).
Attendu : ralentissement, arrêt à au moins 8 cm du pilier (contour « approach » : 12,5 cm
devant le robot), puis recul transmis au robot (ralenti x 0,4 : pilier dans ZoneRalenti).
Prérequis : ros2 launch robot_nav nav_sim.launch.py (gui/rviz au choix).
"""
import math
import os
import statistics
import threading
import time

import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import PoseStamped, Twist
from sensor_msgs.msg import LaserScan
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

DEPART = (-2.0, -0.5, 0.0)
FACE_AU_PILIER = (-1.9, 0.0, 0.0)   # pilier en (-1,1 ; 0) : surface à x = -1,25
V = 0.15                            # m/s, vitesse max du robot
DUREE = 8.0                         # s de poussée vers le pilier
V_RECUL = -0.10                     # m/s
DUREE_RECUL = 2.0                   # s
DIST_MIN = 0.08                     # m entre l'avant du robot et le pilier
AVANT_DEPUIS_LIDAR = 0.125 + 0.032  # avant du robot (base_footprint +0,125) vu du LiDAR (-0,032)


def pose(nav, x, y, yaw):
    p = PoseStamped()
    p.header.frame_id = 'map'
    p.header.stamp = nav.get_clock().now().to_msg()
    p.pose.position.x, p.pose.position.y = x, y
    p.pose.orientation.z, p.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
    return p


class Essai(Node):
    def __init__(self):
        super().__init__('essai_securite')
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.sortie = []        # (t, vx) sur /cmd_vel_robot
        self.devant = math.inf  # distance LiDAR droit devant (±5°)
        self.create_subscription(Twist, 'cmd_vel_robot', self.on_sortie, 10)
        self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

    def maintenant(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def on_sortie(self, m):
        self.sortie.append((self.maintenant(), m.linear.x, self.devant))

    def on_scan(self, m):
        n = len(m.ranges)
        k = int(math.radians(5) / m.angle_increment)
        idx = [i % n for i in range(-k, k + 1)]           # angle 0 = devant
        ok = [m.ranges[i] for i in idx if m.range_min < m.ranges[i] < m.range_max]
        self.devant = min(ok) if ok else math.inf


def main():
    rclpy.init()
    nav = BasicNavigator()
    essai = Essai()
    ex = SingleThreadedExecutor()
    ex.add_node(essai)
    fil = threading.Thread(target=ex.spin, daemon=True)
    fil.start()

    nav.setInitialPose(pose(nav, *DEPART))
    nav.waitUntilNav2Active()
    nav.goToPose(pose(nav, *FACE_AU_PILIER))
    while not nav.isTaskComplete():
        pass
    if nav.getResult() != TaskResult.SUCCEEDED:
        print('ÉCHEC : impossible de placer le robot face au pilier')
        return
    time.sleep(2.0)                                       # Nav2 au repos
    print(f'Robot face au pilier, LiDAR devant : {essai.devant:.3f} m. Poussée à {V} m/s...',
          flush=True)

    essai.sortie.clear()
    m = Twist()
    m.linear.x = V
    t0 = time.time()
    while time.time() - t0 < DUREE:
        essai.pub.publish(m)
        time.sleep(0.1)
    essai.pub.publish(Twist())
    time.sleep(1.0)
    s = list(essai.sortie)
    final = essai.devant - AVANT_DEPUIS_LIDAR
    if os.environ.get('TRACE'):
        dernier = -1.0
        for t, vx, d in s:
            if t - dernier >= 0.25:
                print(f'  t={t - s[0][0]:5.2f} s  vx={vx:.4f}  avant/pilier={d - AVANT_DEPUIS_LIDAR:.3f} m')
                dernier = t

    print(f'Recul à {V_RECUL} m/s...', flush=True)
    essai.sortie.clear()
    m.linear.x = V_RECUL
    t0 = time.time()
    while time.time() - t0 < DUREE_RECUL:
        essai.pub.publish(m)
        time.sleep(0.1)
    essai.pub.publish(Twist())
    time.sleep(1.0)
    recul = min((x[1] for x in essai.sortie), default=0.0)
    apres_recul = essai.devant - AVANT_DEPUIS_LIDAR

    ralenti = next((x for x in s if 0 < x[1] < V * 0.9), None)
    arret = next((x for x in s if x[1] == 0.0 and x[0] > s[0][0] + 0.5), None)
    print('\n=== Bilan ===')
    print(f'vitesse max transmise au robot : {max(x[1] for x in s):.3f} m/s')
    if ralenti:
        print(f'ralentissement : {ralenti[1]:.3f} m/s, avant du robot à '
              f'{ralenti[2] - AVANT_DEPUIS_LIDAR:.3f} m du pilier')
    else:
        print('ralentissement : AUCUN')
    if arret:
        print(f'arrêt commandé : avant du robot à {arret[2] - AVANT_DEPUIS_LIDAR:.3f} m du pilier')
    else:
        print('arrêt commandé : AUCUN')
    # Médiane LiDAR robot arrêté : une mesure seule varie de ±1,5 cm en simulation.
    if arret:
        final = statistics.median(x[2] for x in s if x[0] >= arret[0] and x[1] == 0.0) \
            - AVANT_DEPUIS_LIDAR
    ok_arret = bool(arret) and final >= DIST_MIN
    print(f'distance avant du robot / pilier à l\'arrêt (médiane) : {final:.3f} m -> '
          f'{"OK" if ok_arret else "ÉCHEC"} (attendu >= {DIST_MIN:.2f} m)')
    ok_recul = recul <= V_RECUL * 0.3 and apres_recul > final + 0.02
    print(f'recul transmis au robot : {recul:.3f} m/s, distance ensuite {apres_recul:.3f} m -> '
          f'{"OK" if ok_recul else "ÉCHEC"} (attendu <= {V_RECUL * 0.3:.2f} m/s, éloignement > 2 cm)')
    print('RÉSULTAT :', 'OK' if ok_arret and ok_recul else 'ÉCHEC')

    ex.shutdown()
    fil.join(timeout=2.0)
    essai.destroy_node()
    nav.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
