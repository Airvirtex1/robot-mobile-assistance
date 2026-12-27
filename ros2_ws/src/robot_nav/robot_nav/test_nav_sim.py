#!/usr/bin/env python3
"""Test de Nav2 en simulation (turtlebot3_world) : une série d'objectifs, puis un bilan.

Mesure ce que Nav2 publie réellement sur /cmd_vel (vitesses et accélérations maximales,
à comparer aux limites) et la plus petite distance mesurée par le LiDAR (proximité des
obstacles). Prérequis : ros2 launch robot_nav nav_sim.launch.py (rviz/gui au choix).
"""
import math
import threading
import time

import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import PoseStamped, Twist
from sensor_msgs.msg import LaserScan
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

DEPART = (-2.0, -0.5, 0.0)                       # pose de départ (nav_sim.launch.py)
OBJECTIFS = [(-0.55, 0.55, 0.0), (0.55, -0.55, -1.57), (1.6, 0.0, 1.57),
             (0.55, 0.55, 3.14), (-2.0, -0.5, 0.0)]
LIMITES = {'v': 0.15, 'w': 1.0, 'acc': 0.3, 'dec': 0.5}   # nav2_params.yaml
DUREE_MAX = 120.0                                # s par objectif


def pose(nav, x, y, yaw):
    p = PoseStamped()
    p.header.frame_id = 'map'
    p.header.stamp = nav.get_clock().now().to_msg()
    p.pose.position.x, p.pose.position.y = x, y
    p.pose.orientation.z, p.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
    return p


class Mesures(Node):
    def __init__(self):
        super().__init__('mesures_nav')
        self.cmd = []                      # (t, vx, wz)
        self.scan_min = math.inf
        self.create_subscription(Twist, 'cmd_vel', self.on_cmd, 10)
        self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

    def on_cmd(self, m):
        self.cmd.append((self.get_clock().now().nanoseconds * 1e-9, m.linear.x, m.angular.z))

    def on_scan(self, m):
        ok = [r for r in m.ranges if m.range_min < r < m.range_max]
        if ok:
            self.scan_min = min(self.scan_min, min(ok))

    def bilan(self, fenetre=0.25):
        """Accélérations sur une fenêtre glissante : l'écart entre deux messages reçus
        varie (gigue), ce qui fausserait une dérivée message à message."""
        c = self.cmd
        acc, j = [], 0
        for i in range(len(c)):
            while c[i][0] - c[j][0] > fenetre:
                j += 1
            if j > 0 and c[i][0] - c[j - 1][0] < 2 * fenetre:   # pas de trou dans le flux
                acc.append((c[i][1] - c[j - 1][1]) / (c[i][0] - c[j - 1][0]))
        sauts = [abs(c[i][1] - c[i - 1][1]) for i in range(1, len(c))]
        return {'v': max((abs(x[1]) for x in c), default=0.0),
                'w': max((abs(x[2]) for x in c), default=0.0),
                'acc': max((a for a in acc if a > 0), default=0.0),
                'dec': -min((a for a in acc if a < 0), default=0.0),
                'saut': max(sauts, default=0.0), 'n': len(c)}


def main():
    rclpy.init()
    nav = BasicNavigator()
    mes = Mesures()
    # Les mesures tournent dans leur propre fil : /cmd_vel (20 Hz) et /scan sont tous lus.
    ex = SingleThreadedExecutor()
    ex.add_node(mes)
    fil = threading.Thread(target=ex.spin, daemon=True)
    fil.start()
    nav.setInitialPose(pose(nav, *DEPART))
    nav.waitUntilNav2Active()
    resultats = []
    for x, y, yaw in OBJECTIFS:
        t0 = time.time()
        nav.goToPose(pose(nav, x, y, yaw))
        while not nav.isTaskComplete():
            if time.time() - t0 > DUREE_MAX:
                nav.cancelTask()
        res = nav.getResult()
        resultats.append(res == TaskResult.SUCCEEDED)
        print(f'Objectif ({x:+.2f}, {y:+.2f}) : {"RÉUSSI" if res == TaskResult.SUCCEEDED else "ÉCHEC"}'
              f' en {time.time() - t0:.1f} s', flush=True)

    b = mes.bilan()
    print('\n=== Bilan ===')
    print(f'Objectifs atteints : {sum(resultats)}/{len(resultats)}')
    for k, nom, unite in [('v', 'vitesse linéaire max', 'm/s'), ('w', 'vitesse angulaire max', 'rad/s'),
                          ('acc', 'accélération max', 'm/s²'), ('dec', 'décélération max', 'm/s²')]:
        etat = 'OK' if b[k] <= LIMITES[k] * 1.05 else 'DÉPASSE'
        print(f'{nom:24s}: {b[k]:.3f} {unite} (limite {LIMITES[k]}) {etat}')
    print(f'plus grand saut de vitesse entre 2 messages : {b["saut"]:.4f} m/s '
          f'(lisseur à 20 Hz : 0,015 en accélération, 0,025 en freinage) ; {b["n"]} messages')
    print(f'distance LiDAR minimale : {mes.scan_min:.3f} m')
    ex.shutdown()
    fil.join(timeout=2.0)
    mes.destroy_node()
    nav.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
