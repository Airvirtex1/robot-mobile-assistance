# Planning du stage

> **Version 0.3 du 2026-12-02 (planning resserré, calendrier indonésien)**, à valider avec le tuteur.
> Stage à l'**UGM (Yogyakarta, Indonésie)**, du **mardi 2026-12-01 au vendredi 2027-04-30** (96 jours ouvrés, ~480 h disponibles). Horaires en **heure locale WIB (UTC+7)**.
> **Cible de fin du projet et du rapport : vendredi 19 mars 2027**, soit 68 jours ouvrés (~340 h).
> Ensuite : marge de sécurité jusqu'au 9 avril, puis temps libéré pour d'autres projets.

### Jours non travaillés (SKB 3 Menteri)
| Date | Motif |
|------|-------|
| jeu 24/12, ven 25/12 | Cuti bersama + Noël |
| ven 01/01 | Nouvel An |
| mar 05/01 | Isra Mi'raj |
| ven 05/02 | Cuti bersama Imlek (Nouvel An chinois le sam 06/02) |
| lun 08/03 | Nyepi (*date à confirmer*) |
| mar 09/03 → lun 15/03 | **Lebaran** : Idulfitri (10-11/03) + cuti bersama (09, 12, 15/03) |
| jeu 25/03, ven 26/03 | Cuti bersama (*à confirmer*) + Vendredi saint |

> **Hypothèses retenues (2026-12-02), faute d'information :** aucun congé personnel ni fermeture propre à l'UGM ; **horaires normaux pendant le Ramadan** (~08/02 → 09/03). À réviser si de nouvelles informations arrivent.
> Les créneaux quotidiens sont dans l'agenda Google « Travail » (9h-12h30, 13h30-14h40, 14h40-15h commit + note-stage), jours ci-dessus exclus.

## 1. Estimation de charge

Charge estimée en version optimisée : on réutilise la V1, on n'implémente que les exigences indispensables (« M ») du CDC, et le LLM passe par une API si l'ADR 0003 le permet.

| Phase | Basse | Probable | Haute | **Budget planifié** | Marge incluse |
|-------|-------|----------|-------|---------------------|---------------|
| P0 Cadrage et prise en main | 25 h | 35 h | 45 h | **45 h** (9 j) | +10 h |
| P1 Socle et navigation | 35 h | 60 h | 100 h | **70 h** (14 j) | +10 h |
| P2 Accompagnement | 15 h | 30 h | 40 h | **40 h** (8 j) | +10 h |
| P3 Interaction LLM | 25 h | 45 h | 60 h | **50 h** (10 j) | +5 h |
| P4 Reconnaissance | 20 h | 35 h | 50 h | **40 h** (8 j) | +5 h |
| P5 Intégration et tests | 30 h | 45 h | 60 h | **45 h** (9 j) | — |
| P6 Rapport et passation | 35 h | 50 h | 60 h | **50 h** (10 j) | — |
| **Total** | **~220 h** | **~300 h** | **~415 h** | **340 h** (68 j) | **+40 h** |

**Si on dépasse :** la marge de fin (22/03 → 09/04, 13 j, 65 h) absorbe le scénario pessimiste. Au-delà, on coupe dans les fonctions « S/C » du CDC, jamais dans le cœur : navigation, accompagnement, dialogue.
**Point de recalage :** fin de P0 (11/12), après les tests de la V1 sur le robot. C'est là que l'écart entre l'estimation basse et la haute se resserre.

## 2. Rythme de travail

**Horaires minimum (WIB) :** du lundi au vendredi, de 9h00 à 12h30 et de 13h30 à 15h00, soit 5 h par jour.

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
    excludes weekends, 2026-12-24, 2026-12-25, 2027-01-01, 2027-01-05, 2027-02-05, 2027-03-08, 2027-03-09, 2027-03-10, 2027-03-11, 2027-03-12, 2027-03-15, 2027-03-25, 2027-03-26

    section Cadrage
    P0 Cadrage et prise en main        :p0, 2026-12-01, 2026-12-11
    section Développement
    P1 Socle et navigation             :p1, 2026-12-14, 2027-01-06
    P2 Accompagnement                  :p2, 2027-01-07, 2027-01-18
    P3 Interaction LLM                 :p3, 2027-01-19, 2027-02-01
    P4 Reconnaissance des personnes    :p4, 2027-02-02, 2027-02-12
    P5 Intégration et tests réels      :p5, 2027-02-15, 2027-02-25
    section Fin
    P6 Rapport et passation            :p6, 2027-02-26, 2027-03-19
    Lebaran (congés)                   :crit, lb, 2027-03-08, 2027-03-15
    Marge de sécurité                  :done, mg, 2027-03-22, 2027-04-09
    Temps libéré (autres projets)      :done, tl, 2027-04-12, 2027-04-30
    section Jalons
    M0 Décisions + CDC v1.0            :milestone, m0, 2026-12-11, 0d
    M1 Navigation autonome             :milestone, m1, 2027-01-06, 0d
    M2 Accompagnement                  :milestone, m2, 2027-01-18, 0d
    M3 Dialogue LLM                    :milestone, m3, 2027-02-01, 0d
    M4 Reconnaissance                  :milestone, m4, 2027-02-12, 0d
    M5 Démo finale                     :milestone, m5, 2027-02-25, 0d
    Fin projet + rapport               :milestone, fin, 2027-03-19, 0d
