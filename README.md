# MarketPulse — Équipe G07 (LMB)

Projet final ESILV : comparaison de **TotalEnergies (`TTE.PA`)** et **Air Liquide (`AI.PA`)** face au **CAC 40 (`^FCHI`)** sur un an, en fréquence quotidienne.

> Statut : projet finalisé et vérifié sur environnement propre (jalon M3 / P13).

## Documentation
- [Cahier des charges (`docs/PROJECT_SCOPE.md`)](docs/PROJECT_SCOPE.md)
- [Contrat de données (`docs/DATA_CONTRACT.md`)](docs/DATA_CONTRACT.md)
- [Spécification Dash (`docs/DASH_SPEC.md`)](docs/DASH_SPEC.md)
- [Backlog GitHub Issues](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues)

## Équipe
- **Baptiste Jouve** — données, jeux d'essai, intégration et vérification sur clone propre
- **Maxandre Guillin** — dépôt, Issues, cadrage, calculs financiers, tests et CI
- **Louis Hohwald** — interface Dash, environnement Linux et documentation de reproduction

## Architecture du dépôt
- `src/data/` : ingestion Yahoo Finance, validation et normalisation
- `src/analytics/` : filtrage par période, dates communes, Base 100 et KPIs
- `src/pipeline.py` : orchestration unifiée (`build_comparison`)
- `src/app/` : application web Dash (UI, callbacks, repli automatique hors ligne)
- `tests/` : 40 tests unitaires et d'intégration hors ligne (`pytest`)

## Installation et reproduction (clone vierge)
```bash
git clone https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB.git
cd PROJET_GIT_PYTHON_LMB && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && ./scripts/test.sh
```

## Lancement de l'application Dash
- **Mode hors ligne (défaut) :** `MARKETPULSE_LIVE=0 python -m src.app.main`
- **Mode Yahoo Finance LIVE :** `MARKETPULSE_LIVE=1 python -m src.app.main`
- **URL locale :** `http://127.0.0.1:8050/`

## Vérification finale (P13)
- `ruff check .`, `ruff format --check .` et `pytest -q` (40 tests verts) validés sur clone vierge.
- Application Dash vérifiée sous Linux (Codespaces) et Windows (`HTTP 200` sur `/`).

## Limites connues et comportement en cas de panne

- **Dépendance réseau en mode LIVE (`MARKETPULSE_LIVE=1`)** : si Yahoo Finance est inaccessible ou renvoie des données incomplètes, l'application affiche un message d'erreur explicite dans l'interface sans planter. Le mode hors ligne (`MARKETPULSE_LIVE=0`) reste disponible à tout moment.
- **Lancement de `pytest` sous Windows** : selon la stratégie de contrôle d'application Windows, `pytest.exe` peut être bloqué dans `.venv`. Utiliser `python -m pytest -q` à la place.
- **Script `scripts/run.sh`** : non retenu dans la version finale (ou remplacé par les commandes de lancement directes documentées ci-dessus pour assurer la compatibilité Linux/macOS/WSL et Windows).
