# MarketPulse — Contrat de données

[Issue #3](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues/3) · P02 · [Cahier des charges](PROJECT_SCOPE.md)

**Proposition à relire en équipe.** Le choix des instruments reste soumis à la validation de l’enseignant.

## 1. Séries et période

On compare les variations de cours de deux actions françaises à celles du CAC 40. Les deux actions sont cotées sur le marché parisien. L’indice sert de référence pour ce même marché.

| Série | Rôle | Symbole Yahoo Finance | Marché de référence | Unité de price |
|---|---|---|---|---|
| TotalEnergies | Action A | `TTE.PA` | Euronext Paris | EUR par action |
| Air Liquide | Action B | `AI.PA` | Euronext Paris | EUR par action |
| CAC 40 | Indice | `^FCHI` | Euronext Paris | Points d’indice |

Source envisagée : Yahoo Finance. On demande un an de clôtures quotidiennes. Les bornes de la fenêtre choisie sont incluses. On retient uniquement les séances terminées. On distingue les dates demandées des première et dernière dates communes réellement utilisées.

### Convention de prix proposée

Le [CAC 40 de référence](https://live.euronext.com/sites/default/files/documentation/index-rules2/CAC_Index_Family_Rulebook.pdf#page=8) est un indice de prix. Pour les deux actions, on retient donc les clôtures corrigées des fractionnements, sans réinvestissement des dividendes ordinaires. La comparaison mesure la variation du cours et ne représente pas le rendement total de l’actionnaire.

Lors de l’acquisition, vérifier le traitement du champ `Close` par le fournisseur. Éviter de corriger deux fois un fractionnement ou de substituer un cours intégrant les dividendes. Si la convention ne peut pas être vérifiée, signaler la limite avant toute comparaison.

## 2. Format transmis aux calculs

Chaque ligne représente une observation unique pour un couple `(date, symbol)`. Les trois séries utilisent les mêmes colonnes, dans cet ordre.

| Colonne | Type | Règle |
|---|---|---|
| `date` | Chaîne ISO 8601 | Jour de cotation au format `AAAA-MM-JJ` |
| `symbol` | Chaîne | Exactement `TTE.PA`, `AI.PA` ou `^FCHI` |
| `price` | Nombre flottant | Valeur finie et strictement positive, dans l’unité du tableau ci-dessus |

Conserver séparément la source, la convention de prix, la fréquence, les bornes demandées et les alertes de qualité. Distinguer explicitement les données du fournisseur des exemples synthétiques. Ne pas arrondir les valeurs avant les calculs.

## 3. Nettoyage et alignement

1. **Acquisition.** Conserver la date de séance si elle est déjà fournie. Pour un horodatage avec fuseau, le convertir en heure de Paris avant d’extraire la date. Signaler toute date ambiguë.
2. **Contrôle.** Écarter et compter les lignes dont la date ou le symbole est invalide, ou dont le prix est absent, non numérique, infini, égal à zéro ou négatif. Indiquer les rejets par série.
3. **Doublons.** Pour une même date et un même symbole, garder une seule ligne si les prix sont identiques. Si les prix diffèrent, bloquer la comparaison et indiquer le symbole et la date en conflit.
4. **Fenêtre.** Filtrer les trois séries sur la période choisie, puis trier les lignes par date croissante et par symbole. Ne créer aucune observation pour un jour non coté.
5. **Dates communes.** Dans `src/analytics/`, prendre l’intersection des trois ensembles de dates. Si un cours manque pour une action, retirer cette date des trois séries et signaler la date écartée. Ne jamais recopier le dernier prix connu pour combler un trou.
6. **Restitution.** Renvoyer les dates effectives et les alertes avec les résultats. À chaque changement de période dans Dash, refaire le filtrage, l’alignement et les calculs. Les trois courbes repartent à 100 à la première date commune.

| Cas bloquant | Comportement attendu dans Dash |
|---|---|
| Erreur réseau | Indiquer que la source est indisponible et proposer de réessayer. Ne pas substituer des valeurs de test. |
| Série vide après filtrage | Nommer le symbole sans donnée valide sur la période. |
| Moins de deux dates communes | Demander d’élargir la période pour pouvoir calculer une performance. |
| Prix contradictoires | Indiquer le symbole et la date à vérifier. |

Dans ces cas, effacer les anciens indicateurs et les courbes pour éviter de présenter les résultats de la sélection précédente.

## 4. Exemple synthétique reproductible hors ligne

Ces prix fictifs servent aux tests. L’entrée simplifiée illustre un tableau de clôtures, indépendamment du format technique de la source.

### Entrée brute

```csv
Date,TTE.PA,AI.PA,^FCHI
2026-03-04,121,54,220
2026-03-02,100,50,200
2026-03-03,110,45,210
```

### Sortie normalisée

```csv
date,symbol,price
2026-03-02,AI.PA,50.0
2026-03-02,TTE.PA,100.0
2026-03-02,^FCHI,200.0
2026-03-03,AI.PA,45.0
2026-03-03,TTE.PA,110.0
2026-03-03,^FCHI,210.0
2026-03-04,AI.PA,54.0
2026-03-04,TTE.PA,121.0
2026-03-04,^FCHI,220.0
```

### Contrôles pour les calculs et le dashboard

Pour une série, la base 100 vaut `100 × prix du jour / premier prix commun`. L’écart à l’indice est la différence entre les deux performances exprimées en pourcentage.

| Série | Base 100 du 2 au 4 mars | Performance | Écart au CAC 40 |
|---|---|---|---|
| TTE.PA | 100 → 110 → 121 | +21 % | +11 points de pourcentage |
| AI.PA | 100 → 90 → 108 | +8 % | −2 points de pourcentage |
| ^FCHI | 100 → 105 → 110 | +10 % | — |

- **Période réduite au 3 et au 4 mars.** Les trois bases commencent à 100 le 3 mars. TotalEnergies gagne 10 %, Air Liquide 20 % et l’indice 4,76 % après arrondi.
- **Prix manquant.** Si le cours d’Air Liquide du 3 mars est absent, il reste huit lignes valides avant alignement, puis six lignes communes les 2 et 4 mars. Les performances sur ces deux bornes restent identiques à celles du tableau.
- **Doublon.** Une seconde ligne à 50 pour Air Liquide le 2 mars est supprimée. Une seconde ligne à 51 déclenche une erreur de cohérence.

La couche données fournit les observations validées. La couche analytics aligne les dates et calcule les indicateurs. Dash affiche le résultat commun, les unités, les dates effectives et la provenance.