```

| Phase | Dates | Jours | Jalon de fin |
|-------|-------|-------|--------------|
| P0 Cadrage et prise en main | mar 01/12 → ven 11/12 | 9 | **M0** ADR 0001-0003 + CDC v1.0 soumis au tuteur |
| P1 Socle et navigation | lun 14/12 → mer 06/01 | 14 | **M1** navigation autonome |
| P2 Accompagnement | jeu 07/01 → lun 18/01 | 8 | **M2** guidage vers une salle |
| P3 Interaction LLM | mar 19/01 → lun 01/02 | 10 | **M3** dialogue vocal → action |
| P4 Reconnaissance | mar 02/02 → ven 12/02 | 8 | **M4** identification des personnes |
| P5 Intégration et tests | lun 15/02 → jeu 25/02 | 9 | **M5** démo finale |
| P6 Rapport et passation | ven 26/02 → ven 19/03 (Lebaran déduit) | 10 | **Projet et rapport terminés** |
| Marge | lun 22/03 → ven 09/04 | 13 | Utilisée seulement en cas de retard |
| Temps libéré | lun 12/04 → ven 30/04 | 15 | Autres projets (à convenir avec le tuteur) + soutenance |

> Choix : les **démos et les tests réels (P5) passent avant Lebaran**. La période creuse de la mi-mars tombe donc sur le rapport, qui ne demande pas le robot.

## 4. Détail par phase

### P0 — Cadrage et prise en main (→ ven 11/12)
- [x] Journal de stage automatique, repo GitHub, objectifs + CDC v0.1
- [x] Audit de la V1 sur dossier → CDC v0.2 ; planning
- [ ] Lancer la V1 sur le robot : modèle de Jetson, JetPack, ce qui marche réellement (§7 de l'audit)
- [ ] Mesures : emprise au sol, masse, hauteurs ; test de stabilité au freinage
- [ ] **Contacter le DPO de l'école** pour la reconnaissance faciale (RGPD *et* loi indonésienne sur les données personnelles, UU PDP n° 27/2022), le délai de réponse pouvant être long
- [ ] ADR 0001 (garder la pile V1 ou migrer vers ROS 2), 0002 (base mobile), 0003 (LLM local ou cloud)
- [ ] CDC v1.0 soumis au tuteur ; jalons et issues GitHub créés
- [ ] **Recalage de l'estimation** avec les mesures réelles

### P1 — Socle et navigation (14/12 → 06/01)
- Socle selon l'ADR 0001 : **migration vers ROS 2 Humble + Nav2** (décidée le 2026-12-03, +40 à 60 h à intégrer au recalage #12) : installation sur la Jetson (SSD), bringup TurtleBot3, `slam_toolbox`, Nav2.
- Sécurité : vitesse et accélérations limitées (stabilité), emprise réelle dans la garde anti-collision, arrêt d'urgence
- Cartographie d'une zone de l'école (un couloir et quelques salles), localisation, navigation, zones interdites
- **M1 :** le robot rejoint seul une salle de la zone, sans collision, dans ≥ 90 % des essais

### P2 — Accompagnement (07/01 → 18/01)
- Base des salles, à partir des « lieux nommés » de la V1 ; choix de la destination à l'écran
- Guidage : vitesse adaptée, vérification que la personne suit (suivi de personne de la V1), attente, retour au poste
- **M2 :** une personne choisit une salle à l'écran et le robot l'y conduit

### P3 — Interaction LLM (19/01 → 01/02)
- Chaîne voix en français : STT → LLM → TTS, plus l'écran
- Le LLM ne peut déclencher que des actions autorisées (*tool calling*) : accompagner, renseigner, arrêter
- Base de connaissances minimale de l'école (salles, services)
- **M3 :** « Emmène-moi en salle B204 » à l'oral déclenche l'accompagnement ; réponse en moins de 3 s

### P4 — Reconnaissance des personnes (02/02 → 12/02)
- *Prérequis : feu vert RGPD.* Sans feu vert, on bascule sur le repli : badge ou QR code, ou volontaires consentants.
- Identification par visage (embeddings, à partir de la détection de visages de la V1), base des personnes, enrôlement avec consentement, mode visiteur
- **M4 :** reconnaissance ≥ 95 % des personnes enregistrées, aucun faux « connu »

### P5 — Intégration et tests réels (15/02 → 25/02)
- Scénario complet : accueil → reconnaissance → dialogue → accompagnement → retour
- Supervision minimale (batterie, état), campagne de tests dans l'école, corrections
- **M5 :** démo finale du scénario complet (vidéo pour la soutenance)

### P6 — Rapport et passation (26/02 → 19/03, hors Lebaran)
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
| Pas de feu vert RGPD / UU PDP | P4 | Démarche lancée en P0 ; repli par badge ou QR code |
| Déploiement sur la Jetson laborieux (cf. V1) | Toutes | Environnement reproductible dès P0 ; tests en simulation |
| Retard cumulé | Fin de projet | Marge du 22/03 au 09/04 ; réduction aux exigences « M » |

## Historique
| Version | Date | Modifications |
|---------|------|---------------|
| 0.1 | 2026-12-02 | Première proposition, étalée sur les 22 semaines |
| 0.2 | 2026-12-02 | Planning resserré : estimation de charge (~300 h probables), cible au 19/03, marge jusqu'au 09/04, temps libéré ensuite |
| 0.3 | 2026-12-02 | Calendrier indonésien (stage à Yogyakarta, horaires WIB) : jours fériés et cuti bersama SKB 2027, Lebaran, plus de tampon fêtes ; P1 ramenée à 14 j |
