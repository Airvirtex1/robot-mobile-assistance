# Planning du stage

> **Version 0.2 du 2026-12-02 (planning resserré)**, à valider avec le tuteur.
> Stage : du **mardi 2026-12-01 au vendredi 2027-04-30** (22 semaines, 106 jours ouvrés, ~530 h disponibles).
> **Cible de fin du projet et du rapport : vendredi 19 mars 2027**, soit 69 jours ouvrés (~345 h).
> Ensuite : marge de sécurité jusqu'au 9 avril, puis temps libéré pour d'autres projets.
> Jours fériés retirés : 25/12, 01/01, 29/03. Fermeture pendant les fêtes : *inconnue*. Le planning **ne compte pas** les semaines du 21/12 au 01/01.

## 1. Estimation de charge

Charge estimée en version optimisée : on réutilise la V1, on n'implémente que les exigences indispensables (« M ») du CDC, et le LLM passe par une API si l'ADR 0003 le permet.

| Phase | Basse | Probable | Haute | **Budget planifié** | Marge incluse |
|-------|-------|----------|-------|---------------------|---------------|
| P0 Cadrage et prise en main | 25 h | 35 h | 45 h | **45 h** (9 j) | +10 h |
| P1 Socle et navigation | 35 h | 60 h | 100 h | **75 h** (15 j) | +15 h |
| P2 Accompagnement | 15 h | 30 h | 40 h | **40 h** (8 j) | +10 h |
| P3 Interaction LLM | 25 h | 45 h | 60 h | **50 h** (10 j) | +5 h |
| P4 Reconnaissance | 20 h | 35 h | 50 h | **40 h** (8 j) | +5 h |
| P5 Intégration et tests | 30 h | 45 h | 60 h | **45 h** (9 j) | — |
| P6 Rapport et passation | 35 h | 50 h | 60 h | **50 h** (10 j) | — |
| **Total** | **~220 h** | **~300 h** | **~415 h** | **345 h** (69 j) | **+45 h** |

**Si on dépasse :** la marge de fin (22/03 → 09/04, 70 h) absorbe le scénario pessimiste. Au-delà, on coupe dans les fonctions « S/C » du CDC, jamais dans le cœur : navigation, accompagnement, dialogue.
**Si l'école est ouverte pendant les fêtes :** 8 jours de plus. Ils servent à avancer sans le robot (cf. §4) et peuvent avancer la fin d'environ 1 à 2 semaines.
**Point de recalage :** fin de P0 (11/12), après les tests de la V1 sur le robot. C'est là que l'écart entre l'estimation basse et la haute se resserre.

## 2. Rythme de travail

**Horaires minimum :** du lundi au vendredi, de 9h00 à 12h30 et de 13h30 à 15h00, soit 5 h par jour.

| Créneau | Usage |
|---------|-------|
| 9h00 – 9h15 | Revue de la veille (journal), objectif du jour |
| 9h15 – 12h30 | **Bloc de travail profond** : développement, essais sur le robot |
| 13h30 – 14h40 | Tests, intégration, documentation (ADR, docs) |
| 14h40 – 15h00 | Commit et push, `note-stage`, préparation du lendemain. **Journal automatique à 15h.** |

| Rituel | Quand | Contenu |
|--------|-------|---------|
| Planification | Lundi 9h | Issues GitHub de la semaine dans le jalon en cours |
| Point tuteur | *créneau à fixer* (proposition : vendredi) | Démo, blocages, validations |
| Synthèse | Vendredi 15h (auto) | `hebdo/YYYY-Www.md` dans le vault → matière pour le rapport |

## 3. Vue d'ensemble

