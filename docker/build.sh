#!/usr/bin/env bash
# Construit l'image Docker de développement (ROS 2 Humble + Gazebo + Nav2).
set -euo pipefail
cd "$(dirname "$0")"
docker build -t robot-assistance:humble .
