#!/usr/bin/env bash
# Installe et active robot-bringup.service sur la Jetson (à lancer avec sudo).
# Le service démarrera au prochain boot ; pour le lancer tout de suite :
#   sudo systemctl start robot-bringup   (robot immobile, aucun autre bringup en cours)
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo"; exit 1; }
install -m 644 "$(dirname "$0")/robot-bringup.service" /etc/systemd/system/robot-bringup.service
systemctl daemon-reload
systemctl enable robot-bringup.service
echo "robot-bringup.service installé et activé au démarrage."
