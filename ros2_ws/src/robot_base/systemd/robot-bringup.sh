#!/usr/bin/env bash
# Lancé par robot-bringup.service. Attend l'OpenCR, le LiDAR et le réseau robot-lan, puis
# lance le bringup. Fast DDS choisit ses interfaces à son démarrage : s'il démarrait avant
# robot-lan (192.168.50.1), le PC sur Robot-UGM ne verrait pas le robot.

attendre() {  # attendre <description> <commande de test>
    local desc="$1"; shift
    for _ in $(seq 60); do "$@" && { echo "OK : $desc"; return 0; }; sleep 1; done
    echo "ATTENTION : $desc absent après 60 s, on continue quand même"
}

attendre "OpenCR (/dev/opencr)" test -e /dev/opencr
attendre "LiDAR (/dev/ttyUSB0)" test -e /dev/ttyUSB0
attendre "réseau robot-lan (192.168.50.1)" bash -c "ip -4 addr | grep -q 'inet 192.168.50.1/'"

source /opt/ros/humble/setup.bash
source /home/jetson205/ros2_ws/install/setup.bash
exec ros2 launch robot_base robot_bringup.launch.py