```mermaid
gantt
    title Stage UGM — planning resserré (cible 19/03)
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    excludes weekends

    section Cadrage
    P0 Cadrage et prise en main        :p0, 2026-12-01, 2026-12-11
    section Développement
    P1 Socle et navigation (1/2)       :p1a, 2026-12-14, 2026-12-18
    Fêtes (hors planning)              :crit, f, 2026-12-21, 2027-01-01
    P1 Socle et navigation (2/2)       :p1b, 2027-01-04, 2027-01-15
    P2 Accompagnement                  :p2, 2027-01-18, 2027-01-27
    P3 Interaction LLM                 :p3, 2027-01-28, 2027-02-10
    P4 Reconnaissance des personnes    :p4, 2027-02-11, 2027-02-22
    P5 Intégration et tests réels      :p5, 2027-02-23, 2027-03-05
    section Fin
    P6 Rapport et passation            :p6, 2027-03-08, 2027-03-19
    Marge de sécurité                  :done, mg, 2027-03-22, 2027-04-09
    Temps libéré (autres projets)      :done, lb, 2027-04-12, 2027-04-30
    section Jalons
    M0 Décisions + CDC v1.0            :milestone, m0, 2026-12-11, 0d
    M1 Navigation autonome             :milestone, m1, 2027-01-15, 0d
    M2 Accompagnement                  :milestone, m2, 2027-01-27, 0d
    M3 Dialogue LLM                    :milestone, m3, 2027-02-10, 0d
    M4 Reconnaissance                  :milestone, m4, 2027-02-22, 0d
    M5 Démo finale                     :milestone, m5, 2027-03-05, 0d
    Fin projet + rapport               :milestone, fin, 2027-03-19, 0d
```

| Phase | Dates | Jours | Jalon de fin |
|-------|-------|-------|--------------|
| P0 Cadrage et prise en main | mar 01/12 → ven 11/12 | 9 | **M0** ADR 0001-0003 + CDC v1.0 soumis au tuteur |
| P1 Socle et navigation | lun 14/12 → ven 18/12 puis lun 04/01 → ven 15/01 | 15 | **M1** navigation autonome |
| P2 Accompagnement | lun 18/01 → mer 27/01 | 8 | **M2** guidage vers une salle |
| P3 Interaction LLM | jeu 28/01 → mer 10/02 | 10 | **M3** dialogue vocal → action |
| P4 Reconnaissance | jeu 11/02 → lun 22/02 | 8 | **M4** identification des personnes |
| P5 Intégration et tests | mar 23/02 → ven 05/03 | 9 | **M5** démo finale |
| P6 Rapport et passation | lun 08/03 → ven 19/03 | 10 | **Projet et rapport terminés** |
| Marge | lun 22/03 → ven 09/04 | 14 | Utilisée seulement en cas de retard |
| Temps libéré | lun 12/04 → ven 30/04 | 15 | Autres projets (à convenir avec le tuteur) + soutenance |

## 4. Détail par phase

