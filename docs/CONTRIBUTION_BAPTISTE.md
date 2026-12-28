# Ma contribution à MarketPulse

**Baptiste Jouve** · ESILV · Groupe G07 (LMB) · [@baptistejouve-gif](https://github.com/baptistejouve-gif)

J’ai pris en charge les données de marché, de la récupération des cours jusqu’à leur transmission aux fonctions de calcul de Maxandre. Mon objectif était que Louis puisse afficher dans Dash des performances comparables pour TotalEnergies, Air Liquide et le CAC 40, même si une cotation manque sur une des trois séries.

## Ce que j’ai développé

### P02 — Définir les données à utiliser

J’ai rédigé le contrat de données pour qu’on travaille tous avec les mêmes conventions. On utilise les clôtures quotidiennes de Yahoo Finance et trois colonnes communes, `date`, `symbol` et `price`. Les actions sont cotées en euros et le CAC 40 en points. On compare donc leurs variations à partir d’une même date de départ.

[Contrat de données](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/blob/62a718982669255ea664c3005d171976ff05f8a1/docs/DATA_CONTRACT.md) · [Issue #3](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues/3) · [PR #4](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/4)

### P05 — Contrôler les prix avant les calculs

J’ai créé huit fichiers CSV de test et développé les contrôles dans `src/data/validation.py`. Je rejette notamment les prix nuls, négatifs ou non finis. Si deux lignes donnent le même cours pour un titre à la même date, je n’en garde qu’une. Si elles donnent deux cours différents, le traitement s’arrête pour éviter de choisir un prix arbitrairement.

Après la relecture de Maxandre, j’ai ajouté un contrôle sur les booléens. En Python, `float(True)` vaut `1.0`, donc un simple contrôle de positivité aurait accepté cette valeur comme un prix.

[Issue #8](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues/8) · [PR #9 et 9 tests de validation](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/9) · [Ma réponse à la revue](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/9#issuecomment-7869717809)

### P07 — Récupérer et normaliser les cours

J’ai séparé le téléchargement dans `fetch_prices()` de la mise en forme dans `normalize_prices()`. Pour inclure la dernière séance demandée, je passe à Yahoo Finance le lendemain comme borne de fin exclusive. Je convertis les horodatages dans le fuseau de Paris avant d’extraire les dates.

J’ai écrit 10 tests hors ligne avec des réponses simulées, notamment pour vérifier les bornes de dates, un titre absent et une panne réseau.

[Issue #12](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues/12) · [PR #13](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/13)

### P10 — Relier les données aux calculs financiers

J’ai créé `build_comparison()` dans `src/pipeline.py`. Cette fonction appelle la source choisie, normalise les prix, puis convertit le tableau pandas en liste de dictionnaires pour `build_analytics_snapshot()`. Elle renvoie aussi la source, les dates communes effectivement utilisées et le nombre de rejets et de doublons.

J’ai ajouté 8 tests d’intégration. Pour vérifier les calculs indépendamment de Yahoo Finance, j’ai utilisé les trois séances fictives du 2 au 4 mars 2026.

| Série | Premier cours | Dernier cours | Performance | Écart au CAC 40 |
|---|---:|---:|---:|---:|
| TotalEnergies | 100 € | 121 € | +21 % | +11 points |
| Air Liquide | 50 € | 54 € | +8 % | −2 points |
| CAC 40 | 200 pts | 220 pts | +10 % | Référence |

Par exemple, Air Liquide gagne `(54 / 50 − 1) × 100 = 8 %`. Sur les mêmes dates, le CAC 40 gagne 10 %. L’action progresse donc de 8 % tout en sous-performant l’indice de 2 points de pourcentage.

En cas de panne, mon pipeline remonte une erreur. C’est l’application Dash qui décide ensuite de charger le jeu d’essai et de prévenir l’utilisateur.

[Issue #17](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues/17) · [PR #18](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/18) · [Tests d’intégration](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/blob/62a718982669255ea664c3005d171976ff05f8a1/tests/test_pipeline.py)

## Mes relectures

| Relecture | Ce que j’ai relevé ou demandé |
|---|---|
| [P01 · Cahier des charges](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/2#pullrequestreview-6410581908) | Corriger le Markdown qui empêchait l’affichage des titres, des tableaux et des liens. |
| [P04 · Installation](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/6#pullrequestreview-6423661298) | Ajouter la configuration Python, le script de test et les instructions d’installation. J’ai ensuite [vérifié les corrections sous Ubuntu](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/6#pullrequestreview-6423786437). |
| [P08 · Calculs financiers](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/15#pullrequestreview-6463762641) | Filtrer la période avant d’aligner les séries pour éviter de décaler la fenêtre si le dernier cours manque pour un titre. J’ai aussi demandé de conserver les dates exclues et [vérifié les corrections](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/15#pullrequestreview-6477566208). |
| [P09 · Graphique](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/16#pullrequestreview-6482441453) | Ajouter un test qui vérifie que chacune des trois courbes démarre à 100. |
| [P13 · Lancement de Dash](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/21#pullrequestreview-6515112431) | J’ai repéré que `use_live=False` forçait le mode hors ligne malgré la commande du README. Louis a corrigé le démarrage et ajouté un test. J’ai [validé la correction](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/pull/21#pullrequestreview-6515145109). |

## P14 — Reproduire le projet depuis un nouveau clone

Le 26 décembre 2026, j’ai suivi le README dans un nouveau dossier sous Ubuntu 22.04.2 LTS (WSL), avec Python 3.10.12 et un environnement virtuel vierge. Sur le commit [`62a7189`](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/commit/62a718982669255ea664c3005d171976ff05f8a1), Ruff a validé le code et les **40 tests de l’équipe** ont réussi, dont les **27 tests** que j’ai ajoutés en P05, P07 et P10.

J’ai lancé Dash avec les données synthétiques puis avec Yahoo Finance. J’ai vérifié le changement de période et le passage de la base 100 au rendement cumulé. J’ai aussi relancé séparément le test de panne simulée. Il vérifie que l’application signale le passage aux données locales. Maxandre a reproduit la vérification sous Windows sur le même commit le 27 décembre.

[Mon compte rendu](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues/22#issuecomment-8096071589) · [Vérification de Maxandre](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues/22#issuecomment-8125692376) · [Résultats GitHub Actions](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/actions/runs/51963519027)
