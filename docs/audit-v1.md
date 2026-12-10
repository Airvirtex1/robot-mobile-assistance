# Audit de la V1 — « View360 »

> Version 0.2 du 2026-12-02 : ajout des relevés faits sur le robot (§7).
> **Source :** l'archive Google Drive `02_00_View360` (code, documentation `View360_Documentation.docx`, logs, photos de septembre 2026).
> Je l'ai extraite hors du dépôt, dans `~/Projets/UGM/V1-View360/`, sans son `.venv` Windows.
> Audit fait **sur le code et la documentation uniquement** : rien n'a encore été testé sur le robot.

## 1. Synthèse

La V1 est un robot d'environ **1,20 m de haut**, construit sur une **base TurtleBot3 Burger** (ROBOTIS), dont la Raspberry Pi d'origine a été remplacée, dans le rôle de calculateur principal, par une **NVIDIA Jetson**. Celle-ci fait tourner **View360 v3.0.0**, une application Python maison (~14 500 lignes, 80 tests) **qui n'utilise pas ROS**. Elle couvre déjà une bonne partie de la base : SLAM 2D, navigation sur carte, suivi de personne, détection de visages et de personnes, gestes, commande vocale, interface sur l'écran et sur téléphone, et simulateur.

**Points forts :** l'architecture est modulaire et bien documentée, il y a un simulateur et des tests, et un firmware OpenCR fiabilisé.
**Écarts avec l'objectif V2 :**
- pas de *re*connaissance des personnes (seulement de la détection) ;
- pas de LLM (des commandes vocales en anglais à grammaire fixe) ;
- une motorisation Burger lente (0,22 m/s) sous une structure haute (stabilité à vérifier) ;
- un déploiement sur la Jetson qui n'a pas été validé de bout en bout.

## 2. Matériel

