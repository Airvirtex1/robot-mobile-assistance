#!/usr/bin/env python3
"""Rééchantillonne /scan (LDS-02 : 209 à 214 points selon le tour) sur 360 points fixes -> /scan_fixe.

slam_toolbox fixe le nombre de points attendu sur le premier scan et rejette
tous les scans de taille différente : sans ce nœud, la carte ne se met plus à jour.
"""
import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

N = 360
INC = 2 * math.pi / N


class ScanFixe(Node):
    def __init__(self):
        super().__init__('scan_fixe')
        self.pub = self.create_publisher(LaserScan, '/scan_fixe', qos_profile_sensor_data)
        self.create_subscription(LaserScan, '/scan', self.cb, qos_profile_sensor_data)

    def cb(self, m: LaserScan):
        out = LaserScan()
        out.header = m.header
        out.angle_min, out.angle_max, out.angle_increment = 0.0, 2 * math.pi - INC, INC
        out.time_increment = m.scan_time / N if m.scan_time > 0 else 0.0
        out.scan_time, out.range_min, out.range_max = m.scan_time, m.range_min, m.range_max
        ranges = [math.inf] * N
        intens = [0.0] * N
        has_int = len(m.intensities) == len(m.ranges)
        for i, r in enumerate(m.ranges):
            if not (m.range_min <= r <= m.range_max):
                continue
            a = (m.angle_min + i * m.angle_increment) % (2 * math.pi)
            k = int(round(a / INC)) % N
            if r < ranges[k]:            # garder l'obstacle le plus proche du secteur
                ranges[k] = r
                if has_int:
                    intens[k] = m.intensities[i]
        out.ranges, out.intensities = ranges, intens
        self.pub.publish(out)


def main():
    rclpy.init()
    rclpy.spin(ScanFixe())


if __name__ == '__main__':
    main()
