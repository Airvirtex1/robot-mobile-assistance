#!/usr/bin/env python3
"""Téléop ZQSD dans une petite fenêtre : le robot bouge tant qu'on garde la touche enfoncée.

- z / s / q / d (combinables, ex. z + q) : avancer / reculer / gauche / droite ; relâcher = arrêt.
- Flèches haut / bas : vitesse de 10 % à 100 % des limites (0,15 m/s et 1,0 rad/s).
- ESPACE : arrêt. Fenêtre qui perd le focus ou fermée : arrêt.
- Publie /cmd_vel en continu (20 Hz) : compatible avec le chien de garde de la Jetson.

Une fenêtre (Qt) reçoit les vrais événements « enfoncée » / « relâchée » : contrairement
à un terminal, elle ne dépend ni de la répétition automatique du clavier ni des menus
d'accents du bureau.
"""
import sys

import rclpy
from geometry_msgs.msg import Twist
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

MAX_LIN, MAX_ANG = 0.15, 1.0      # mêmes limites que le chien de garde
TOUCHES = {Qt.Key_Z: 'z', Qt.Key_S: 's', Qt.Key_Q: 'q', Qt.Key_D: 'd'}
AIDE = ('<b>Téléop ZQSD</b> : garder enfoncé pour bouger, relâcher pour s\'arrêter<br>'
        'z avancer · s reculer · q gauche · d droite (combinables)<br>'
        'Flèches ↑ / ↓ : vitesse · ESPACE : arrêt · fermer la fenêtre : arrêt')


class Teleop(QWidget):
    def __init__(self, node):
        super().__init__()
        self.node = node
        self.pub = node.create_publisher(Twist, 'cmd_vel', 10)
        self.enfoncees = set()
        self.niveau = 0.4             # 40 % : 0,06 m/s et 0,4 rad/s
        self.setWindowTitle('Téléop robot (ZQSD)')
        self.etat = QLabel()
        self.etat.setStyleSheet('font-size: 18px; padding: 8px;')
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(AIDE))
        lay.addWidget(self.etat)
        self.resize(460, 160)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.publier)
        self.timer.start(50)          # 20 Hz
        self.afficher(Twist())

    def keyPressEvent(self, e):
        if e.isAutoRepeat():
            return
        if e.key() in TOUCHES:
            self.enfoncees.add(TOUCHES[e.key()])
        elif e.key() == Qt.Key_Up:
            self.niveau = min(1.0, round(self.niveau + 0.1, 1))
        elif e.key() == Qt.Key_Down:
            self.niveau = max(0.1, round(self.niveau - 0.1, 1))
        elif e.key() == Qt.Key_Space:
            self.enfoncees.clear()

    def keyReleaseEvent(self, e):
        if not e.isAutoRepeat() and e.key() in TOUCHES:
            self.enfoncees.discard(TOUCHES[e.key()])

    def focusOutEvent(self, e):       # clic ailleurs : on ne garde pas une touche « coincée »
        self.enfoncees.clear()

    def publier(self):
        k = self.enfoncees
        cmd = Twist()
        cmd.linear.x = ((('z' in k) - ('s' in k)) * self.niveau * MAX_LIN)
        cmd.angular.z = ((('q' in k) - ('d' in k)) * self.niveau * MAX_ANG)
        self.pub.publish(cmd)
        rclpy.spin_once(self.node, timeout_sec=0)
        self.afficher(cmd)

    def afficher(self, cmd):
        self.etat.setText(f'Vitesse {self.niveau * 100:.0f} %  ({self.niveau * MAX_LIN:.3f} m/s)'
                          f'<br>Commande : {cmd.linear.x:+.3f} m/s, {cmd.angular.z:+.2f} rad/s')

    def closeEvent(self, e):
        for _ in range(3):
            self.pub.publish(Twist())
        e.accept()


def main():
    rclpy.init()
    node = rclpy.create_node('teleop_zqsd')
    app = QApplication(sys.argv)
    fenetre = Teleop(node)
    fenetre.show()
    try:
        app.exec_()
    finally:
        for _ in range(3):
            fenetre.pub.publish(Twist())
        rclpy.shutdown()


if __name__ == '__main__':
    main()
