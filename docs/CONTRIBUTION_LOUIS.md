# Contribution individuelle — Louis Hohwald

Projet MarketPulse, équipe G07 – LMB (Baptiste Jouve, Maxandre Guillin, Louis Hohwald)  

Compte GitHub : louishohwald-sudo — Dépôt : maxandreguillin24/PROJET_GIT_PYTHON_LMB  

Mon périmètre : interface Dash, environnement Linux (GitHub Codespaces), intégration de l'interface avec les données et documentation de reproduction.  

## 1. Vue d'ensemble P01 à P13

| Étape | Sujet | Auteur | Mon rôle | PR |
| --- | --- | --- | --- | --- |
| P01 | Cahier des charges | Maxandre | — | — |
| P02 | Contrat de données | Baptiste | Relecteur | #4 |
| P03 | Spécification Dash | Louis | Auteur | #5 |
| P04 | Structure du dépôt et environnement | Louis | Auteur | #6 |
| P05 | Jeux d'essai | Baptiste | — | — |
| P06 | CI GitHub Actions | Maxandre | Relecteur | #11 |
| P07 | Acquisition et contrôle des données | Baptiste | — | — |
| P08 | Calculs financiers | Maxandre | — | — |
| P09 | Application Dash | Louis | Auteur | #16 |
| P10 | Intégration données et calculs | Baptiste | Relecteur | #18 |
| P11 | Dash branché sur le pipeline | Louis | Auteur | #19 |
| P12 | README final | Maxandre | Relecteur | #20 |
| P13 | Guide de reproduction | Louis | Auteur | #21 |

## 2. Mes réalisations

### P03 — Spécification de l'interface Dash (PR #5)

- Rédaction de `docs/DASH_SPEC.md` (branche `docs/p03-dash-spec`, commit 1fc4193).
- Choix : univers CAC 40, TotalEnergies et Air Liquide ; sélecteurs de période et de métrique (Base 100 / rendement cumulé) ; aucun calcul financier dans les callbacks ; états vides et erreurs prévus.
- Relecteur : Maxandre.
- Choix : séparer le socle obligatoire du facultatif, pour livrer d'abord un tableau de bord complet et fiable.
- Retour de la revue de Maxandre : ne pas mélanger les unités sur l'axe Y, et préciser que la période choisie recalcule la Base 100 et les KPI.

