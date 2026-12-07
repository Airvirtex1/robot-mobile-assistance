#!/usr/bin/env python3
"""Chien de garde des commandes de vitesse (tourne sur la Jetson).

/cmd_vel (PC, téléop, Nav2) -> [limitation des vitesses] -> /cmd_vel_robot (turtlebot3_node).
Sans commande depuis `timeout` s (Wi-Fi coupé, PC planté, téléop fermée), il publie
une vitesse nulle : le firmware TurtleBot3 de l'OpenCR n'a pas d'arrêt automatique court.
"""
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Twist

# Entrée en « best effort », profondeur 1 : pas de renvoi des messages perdus. Avec la QoS
# fiable, à la reconnexion du Wi-Fi l'émetteur rejouait ses 10 dernières commandes d'un coup
# (essai du 07/12) ; une commande de vitesse est republiée en continu, seule la dernière compte.
# Compatible avec les émetteurs fiables (téléop, Nav2).
QOS_CMD = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT,
                     history=HistoryPolicy.KEEP_LAST)


def borne(v, vmax):
    return max(-vmax, min(vmax, v))


class CmdVelWatchdog(Node):
    def __init__(self):
        super().__init__('cmd_vel_watchdog')
        self.timeout = self.declare_parameter('timeout', 0.5).value
        self.max_lin = self.declare_parameter('max_linear', 0.15).value
        self.max_ang = self.declare_parameter('max_angular', 1.0).value
        self.pub = self.create_publisher(Twist, 'cmd_vel_robot', 10)
        self.create_subscription(Twist, 'cmd_vel', self.on_cmd, QOS_CMD)
        self.derniere = None        # instant de la dernière commande reçue
        self.arrets_restants = 3    # vitesse nulle envoyée 3 fois (démarrage = robot à l'arrêt)
        self.create_timer(0.05, self.verifier)
        self.get_logger().info(
            f'Chien de garde actif : arrêt après {self.timeout} s sans commande, '
            f'max {self.max_lin} m/s et {self.max_ang} rad/s')

    def on_cmd(self, m: Twist):
        out = Twist()
        out.linear.x = borne(m.linear.x, self.max_lin)
        out.angular.z = borne(m.angular.z, self.max_ang)
        self.pub.publish(out)
        if self.derniere is None or self.arrets_restants:
            self.get_logger().info('Commandes reçues : transmission au robot')
        self.derniere = self.get_clock().now()
        self.arrets_restants = 0

    def verifier(self):
        if self.derniere is not None:
            age = (self.get_clock().now() - self.derniere).nanoseconds * 1e-9
            if age > self.timeout:
                self.get_logger().warn(f'Aucune commande depuis {age:.2f} s : ARRÊT du robot')
                self.derniere = None
                self.arrets_restants = 3
        if self.arrets_restants:
            self.pub.publish(Twist())
            self.arrets_restants -= 1


def main():
    rclpy.init()
    node = CmdVelWatchdog()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.pub.publish(Twist())   # arrêt à la sortie du nœud
            rclpy.shutdown()


if __name__ == '__main__':
    main()
