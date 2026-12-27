# Environnement de développement et de simulation du robot d'assistance.
# ROS 2 Humble (Ubuntu 22.04, comme JetPack 6.2 sur la Jetson) + Gazebo 11,
# TurtleBot3 (base Burger), slam_toolbox et Nav2. Voir docs/decisions/0001.
FROM osrf/ros:humble-desktop

ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        git build-essential python3-colcon-common-extensions python3-pip \
        ros-humble-gazebo-ros-pkgs \
        ros-humble-turtlebot3 ros-humble-turtlebot3-msgs \
        ros-humble-turtlebot3-simulations \
        ros-humble-navigation2 ros-humble-nav2-bringup \
        ros-humble-nav2-simple-commander \
        ros-humble-slam-toolbox \
        ros-humble-teleop-twist-keyboard \
        ros-humble-xacro ros-humble-joint-state-publisher-gui \
        ros-humble-ament-flake8 ros-humble-ament-pep257 \
        mesa-utils \
    && rm -rf /var/lib/apt/lists/*

ENV TURTLEBOT3_MODEL=burger \
    GAZEBO_MODEL_PATH=/opt/ros/humble/share/turtlebot3_gazebo/models

RUN echo 'source /opt/ros/humble/setup.bash' >> /root/.bashrc \
 && echo 'source /usr/share/gazebo/setup.sh' >> /root/.bashrc \
 && echo '[ -f /root/ros2_ws/install/setup.bash ] && source /root/ros2_ws/install/setup.bash' >> /root/.bashrc

WORKDIR /root/ros2_ws
CMD ["bash"]
