# Robot mobile d'assistance

Projet de stage à l'UGM (démarré le 2026-12-01) : conception et développement d'un robot mobile d'assistance.

> 🚧 Projet en phase de cadrage : objectifs et exigences en cours de rédaction dans [`docs/specs/`](docs/specs/).

## Structure du dépôt

```
.
├── docs/
│   ├── audit-v1.md   # État des lieux de la V1 (View360)
│   ├── planning.md   # Planning du stage (phases, jalons, rythme)
│   ├── specs/        # Cahier des charges, objectifs, exigences
│   └── decisions/    # Décisions techniques (ADR)
├── docker/           # Environnement de dev/simulation (ROS 2 Humble + Gazebo + Nav2)
├── ros2_ws/src/      # Paquets ROS 2 du robot
└── README.md
```

## Simulation (PC de développement)

Stack : **ROS 2 Humble + Nav2** ([ADR 0001](docs/decisions/0001-ros2-ou-pile-v1.md)), dans Docker (hôte sans ROS natif).

```bash
sudo systemctl start docker      # si le démon n'est pas lancé
docker/build.sh                  # une fois (≈ 10-15 min)
docker/run.sh                    # shell dans le conteneur (SIMULATION, domaine ROS 2 43)
ROBOT=1 docker/run.sh            # shell relié au robot réel (domaine 42, câble USB ou même réseau)
docker exec -it robot-assistance bash   # terminal supplémentaire
```

Dans le conteneur :
```bash
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py        # Gazebo + Burger
ros2 run teleop_twist_keyboard teleop_twist_keyboard            # conduite clavier
ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true   # cartographie
ros2 launch nav2_bringup navigation_launch.py use_sim_time:=true     # navigation
```

Navigation avec nos paramètres (paquet `robot_nav` : 0,15 m/s, 1,0 rad/s, accélérations douces, encombrement réel 250 × 286 mm) :
```bash
ros2 launch robot_nav nav_sim.launch.py      # Gazebo + Nav2 + RViz (2D Pose Estimate, puis Nav2 Goal)
ros2 run robot_nav test_nav_sim              # test : 5 objectifs + bilan vitesses/accélérations
ros2 run robot_nav test_securite_sim         # test : robot poussé vers un pilier, ralentit puis s'arrête
```
La simulation reprend la chaîne de commande du robot réel (`robot_base/launch/securite.launch.py`) : `/cmd_vel` → chien de garde → `collision_monitor` (arrêt à ≈ 17 cm, ralentissement à ≈ 37 cm devant) → chien de garde → `/cmd_vel_robot`.

**Démarrage du robot réel, dans cet ordre :**
1. Brancher la batterie 12 V.
2. Allumer l'**OpenCR en premier**. Si elle démarre sans le 12 V, les moteurs restent inertes même après `/motor_power`.
3. Allumer la Jetson, robot posé et **immobile**. Le service `robot-bringup` lance seul le pilote, le chien de garde et le couple moteur, avec la calibration du gyroscope (5 s).

Service `robot-bringup` (fichiers dans `ros2_ws/src/robot_base/systemd/`) :
- installation, une seule fois : `sudo bash ~/ros2_ws/src/robot_base/systemd/install_service.sh` ;
- logs : `journalctl -u robot-bringup -f` ;
- bringup manuel (`ros2 launch robot_base robot_bringup.launch.py`) : faire d'abord `sudo systemctl stop robot-bringup`.

Pour éteindre : `sudo poweroff` sur la Jetson, puis l'OpenCR sur OFF.

Ensuite, depuis un conteneur `ROBOT=1` :
```bash
ros2 launch turtlebot3_bringup rviz2.launch.py                  # visualisation
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p speed:=0.1 -p turn:=0.5
```
> ⚠️ Ne jamais lancer la simulation en mode `ROBOT=1` : ses commandes `/cmd_vel` atteindraient le vrai robot.

## Conventions

### Commits — [Conventional Commits](https://www.conventionalcommits.org/fr/)
```
<type>(<portée>): <description à l'impératif>
```
Types : `feat` · `fix` · `docs` · `refactor` · `test` · `chore` · `build`
Exemples : `docs(specs): ajoute les exigences de navigation` · `feat(moteurs): asservissement PID en vitesse`

Un message de commit clair et explicite aide aussi le journal de stage, qui est généré automatiquement à partir de l'historique git.

### Branches
- `main` : toujours stable
- `feat/<sujet>`, `fix/<sujet>`, `docs/<sujet>` : une branche par tâche, fusionnée par pull request

### Décisions techniques
Chaque choix structurant (capteurs, microcontrôleur, middleware…) est consigné dans `docs/decisions/NNNN-titre.md` (voir [le modèle](docs/decisions/0000-modele.md)).

## Auteur
Matéo Repullès — stagiaire ingénieur (Efrei Paris)
