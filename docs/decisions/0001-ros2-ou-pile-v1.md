# 0001 — Garder la pile Python V1 ou migrer vers ROS 2 + Nav2

- **Date** : 2026-12-03
- **Statut** : **acceptée** (décision de Mat, **validée par le tuteur le 2026-12-03**). Les sous-choix techniques (§ Décision) sont validés provisoirement, à revoir partie par partie.
- **Issue** : #8

## Contexte

La V1 (View360 v4.0.0) est une **pile Python maison, sans ROS** : un seul processus gère les pilotes (OpenCR, LiDAR, caméra), le SLAM, la navigation, la vision, la voix et deux interfaces (bureau Tkinter et web). Les tests du 2026-12-02 et du 2026-12-03 (`docs/audit-v1.md` §7) montrent qu'elle **fonctionne** : conduite, LiDAR, détection, gestes, voix.

Mais le projet vise une solution **propre, maintenable et professionnelle** (ENF7), à l'échelle d'un bâtiment de l'école (couloirs, plusieurs salles, une carte bien plus grande que la pièce 205), et reprenable par un futur stagiaire.

Contraintes :
- Jetson Orin Nano Super, **JetPack 6.2 = Ubuntu 22.04** → la distribution ROS 2 native est **Humble** (support jusqu'en mai 2027, après la fin du stage le 30/04/2027).
- Base **TurtleBot3 Burger** (OpenCR 1.0, Dynamixel XL430, LiDAR LDS-02), pour laquelle ROBOTIS fournit des paquets ROS 2 officiels.
- Expérience préalable de Mat sur ROS 2 Humble + Nav2 (cours EFREI).

## Options envisagées

### Option A — Garder la pile Python V1
- ✅ Fonctionne déjà, aucun coût de migration, code connu (audit).
- ❌ Architecture monolithique : un processus, pas d'outils standard (visualisation, enregistrement, simulation), SLAM et planification maison non éprouvés à l'échelle d'un bâtiment.
- ❌ Difficile à reprendre et à faire évoluer par quelqu'un d'autre ; peu valorisable.

### Option B — Migrer vers ROS 2 Humble + Nav2
- ✅ Standard de l'industrie et de la recherche : nœuds découplés, interfaces typées (topics, services, actions).
- ✅ Briques éprouvées : `slam_toolbox` (cartographie de grands espaces), **Nav2** (planification, évitement, zones interdites via *keepout filter*, *collision monitor*), RViz, `ros2 bag`, Gazebo.
- ✅ Paquets officiels TurtleBot3 pour Humble (bringup, description URDF, LDS-02).
- ❌ Coût de migration estimé à **+40 à 60 h** ; courbe de réglage de Nav2 sur un robot haut et lent.
- ❌ Empreinte mémoire plus forte sur une Jetson de 8 Go partagés (à surveiller avec la vision et le LLM).

## Décision

**Option B : ROS 2 Humble + Nav2**, décidée par Mat le 2026-12-03 pour la qualité et la maintenabilité de la solution.

Sous-choix **proposés**, à valider avant l'implémentation :

| Sujet | Proposition | Alternative |
|-------|-------------|-------------|
| Distribution | **Humble en natif** sur la Jetson (Ubuntu 22.04) | Jazzy en conteneur Docker (Ubuntu 24.04) : plus récent mais plus lourd à mettre en place |
| Base mobile | **Firmware OpenCR officiel TurtleBot3** (ROS 2) + `turtlebot3_bringup` : odométrie, IMU, `cmd_vel` standards | Garder le firmware `view360-1.0` et écrire un nœud pilote pour son protocole `$V/$O/$H` |
| LiDAR | Pilote LDS-02 des paquets TurtleBot3 (`LDS_MODEL=LDS-02`) | — |
| Caméra | `v4l2_camera` ou `usb_cam` | — |
| SLAM / navigation | `slam_toolbox` + Nav2, **empreinte réelle** du robot (structure de 1,20 m) dans les *costmaps*, vitesses et accélérations bridées (stabilité) | — |
| Langage des nœuds | **Python (`rclpy`)** pour la logique applicative (missions, dialogue, IHM) ; C++ seulement si un nœud est trop lent | Tout en C++ |
| Environnement de dev | Simulation Gazebo sur le PC (Docker Humble, déjà utilisé au cours EFREI), déploiement sur la Jetson | — |

Le firmware `view360-1.0` est conservé dans le dépôt de la V1 : le reflashage de l'OpenCR est **réversible**.

## Mise en œuvre (2026-12-03)

| Étape | Résultat |
|-------|----------|
| ROS 2 Humble `ros-base` + `ros-dev-tools` sur la Jetson (SSD, mode 25 W) | ✅ |
| Firmware OpenCR officiel **TurtleBot3 burger V230127R1** (ROS 2) flashé | ✅ CRC OK |
| `turtlebot3_bringup` (`robot.launch.py`) + pilote LDS-02 (`ld08_driver`) | ✅ `/scan` ~10,9 Hz, `/odom` 20 Hz, `/imu`, `/battery_state` |
| Sens des roues (avance, rotation à gauche), roues en l'air | ✅ convention TurtleBot3 standard, aucune correction |
| Visualisation RViz sur le PC (conteneur Docker) | ✅ par câble USB ; ✅ par partage iPhone avec profil Fast DDS unicast |

Points d'attention relevés :
- **Calibration du gyroscope** : 5 s au lancement du pilote, **robot immobile**, sinon dérive de l'orientation (~1,7°/s mesuré, contre 0,02°/10 s bien calibré).
- **Pas d'arrêt automatique** quand les commandes cessent (contrairement au firmware V1, watchdog 500 ms) : les tests doivent envoyer l'arrêt explicitement ; la sécurité devra être assurée côté ROS 2 (Nav2 *collision monitor*, nœud de surveillance de `/cmd_vel`).
- **View360 ne pilote plus les moteurs** avec ce firmware (retour possible : reflasher `firmware/opencr_view360` via l'IDE Arduino).
- **Domaines ROS 2 séparés** : simulation 43, robot réel 42, pour qu'une simulation ne commande jamais le vrai robot.

## Conséquences

- **Reprise de la V1** : on n'en garde pas le code tel quel, mais les **idées et les réglages** (garde anti-collision → *collision monitor* de Nav2, lieux nommés → base des salles, suivi de personne, interface web, chaîne vocale).
- **Planning** : l'hypothèse « on garde la pile V1 » de P1 tombe ; prévoir **+40 à 60 h** en P1 (installation ROS 2 sur la Jetson, bringup, SLAM, Nav2). Recaler l'estimation (#12).
- **Prérequis** : mettre le **SSD de 1 To** en service (installation de ROS 2, cartes, bags) ; passer la Jetson en mode **25 W**.
- **Sécurité** : tant que Nav2 n'est pas réglé, tests roues en l'air puis au sol à vitesse réduite, arrêt d'urgence accessible.
- **ADR liés** : 0002 (base mobile) — ROS 2 facilite un changement de base plus tard (seul le pilote change) ; 0003 (LLM) — le module de dialogue devient un nœud ROS 2 qui appelle des actions Nav2.

## Sources
- Audit de la V1 et relevés sur le robot : `docs/audit-v1.md`
- [ROBOTIS — TurtleBot3 e-Manual (ROS 2 Humble)](https://emanual.robotis.com/docs/en/platform/turtlebot3/quick-start/)
- [Nav2 — documentation](https://docs.nav2.org/)
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox)
