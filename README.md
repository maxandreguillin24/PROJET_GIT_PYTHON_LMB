# MarketPulse — Équipe G07 (LMB)

Projet final ESILV : comparaison de **TotalEnergies (`TTE.PA`)** et **Air Liquide (`AI.PA`)** face au **CAC 40 (`^FCHI`)** sur un an, en fréquence quotidienne.

> Statut : cadrage initial en cours de validation par l'enseignant.

## Documentation
- [Cahier des charges initial (`docs/PROJECT_SCOPE.md`)](docs/PROJECT_SCOPE.md)
- [Backlog GitHub Issues](https://github.com/maxandreguillin24/PROJET_GIT_PYTHON_LMB/issues)

## Équipe
- **Baptiste Jouve** — données, jeux d'essai, intégration et vérification sur clone propre
- **Maxandre Guillin** — dépôt, Issues, cadrage, calculs financiers, tests et CI
- **Louis Hohwald** — interface Dash, environnement Linux et documentation de reproduction
## Installation et vérifications (Linux / Codespaces)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
./scripts/test.sh

q


```