### P0 — Cadrage et prise en main (→ ven 11/12)
- [x] Journal de stage automatique, repo GitHub, objectifs + CDC v0.1
- [x] Audit de la V1 sur dossier → CDC v0.2 ; planning
- [ ] Lancer la V1 sur le robot : modèle de Jetson, JetPack, ce qui marche réellement (§7 de l'audit)
- [ ] Mesures : emprise au sol, masse, hauteurs ; test de stabilité au freinage
- [ ] **Contacter le DPO de l'école** pour la reconnaissance faciale (RGPD), le délai de réponse pouvant être long
- [ ] ADR 0001 (garder la pile V1 ou migrer vers ROS 2), 0002 (base mobile), 0003 (LLM local ou cloud)
- [ ] CDC v1.0 soumis au tuteur ; jalons et issues GitHub créés
- [ ] **Recalage de l'estimation** avec les mesures réelles

### P1 — Socle et navigation (14/12 → 15/01)
- Socle selon l'ADR 0001. Hypothèse optimisée : **on garde la pile V1** et on corrige son déploiement sur la Jetson.
- Sécurité : vitesse et accélérations limitées (stabilité), emprise réelle dans la garde anti-collision, arrêt d'urgence
- Cartographie d'une zone de l'école (un couloir et quelques salles), localisation, navigation, zones interdites
- **M1 :** le robot rejoint seul une salle de la zone, sans collision, dans ≥ 90 % des essais

### P2 — Accompagnement (18/01 → 27/01)
- Base des salles, à partir des « lieux nommés » de la V1 ; choix de la destination à l'écran
- Guidage : vitesse adaptée, vérification que la personne suit (suivi de personne de la V1), attente, retour au poste
- **M2 :** une personne choisit une salle à l'écran et le robot l'y conduit

### P3 — Interaction LLM (28/01 → 10/02)
- Chaîne voix en français : STT → LLM → TTS, plus l'écran
- Le LLM ne peut déclencher que des actions autorisées (*tool calling*) : accompagner, renseigner, arrêter
- Base de connaissances minimale de l'école (salles, services)
- **M3 :** « Emmène-moi en salle B204 » à l'oral déclenche l'accompagnement ; réponse en moins de 3 s

### P4 — Reconnaissance des personnes (11/02 → 22/02)
- *Prérequis : feu vert RGPD.* Sans feu vert, on bascule sur le repli : badge ou QR code, ou volontaires consentants.
- Identification par visage (embeddings, à partir de la détection de visages de la V1), base des personnes, enrôlement avec consentement, mode visiteur
- **M4 :** reconnaissance ≥ 95 % des personnes enregistrées, aucun faux « connu »

### P5 — Intégration et tests réels (23/02 → 05/03)
- Scénario complet : accueil → reconnaissance → dialogue → accompagnement → retour
- Supervision minimale (batterie, état), campagne de tests dans l'école, corrections
- **M5 :** démo finale du scénario complet (vidéo pour la soutenance)

### P6 — Rapport et passation (08/03 → 19/03)
- Rapport de stage rédigé à partir des journaux et synthèses hebdo du vault
- Documentation de passation : installation, utilisation, architecture, limites et pistes
- La soutenance se prépare plus tard, selon la date fixée par l'école, sur le temps libéré

## 5. Ce qui permet de tenir la cible

1. **Réutiliser la V1** (navigation, lieux nommés, suivi de personne, détection de visages, simulateur) plutôt que tout réécrire. On ne migre vers ROS 2 que si la V1 ne tient pas à l'échelle de l'école.
2. **Utiliser des briques existantes** pour la voix, le LLM et la reconnaissance plutôt que des développements maison.
3. **Viser les exigences « M » du CDC.** Les « S » et « C » se font seulement s'il reste du temps.
4. **Rédiger le rapport en continu** : journal quotidien et synthèse hebdo automatiques.
5. **Une démo par jalon**, pour détecter tôt les dérives.

## 6. Risques et parades

| Risque | Impact | Parade |
|--------|--------|--------|
| Pile V1 insuffisante à l'échelle de l'école | P1 (+40 à 60 h) | Décision à la fin de P0 ; migration ciblée (navigation seule) ; utilise la marge de fin |
| Jetson trop faible pour le LLM ou la reconnaissance en local | P3, P4 | ADR 0003 dès P0 ; API cloud ou modèles plus petits |
| Stabilité de la structure de 1,20 m | P1, P2 | Mesures en P0 ; vitesses et accélérations bridées |
| Pas de feu vert RGPD | P4 | Démarche lancée en P0 ; repli par badge ou QR code |
| Déploiement sur la Jetson laborieux (cf. V1) | Toutes | Environnement reproductible dès P0 ; tests en simulation |
| Retard cumulé | Fin de projet | Marge du 22/03 au 09/04 ; réduction aux exigences « M » |

## Historique
| Version | Date | Modifications |
|---------|------|---------------|
| 0.1 | 2026-12-02 | Première proposition, étalée sur les 22 semaines |
| 0.2 | 2026-12-02 | Planning resserré : estimation de charge (~300 h probables), cible au 19/03, marge jusqu'au 09/04, temps libéré ensuite |
