# Objectifs du projet

> Version 0.1 du 2026-12-01 : premier cadrage, rédigé avant d'avoir accès au code et à la documentation de la V1.
> Les éléments *à confirmer* seront validés avec le tuteur.

## Contexte
L'UGM dispose d'un robot mobile **V1** déjà construit, avec une structure logicielle établie. Il embarque une carte de calcul NVIDIA, une carte OpenCR, une Raspberry Pi, des moteurs, un LiDAR, une caméra, un écran et des enceintes.
Mon stage consiste à reprendre ce robot pour en faire un **robot d'assistance pour l'école**.

## Objectif général
> Disposer d'un robot autonome qui circule dans l'école et assiste les personnes qu'il rencontre : il les reconnaît, dialogue avec elles en langage naturel et les accompagne jusqu'à un lieu précis.

## Objectifs spécifiques

| # | Objectif | Indicateur de réussite (proposé, *à valider*) |
|---|----------|------------------------------------------------|
| O1 | **Se déplacer de façon autonome et sûre** dans les espaces de l'école | Atteint un point donné de la carte dans ≥ 90 % des essais, sans collision |
| O2 | **Accompagner une personne vers une salle** demandée | Guide jusqu'à la bonne salle en s'adaptant au rythme de la personne |
| O3 | **Reconnaître les personnes** enregistrées dans une base de données | Identification correcte ≥ 95 % des personnes enregistrées, aucun faux positif « personne connue » sur les inconnus testés |
| O4 | **Interagir en langage naturel** grâce à un LLM (voix et écran) | Comprend une demande orale et répond en moins de 3 s (latence perçue) |
| O5 | **Fonctionner en autonomie** sur la durée d'une demi-journée | Retour à la base / recharge, supervision de l'état du robot |

## Hors périmètre (proposé, *à valider*)
- Manipulation d'objets (le robot n'a pas de bras)
- Usage en extérieur
- Changement d'étage autonome par ascenseur *(à confirmer : bâtiment sur plusieurs étages ?)*

## Démarche
1. **Audit de la V1** : matériel, logiciel, état de fonctionnement
2. Rédaction et validation du [cahier des charges](cahier-des-charges.md)
3. Développement par incréments : navigation → accompagnement → interaction LLM → reconnaissance des personnes
4. Intégration, tests en conditions réelles, documentation
