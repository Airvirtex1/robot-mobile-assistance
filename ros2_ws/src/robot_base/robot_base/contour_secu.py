#!/usr/bin/env python3
"""Publie le contour de sécurité du robot (/contour_secu) pour le polygone « approach ».

Sous Humble, un polygone « approach » de collision_monitor ignore ses `points` et lit sa
forme sur `footprint_topic` (par défaut le contour du costmap local de Nav2). Sans Nav2
(téléop sur le robot réel), rien n'y est publié et le polygone resterait vide : aucune
protection. Ce nœud publie le contour défini dans config/collision_monitor.yaml.
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point32, PolygonStamped


class ContourSecu(Node):
    def __init__(self):
        super().__init__('contour_secu')
        p = self.declare_parameter('points', [0.0] * 6).value  # x1, y1, x2, y2, ...
        self.msg = PolygonStamped()
        self.msg.header.frame_id = self.declare_parameter('frame_id', 'base_footprint').value
        self.msg.polygon.points = [Point32(x=float(p[i]), y=float(p[i + 1]))
                                   for i in range(0, len(p), 2)]
        self.pub = self.create_publisher(PolygonStamped, 'contour_secu', 10)
        self.create_timer(0.2, self.publie)
        self.get_logger().info(f'Contour de sécurité : {list(p)}')

    def publie(self):
        self.msg.header.stamp = self.get_clock().now().to_msg()
        self.pub.publish(self.msg)


def main():
    rclpy.init()
    noeud = ContourSecu()
    try:
        rclpy.spin(noeud)
    except KeyboardInterrupt:
        pass
    finally:
        noeud.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
