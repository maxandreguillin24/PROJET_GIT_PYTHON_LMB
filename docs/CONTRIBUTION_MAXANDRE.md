# Contribution individuelle — Maxandre Guillin

**Projet :** MarketPulse (`PROJET_GIT_PYTHON_LMB`) — Équipe G07 (LMB)
**Compte GitHub :** `@maxandreguillin24`
**Rôle :** Dépôt, Issues, cadrage, calculs financiers, tests et CI

## 1. Travail réalisé et choix techniques

- **Cadrage initial du projet (`Issue #1` / `PR #2`)** :
  - Rédaction du cahier des charges initial dans `docs/PROJECT_SCOPE.md` et liaison depuis le `README.md`.
  - Correction du formatage Markdown dans `README.md` et `docs/PROJECT_SCOPE.md`.
- **Intégration continue GitHub Actions (`Issue #10` / `PR #11`)** :
  - Mise en place du workflow CI GitHub Actions exécutant `ruff` (lint et format) et la suite de tests `pytest` hors ligne à chaque Push/PR.
- **Moteur d'analyse financière (`Issue #14` / `PR #15`)** :
  - Alignement des séries sur les dates communes et calcul des KPIs financiers et séries normalisées (`src/analytics/`).
  - Correction de l'ordre des opérations : filtrage par période **avant** alignement sur dates communes, et exposition des dates exclues pour la traçabilité.
  - Mise en conformité complète avec Ruff (formatage, suppression des tabulations mixtes et du BOM UTF-8).
- **Finalisation documentaire et reproductibilité (`P12` / `PR #20`)** :
  - Mise à jour finale du `README.md` : architecture du dépôt (`src/data`, `src/analytics`, `src/pipeline.py`, `src/app`), procédures d'installation et de tests sous Linux/macOS/WSL et Windows (PowerShell), et commandes de lancement Dash (`MARKETPULSE_LIVE=0` et `MARKETPULSE_LIVE=1`).

## 2. Pull Requests, commits et Issues

- **PR #2** (`docs/issue-1-project-scope` → `main`) — Merge : `87e8f0c`
  - `b195a5e` — `docs: add initial PROJECT_SCOPE.md and link it in README`
  - `0f3a6b6` — `docs: fix Markdown formatting in README and PROJECT_SCOPE`
  - Lien : https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/2
- **PR #11** (`ci/issue-10-github-actions` → `main`) — Merge : `739c70b`
  - `c3513c1` — `ci: add GitHub Actions workflow (Ruff and offline pytest)`
  - Lien : https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/11
- **PR #15** (`feat/issue-14-analytics` → `main`) — Merge : `2b53c95`
  - `baa389b` — `feat(analytics): align common dates and compute financial KPIs (#14)`
  - `e61f3ec` — `fix(analytics): filter before align, expose excluded dates and fix test indentation`
  - `4b201a8` — `style(analytics): apply ruff formatting`
  - `726217d` — `style(analytics): fix indentation and remove mixed tabs`
  - `e9e00d8` — `style(analytics): remove UTF-8 BOM and fix ruff formatting`
  - Lien : https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/15
- **PR #20** (`docs/p12-finalization` → `main`) — Merge : `779d5cc`
  - `92eb9e7` — `docs: finalize README and reproducibility guide (P12)`
  - Approuvée par `@louishohwald-sudo` (CI verte).
  - Lien : https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/20

## 3. Tests et vérifications effectués

- **Validation locale P12 (Windows PowerShell, `.venv` vierge, Python 3.13)** :
  - `pytest -q` : **39 passed**
  - `ruff check .` : `All checks passed!`
  - `ruff format --check .` : `20 files already formatted`
  - Application Dash (`MARKETPULSE_LIVE=0`) : démarrée et vérifiée sur `http://127.0.0.1:8050/` (réponses HTTP `200`).
- **Vérification croisée P14 sur clone propre (commit `62a7189`, 27/12/2026)** :
  - Environnement : Windows (PowerShell), Python 3.13, `.venv` vierge.
  - `ruff check .` : `All checks passed!`
  - `ruff format --check .` : `20 files already formatted`
  - `python -m pytest -q` : **40 passed in 2.89s** *(note : `pytest.exe` bloqué par une stratégie de contrôle d'application Windows ; exécution via `python -m pytest -q` sans erreur)*
  - Mode hors ligne (`MARKETPULSE_LIVE=0`) et mode Yahoo Finance (`MARKETPULSE_LIVE=1`) : OK, changements de période, métriques et graphiques cohérents.
  - Dates d'en-tête (`Fenêtre effective`) : OK, suivent bien la période sélectionnée.

## 4. Revues de code et validations

- **Issue #22 (P14)** — Revue croisée publiée et validée sur le commit `62a7189` : https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues/22