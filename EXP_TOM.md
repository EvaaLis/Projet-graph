# Groupe 7 · Descente à départs multiples sur exp/tom

## Objectif

Associer les `n` qubits logiques à `n` qubits physiques distincts parmi les `m` disponibles. Le score à minimiser est la profondeur du circuit renvoyée par `fitness` après compilation.

## Algorithme

1. Évaluer le placement initial `[0, 1, …, n−1]`. Lancer la première descente depuis ce placement, puis alterner entre cinq départs guidés par le graphe et quatre départs aléatoires.
2. Construire chaque départ guidé en suivant l’ordre d’apparition des qubits dans les opérations à deux qubits. Alterner entre cet ordre et son inverse. Les trois premiers départs guidés comptent chaque opération à deux qubits avec un poids de 1. Les deux derniers donnent un poids de 2 aux opérations à deux qubits de la première moitié du circuit et de 1 aux autres. Une affectation à distance physique `d` ajoute une pénalité pondérée de `d² − 1`. Garder jusqu’à 64 placements partiels à chaque étape, puis évaluer les quatre premiers placements complets avec `fitness` pour choisir le point de départ.
3. Représenter le placement par une permutation des `m` qubits physiques. Les `n` premières positions donnent les qubits affectés au circuit. À chaque essai, échanger une de ces positions avec une autre position de la permutation. L'échange permute deux affectations ou attribue un qubit physique encore disponible.
4. Après 20 échanges simples sans amélioration, essayer deux échanges d'un coup sur trois positions distinctes, puis revenir aux échanges simples. Un essai compte toujours pour une seule évaluation. Accepter le voisin uniquement si `fitness` baisse.
5. Affiner le meilleur placement avec huit nouvelles descentes. Avant chacune, perturber ce placement de deux, trois ou quatre échanges, puis essayer 124 voisins. Revenir à deux échanges après une amélioration et exporter le meilleur placement trouvé sur l'ensemble de la recherche.

Les neuf instances utilisent les mêmes paramètres et le même budget de 2 010 appels à `fitness`. La recherche initiale en utilise 1 010, candidats guidés compris. L'affinage en utilise 1 000. `SEED` fixe le tirage des placements et des échanges. La compilation effectuée par Qiskit peut faire varier certains scores entre deux exécutions.

### Liens avec le cours de graphes et d'optimisation combinatoire

- **Association de graphes.** Le premier graphe représente les interactions entre qubits logiques. Le second représente les connexions physiques de la machine. Le placement associe les sommets du premier graphe à des sommets distincts du second. Les portes sont exécutées dans un ordre donné, ce qui explique pourquoi deux placements aux pénalités de distance proches peuvent avoir des profondeurs différentes. [Énoncé, pages PDF 7 et 10](doc/GOC_2026_Qubit_Allocation.pdf)
- **Matrice des plus courts chemins.** La construction guidée utilise les distances fournies par Qiskit entre les qubits physiques. Le cours présente cette représentation sous la forme d'un distancier dans le chapitre sur l'algorithme de Floyd. La pénalité de distance sert à classer les placements partiels, puis `fitness` mesure la profondeur des candidats complets. [Optimisation combinatoire, chapitre 3, page PDF 62](documents/Graphe/TEAMS-OC-3.pdf)
- **Descente et transpositions.** `descend` essaie des échanges de positions et accepte uniquement ceux qui réduisent le coût. Les départs multiples permettent de reprendre la recherche dans d'autres régions quand une descente stagne. [Métaheuristiques, partie 1, pages PDF 20 à 22 et 26](documents/Graphe/TEAMS-META-Partie1.pdf) · [Voisinages sur les permutations, page PDF 11](documents/Graphe/FPMS-OC-8.pdf)
- **Recherche à voisinage variable.** `refine_placement` reprend la séquence du cours. On perturbe le meilleur placement, on relance une descente, puis on agrandit la perturbation en cas d'échec ou on revient à deux échanges après une amélioration. [Métaheuristiques, partie 2, pages PDF 2 à 4](documents/Graphe/TEAMS-META-Partie2.pdf) · [Pseudo-code du cours, pages PDF 30 à 32](documents/Graphe/metaheurisitque.pdf)

## Comparaison des coûts par instance

La colonne Groupe 7 donne les coûts du dernier lot dans `solutions/`. Les neuf fichiers ont été générés avec la pondération temporelle et huit descentes d'affinage, avec Qiskit 1.2.4, la graine de recherche 7 et 2 010 évaluations par instance. Les coûts IBM et Jérôme Rouzé proviennent de la dernière diapositive de l’énoncé. [Énoncé du projet, page PDF 15](doc/GOC_2026_Qubit_Allocation.pdf)