| Élément | Modèle (d'après la V1) | Liaison | Remarques |
|---------|------------------------|---------|-----------|
| Calculateur principal | NVIDIA Jetson, hostname `jetson205-desktop` | — | **Modèle exact inconnu** (la doc annonce la compatibilité JetPack 5, 6 et 7). Ubuntu avec bureau GNOME |
| Base mobile | Base TurtleBot3 **Burger** surmontée d'une structure (**~1,20 m de haut au total**) | — | Différentielle, **v_max ≈ 0,22 m/s** (moteurs XL430). Le logiciel utilise les dimensions du Burger (`robot.model: burger`) |
| Carte bas niveau | OpenCR 1.0 (STM32) | USB `/dev/opencr` | Firmware maison `opencr_view360.ino` |
| Moteurs | 2 × Dynamixel **XL430** | Bus Dynamixel (OpenCR) | Odométrie par les encodeurs |
| LiDAR | **LDS-02** (LDRobot LD08), 360°, 5 tours/s, portée ≤ 8 m | USB `/dev/lidar` (CP2102) | Fonctionne sur la Jetson (photo : 638 rpm, 0 erreur CRC) |
| Caméra | Webcam USB ou caméra CSI | `/dev/video*` | Modèle non précisé (la doc cite C270/C920) |
| Écran | Écran sur un support, relié à la Jetson | HDMI/DSI | Affiche l'interface View360 |
| Audio | Micro et haut-parleur USB | USB | Utilisés par le module voix |
| Alimentation | Batterie LiPo 3S 12 V | — | Seuil d'alerte à 11 V |
| Raspberry Pi | SBC d'origine du TurtleBot3 | — | **N'est utilisée nulle part dans le code V1** → probablement inutilisée |

## 3. Architecture logicielle

```
Jetson — application View360 (Python 3.8+, NumPy, ONNX Runtime, Tkinter)
│
├─ drivers/      OpenCR (protocole série $V,…*HH à 20 Hz) · LiDAR LDS-02 (CRC)
├─ control/      RobotCore.tick() à 20 Hz : choisit la commande selon le mode
│                + garde anti-collision unique (arrêt à 8 cm, dans tous les modes)
├─ navigation/   odométrie · SLAM 2D (scan matching + grille log-odds, cartes
│                compatibles ROS map_server / Nav2) · relocalisation globale ·
│                planificateur Dijkstra + pure pursuit · exploration par frontières ·
│                suivi de personne · personnes placées sur la carte
├─ perception/   visages (UltraFace ONNX) · personnes et squelettes (MoveNet ;
│                YOLOv8 / MediaPipe / HOG en option) · gestes · suivi de cible
├─ voice/        mot d'éveil « robot » · STT Vosk (anglais, grammaire fermée) ·
│                intentions par règles · lieux nommés · TTS Piper/espeak
├─ ui/           interface de bureau (onglets Vision, Drive, Explore, Map)
├─ web/          page de contrôle depuis un téléphone + hotspot Wi-Fi + QR code
└─ simulation/   mondes simulés (appartement, couloir, suivi de personne)
        │ USB série
OpenCR — firmware : rampes d'accélération, watchdog (arrêt après 500 ms sans
         ordre), odométrie à 25 Hz
```

- **Lancement :** `bash run.sh` installe ce qui manque (paquets apt, règles udev, venv, modèles), puis démarre l'application. Il y a aussi un service systemd et une icône de bureau.
- **Configuration :** `config/defaults.jsonc`, entièrement commenté, est surchargé par `config/settings.json`.
- **Conventions :** code, commentaires et messages en anglais ; docstrings partout ; unités SI.

## 4. Fonctions existantes et utilité pour la V2

| Fonction V1 | État | Utile pour la V2 |
|-------------|------|------------------|
| Conduite manuelle (clavier, pad, téléphone) + garde anti-collision | Validé en simulation, utilisé sur le robot | ✅ Base de sécurité (ENF1) |
| SLAM 2D et sauvegarde de cartes (`room205`, `living_room`…) | Cartes réelles présentes dans `maps/` | ⚠️ Carte limitée à un carré de **24 m** ; pas de fermeture de boucle explicite → insuffisant à l'échelle d'une école (EF1.1) |
| Localisation sur une carte + relocalisation globale | Implémenté | ✅ EF1.2 |
| Navigation vers un point cliqué (Dijkstra + pure pursuit) | Implémenté | ✅ Base pour EF1.3 / EF2.2 |
| **Lieux nommés** (« go to the kitchen », fichier `<carte>.places.json`) | Implémenté | ✅ Prototype direct de EF2.1 (base des salles) |
| Suivi d'une personne (contourne les obstacles, la recherche si elle est perdue) | Validé en simulation | ✅ Réutilisable pour EF2.3 (vérifier que la personne suit) |
| Détection de visages (UltraFace) | Implémenté, vitesse non mesurée sur la Jetson | ⚠️ Détection seulement : **pas d'identification** (EF3.2 à construire) |
| Détection de personnes et squelettes (MoveNet), gestes | Implémenté | ✅ EF3.1 ; gestes en complément de l'interaction |
| Personnes positionnées sur la carte (caméra + LiDAR) | Implémenté | ✅ Utile pour aborder une personne (EF4.1) |
| Commande vocale (Vosk + intentions + Piper) | Présent dans le code, **absent de la doc**, désactivé par défaut | ⚠️ Anglais, grammaire fermée, pas de LLM → à remplacer par la chaîne STT → LLM → TTS en français (EF4) |
| Page web pour téléphone + hotspot | Testé sur PC, pas sur la Jetson | ➖ Utile pour la supervision et l'administration (EF5) |
| Simulateur + 80 tests | Tous passent sur PC Windows | ✅ Précieux pour développer sans le robot |

## 5. Problèmes et risques identifiés

1. **Déploiement sur la Jetson fragile.** D'après les logs, le développement s'est fait surtout sur un **PC Windows ARM**. Les photos de septembre montrent sur la Jetson :
   - un conflit NumPy 1.x / 2.x avec OpenCV ;
   - l'absence d'internet (`Temporary failure in name resolution`) ;
   - « detector unavailable: model not found ».

   La doc (§3.11) reconnaît elle-même que plusieurs points restent « à essayer sur la Jetson ».
2. **Vitesse de la plateforme.** Le Burger plafonne à 0,22 m/s, alors qu'un piéton marche à ~1,2 m/s. Accompagner quelqu'un jusqu'à une salle sera très lent : **contrainte majeure pour EF2**.
3. **Stabilité.** Une structure de ~1,20 m sur l'empattement réduit d'un Burger, c'est un centre de gravité haut et un risque de basculement en freinage d'urgence ou en virage. Il faut vérifier les rampes d'accélération (0,5 m/s² côté hôte) et le comportement de l'arrêt d'urgence sans rampe (`$S`). Le rayon du robot utilisé par la garde anti-collision est celui du Burger, à vérifier lui aussi si la structure déborde de la base. La hauteur est en revanche un atout : écran, caméra et micro peuvent être placés à hauteur de visage (à vérifier).
4. **Échelle de la carte.** Le SLAM maison est prévu pour une pièce (24 m, pas de fermeture de boucle), alors qu'une école fait des couloirs de plusieurs dizaines de mètres, voire plusieurs étages.
5. **Pas de ROS.** C'est un choix assumé par la V1 (légèreté), mais il prive le projet de l'écosystème standard : Nav2, slam_toolbox, AMCL, outils de visualisation, paquets TurtleBot3 officiels. C'est la **décision d'architecture n°1** de la V2.
6. **Calcul embarqué.** La puissance de la Jetson, dont le modèle est inconnu, conditionne la faisabilité d'un LLM et d'une reconnaissance faciale en local.
7. **Mode d'arrêt d'urgence.** Il n'existe qu'en logiciel (bouton STOP, gestes, voix, watchdog du firmware). Il n'y a pas d'arrêt d'urgence physique.

## 6. Recommandations pour la V2

1. **Faire tourner la V1 telle quelle sur le robot** pour mesurer l'existant : identifier le modèle de Jetson et la version de JetPack, puis vérifier ce qui marche vraiment.
2. **ADR 0001 : garder la pile Python maison ou migrer vers ROS 2 + Nav2.** La migration est envisageable progressivement : les cartes V1 sont déjà compatibles Nav2, et le TurtleBot3 a des paquets ROS 2 officiels.
3. **ADR 0002 : plateforme mobile.** Garder la base Burger (vitesse limitée à 0,22 m/s, stabilité à valider) ou passer à une base plus rapide et plus large sous la structure existante de 1,20 m.
4. **ADR 0003 : LLM local sur la Jetson ou API cloud**, une fois le modèle de Jetson connu.
5. Réutiliser les idées et les modules les plus solides de la V1 : firmware OpenCR, garde anti-collision, lieux nommés, suivi de personne, simulateur.

## 7. Relevés sur le robot (2026-12-02, par SSH)

> Accès : câble USB entre le PC et la Jetson (mode *device* : Jetson en `192.168.55.1`), utilisateur `jetson205`, clé SSH. Droits administrateur (sudo) : mot de passe obtenu le 2026-12-03, installations libres autorisées par le tuteur.

| Élément | Relevé | Conséquence |
|---------|--------|-------------|
| Calculateur | **Jetson Orin Nano 8 Go « Super »** (dev kit), 6 cœurs, 7,4 Gio de RAM | Assez pour un petit LLM quantifié (≤ 3-4 B) ou la reconnaissance faciale en local, pas pour un gros LLM (→ ADR 0003) |
| Logiciel système | **JetPack 6.2** (L4T R36.4.3), Ubuntu 22.04.5, CUDA 12.6, Python 3.10, Docker installé. **ROS 2 Humble `ros-base` installé le 2026-12-03** | → ADR 0001 |
| Mode d'alimentation | Relevé : 15 W. **Passé en 25 W le 2026-12-03** (MAXN_SUPER écarté : consommation non bornée sur batterie) | ✅ |
| Stockage | Système sur **microSD de 28 Go, 88 % pleine**. Un **SSD NVMe Kingston de 1 To** est installé : visible sur le PCIe (`lspci`), mais **aucun disque `/dev/nvme0n1`** (03/12) : lien PCIe Gen3 x4 OK, contrôleur jamais prêt (`Device not ready, CSTS=0x0`), même après réinitialisation. Sur le PC via adaptateur USB (RTL9210) : table de partitions Jetson lue, puis blocage et erreurs d'E/S dès les vraies lectures | **SSD Kingston NV3 défectueux** (confirmé : un autre SSD fonctionne dans le même emplacement). Rachat prévu par l'UGM. **Depuis le 2026-12-03 : système migré sur un SSD Samsung PM981a 1 To (prêt de Mat)**, démarrage UEFI sur le SSD, 866 Go libres ; la microSD reste intacte (secours : Échap → Boot Manager → UEFI SD Device) |
| OpenCR | `/dev/opencr` → ttyACM0. Le 03/12 avec **view360-1.0** : moteurs détectés (Dynamixel à 1 Mbit/s), batterie 12,1 V, 0 erreur. **Puis reflashée avec le firmware officiel TurtleBot3 burger V230127R1 (ROS 2)** → ADR 0001 | ✅ |
| LiDAR | `/dev/lidar` → ttyUSB0 (CP2102) | ✅ |
| Caméra | **Logitech C270** (720p, micro intégré) | Champ de vision 55° ; qualité limite pour la reconnaissance à distance |
| Audio | Carte **KT USB Audio** (sortie haut-parleur) + micro de la C270 | Micro de webcam peu adapté à un couloir bruyant |
| Écran | Non identifié à distance | À relever sur place |
| Réseau | Wi-Fi **UGM-Hotspot** (ouvert, 5 GHz), IP en DHCP. **Isolation entre clients** : SSH par Wi-Fi impossible depuis le PC. Partage de connexion iPhone : SSH OK, mais **pas de multicast** (ROS 2 en unicast via profil Fast DDS) et **décrochages** de la Jetson | Câble USB ou partage iPhone en attendant un réseau dédié → `docs/materiel/reseau.md` |
| Groupes utilisateur | `sudo`, `dialout`, `video`, `audio`, `gpio`, `i2c` | Accès aux périphériques sans sudo |

### Accès à distance (2026-12-03)
| Usage | Accès |
|-------|-------|
| Pilotage (caméra, LiDAR, carte, joystick, STOP, modes) | Interface web de View360, **sans authentification** : `http://192.168.55.1:8080` (câble USB), `http://10.42.0.1:8080` (Wi-Fi du robot `View360-Robot`), `http://172.20.10.2:8080` (partage de connexion, IP variable). Micro du navigateur : `https://…:8443` |
| Bureau de la Jetson | `x11vnc` n'écoute qu'en local (`-localhost`, sans mot de passe) → tunnel : `ssh -f -N -L 5901:localhost:5900 robot-usb` puis client VNC sur `localhost:5901`. Lent et peu fiable : préférer l'interface web |

> Ne jamais utiliser l'interface web sur un réseau partagé (UGM-Hotspot) : n'importe qui pourrait conduire le robot.

### Version du logiciel sur le robot
- `~/View360` contient la **v4.0.0**, plus récente que l'archive auditée (v3.0.0). C'est un dépôt git de **9 commits du 25/09/2026**, un import de passation plus qu'un vrai historique.
- Copie locale de référence : `~/Projets/UGM/V1-View360-robot/` (sans `.venv`).
- Modifications non commitées sur le robot :
  - `config/settings.json` : commande vocale activée, dernière carte `room205`, réglage miroir de la C270 ;
  - nouveau fichier `maps/room205.objects.json` : objets détectés et placés sur la carte (canapé, lit…), une **fonction de la v4 absente de l'archive**.
- `.venv` : NumPy 1.26.4 (le conflit NumPy 2 vu sur les photos est résolu), OpenCV 4.8.0, **ONNX Runtime 1.23.2 en CPU uniquement** (le GPU n'est pas utilisé pour la détection).
- Voix : mot d'éveil `jetson`. Les logs du 30/10 montrent beaucoup de phrases mal reconnues (« banana about », « the map knife »…) : **le STT Vosk anglais à petite grammaire est peu fiable** dans la pièce.

### Tests fonctionnels de View360 v4 (2026-12-02, robot sur un bureau, sans moteurs)
| Fonction | Résultat | Remarques |
|----------|----------|-----------|
| Démarrage | ✅ `run.sh --check` : tout est installé | Au lancement, View360 **active son hotspot `View360-Robot` et coupe le Wi-Fi courant** (page web pour téléphone activée) |
| LiDAR | ✅ 10,8 Hz, scan cohérent | |
| Caméra + détection | ✅ Personne ~12/s, visage ~35/s, personne placée sur la carte (caméra + LiDAR) | Tout sur CPU : **~390 % de CPU** pour le processus |
| Gestes | ✅ À 2-3 m : STOP, follow me, come here → missions lancées | ❌ De près, mains hors cadre (C270 55°). ⚠️ Les missions partent **même moteurs coupés** : danger si on rebranche sur un bureau |
| Moteurs / conduite | ✅ Le 03/12, après réparation (Dynamixel rebranché, batterie alimentée) : conduite manuelle OK | Test au sol (stabilité, SLAM, navigation) restant |
| Haut-parleur | ✅ Après rebranchement physique (carte KT USB) | |
| Micro | ⚠️ La carte KT USB n'a pas de micro (silence). **Corrigé :** `voice.stt.input_device = "C270"` (micro de la webcam) | Sauvegarde : `config/settings.json.bak-2026-12-02` |
| Commande vocale | ⚠️ Chaîne complète OK (« jetson, hello » → réponse vocale) | **STT Vosk small-en peu fiable** : mot d'éveil raté 2 fois sur 3, phrases déformées → Whisper + micro dédié + LLM en V2 |
| Écran | ⚠️ L'interface déborde de l'écran 1024×600 au démarrage | Le plein écran (F11) est à essayer |

## 8. Reste à vérifier sur le robot

- [x] Modèle de la Jetson, mémoire, JetPack, Ubuntu → §7
- [x] Version du firmware OpenCR → view360-1.0
- [ ] Modèle de l'écran (caméra C270 et audio KT USB relevés), état du haut-parleur
- [ ] État de la batterie et autonomie réelle
- [ ] Structure : dimensions et emprise au sol, masse, hauteur de l'écran, de la caméra et du LiDAR ; stabilité au freinage
- [ ] Rôle de la Raspberry Pi : présente sur le châssis ? branchée ?
- [x] Lancement de View360 sur la Jetson et tests fonctionnels → §7
- [x] Rebrancher le Dynamixel, vérifier la batterie → réparé, 12,1 V, conduite OK (03/12)
- [ ] Tester conduite, SLAM et navigation **au sol** ; stabilité au freinage
- [x] Système migré sur SSD (Samsung PM981a de Mat, 2026-12-03) — à recopier sur le SSD de l'UGM quand il sera acheté
- [x] Historique git de la V1 : récupéré depuis le robot (9 commits, v4.0.0) → §7
