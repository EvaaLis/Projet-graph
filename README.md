# Projet de Graphes et Optimisation Combinatoire · Placement de qubits

Ce projet de **Graphes et Optimisation Combinatoire** cherche un placement initial des qubits d’un circuit sur un processeur quantique. Comme seules certaines paires de positions physiques sont directement connectées, un bon placement peut limiter le routage nécessaire et réduire la profondeur du circuit transpilé. Le programme traite les neuf instances du challenge. [Énoncé du projet](doc/GOC_2026_Qubit_Allocation.pdf)

## Algorithme

Le placement associe chaque qubit logique à une position physique distincte. Les distances dans le graphe de couplage, calculées par Floyd–Warshall, servent à estimer rapidement la qualité des placements. Qiskit mesure ensuite la profondeur du circuit transpilé pour départager les candidats.

```mermaid
flowchart TD
    A["Circuit et graphe de couplage"] --> B["Compter les interactions et calculer les distances"]
    B --> C["1. Recuit simulé avec plusieurs départs"]
    C -->|"Candidats retenus selon le coût approximatif"| D["2. Comparer les coûts réels avec Qiskit"]
    D -->|"Meilleur candidat évalué"| E["3. Recherche locale sur le coût réel"]
    E -->|"Budget atteint ou stagnation prolongée"| F["Meilleur placement enregistré et sa profondeur"]
```

[Modèle, pseudo-code et liens avec le cours](doc/algorithme.md)

## Lancer le programme

### Windows

Sous Windows, avec **Python 3.12**, ouvrir PowerShell à la racine du dépôt. Installer la version de Qiskit demandée dans l’énoncé, puis lancer le script depuis `src`. [Énoncé du projet](doc/GOC_2026_Qubit_Allocation.pdf)

```powershell
py -3.12 -m pip install qiskit==1.2.4
cd src
py -3.12 StudentCode.py
```

### macOS et Linux

La procédure est la même sur macOS et Linux. Depuis la racine du dépôt, ouvrir un terminal Bash ou Zsh et vérifier que `python3 --version` indique **Python 3.12**. Créer ensuite un environnement virtuel et installer Qiskit.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install qiskit==1.2.4
```

Le chargeur fourni utilise des chemins Windows. La commande suivante crée des liens vers les fichiers QASM dans un dossier temporaire, exécute le script, puis supprime les liens à la fin. [Chargement des instances](src/source.py)

```bash
python - <<'PY'
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

src = Path("src").resolve()
with TemporaryDirectory() as dossier:
    for instance in (src / "Instances").glob("Instance_*.qasm"):
        lien = Path(dossier) / rf".\Instances\{instance.name}"
        lien.symlink_to(instance)
    subprocess.run([sys.executable, str(src / "StudentCode.py")], cwd=dossier, check=True)
PY
```

Le script exécute les neuf instances et affiche le placement retenu et sa profondeur pour chacune. Le bloc `RÉSUMÉ` rassemble les résultats à la fin. [Script principal](src/StudentCode.py)

## Évaluer l’algorithme

Le tableau compare la **profondeur après transpilation** sur les neuf instances. Une valeur plus faible correspond à un meilleur placement. La colonne « Notre méthode » reprend un essai archivé de l’algorithme sur la branche `exp/Julia` (`c185842`), avec les graines Python et Qiskit fixées à 7 et un budget de 200 secondes par instance. Les colonnes SABRE et GRASP sont les références publiées dans l’énoncé. [Références du challenge](doc/GOC_2026_Qubit_Allocation.pdf#page=15)

| Instance | Notre méthode (essai archivé) | IBM SABRE | GRASP |
| --- | ---: | ---: | ---: |
| 1 | 30 | 50 | 31 |
| 2 | 59 | 59 | 59 |
| 3 | 116 | 108 | 113 |
| 4 | 30 | 35 | 30 |
| 5 | 315 | 323 | 308 |
| 6 | 25 | 25 | 25 |
| 7 | 22 | 22 | 22 |
| 8 | 17 | 17 | 17 |
| 9 | 37 | 51 | 36 |

Dans cet essai, la méthode atteint les optima indiqués dans l’énoncé pour les instances 2 et 7. Pour mesurer la régularité des résultats, on peut comparer les profondeurs obtenues sur plusieurs lancements, avec les mêmes instances et le même budget. Les mesures de l’essai archivé sont consultables dans l’historique Git avec `git show 05c1203:resultats/resultats_julia.csv`.

## Cadre du projet

Ce projet a été réalisé dans le cadre du cours de **Graphes et Optimisation Combinatoire** à l’**Université de Mons (UMONS)** par quatre étudiants.

- Eva Kabelis
- Julia Pierri
- Martin Lempire
- Tom Boreux
