# Planning du stage

> **Version 0.1 du 2026-12-02 (proposition)**, à valider avec le tuteur.
> Période : du **mardi 2026-12-01 au vendredi 2027-04-30**, soit **22 semaines, 106 jours ouvrés, ~530 h**.
> Jours fériés retirés : 25/12, 01/01, 29/03 (lundi de Pâques). Fermeture pendant les fêtes : *inconnue*. Les semaines S04-S05 servent de tampon.

## 1. Rythme de travail

**Horaires minimum :** du lundi au vendredi, de 9h00 à 12h30 et de 13h30 à 15h00, soit 5 h par jour.

| Créneau | Usage |
|---------|-------|
| 9h00 – 9h15 | Revue de la veille (journal), objectif du jour |
| 9h15 – 12h30 | **Bloc de travail profond** : développement, essais sur le robot (3 h 15) |
| 13h30 – 14h40 | Tests, intégration, documentation technique (ADR, docs) |
| 14h40 – 15h00 | Commit et push, `note-stage` (réunions, essais, mesures), préparation du lendemain. **Le journal se génère automatiquement à 15h.** |

| Rituel hebdo | Quand | Contenu |
|--------------|-------|---------|
| Planification | Lundi 9h | Choisir les issues GitHub de la semaine dans le jalon en cours |
| Point tuteur | *créneau à fixer* (proposition : vendredi) | Démo, blocages, validations |
| Synthèse | Vendredi 15h (auto) | `hebdo/YYYY-Www.md` dans le vault → matière pour le rapport |

## 2. Vue d'ensemble

```mermaid
gantt
    title Stage UGM — robot mobile d'assistance
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    excludes weekends

    section Cadrage
    P0 Cadrage et prise en main        :p0, 2026-12-01, 2026-12-18
    Tampon fêtes (fermeture ?)         :crit, tp, 2026-12-21, 2027-01-01
    section Développement
    P1 Socle et navigation             :p1, 2027-01-04, 2027-01-29
    P2 Accompagnement vers une salle   :p2, 2027-02-01, 2027-02-12
    P3 Interaction LLM                 :p3, 2027-02-15, 2027-03-05
    P4 Reconnaissance des personnes    :p4, 2027-03-08, 2027-03-26
    P5 Intégration et tests réels      :p5, 2027-03-29, 2027-04-09
    section Fin de stage
    P6 Rapport, passation, soutenance  :p6, 2027-04-12, 2027-04-30
    section Jalons
    M0 CDC v1.0 + ADR                  :milestone, m0, 2026-12-18, 0d
    M1 Navigation autonome             :milestone, m1, 2027-01-29, 0d
    M2 Accompagnement                  :milestone, m2, 2027-02-12, 0d
    M3 Dialogue LLM                    :milestone, m3, 2027-03-05, 0d
    M4 Reconnaissance                  :milestone, m4, 2027-03-26, 0d
    M5 Démo finale                     :milestone, m5, 2027-04-09, 0d
```

| Phase | Semaines | Dates | Jours | Jalon de fin |
|-------|----------|-------|-------|--------------|
| P0 Cadrage et prise en main | S01–S03 | 01/12 → 18/12 | 14 | **M0** CDC v1.0 validé + ADR 0001-0003 |
| Tampon fêtes | S04–S05 | 21/12 → 01/01 | 8 max | — |
| P1 Socle et navigation | S06–S09 | 04/01 → 29/01 | 20 | **M1** navigation autonome |
| P2 Accompagnement | S10–S11 | 01/02 → 12/02 | 10 | **M2** guidage vers une salle |
| P3 Interaction LLM | S12–S14 | 15/02 → 05/03 | 15 | **M3** dialogue vocal → action |
| P4 Reconnaissance | S15–S17 | 08/03 → 26/03 | 15 | **M4** identification des personnes |
| P5 Intégration et tests | S18–S19 | 29/03 → 09/04 | 9 | **M5** démo finale |
| P6 Rapport et soutenance | S20–S22 | 12/04 → 30/04 | 15 | Rapport rendu, passation |

L'ordre suit les dépendances : il faut savoir naviguer pour accompagner, l'accompagnement donne au LLM une action utile à déclencher, et la reconnaissance vient enrichir l'interaction. Chaque jalon produit une **démo**.

## 3. Détail par phase

