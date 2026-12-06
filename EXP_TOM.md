# Groupe 7 · Descente à départs multiples sur exp/tom

## Objectif

Associer les `n` qubits logiques à `n` qubits physiques distincts parmi les `m` disponibles. Le score à minimiser est la profondeur du circuit renvoyée par `fitness` après compilation.

## Algorithme

1. Évaluer le placement initial `[0, 1, …, n−1]`. Lancer la première descente depuis ce placement, puis alterner entre cinq départs guidés par le graphe et quatre départs aléatoires.
2. Construire chaque départ guidé en suivant l’ordre d’apparition des qubits dans les opérations à deux qubits. Alterner entre cet ordre et son inverse. Le poids d’une interaction est le nombre d’opérations entre les deux qubits. Une affectation à distance physique `d` ajoute une pénalité pondérée de `d² − 1`. Garder jusqu’à 64 placements partiels à chaque étape, puis évaluer les quatre premiers placements complets avec `fitness` pour choisir le point de départ.
3. Représenter le placement par une permutation des `m` qubits physiques. Les `n` premières positions donnent les qubits affectés au circuit. À chaque essai, échanger une de ces positions avec une autre position de la permutation. L'échange permute deux affectations ou attribue un qubit physique encore disponible.
4. Évaluer le voisin avec `fitness` et l'accepter uniquement si son coût est strictement inférieur à celui du placement courant. Exporter le meilleur placement trouvé parmi les dix descentes.

Les neuf instances utilisent les mêmes paramètres et le même budget de 1 010 appels à `fitness`. Chaque descente dispose de 101 évaluations au total, choix du départ compris. Les évaluations des candidats guidés sont comptées dans ce budget. `SEED` fixe le tirage des placements et des échanges. La compilation effectuée par Qiskit peut faire varier certains scores entre deux exécutions.

### Liens avec le cours

- **Descente et départs multiples.** Chaque descente conserve uniquement les améliorations. Relancer depuis plusieurs placements permet d'explorer d'autres zones lorsque les échanges autour du placement courant ne donnent plus d'amélioration. [Métaheuristiques, partie 1, pages PDF 20 à 22](documents/Graphe/TEAMS-META-Partie1.pdf)
- **Voisinage par transposition.** Un voisin est obtenu en échangeant deux positions de la permutation. L'algorithme échantillonne ce voisinage avec un tirage aléatoire à chaque essai. [FPMS-OC-8, pages PDF 3 à 4 et 11](documents/Graphe/FPMS-OC-8.pdf)
- **Distances dans un graphe.** Les départs guidés utilisent les distances de plus court chemin entre qubits physiques. La pénalité sert à orienter la construction. Le coût exporté reste la profondeur renvoyée par `fitness`. [Optimisation combinatoire, chapitre 3, page PDF 62](documents/Graphe/TEAMS-OC-3.pdf)

## Comparaison des coûts par instance

La colonne Groupe 7 donne les coûts des fichiers dans `solutions/`, générés avec Qiskit 1.2.4, la graine 7 et 1 010 évaluations par instance. Les coûts IBM et Jérôme Rouzé proviennent de la dernière diapositive de l’énoncé. [Énoncé du projet, page PDF 15](doc/GOC_2026_Qubit_Allocation.pdf)

| Instance | IBM (SABRE) | Jérôme Rouzé (GRASP) | Groupe 7 (dernier lancement) |
|---|---:|---:|---:|
| 1 | 50 | 31 | 33 |
| 2 | 59 | 59 | 59 |
| 3 | 108 | 113 | 118 |
| 4 | 35 | 30 | 32 |
| 5 | 323 | 308 | 318 |
| 6 | 25 | 25 | 28 |
| 7 | 22 | 22 | 22 |
| 8 | 17 | 17 | 25 |
| 9 | 51 | 36 | 36 |

Un coût plus bas est meilleur. L’énoncé indique que les optima sont **59** pour l’instance 2 et **22** pour l’instance 7.

## Exécution et rendu

Installer Qiskit 1.2.4 dans l'environnement Python utilisé. Dans `src/StudentCode.py`, choisir une valeur de 1 à 9 pour `instance_num`, puis lancer depuis la racine du dépôt.

```sh
python src/StudentCode.py
```

Le chargeur fourni utilise un chemin Windows. Si le lancement échoue sur macOS ou Linux avec `FileNotFoundError`, remplacer localement la définition de `qasmfile` dans `src/source.py` par `qasmfile = f"./Instances/Instance_{instance_num}.qasm"` pour le lancement depuis la racine. Garder cette correction locale en dehors des commits.

Le script écrit `solutions/Groupe7_Challenge_<numéro>.txt` à la racine du dépôt. Le fichier contient une ligne avec les `n` numéros du placement suivis du coût, tous séparés par des espaces. Relancer la même instance remplace son fichier. [Placements exportés et coûts](README.md#solutions-du-groupe-7)
