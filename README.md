# Projet de Graphes et Optimisation Combinatoire · Placement de qubits

Ce projet de **Graphes et Optimisation Combinatoire** cherche un placement initial des qubits d’un circuit sur un processeur quantique. Comme seules certaines paires de positions physiques sont directement connectées, un bon placement peut limiter le routage nécessaire et réduire la profondeur du circuit transpilé. Le programme traite les neuf instances du challenge. [Énoncé du projet](doc/GOC_2026_Qubit_Allocation.pdf)

## Modélisation du problème

Un placement `p` associe à chaque qubit logique `i` une position physique `p[i]`. Les positions sont toutes distinctes. Par exemple, `[2, 0, 3]` place les qubits logiques 0, 1 et 2 aux positions physiques 2, 0 et 3. C’est une **permutation partielle** de `n` positions parmi les `m` disponibles. Le problème se rapproche de l’**affectation** du cours par la contrainte d’unicité. Ici, le coût d’une interaction dépend des positions attribuées à deux qubits à la fois. [Énoncé du projet](doc/GOC_2026_Qubit_Allocation.pdf) · [Le problème d’affectation](doc/Cours/TEAMS-MCGT-FlotMaxCoutMin-Affectation.pdf)

Le **graphe de couplage** représente les positions physiques par des sommets et les connexions directes par des arêtes. Pour estimer rapidement la qualité d’un placement, le programme traite ces connexions comme non orientées et calcule les distances entre toutes les paires de sommets avec **Floyd–Warshall**. À chaque étape, il teste si un chemin passant par un sommet intermédiaire est plus court que le meilleur chemin connu. C’est une application de la notion de **plus court chemin** du cours. [Théorie des graphes, partie 2](doc/Cours/FPMs-TG-2223-Partie-2.pdf) · [Calcul des distances](src/StudentCode.py)

Le programme utilise deux coûts complémentaires.

| Coût | Calcul | Rôle |
| --- | --- | --- |
| **Approximatif** | Pour chaque paire de qubits qui interagit, on multiplie le nombre de portes à deux qubits par `distance − 1`, puis on additionne les contributions. | Comparer rapidement de nombreux placements. |
| **Réel** | Qiskit transpile le circuit avec le placement proposé. La fonction du challenge renvoie la profondeur du circuit obtenu. | Choisir le meilleur placement effectivement évalué. |

Par exemple, si trois portes relient deux qubits placés aux extrémités du chemin `0 — 1 — 2`, leur contribution au coût approximatif vaut `3 × (2 − 1) = 3`. Sur deux positions adjacentes, elle vaut zéro. Cette estimation résume les interactions par paire. La profondeur réelle dépend aussi de l’ordre des portes et du routage effectué à la transpilation. [Coût approximatif](src/StudentCode.py) · [Fonction objectif](src/source.py)

## Algorithme

Un recuit classe beaucoup de placements avec une estimation rapide. Qiskit départage ensuite les meilleurs candidats, puis la recherche locale utilise la profondeur réelle pour décider quels déplacements conserver.

```mermaid
flowchart TD
    A["Circuit et graphe de couplage"] --> B["Compter les interactions et calculer les distances"]
    B --> C["1. Recuit simulé avec plusieurs départs"]
    C -->|"Candidats retenus selon le coût approximatif"| D["2. Comparer les coûts réels avec Qiskit"]
    D -->|"Meilleur candidat évalué"| E["3. Recherche locale sur le coût réel"]
    E -->|"Budget atteint ou stagnation prolongée"| F["Meilleur placement enregistré et sa profondeur"]
```

### 1. Produire des candidats par recuit simulé

Chaque recuit commence par un tirage de `n` positions distinctes parmi les `m` positions physiques. Pour obtenir un **voisin** du placement courant, on échange les positions de deux qubits ou on déplace un qubit vers une position libre. Par exemple, à partir de `[2, 0, 3]`, on peut obtenir `[0, 2, 3]` par échange, ou `[2, 1, 3]` en déplaçant le qubit logique 1 vers la position libre 1. Les deux mouvements préservent la validité du placement.

