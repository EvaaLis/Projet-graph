# Projet de Graphes et Optimisation Combinatoire · Placement de qubits

Ce projet de **Graphes et Optimisation Combinatoire** cherche un placement initial des qubits d’un circuit sur un processeur quantique. Comme seules certaines paires de positions physiques sont directement connectées, un bon placement peut limiter le routage nécessaire et réduire la profondeur du circuit transpilé. Le programme traite trois instances à la suite par exécution. [Énoncé du projet](doc/GOC_2026_Qubit_Allocation.pdf)

## Algorithme

Sur `exp/challenge2`, les instances 1, 2 et 3 sont traitées dans cet ordre sur **10 min au total**. Au début, le budget prévu est de 3 min 20 s par instance. Avant l’instance suivante, le programme répartit le temps restant entre les instances encore à traiter. Chaque instance lance deux recherches locales si deux placements distincts sont disponibles. Un troisième départ est possible s’il reste **au moins 90 s**. [Code de l’algorithme](src/StudentCode.py)

Le placement associe chaque qubit logique à une position physique distincte. Les distances dans le graphe de couplage, calculées par Floyd–Warshall, servent à estimer rapidement la qualité des placements. Qiskit mesure ensuite la profondeur du circuit transpilé pour départager les candidats.

Le premier départ utilise le candidat de plus faible profondeur. Pour les suivants, le programme favorise la diversité des placements proches du meilleur coût. Il réserve **80 s** au deuxième départ et passe au suivant après **80 s sans nouveau record** ou lorsque l’échéance est atteinte.

```mermaid
flowchart TD
    A["Circuit et graphe de couplage"] --> B["Compter les interactions et calculer les distances"]
    B --> C["1. Recuit simulé pendant 10 s, jusqu’à 40 candidats retenus"]
    C -->|"Candidats retenus selon le coût approximatif"| D["2. Comparer les coûts réels avec Qiskit pendant 20 s au plus"]
    D -->|"Jusqu’à trois placements de départ"| E["3. Recherche locale sur le coût réel"]
    E -->|"Budget atteint ou stagnation prolongée"| F["Meilleur placement enregistré et sa profondeur"]
```

[Modèle, pseudo-code et liens avec le cours](doc/algorithme.md)

## Run the program

Place only `Instance_1.qasm`, `Instance_2.qasm`, and `Instance_3.qasm` in `src/Instances`. The original instance selector assigns all three numbers to the 16-position backend.

### Windows

From the repository root, using Python 3.12:

```powershell
py -3.12 -m pip install qiskit==1.2.4
cd src
py -3.12 StudentCode.py --output ../outputs/run-1
```

### macOS and Linux

From the repository root, using Python 3.12:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install qiskit==1.2.4
```

The block below prepares the paths expected by the original loader in a temporary directory, then runs `StudentCode.py`.

```bash
.venv/bin/python - <<'PY'
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

src = Path("src").resolve()
output = Path("outputs/run-1").resolve()
with TemporaryDirectory() as directory:
    workdir = Path(directory)
    for number in (1, 2, 3):
        name = f"Instance_{number}.qasm"
        copyfile(src / "Instances" / name, workdir / (".\\Instances\\" + name))
    subprocess.run(
        [sys.executable, str(src / "StudentCode.py"), "--output", str(output)],
        cwd=workdir, check=True,
    )
PY
```

Each run processes instances 1, 2, and 3 sequentially within a shared 10-minute window. Unused time carries over to the remaining instances. To run three rounds, repeat the command manually with `outputs/run-2` and `outputs/run-3`. Allow for startup and file-writing time if the 30-minute limit is strict.

The default output directory is `outputs/`. Each `Groupe7_Challenge_<number>.txt` file contains the placement followed by its circuit depth. [Program](src/StudentCode.py)

## Évaluer l’algorithme

### Résultats sur les neuf instances

Essai sur le code de `main` (`a607bc8`) avec un budget de **300 s par instance** et **120 s réservées au deuxième départ** lorsqu’il existe. Le lanceur a fixé la graine Python et la graine de transpilation à **7**. Les essais ont tourné par groupes de trois au maximum, avec Python 3.9.6 et Qiskit 1.2.4.

Le tableau compare la **profondeur après transpilation**. Une valeur plus faible correspond à un meilleur placement. Chaque fichier contient les positions physiques dans l’ordre des qubits logiques, suivies de la profondeur validée avec Qiskit. [Références SABRE et GRASP](doc/GOC_2026_Qubit_Allocation.pdf#page=15)

| Instance | Notre profondeur | Temps total | IBM SABRE | GRASP | Fichier de placement |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 27 | 5 min 00 s | 50 | 31 | [Groupe7_Challenge_1.txt](outputs/Groupe7_Challenge_1.txt) |
| 2 | 59 | 2 min 56 s | 59 | 59 | [Groupe7_Challenge_2.txt](outputs/Groupe7_Challenge_2.txt) |
| 3 | 117 | 4 min 49 s | 108 | 113 | [Groupe7_Challenge_3.txt](outputs/Groupe7_Challenge_3.txt) |
| 4 | 29 | 2 min 39 s | 35 | 30 | [Groupe7_Challenge_4.txt](outputs/Groupe7_Challenge_4.txt) |
| 5 | 315 | 4 min 09 s | 323 | 308 | [Groupe7_Challenge_5.txt](outputs/Groupe7_Challenge_5.txt) |
| 6 | 25 | 3 min 24 s | 25 | 25 | [Groupe7_Challenge_6.txt](outputs/Groupe7_Challenge_6.txt) |
| 7 | 22 | 2 min 51 s | 22 | 22 | [Groupe7_Challenge_7.txt](outputs/Groupe7_Challenge_7.txt) |
| 8 | 17 | 1 min 31 s | 17 | 17 | [Groupe7_Challenge_8.txt](outputs/Groupe7_Challenge_8.txt) |
| 9 | 39 | 4 min 22 s | 51 | 36 | [Groupe7_Challenge_9.txt](outputs/Groupe7_Challenge_9.txt) |

L’essai archivé sur `exp/Julia` (`c185842`) reste consultable avec `git show 05c1203:resultats/resultats_julia.csv`.

### Comparaison précédente des réserves de 30 s et 120 s

Sur `exp/redefine-step3` (`988f9da`), un essai sur les instances 3, 5 et 9 a comparé deux réserves de temps pour le second départ. Le budget de **300 s**, la variante à **120 s** et les graines Python et Qiskit fixées à **7** ont été appliqués dans le lanceur de test.

| Instance | Profondeur et temps avec 30 s de réserve | Profondeur et temps avec 120 s de réserve |
| --- | ---: | ---: |
| 3 | 118 en 1 min 55 s | 113 en 4 min 42 s |
| 5 | 310 en 5 min | 310 en 5 min |
| 9 | 39 en 5 min | 34 en 3 min 45 s |

Avec 30 s de réserve, l’instance 3 a terminé après son unique départ. Avec 120 s, les instances 3 et 9 se sont arrêtées au second départ après 80 s sans amélioration. Les instances ont été testées en parallèle. Le nombre de recuits réalisés pendant les dix premières secondes peut varier malgré la graine fixe.

## Cadre du projet

Ce projet a été réalisé dans le cadre du cours de **Graphes et Optimisation Combinatoire** à l’**Université de Mons (UMONS)** par quatre étudiants.

- Eva Kabelis
- Julia Pierri
- Martin Lempire
- Tom Boreux