### P0 — Cadrage et prise en main (S01–S03, jusqu'au 18/12)
- [x] Journal de stage automatique, repo GitHub, objectifs + CDC v0.1
- [x] Audit de la V1 sur dossier (code, doc) → CDC v0.2
- [ ] **S02** Lancer la V1 sur le robot : modèle de Jetson, JetPack, ce qui marche réellement (§7 de l'audit)
- [ ] **S02** Mesures : emprise au sol, masse, hauteurs des capteurs ; test de stabilité au freinage
- [ ] **S02** Contacter le DPO de l'école pour la reconnaissance faciale (RGPD). Le délai de réponse peut être long, d'où le démarrage dès maintenant.
- [ ] **S02-S03** ADR 0001 (ROS 2 + Nav2 ou pile maison), 0002 (base mobile), 0003 (LLM local ou cloud) : petits essais et benchmarks sur la Jetson
- [ ] **S03** Valider le CDC v1.0 avec le tuteur ; créer les jalons et issues GitHub de P1
- [ ] **S03** Environnement de dev reproductible (simulation sur PC + déploiement sur la Jetson)

### Tampon fêtes (S04–S05)
- Si l'école est ouverte : tâches qui ne demandent pas le robot (simulation, choix et tests des briques STT/TTS/LLM sur PC, lectures, rattrapage du retard de P0).
- Si elle est fermée : rien n'est prévu, le planning tient sans ces semaines.

### P1 — Socle et navigation (S06–S09)
- Socle logiciel selon l'ADR 0001 (bring-up des drivers, OpenCR, LiDAR, caméra)
- Sécurité d'abord : vitesse et accélérations limitées (stabilité), arrêt d'urgence, garde anti-collision avec l'emprise réelle
- Cartographie d'une zone de l'école (un couloir et quelques salles), localisation, navigation d'un point à un autre
- Zones interdites (escaliers)
- **M1 :** le robot rejoint seul une salle de la zone cartographiée, sans collision, dans ≥ 90 % des essais

### P2 — Accompagnement (S10–S11)
- Base des lieux (salles → positions sur la carte), choix de la destination à l'écran
- Guidage : vitesse adaptée, vérification que la personne suit (réutiliser le suivi de personne de la V1), attente si elle s'arrête, retour au poste
- **M2 :** une personne choisit une salle à l'écran et le robot l'y conduit

### P3 — Interaction LLM (S12–S14)
- Chaîne voix en français : STT → LLM → TTS, avec affichage à l'écran
- Le LLM ne peut déclencher que des actions autorisées (*tool calling*) : accompagner, renseigner, arrêter
- Base de connaissances de l'école (salles, services, horaires)
- **M3 :** « Emmène-moi en salle B204 » à l'oral déclenche l'accompagnement ; réponse en moins de 3 s

### P4 — Reconnaissance des personnes (S15–S17)
- *Prérequis : feu vert RGPD obtenu en P0-P1*
- Identification par visage (embeddings), base des personnes, enrôlement avec consentement, mode visiteur pour les inconnus
- Personnalisation du dialogue (prénom, informations utiles)
- **M4 :** reconnaissance ≥ 95 % des personnes enregistrées, aucun faux « connu »

### P5 — Intégration et tests réels (S18–S19)
- Scénario complet : accueil → reconnaissance → dialogue → accompagnement → retour
- Supervision (batterie, état, journaux), retour à la base
- Campagne de tests dans l'école, correction des défauts
- **M5 :** démo finale du scénario complet

### P6 — Rapport, passation, soutenance (S20–S22)
- Rapport de stage, à partir des journaux et synthèses hebdo du vault
- Documentation de passation : installation, utilisation, architecture, limites
- Préparation de la soutenance (slides, vidéo de démo)
- Les après-midis de S20 restent libres pour corriger les défauts de dernière minute

## 4. Risques et parades

| Risque | Impact | Parade |
|--------|--------|--------|
| Jetson trop faible pour un LLM ou la reconnaissance en local | P3, P4 | ADR 0003 tranchée tôt (P0) ; repli sur une API cloud ou des modèles plus petits |
| Stabilité ou vitesse du Burger insuffisantes | P1, P2 | Mesures en S02 ; si on change de base, développer sur le Burger en attendant (ADR 0002) |
| Pas de feu vert RGPD pour la reconnaissance faciale | P4 | Démarche lancée en S02 ; repli : reconnaissance par badge ou QR code, ou démo sur des volontaires consentants |
| Déploiement sur la Jetson laborieux (cf. V1) | Toutes | Environnement reproductible dès P0 ; tests en simulation |
| Migration vers ROS 2 plus longue que prévu | P1 | Garder la V1 fonctionnelle comme solution de repli ; migration par briques |
| Retard cumulé | Fin de stage | Tampon S04-S05 ; P4 et P5 peuvent être réduits (fonctions « S/C » du CDC) sans toucher au cœur (navigation, accompagnement, dialogue) |

## Historique
| Version | Date | Modifications |
|---------|------|---------------|
| 0.1 | 2026-12-02 | Première proposition |
