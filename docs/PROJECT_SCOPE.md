# MarketPulse — Cahier des charges initial (`PROJECT_SCOPE.md`)

> Statut : **brouillon V1 — en attente de validation par l'enseignant**
> Dernière mise à jour : 18/12/2026

## 1. Équipe et dépôt
- **Équipe** : G07 – LMB (ESILV — A4 Ingénierie Financière)
- **Dépôt GitHub** : `https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB` *(convention de nommage exacte à confirmer avec l'enseignant)*
- **Référent administratif / intervenant** : *à confirmer*
- **Date de remise** : *à confirmer*
- **Modalité de versionnement** : tag de remise identifiable *(tag manuel ou SemVer automatique : à arbitrer)*
- **Membres et rôles** :
  - **Baptiste Jouve** — acquisition, nettoyage/contrôle des données, jeux d'essai, intégration et vérification sur clone propre (P02, P05, P07, P10, P14)
  - **Maxandre Guillin** — propriétaire du dépôt, accès/Issues, cadrage, calculs financiers, tests numériques, CI GitHub Actions et coordination de la remise (P01, P06, P08, P12, P15)
  - **Louis Hohwald** — interface Dash, interactions, messages d'erreur, environnement Linux, lancement et documentation de reproduction

## 2. Question financière et public visé
- **Question** : sur un an, à dates et conventions comparables en fréquence quotidienne, laquelle des deux actions (**TotalEnergies** ou **Air Liquide**) a le plus progressé par rapport au **CAC 40**, et de combien de points de pourcentage ?
- **Public visé** : enseignant évaluateur et tout étudiant souhaitant reproduire une analyse comparative simple et transparente sur actions françaises.

## 3. Univers financier retenu *(à faire valider avant le développement d'acquisition)*
| Rôle | Nom | Symbole | Place de cotation | Source envisagée | Unité |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Indice de référence | CAC 40 | `^FCHI` | Euronext Paris | Yahoo Finance | points |
| Instrument A | TotalEnergies | `TTE.PA` | Euronext Paris | Yahoo Finance | EUR |
| Instrument B | Air Liquide | `AI.PA` | Euronext Paris | Yahoo Finance | EUR |

- **Cohérence** : trois séries françaises cotées sur Euronext Paris, même fuseau horaire et même calendrier de bourse principal.
- **Exclusion explicite** : `AAPL` (utilisé en TD) est exclu.
- **Jeux d'essai** : des fixtures synthétiques hors ligne seront utilisées pour les tests et la CI, sans jamais être présentées comme des données LIVE.

## 4. Période, fréquence et conventions de données
- **Historique cible** : 1 an, **fréquence quotidienne**.
- **Alignement** : intersection des dates communes aux trois séries, triées par ordre croissant avant tout calcul.
- **Données invalides / manquantes** : suppression ou rejet explicite des doublons, valeurs non numériques, `NaN`, prix `<= 0` ; gestion des erreurs réseau et messages explicites si moins de 2 dates communes subsistent.
- **Convention de prix /