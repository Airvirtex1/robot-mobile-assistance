#!/usr/bin/env python3
"""Retire du LiDAR les échos du robot lui-même : /scan -> /scan_secu (pour collision_monitor).

Le LDS-02 voit la structure du robot (et ce qui y est accroché) à 0,157-0,172 m du LiDAR, et
publie range_min = 0 : ces points tomberaient dans le contour « approach » de
collision_monitor et feraient freiner le robot à tort.

Filtre géométrique : chaque mesure est placée dans base_footprint (pose du LiDAR lue sur TF) ;
celles qui tombent DANS l'emprise du robot, agrandie de `marge`, sont remplacées par +inf.
Un vrai obstacle ne peut pas être dans le robot : seule une bande de `marge` autour du
châssis devient aveugle.
Historique (08/12) : le filtre précédent par secteurs angulaires laissait passer tout nouvel
écho hors des secteurs. Un câble près du LiDAR a ainsi mis 1 à 8 points par scan dans le
contour, et collision_monitor coupait 75 % des commandes (marche saccadée).
Tant que la pose du LiDAR est inconnue, le scan est publié sans filtre : le robot freine
plus que nécessaire, jamais moins.
"""
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener


class ScanFiltre(Node):
    def __init__(self):
        super().__init__('scan_filtre')
        # Emprise du robot dans base_footprint : x_min, x_max, y_min, y_max (m), 250 x 286 mm.
        e = self.declare_parameter('emprise', [-0.125, 0.125, -0.143, 0.143]).value
        m = self.declare_parameter('marge', 0.01).value  # m ; couvre une pièce qui dépasse à l'arrière droit (≈ 0,8 cm)
        self.boite = (e[0] - m, e[1] + m, e[2] - m, e[3] + m)
        self.repere = self.declare_parameter('frame_id', 'base_footprint').value
        self.pose = None    # (x, y, lacet) du LiDAR dans base_footprint
        self.trigo = None   # (clé du scan, [(cos, sin) par mesure])
        self.tf = Buffer()
        self.tf_listener = TransformListener(self.tf, self)
        self.pub = self.create_publisher(LaserScan, 'scan_secu', qos_profile_sensor_data)
        self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

    def lit_pose(self, frame_lidar):
        try:
            t = self.tf.lookup_transform(self.repere, frame_lidar, Time()).transform
        except Exception as ex:  # TF pas encore disponible
            self.get_logger().warn(f'Pose du LiDAR inconnue, scan non filtré : {ex}',
                                   throttle_duration_sec=5.0)
            return None
        q = t.rotation
        lacet = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        self.get_logger().info(f'LiDAR dans {self.repere} : x={t.translation.x:.3f} '
                               f'y={t.translation.y:.3f} lacet={math.degrees(lacet):.1f}°, '
                               f'zone filtrée {[round(v, 3) for v in self.boite]}')
        return (t.translation.x, t.translation.y, lacet)

    def on_scan(self, msg):
        if self.pose is None:
            self.pose = self.lit_pose(msg.header.frame_id)
            if self.pose is None:
                self.pub.publish(msg)
                return
        cle = (len(msg.ranges), msg.angle_min, msg.angle_increment)
        if self.trigo is None or self.trigo[0] != cle:
            lacet = self.pose[2]
            self.trigo = (cle, [(math.cos(msg.angle_min + i * msg.angle_increment + lacet),
                                 math.sin(msg.angle_min + i * msg.angle_increment + lacet))
                                for i in range(len(msg.ranges))])
        x0, y0, _ = self.pose
        xmin, xmax, ymin, ymax = self.boite
        sortie = list(msg.ranges)
        for i, (c, s) in enumerate(self.trigo[1]):
            r = sortie[i]
            if math.isfinite(r) and xmin <= x0 + r * c <= xmax and ymin <= y0 + r * s <= ymax:
                sortie[i] = math.inf
        msg.ranges = sortie
        self.pub.publish(msg)


def main():
    rclpy.init()
    noeud = ScanFiltre()
    try:
        rclpy.spin(noeud)
    except KeyboardInterrupt:
        pass
    finally:
        noeud.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
