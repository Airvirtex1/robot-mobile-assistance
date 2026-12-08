#!/usr/bin/env bash
# Lance le conteneur de développement avec l'affichage graphique (Gazebo, RViz).
#
# - ros2_ws/src du dépôt est monté dans le conteneur (édition depuis l'hôte) ;
#   build/install/log vivent dans des volumes Docker nommés.
# - GPU Intel via /dev/dri (accélération 3D). En cas de souci d'affichage :
#   LIBGL_ALWAYS_SOFTWARE=1 ./run.sh
# - Un 2e terminal dans le même conteneur : docker exec -it robot-assistance bash
# - Domaine ROS 2 : SIMULATION par défaut (43), isolée du robot réel.
#   ROBOT=1 pour rejoindre le domaine du robot réel (42, même valeur que sur la Jetson).
#   Ne jamais lancer la simulation en mode ROBOT=1 : ses /cmd_vel feraient bouger le robot.
#
# Usage : ./run.sh                     # simulation, shell interactif
#         ./run.sh ros2 launch ...     # simulation, commande directe
#         ROBOT=1 ./run.sh             # robot réel (RViz, téléop, outils)
#         ROBOT=1 FASTDDS=0 ./run.sh   # robot réel sur Robot-UGM (multicast OK, sans profil unicast)
#
# Les cartes sauvegardées dans /root/maps arrivent dans maps/ du dépôt.
# Gazebo hors ligne : sans base de modèles en ligne (GAZEBO_MODEL_DATABASE_URI vide), avec
# ground_plane et sun pris dans /usr/share/gazebo-11/models. Essai du 08/12 : le
# téléchargement en ligne faisait échouer spawn_entity (délai dépassé) ; base coupée sans
# ce chemin, le monde n'avait plus de sol et le robot tombait.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
WS_SRC="$(cd "${HERE}/.." && pwd)/ros2_ws/src"
MAPS="$(cd "${HERE}/.." && pwd)/maps"
mkdir -p "${MAPS}"

# Accès au serveur X (X11 ou XWayland) par le cookie Xauthority, sans xhost.
XAUTH_HOST="${XAUTHORITY:-$HOME/.Xauthority}"
XAUTH_ARGS=()
if [ -f "${XAUTH_HOST}" ]; then
    XAUTH_ARGS=(-e XAUTHORITY=/tmp/xauth -v "${XAUTH_HOST}:/tmp/xauth:ro")
fi

TTY_ARGS=(-i)
[ -t 0 ] && TTY_ARGS=(-it)

DDS_ARGS=()
if [ "${ROBOT:-0}" = "1" ]; then
    DOMAIN="${ROS_DOMAIN_ID:-42}"; echo "== Mode ROBOT RÉEL (ROS_DOMAIN_ID=${DOMAIN})" >&2
    # Découverte unicast vers la Jetson (réseaux sans multicast, ex. partage iPhone).
    # FASTDDS=0 sur le Wi-Fi du robot Robot-UGM, où le multicast passe.
    if [ "${FASTDDS:-1}" = "1" ]; then
        DDS_ARGS=(-e FASTRTPS_DEFAULT_PROFILES_FILE=/etc/fastdds_peers.xml
                  -v "${HERE}/fastdds_peers.xml:/etc/fastdds_peers.xml:ro")
    else
        echo "== Sans profil Fast DDS (découverte multicast standard)" >&2
    fi
else
    DOMAIN="${ROS_DOMAIN_ID:-43}"; echo "== Mode SIMULATION (ROS_DOMAIN_ID=${DOMAIN})" >&2
fi

GPU_ARGS=()
[ -d /dev/dri ] && GPU_ARGS=(--device /dev/dri)

docker run "${TTY_ARGS[@]}" --rm \
    --name robot-assistance \
    --net=host --ipc=host \
    -e DISPLAY="${DISPLAY:-:0}" \
    -e QT_X11_NO_MITSHM=1 \
    -e LIBGL_ALWAYS_SOFTWARE="${LIBGL_ALWAYS_SOFTWARE:-0}" \
    -e XDG_RUNTIME_DIR=/tmp/runtime-root \
    -e ROS_DOMAIN_ID="${DOMAIN}" \
    -e GAZEBO_MODEL_DATABASE_URI= \
    -e GAZEBO_MODEL_PATH=/opt/ros/humble/share/turtlebot3_gazebo/models:/usr/share/gazebo-11/models \
    "${XAUTH_ARGS[@]}" \
    "${GPU_ARGS[@]}" \
    "${DDS_ARGS[@]}" \
    -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
    -v "${WS_SRC}:/root/ros2_ws/src:rw" \
    -v "${MAPS}:/root/maps:rw" \
    -v robot_assistance_build:/root/ros2_ws/build \
    -v robot_assistance_install:/root/ros2_ws/install \
    -v robot_assistance_log:/root/ros2_ws/log \
    robot-assistance:humble \
    "${@:-bash}"
