# Projet de Graphes et Optimisation Combinatoire · Placement de qubits

Ce projet de **Graphes et Optimisation Combinatoire** cherche un placement initial des qubits d’un circuit sur un processeur quantique. Comme seules certaines paires de positions physiques sont directement connectées, un bon placement peut limiter le routage nécessaire et réduire la profondeur du circuit transpilé. Le programme traite les neuf instances du challenge. [Énoncé du projet](doc/GOC_2026_Qubit_Allocation.pdf)

## Algorithme

La version actuelle est celle de la branche `exp/redefine-step3`, introduite dans sa configuration actuelle par le commit `988f9da`. Elle combine un recuit simulé, une sélection avec Qiskit et une recherche locale à **un ou deux départs**. Le code fixe un budget de **200 s par instance**, dont les **30 dernières secondes** sont réservées au second départ lorsqu’il existe. Si le premier s’arrête plus tôt, le second démarre immédiatement et peut utiliser tout le temps restant. [Code de l’algorithme](src/StudentCode.py)

Le placement associe chaque qubit logique à une position physique distincte. Les distances dans le graphe de couplage, calculées par Floyd–Warshall, servent à estimer rapidement la qualité des placements. Qiskit mesure ensuite la profondeur du circuit transpilé pour départager les candidats.

Le premier départ utilise le candidat de plus faible profondeur. Le second, s’il existe, utilise le placement qui diffère le plus du premier parmi les autres candidats dont la profondeur dépasse celle du premier d’au plus **5 %**. Chaque départ s’arrête à son échéance ou après **80 s sans amélioration** de son meilleur résultat.

```mermaid
flowchart TD
    A["Circuit et graphe de couplage"] --> B["Compter les interactions et calculer les distances"]
    B --> C["1. Recuit simulé pendant 10 s, jusqu’à 40 candidats retenus"]
    C -->|"Candidats retenus selon le coût approximatif"| D["2. Comparer les coûts réels avec Qiskit"]
    D -->|"Meilleur candidat et second candidat admissible s’il existe"| E["3. Recherche locale sur le coût réel"]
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

Le calcul démarre avec le message `Démarrage de l’instance 1`. Le script enregistre le placement et sa profondeur dans `outputs/Groupe7_Challenge_<numéro>.txt` après chaque instance. Une fois les neuf instances traitées, le bloc `RÉSUMÉ` affiche les résultats. Pour relancer le calcul plus tard, rouvrir le terminal à la racine du projet et reprendre à l’étape 3. [Script principal](src/StudentCode.py)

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
