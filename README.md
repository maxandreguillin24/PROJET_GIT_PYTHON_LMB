# MarketPulse — Équipe G07 (LMB)

Projet final ESILV : comparaison de **TotalEnergies (`TTE.PA`)** et **Air Liquide (`AI.PA`)** face au **CAC 40 (`^FCHI`)** sur un an, en fréquence quotidienne.

> Statut : finalisation documentaire et reproductibilité (P12 / jalon M3).

## Documentation
- [Cahier des charges initial (`docs/PROJECT_SCOPE.md`)](docs/PROJECT_SCOPE.md)
- [Backlog GitHub Issues](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues)

## Équipe
- **Baptiste Jouve** — données, jeux d'essai, intégration et vérification sur clone propre
- **Maxandre Guillin** — dépôt, Issues, cadrage, calculs financiers, tests et CI
- **Louis Hohwald** — interface Dash, environnement Linux et documentation de reproduction

## Architecture du dépôt

```text
PROJET_GIT_PYTHON_LMB/
├── src/
│   ├── data/          # Ingestion (Yahoo Finance), validation et normalisation
│   ├── analytics/     # Filtrage par période, alignement sur dates communes, Base 100 & KPIs
│   ├── pipeline.py    # Orchestration unifiée (build_comparison)
│   └── app/           # Application web Dash (UI, callbacks, repli automatique hors ligne)
├── tests/             # Suite de tests unitaires hors ligne (pytest)
├── scripts/           # Scripts utilitaires (ex. test.sh)
├── docs/              # Documentation complémentaire
├── requirements.txt   # Dépendances Python du projet
└── README.md