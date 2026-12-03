# 0002 — Base mobile : garder la base TurtleBot3 Burger ?

- **Date** : 2026-12-03
- **Statut** : **acceptée** avec le tuteur le 2026-12-03 : **on garde la base Burger**, améliorable avec le matériel du labo (imprimante 3D)
- **Issue** : #9

## Contexte

La V1 repose sur une base **TurtleBot3 Burger** (OpenCR 1.0, 2 Dynamixel XL430, LiDAR LDS-02) surmontée d'une structure d'environ **1,20 m** (écran, caméra). Points relevés dans l'audit (`docs/audit-v1.md`) :
- vitesse maximale **0,22 m/s**, lente pour accompagner une personne dans un couloir ;
- **centre de gravité haut** sur un empattement réduit : risque de basculement au freinage ou en virage ;
- la base fonctionne (moteurs et batterie réparés le 2026-12-03, conduite OK) et dispose de paquets ROS 2 officiels (ADR 0001).

## Options envisagées

1. **Garder la Burger** — ✅ disponible, fonctionnelle, intégrée à ROS 2 ; ❌ lente, stabilité à valider.
2. **Passer à une base plus grande** (Waffle Pi, base du commerce ou sur mesure) — ✅ plus stable et plus rapide ; ❌ budget, délai d'approvisionnement, intégration à refaire.

## Décision

**Option 1 : garder la base Burger**, décidée avec le tuteur. Le labo donne accès à une **imprimante 3D** pour l'améliorer.

## Conséquences

- **Stabilité** : mesurer la structure (dimensions, masse, hauteur du centre de gravité) et tester le freinage (#5). Pistes d'amélioration imprimables : élargir l'empattement (roulettes ou patins stabilisateurs), abaisser la masse (lest bas, batterie au plus près du sol), alléger le haut de la structure.
- **Navigation** : vitesse et accélérations bridées dans Nav2 ; emprise au sol réelle (structure comprise) dans les *costmaps* et dans le modèle URDF.
- **Accompagnement** : 0,22 m/s maximum, c'est lent mais acceptable pour guider une personne qui marche doucement ; à évaluer en P2.
- **Réversible** : grâce à ROS 2, changer de base plus tard ne remplacerait que le pilote et l'URDF.
