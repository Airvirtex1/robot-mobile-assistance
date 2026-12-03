#!/usr/bin/env bash
# Lance le conteneur de développement avec l'affichage graphique (Gazebo, RViz).
#
# - ros2_ws/src du dépôt est monté dans le conteneur (édition depuis l'hôte) ;
#   build/install/log vivent dans des volumes Docker nommés.
# - GPU Intel via /dev/dri (accélération 3D). En cas de souci d'affichage :
#   LIBGL_ALWAYS_SOFTWARE=1 ./run.sh
# - Un 2e terminal dans le même conteneur : docker exec -it robot-assistance bash
#
# Usage : ./run.sh                     # shell interactif
#         ./run.sh ros2 launch ...     # commande directe
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
WS_SRC="$(cd "${HERE}/.." && pwd)/ros2_ws/src"

# Accès au serveur X (X11 ou XWayland) par le cookie Xauthority, sans xhost.
XAUTH_HOST="${XAUTHORITY:-$HOME/.Xauthority}"
XAUTH_ARGS=()
if [ -f "${XAUTH_HOST}" ]; then
    XAUTH_ARGS=(-e XAUTHORITY=/tmp/xauth -v "${XAUTH_HOST}:/tmp/xauth:ro")
fi

TTY_ARGS=(-i)
[ -t 0 ] && TTY_ARGS=(-it)

GPU_ARGS=()
[ -d /dev/dri ] && GPU_ARGS=(--device /dev/dri)

docker run "${TTY_ARGS[@]}" --rm \
    --name robot-assistance \
    --net=host --ipc=host \
    -e DISPLAY="${DISPLAY:-:0}" \
    -e QT_X11_NO_MITSHM=1 \
    -e LIBGL_ALWAYS_SOFTWARE="${LIBGL_ALWAYS_SOFTWARE:-0}" \
    -e XDG_RUNTIME_DIR=/tmp/runtime-root \
    -e ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-42}" \
    "${XAUTH_ARGS[@]}" \
    "${GPU_ARGS[@]}" \
    -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
    -v "${WS_SRC}:/root/ros2_ws/src:rw" \
    -v robot_assistance_build:/root/ros2_ws/build \
    -v robot_assistance_install:/root/ros2_ws/install \
    -v robot_assistance_log:/root/ros2_ws/log \
    robot-assistance:humble \
    "${@:-bash}"
