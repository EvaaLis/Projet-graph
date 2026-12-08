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

**1. Ouvrir le terminal à la racine du projet.** C’est le dossier qui contient ce `README.md` et le sous-dossier `src`. Dans VS Code, ouvrir le dossier du projet puis choisir **Terminal → Nouveau terminal**. La commande `ls` doit afficher `README.md` et `src`.

**2. Installer Qiskit une seule fois.** Vérifier que `python3 --version` indique **Python 3.12**, puis exécuter ces deux commandes dans le terminal.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install qiskit==1.2.4
```

**3. Lancer le calcul.** Depuis le même terminal, copier-coller **tout le bloc ci-dessous**, de la première ligne jusqu’à la dernière ligne `PY` comprise, puis appuyer sur Entrée. Le bloc lance le programme avec le Python de l’environnement virtuel et prépare automatiquement les chemins des fichiers QASM. [Chargement des instances](src/source.py)

```bash
.venv/bin/python - <<'PY'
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

Le calcul démarre avec le message `Démarrage de l’instance 1`. Une fois les neuf instances traitées, le bloc `RÉSUMÉ` affiche les résultats. Pour relancer le calcul plus tard, rouvrir le terminal à la racine du projet et reprendre à l’étape 3. [Script principal](src/StudentCode.py)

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
