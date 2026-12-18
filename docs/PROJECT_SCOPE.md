\# MarketPulse — Cahier des charges initial (`PROJECT\_SCOPE.md`)



> Statut : \*\*brouillon V1 — en attente de validation par l'enseignant\*\*

> Dernière mise à jour : 18/12/2026



\## 1. Équipe et dépôt

\- \*\*Équipe\*\* : G07 – LMB (ESILV — A4 Ingénierie Financière)

\- \*\*Dépôt GitHub\*\* : `https://github.com/maxandreguillin24/PROJET\_GIT\_PYTHON\_LMB` \*(convention de nommage exacte à confirmer avec l'enseignant)\*

\- \*\*Référent administratif / intervenant\*\* : \*à confirmer\*

\- \*\*Date de remise\*\* : \*à confirmer\*

\- \*\*Modalité de versionnement\*\* : tag de remise identifiable \*(tag manuel ou SemVer automatique : à arbitrer)\*

\- \*\*Membres et rôles\*\* :

&#x20; - \*\*Baptiste Jouve\*\* — acquisition, nettoyage/contrôle des données, jeux d'essai, intégration et vérification sur clone propre (P02, P05, P07, P10, P14)

&#x20; - \*\*Maxandre Guillin\*\* — propriétaire du dépôt, accès/Issues, cadrage, calculs financiers, tests numériques, CI GitHub Actions et coordination de la remise (P01, P06, P08, P12, P15)

&#x20; - \*\*Louis Hohwald\*\* — interface Dash, interactions, messages d'erreur, environnement Linux, lancement et documentation de reproduction



\## 2. Question financière et public visé

\- \*\*Question\*\* : sur un an, à dates et conventions comparables en fréquence quotidienne, laquelle des deux actions (\*\*TotalEnergies\*\* ou \*\*Air Liquide\*\*) a le plus progressé par rapport au \*\*CAC 40\*\*, et de combien de points de pourcentage ?

\- \*\*Public visé\*\* : enseignant évaluateur et tout étudiant souhaitant reproduire une analyse comparative simple et transparente sur actions françaises.



\## 3. Univers financier retenu \*(à faire valider avant le développement d'acquisition)\*

| Rôle | Nom | Symbole | Place de cotation | Source envisagée | Unité |

| :--- | :--- | :--- | :--- | :--- | :--- |

| Indice de référence | CAC 40 | `^FCHI` | Euronext Paris | Yahoo Finance | points |

| Instrument A | TotalEnergies | `TTE.PA` | Euronext Paris | Yahoo Finance | EUR |

| Instrument B | Air Liquide | `AI.PA` | Euronext Paris | Yahoo Finance | EUR |



\- \*\*Cohérence\*\* : trois séries françaises cotées sur Euronext Paris, même fuseau horaire et même calendrier de bourse principal.

\- \*\*Exclusion explicite\*\* : `AAPL` (utilisé en TD) est exclu.

\- \*\*Jeux d'essai\*\* : des fixtures synthétiques hors ligne seront utilisées pour les tests et la CI, sans jamais être présentées comme des données LIVE.



\## 4. Période, fréquence et conventions de données

\- \*\*Historique cible\*\* : 1 an, \*\*fréquence quotidienne\*\*.

\- \*\*Alignement\*\* : intersection des dates communes aux trois séries, triées par ordre croissant avant tout calcul.

\- \*\*Données invalides / manquantes\*\* : suppression ou rejet explicite des doublons, valeurs non numériques, `NaN`, prix `<= 0` ; gestion des erreurs réseau et messages explicites si moins de 2 dates communes subsistent.

\- \*\*Convention de prix / biais\*\* : distinction entre prix (EUR), indice (points), Base 100, rendements (%) et écarts (points de pourcentage). Le traitement des dividendes et fractionnements (prix ajusté vs clôture brute) et le biais éventuel de comparaison action/indice seront documentés avec la source finale validée.



\## 5. KPI, graphiques et dashboard Dash

\- \*\*Graphique principal\*\* : courbes comparatives \*\*Base 100\*\* des trois séries (`^FCHI`, `TTE.PA`, `AI.PA`) sur la fenêtre sélectionnée.

\- \*\*Indicateurs (KPI)\*\* : rendement cumulé (%) et base 100 finale de chaque série, écart de performance de TotalEnergies et d'Air Liquide face au CAC 40 (points de pourcentage), période et fréquence affichées.

\- \*\*Interaction minimum\*\* : sélecteur de période recalculant la Base 100 et les KPI sur la même fenêtre.

\- \*\*Gestion d'erreur\*\* : message clair dans l'interface si les données sont incomplètes ou indisponibles.

\- \*\*Architecture\*\* : les calculs restent dans `src/analytics/` ; les callbacks Dash appellent cette couche et affichent les résultats.



\## 6. Backlog et organisation GitHub

\- Backlog suivi dans l'onglet \*\*Issues\*\* : `https://github.com/maxandreguillin24/PROJET\_GIT\_PYTHON\_LMB/issues`

\- Flux obligatoire : `Issue → branche dédiée → PR → revue par un pair distinct → CI verte → merge`.



\## 7. Lancement, tests et limites

\- \*\*Tests prévus\*\* : `pytest -q` (hors ligne, sur fixtures déterministes), `ruff check .` et `ruff format --check .` (Python 3.12 sous Linux).

\- \*\*Lancement\*\* : commandes documentées dans `README.md` au fur et à mesure de l'avancement.

\- \*\*Risques et exclusions\*\* : indisponibilité ponctuelle de Yahoo Finance, pas de connexion Bloomberg garantie, pas de Docker ni de déploiement cloud ni de PowerPoint obligatoire dans le socle.