Avant de lancer les recuits, le programme estime l’écart typique de coût entre deux placements voisins. Cette estimation donne une température initiale adaptée à l’instance. Chaque recuit suit ensuite le même déroulement.

1. À chaque itération, on tire un voisin et on calcule `Δ = coût du voisin − coût courant`.
2. Le voisin devient le placement courant si `Δ ≤ 0`. Si `Δ > 0`, il est accepté avec la probabilité `exp(−Δ / T)`, où `T` est la température courante.
3. La température baisse au fil des itérations. Le meilleur placement rencontré est mémorisé séparément et transmis à la fin du recuit.

À température élevée, le **recuit simulé** accepte plus facilement une dégradation pour sortir d’un minimum local. À mesure que la température baisse, il se concentre davantage sur l’amélioration du placement courant. [Métaheuristiques, partie 1](doc/Cours/TEAMS-META-Partie1.pdf)

Tant qu’il reste du temps pour cette étape, le programme relance le recuit depuis un nouveau placement aléatoire. Ces départs multiples diversifient les zones explorées. Le programme élimine les doublons, classe les meilleurs placements issus des recuits selon leur coût approximatif et transmet les premiers de ce classement à l’étape suivante. [Implémentation](src/StudentCode.py)

### 2. Choisir le point de départ avec Qiskit

Le programme prend les candidats du recuit et peut y ajouter une solution connue. Pour chacun, il fixe le placement initial dans Qiskit, transpile le circuit pour le processeur de l’instance et lit sa profondeur. Un candidat moins bien classé par le coût approximatif peut alors remonter dans le classement si son circuit transpilé a une profondeur plus faible.

L’étape transmet le placement de plus faible profondeur et son coût à la recherche locale. En cas d’égalité, elle garde le premier candidat rencontré. Elle remplit aussi un cache qui permet de réutiliser la profondeur d’un placement déjà évalué, y compris pendant l’étape suivante. [Implémentation](src/StudentCode.py) · [Fonction objectif](src/source.py)

### 3. Améliorer le placement par recherche locale

Au départ, le placement sélectionné à l’étape 2 sert à la fois de **placement courant**, à partir duquel on génère les voisins, et de **meilleur placement**, conservé pour le résultat final. À chaque itération, le programme suit trois étapes.

1. **Choisir un voisin.** Le programme choisit au hasard entre tirer directement un voisin et en tirer plusieurs pour retenir celui de plus faible coût approximatif. Dans les deux cas, un seul voisin passe à la comparaison au coût réel.
2. **Mettre à jour le placement courant.** Le voisin est accepté si sa profondeur est inférieure ou égale à celle du placement courant. Une profondeur égale permet de se déplacer sur un **plateau** et d’essayer d’autres voisins à partir de là. Le meilleur placement enregistré est mis à jour quand un nouveau record est atteint.
3. **Relancer en cas de stagnation.** Après plusieurs essais consécutifs sans baisse du coût courant, le programme repart du meilleur placement enregistré et lui applique quelques mouvements aléatoires. Le placement perturbé devient le nouveau point de départ de la recherche locale. Le meilleur placement reste en mémoire.

La recherche autour des bons placements correspond à l’**intensification** du cours. Les perturbations et les choix aléatoires apportent de la **diversification** en permettant d’explorer d’autres régions de l’espace des solutions. [Métaheuristiques, partie 1](doc/Cours/TEAMS-META-Partie1.pdf) · [Métaheuristiques, partie 2](doc/Cours/TEAMS-META-Partie2.pdf)

Le programme arrête la recherche locale quand le **budget de temps de l’instance** est atteint ou que le **meilleur coût** stagne trop longtemps. Le budget est compté depuis le début de l’instance. Le délai de stagnation repart à chaque nouveau record. Le nombre d’essais sans amélioration du placement courant sert, lui, à décider quand relancer la recherche par une perturbation. À la fin, le programme affiche le motif d’arrêt, le meilleur placement enregistré et sa profondeur. [Implémentation](src/StudentCode.py)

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
