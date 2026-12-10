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
└── README.md
```

L'arborescence du code (firmware, logiciel embarqué, simulation…) sera définie une fois la stack choisie.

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
Matéo Repulles — stagiaire ingénieur (Efrei Paris)
