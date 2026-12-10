#!/usr/bin/env python3
"""Chien de garde des commandes de vitesse (tourne sur la Jetson).

Sans moniteur :  /cmd_vel -> [limites] -> /cmd_vel_robot (turtlebot3_node).
Avec moniteur (paramètre `moniteur`, cf. launch/securite.launch.py) :
  /cmd_vel -> [limites] -> /cmd_vel_entree -> collision_monitor -> /cmd_vel_secu -> [délai] -> /cmd_vel_robot
L'entrée en best effort écarte les commandes rejouées à la reconnexion du Wi-Fi ; le délai est
mesuré en sortie du moniteur : s'il plante ou si le PC se tait, le robot s'arrête quand même.
Sans commande depuis `timeout` s (Wi-Fi coupé, PC planté, téléop fermée), il publie
une vitesse nulle : le firmware TurtleBot3 de l'OpenCR n'a pas d'arrêt automatique court.

Rotation : l'OpenCR calcule les vitesses de roues avec la voie du Burger d'origine (0,160 m),
alors que celle du robot est proche de 0,30 m : il tournait à 0,53 rad/s pour 1,0 demandé (essai
du 10/12). `facteur_rotation` corrige la commande au dernier étage, juste avant l'OpenCR : tous
les topics en amont (dont ceux de collision_monitor) portent les vitesses réelles du robot.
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


def limite_roues(v, w, voie, max_roue):
    """Réduit v et w ensemble (même courbe) si la roue extérieure dépasse max_roue (m/s)."""
    roue = abs(v) + abs(w) * voie / 2
    k = min(1.0, max_roue / roue) if roue > 0 else 1.0
    return v * k, w * k


class CmdVelWatchdog(Node):
    def __init__(self):
        super().__init__('cmd_vel_watchdog')
        self.timeout = self.declare_parameter('timeout', 0.5).value
        self.max_lin = self.declare_parameter('max_linear', 0.15).value
        self.max_ang = self.declare_parameter('max_angular', 1.0).value
        self.voie = self.declare_parameter('voie', 0.30).value
        self.max_roue = self.declare_parameter('max_roue', 0.22).value
        self.facteur_rotation = self.declare_parameter('facteur_rotation', 1.0).value
        self.moniteur = self.declare_parameter('moniteur', False).value
        self.pub = self.create_publisher(Twist, 'cmd_vel_robot', 10)
        if self.moniteur:
            self.pub_entree = self.create_publisher(Twist, 'cmd_vel_entree', 10)
            self.create_subscription(Twist, 'cmd_vel', self.on_entree, QOS_CMD)
            self.create_subscription(Twist, 'cmd_vel_secu', self.on_cmd, 10)  # local, fiable
        else:
            self.create_subscription(Twist, 'cmd_vel', self.on_cmd, QOS_CMD)
        self.derniere = None        # instant de la dernière commande reçue
        self.arrets_restants = 3    # vitesse nulle envoyée 3 fois (démarrage = robot à l'arrêt)
        self.create_timer(0.05, self.verifier)
        self.get_logger().info(
            f'Chien de garde actif : arrêt après {self.timeout} s sans commande, '
            f'max {self.max_lin} m/s et {self.max_ang} rad/s, '
            f'roues {self.max_roue} m/s, rotation x{self.facteur_rotation}'
            + (', via collision_monitor' if self.moniteur else ''))

    def bornee(self, m: Twist) -> Twist:
        out = Twist()
        out.linear.x, out.angular.z = limite_roues(
            borne(m.linear.x, self.max_lin), borne(m.angular.z, self.max_ang),
            self.voie, self.max_roue)
        return out

    def on_entree(self, m: Twist):
        self.pub_entree.publish(self.bornee(m))

    def on_cmd(self, m: Twist):
        out = self.bornee(m)
        out.angular.z *= self.facteur_rotation   # voie réelle -> voie supposée par l'OpenCR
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