| Instance | IBM (SABRE) | Jérôme Rouzé (GRASP) | Groupe 7 (dernier lancement) |
|---|---:|---:|---:|
| 1 | 50 | 31 | 32 |
| 2 | 59 | 59 | 59 |
| 3 | 108 | 113 | 116 |
| 4 | 35 | 30 | 31 |
| 5 | 323 | 308 | 312 |
| 6 | 25 | 25 | 28 |
| 7 | 22 | 22 | 22 |
| 8 | 17 | 17 | 25 |
| 9 | 51 | 36 | 39 |

Un coût plus bas est meilleur. L’énoncé indique que les optima sont **59** pour l’instance 2 et **22** pour l’instance 7.

## Essais à budget égal

La pondération temporelle a été comparée au comptage uniforme avec deux graines de compilation Qiskit et 2 010 évaluations par exécution. La graine de recherche est restée à 7.

| Instance | Graine de compilation | Poids uniformes | Pondération temporelle |
|---|---:|---:|---:|
| 3 | 7 | 114 | 114 |
| 3 | 17 | 115 | 115 |
| 8 | 7 | 25 | 24 |
| 8 | 17 | 24 | 24 |

L'essai sans répétition des échanges simples, à graine de compilation fixe et à 2 010 évaluations, a donné **114 → 116** sur la 3, **317 → 309** sur la 5 et **25 → 25** sur la 8. Les coûts de la 7 et de la 9 sont restés à 22 et 42 dans cet essai. Cette variante a été testée dans une copie temporaire.

### Recuit simulé en fin d'affinage, variante écartée

L'essai a remplacé les deux dernières descentes d'affinage par du recuit simulé. Chaque passage disposait des mêmes 124 essais. La température initiale était de 3, multipliée par 0,97 après chaque essai. Une hausse de coût `Δ` était acceptée avec la probabilité `exp(-Δ/T)`. [Métaheuristiques, partie 1, pages PDF 29 à 33](documents/Graphe/TEAMS-META-Partie1.pdf)

| Instance | Graine de compilation | Huit descentes | Six descentes et deux recuits |
|---|---:|---:|---:|
| 3 | 7 | 114 | 118 |
| 5 | 7 | 313 | 313 |
| 8 | 7 | 24 | 26 |
| 8 | 17 | 24 | 24 |

Le meilleur coût n'a baissé dans aucun des quatre essais. La version utilisée pour les prochains exports conserve les huit descentes.

## Pistes à tester

- **Choisir les échanges à évaluer avec le graphe.** Prélever quelques échanges, calculer leur effet sur la pénalité de distance et évaluer en priorité les plus prometteurs avec `fitness`. Alterner avec des essais aléatoires pour explorer aussi des échanges peu favorables selon la pénalité. Cette piste permet de tester une autre utilisation du budget sur l'instance 5. [Métaheuristiques, partie 1, pages PDF 22 et 26](documents/Graphe/TEAMS-META-Partie1.pdf) · [Plus courts chemins, page PDF 62](documents/Graphe/TEAMS-OC-3.pdf)

Tester une modification à la fois, avec 2 010 appels à `fitness` par instance et les mêmes graines de recherche et de compilation pour chaque paire d'essais. Avant de renouveler les exports, vérifier les résultats sur les neuf instances avec les mêmes paramètres.

## Exécution et rendu

Installer Qiskit 1.2.4 dans l'environnement Python utilisé. Dans `src/StudentCode.py`, choisir une valeur de 1 à 9 pour `instance_num`, puis lancer depuis la racine du dépôt.

```sh
python src/StudentCode.py
```

Le chargeur fourni utilise un chemin Windows. Si le lancement échoue sur macOS ou Linux avec `FileNotFoundError`, remplacer localement la définition de `qasmfile` dans `src/source.py` par `qasmfile = f"./Instances/Instance_{instance_num}.qasm"` pour le lancement depuis la racine. Garder cette correction locale en dehors des commits.

Le script écrit `solutions/Groupe7_Challenge_<numéro>.txt` à la racine du dépôt. Le fichier contient une ligne avec les `n` numéros du placement suivis du coût, tous séparés par des espaces. Relancer la même instance remplace son fichier. [Placements exportés et coûts](README.md#solutions-du-groupe-7)