Lien : [PR #5](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/5)

### P04 — Initialisation du dépôt et de l'environnement (PR #6)

- Arborescence, dépendances et `.gitignore` (branche `chore/p04-repo-init`, commit 0237eda).
- Après la demande de Baptiste : `pyproject.toml`, `scripts/test.sh`, instructions d'environnement virtuel dans le README (4444d58, 7891c8f) et rattachement de l'Issue #7.
- Choix : un dossier par responsabilité (données, calculs, interface, tests) pour travailler à trois sans se gêner ; secrets et environnements virtuels exclus du dépôt.
- Difficulté : ma première version ne suffisait pas à clore P04 (configuration, script de test et instructions d'installation manquaient).

Lien : [PR #6](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/6)

![Capture 1 : PR #6, changements demandés par Baptiste et commits ajoutés ensuite](captures/capture-01.jpg)

*Capture 1 : PR #6, changements demandés par Baptiste et commits ajoutés ensuite*

![Capture 2 : PR #6 approuvée par Baptiste](captures/capture-02.jpg)

*Capture 2 : PR #6 approuvée par Baptiste*

### P09 — Application Dash et tests hors ligne (PR #16)

- `src/app/main.py` : sélecteurs 1M, 3M, 6M, 1Y, métrique Base 100 ou rendement cumulé, cartes KPI, écart au CAC 40 en points.
- Choix : calculs délégués à `src/analytics` ; bascule sur les données de test si Yahoo Finance est indisponible.
- Tests (total du projet) : 29 au premier envoi, puis 30 avec le test « les 3 courbes démarrent à 100 » demandé par Baptiste (commits 9f2278b et 911f29b).
- Choix : des tests sans réseau, donc reproductibles même si Yahoo Finance ne répond pas.
- Difficulté : la normalisation en Base 100 n'était pas vérifiée par un test, ajouté après la revue.

Lien : [PR #16](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/16)

![Capture 3 : PR #16, demande de modification de Baptiste](captures/capture-03.jpg)

*Capture 3 : PR #16, demande de modification de Baptiste*

![Capture 4 : Terminal : 30 tests réussis et envoi de la correction](captures/capture-04.jpg)

*Capture 4 : Terminal : 30 tests réussis et envoi de la correction*

![Capture 5 : PR #16 approuvée par Baptiste](captures/capture-05.jpg)

*Capture 5 : PR #16 approuvée par Baptiste*

### P11 — Connexion de Dash au pipeline (PR #19)

- Branchement de l'application sur build_comparison (`src/pipeline.py`), commit d22110e ; 39 tests réussis sur l'ensemble du projet.
- Après la revue de Maxandre : factorisation du chargement des données de test (`_load_fixture_snapshot`, commit bf4000e).
- Choix : un seul pipeline pour les modes réel et hors ligne, et affichage de la période réellement comparée.
- Difficulté : la revue a relevé des imports devenus inutiles et un chargement de données de test dupliqué.

Lien : [PR #19](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/19)

![Capture 6 : PR #19, revue et approbation de Maxandre](captures/capture-06.jpg)

*Capture 6 : PR #19, revue et approbation de Maxandre*

![Capture 7 : PR #19, commit de refactorisation et ma réponse](captures/capture-07.jpg)

*Capture 7 : PR #19, commit de refactorisation et ma réponse*

### P13 — Guide de reproduction (PR #21)

- Guide d'installation et de reproduction dans `README.md` (branche `docs/p13-reproduction-guide`).
- Baptiste a signalé que le mode hors ligne était forcé dans main.py : correction pour respecter `MARKETPULSE_LIVE=1` (commit 081e33b) et test dédié, soit 40 tests réussis sur l'ensemble du projet.
- Choix : mode hors ligne par défaut (résultats identiques à chaque lancement), mode réel activé par `MARKETPULSE_LIVE=1`.
- Difficulté : ce mode réel restait inaccessible car le code forçait le hors ligne.

Lien : [PR #21](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/21)

![Capture 8 : PR #21, demande de modification de Baptiste](captures/capture-08.jpg)

*Capture 8 : PR #21, demande de modification de Baptiste*

![Capture 9 : PR #21, correction et réponse à Baptiste](captures/capture-09.jpg)

*Capture 9 : PR #21, correction et réponse à Baptiste*

## 3. Mes revues de code

Mes quatre revues sont publiées sur GitHub ; chaque lien ouvre directement mon commentaire.  

### P02 — Contrat de données (PR #4, Baptiste)

- Fichier relu : `docs/DATA_CONTRACT.md`.
- Symboles \^FCHI, TTE.PA, AI.PA (AAPL exclu) ; format des dates, tri, doublons et valeurs manquantes.
- Alignement sur les dates communes et unités ; gestion des erreurs et distinction entre données réelles et données de test.

Mon commentaire de revue : [PR #4](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/4#pullrequestreview-6411181557)

### P06 — CI GitHub Actions (PR #11, Maxandre)

- Workflow `ci.yml` : Ubuntu, Python 3.12, droits en lecture seule, aucun secret ni appel réseau.
- Jobs lint (Ruff) et test (pytest) verts ; configuration `pyproject.toml` cohérente.
- Décision écrite dans la revue : approuvé.

Mon commentaire de revue : [PR #11](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/11#pullrequestreview-6425694205)

![Capture 10 : PR #11, Maxandre me demande une revue](captures/capture-10.jpg)

*Capture 10 : PR #11, Maxandre me demande une revue*

### P10 — Intégration données et calculs (PR #18, Baptiste)

- `build_comparison()` relie acquisition, validation et calculs financiers.
- Erreurs réseau gérées sans bascule silencieuse ; 8 tests d'intégration hors ligne, Ruff et CI verts.
- Décision écrite dans la revue : approuvé.

Mon commentaire de revue : [PR #18](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/18#pullrequestreview-6482835321)

![Capture 11 : PR #18, objectif et modifications (revue demandée)](captures/capture-11.jpg)

*Capture 11 : PR #18, objectif et modifications (revue demandée)*

### P12 — README final (PR #20, Maxandre)

- README conforme à l'architecture finale du dépôt.
- Installation, tests et lancement (hors ligne et LIVE) reproductibles sous Linux, macOS, WSL et Windows ; CI verte.
- Décision écrite dans la revue : approuvé.

Mon commentaire de revue : [PR #20](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/20#pullrequestreview-6499151462)

![Capture 12 : PR #20, Maxandre me demande une revue](captures/capture-12.jpg)

*Capture 12 : PR #20, Maxandre me demande une revue*

