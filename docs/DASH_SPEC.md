# Spécification Dash — MarketPulse (P03)

- **Univers :** CAC 40 (^FCHI), TotalEnergies (TTE.PA), Air Liquide (AI.PA) — AAPL exclu
- **Période / fréquence :** 1 an, quotidien (aligné sur dates communes)
- **Règle d'architecture :** aucun calcul financier dans les callbacks ; appel à `src/analytics`

## Mise en page (socle)
- En-tête : titre, univers, période, mention explicite LIVE vs fixture hors ligne
- Contrôles : sélecteur de période (1M, 3M, 6M, 1Y) et sélecteur de métrique (Base 100 / Rendement cumulé)
- KPI : performance cumulée (%) et écart au benchmark (points de pourcentage, pp) pour chaque série
- Graphique principal : 3 courbes comparatives avec unités explicites (€ actions, points indice, base 100)

## États vides et gestion d'erreurs
- Série vide ou données manquantes : bandeau explicite sans crash
- Fenêtre < 2 dates communes : message clair invitant à élargir la période
- Source indisponible : repli sur fixture hors ligne avec avertissement non-LIVE

## Hors socle (facultatif)
- Volatilité, drawdown, corrélation, ratio de Sharpe, vues complémentaires
