#!/usr/bin/env bash
# Lancé après le démarrage de robot-bringup.service : active le couple des moteurs
# dès que le service /motor_power de turtlebot3_node répond (60 s au plus).
source /opt/ros/humble/setup.bash
for _ in $(seq 12); do
    if timeout 5 ros2 service call /motor_power std_srvs/srv/SetBool "{data: true}" \
            | grep -q 'success=True'; then
        echo "Couple moteur activé"; exit 0
    fi
    sleep 5
done
echo "ATTENTION : /motor_power n'a pas répondu, couple moteur non activé"
exit 1
