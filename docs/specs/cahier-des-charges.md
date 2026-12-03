# Cahier des charges — Robot mobile d'assistance

> **Version 0.2 du 2026-12-02 (brouillon)** : intègre l'audit de la V1 sur la base du code et de la documentation (pas encore testé sur le robot). Les valeurs chiffrées sont des **propositions à valider** avec le tuteur.
> Priorités au format MoSCoW : **M** = indispensable (Must), **S** = important (Should), **C** = souhaitable (Could), **W** = pas dans cette version (Won't).
> Voir aussi : [Objectifs](objectifs.md)

## 1. Présentation du projet
### 1.1 Contexte
L'UGM possède un robot mobile V1 avec une structure logicielle établie. Le stage vise à en faire un robot d'assistance qui circule dans l'école, reconnaît les personnes et les aide, en particulier en les accompagnant jusqu'à une salle. Le dialogue passe par un modèle de langage (LLM).

### 1.2 Utilisateurs
| Profil | Besoins principaux |
|--------|-------------------|
| Visiteur (inconnu de la base) | Trouver une salle, obtenir une information, être guidé |
| Étudiant / personnel enregistré | Accueil personnalisé, accompagnement, informations |
| Administrateur (personnel technique) | Gérer la base des personnes et des lieux, superviser le robot, le mettre en marche et à l'arrêt |

### 1.3 Environnement d'utilisation
- Intérieur : couloirs, halls, salles de l'école ; présence de foule aux intercours
- Obstacles : portes, mobilier, escaliers (à ne jamais approcher), personnes en mouvement
- *À confirmer :* nombre d'étages, ascenseurs, couverture Wi-Fi, accès réseau autorisé pour le robot

## 2. État de l'existant (V1)
Détail complet : [audit de la V1](../audit-v1.md).

La V1 (« View360 ») est un robot d'environ **1,20 m de haut** sur une base **TurtleBot3 Burger** (OpenCR + 2 Dynamixel XL430 + LiDAR LDS-02) piloté par une **NVIDIA Jetson** (modèle à identifier). Il porte une caméra, un écran, un micro et un haut-parleur USB. La Raspberry Pi d'origine n'est pas utilisée par le logiciel.
Le logiciel est une application Python maison **sans ROS**. Elle propose déjà : SLAM 2D, navigation sur carte, lieux nommés, suivi de personne, détection de visages et de personnes, gestes, commande vocale en anglais à grammaire fixe, interface sur l'écran et sur téléphone, simulateur et 80 tests.

**Ce qui manque pour la V2 :**
- la reconnaissance des personnes (seulement de la détection aujourd'hui) ;
- l'interaction par LLM, en français ;
- une navigation à l'échelle d'un bâtiment ;
- un déploiement validé sur la Jetson.

## 3. Exigences fonctionnelles

### EF1 — Navigation autonome
| ID | Exigence | Priorité |
|----|----------|----------|
| EF1.1 | Construire une carte des espaces de l'école (SLAM) | M |
| EF1.2 | Se localiser sur la carte au démarrage et en continu | M |
| EF1.3 | Planifier et suivre un trajet vers un point de la carte | M |
| EF1.4 | Éviter les obstacles statiques et dynamiques (personnes) | M |
| EF1.5 | Patrouiller entre des points d'intérêt ou attendre à un poste d'accueil | S |
| EF1.6 | Retourner seul à sa base quand la batterie est faible | S |
| EF1.7 | Recharge autonome (station d'accueil) | C |

### EF2 — Accompagnement vers un lieu
| ID | Exigence | Priorité |
|----|----------|----------|
| EF2.1 | Gérer une base des lieux (salles, bureaux, services) associés à des positions sur la carte | M |
| EF2.2 | Guider une personne jusqu'au lieu demandé | M |
| EF2.3 | Adapter sa vitesse et vérifier que la personne suit ; s'arrêter et l'attendre s'il la perd | S |
| EF2.4 | Annoncer l'arrivée, puis retourner à son poste | M |
| EF2.5 | Indiquer le chemin sans accompagner (sur l'écran ou à l'oral) | C |

### EF3 — Reconnaissance des personnes
| ID | Exigence | Priorité |
|----|----------|----------|
| EF3.1 | Détecter les personnes à proximité (caméra) | M |
| EF3.2 | Identifier une personne enregistrée dans la base | M |
| EF3.3 | Traiter un inconnu en mode « visiteur » sans rien enregistrer | M |
| EF3.4 | Enregistrer une nouvelle personne (avec son consentement explicite) | S |
| EF3.5 | Personnaliser l'interaction (nom, préférences, informations utiles) | S |

### EF4 — Interaction en langage naturel (LLM)
| ID | Exigence | Priorité |
|----|----------|----------|
| EF4.1 | Engager la conversation quand une personne se présente devant le robot | M |
| EF4.2 | Reconnaître la parole (STT) en français | M |
| EF4.3 | Générer les réponses avec un LLM, contextualisé sur l'école | M |
| EF4.4 | Synthétiser la voix (TTS) et afficher le texte et les infos à l'écran | M |
| EF4.5 | Transformer une demande en action du robot (ex. « emmène-moi en B204 » → navigation), en limitant le LLM à des actions autorisées (*tool calling*) | M |
| EF4.6 | Répondre à partir d'une base de connaissances de l'école (plans, horaires, services) | S |
| EF4.7 | Interaction possible sans la voix, par l'écran tactile | S |
| EF4.8 | Gérer plusieurs langues (anglais) | C |

### EF5 — Supervision et administration
| ID | Exigence | Priorité |
|----|----------|----------|
| EF5.1 | Afficher l'état du robot (batterie, position, mission, erreurs) | S |
| EF5.2 | Permettre à un administrateur de gérer les lieux et les personnes | S |
| EF5.3 | Journaliser les missions et les erreurs, sans données personnelles inutiles | S |

## 4. Exigences non fonctionnelles
| ID | Catégorie | Exigence (valeurs proposées, *à valider*) | Priorité |
|----|-----------|--------------------------------------------|----------|
| ENF1 | Sécurité | Stabilité garantie (pas de basculement au freinage d'urgence ni en virage) ; vitesse limitée (≤ 0,5 m/s, et moins près des personnes ; ≤ 0,22 m/s de toute façon sur le Burger) ; arrêt d'urgence physique accessible ; arrêt immédiat en cas d'obstacle proche | M |
| ENF2 | Sécurité | Ne jamais approcher les escaliers ni les zones interdites (zones exclues de la carte) | M |
| ENF3 | Données personnelles | Respect du RGPD : données biométriques (art. 9) traitées **avec consentement explicite**, de préférence **en local**, avec durée de conservation définie, droit d'effacement et information des personnes | M |
| ENF4 | Performance | Latence perçue de réponse vocale < 3 s ; reconnaissance d'une personne en < 1 s | S |
| ENF5 | Autonomie | ≥ 3 h de fonctionnement continu *(selon la batterie de la V1)* | S |
| ENF6 | Fiabilité | Fonctionnement dégradé sans réseau (navigation et sécurité restent locales) | S |
| ENF7 | Maintenabilité | Code versionné, documenté, architecture modulaire (ROS 2 *à confirmer*), lancement en une commande | M |
| ENF8 | Ergonomie | Interaction compréhensible par un visiteur sans formation ; textes lisibles à l'écran | S |

## 5. Contraintes
- **Matériel** : réutiliser le matériel de la V1 (ajouts possibles selon le budget, *à confirmer*)
- **Plateforme** : le TurtleBot3 Burger plafonne à **0,22 m/s** (un piéton marche à ~1,2 m/s) Cela limite fortement l'accompagnement (EF2). Avec ~1,20 m de structure sur une petite base, le **centre de gravité est haut** : accélérations et freinages devront être limités pour éviter le basculement. Une ADR tranchera entre garder la base et en changer.
- **Architecture logicielle** : la V1 n'utilise pas ROS. Le choix entre garder la pile maison et migrer vers ROS 2 + Nav2 fera l'objet d'une ADR.
- **Calcul embarqué** : la puissance de la carte NVIDIA limite la taille des modèles exécutés en local (LLM, vision)
- **Choix du LLM** : en local (confidentialité, pas de dépendance au réseau, mais modèle plus petit) ou en API cloud (meilleure qualité, mais réseau, coût et données envoyées à l'extérieur). Le choix sera fait dans une ADR.
- **Durée** : celle du stage *(dates de fin à préciser)*
- **Budget** : *à préciser*

## 6. Livrables
1. Audit de la V1 (`docs/audit-v1.md`)
2. Cahier des charges validé (ce document, v1.0)
3. Code source documenté (dépôt GitHub) + procédure d'installation et de lancement
4. Décisions techniques (`docs/decisions/`)
5. Démonstration : accompagnement d'une personne reconnue vers une salle après un dialogue
6. Rapport de stage et soutenance

## 7. Planning prévisionnel (*à ajuster après l'audit*)
| Jalon | Contenu | Exigences couvertes |
|-------|---------|---------------------|
| J0 — Cadrage | Audit V1, cahier des charges validé | — |
| J1 — Navigation | Carte de l'école, navigation autonome sûre | EF1, ENF1-2 |
| J2 — Accompagnement | Base des lieux, guidage d'une personne | EF2 |
| J3 — Interaction | Chaîne voix STT → LLM → TTS + écran, actions | EF4 |
| J4 — Reconnaissance | Détection et identification, consentement, base des personnes | EF3, ENF3 |
| J5 — Intégration | Scénario complet, supervision, tests en conditions réelles | EF5, toutes |

## 8. Questions ouvertes
- [x] Code et documentation de la V1 : récupérés le 2026-12-02 → [audit](../audit-v1.md)
- [ ] Historique git de la V1 et contact du stagiaire précédent ?
- [ ] Modèles exacts restants : Jetson (+ JetPack), caméra, écran, micro et enceintes, batterie. Connus : LDS-02, Dynamixel XL430, OpenCR 1.0, Burger
- [x] Base Burger conservée, améliorable par impression 3D → [ADR 0002](../decisions/0002-base-mobile.md) (2026-12-03)
- [ ] Dimensions et masse de la structure ; hauteur de l'écran, de la caméra et du LiDAR
- [x] Stack logicielle : Python maison, sans ROS. Rôle de la Raspberry Pi : aucun dans le code → vérifier sur le robot
- [ ] Bâtiment : étages, ascenseurs, zones autorisées
- [ ] Réseau : pas de réseau dédié au robot pour l'instant → **liste de composants à fournir au tuteur** (2026-12-03)
- [x] Données personnelles : *« tant que les données restent en local, pas de problème »* (tuteur, 2026-12-03). Qui est enregistré dans la base : à préciser
- [x] LLM : cloud (Anthropic), clé d'API fournie → [ADR 0003](../decisions/0003-llm-local-ou-cloud.md). ⚠️ Envoi des transcriptions à confirmer
- [ ] Budget pour du matériel supplémentaire (micro, arrêt d'urgence, station de recharge)
- [ ] Dates du stage, rythme des points avec le tuteur

## Historique
| Version | Date | Auteur | Modifications |
|---------|------|--------|---------------|
| 0.1 | 2026-12-01 | Matéo Repullès | Premier brouillon, avant l'audit de la V1 |
| 0.2 | 2026-12-02 | Matéo Repullès | Intégration de l'audit de la V1 (existant, contraintes plateforme et architecture) |
