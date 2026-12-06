# Groupe 7 · Descente à départs multiples sur exp/tom

[Guide pas à pas et modèle mathématique](algorithm.md)

## Objectif

Associer les `n` qubits logiques à `n` qubits physiques distincts parmi les `m` disponibles. Le score à minimiser est la profondeur du circuit renvoyée par `fitness` après compilation.

## Algorithme

1. Évaluer le placement initial `[0, 1, …, n−1]`. Lancer la première descente depuis ce placement, puis alterner entre cinq départs guidés par le graphe et quatre départs aléatoires.
2. Construire les départs guidés à partir de l’ordre d’apparition des qubits et alterner le sens du parcours. Les deuxième et troisième départs traitent les groupes reliés par des interactions l’un après l’autre. Avec un seul groupe, l’ordre d’apparition suffit. Les trois premiers départs guidés comptent chaque opération à deux qubits avec un poids de 1. Les deux derniers donnent un poids de 2 aux opérations de la première moitié du circuit et de 1 aux autres. Une affectation à distance physique `d` ajoute une pénalité pondérée de `d² − 1`. Garder jusqu’à 64 placements partiels à chaque étape, puis évaluer les quatre premiers placements complets avec `fitness`.
3. Représenter le placement par une permutation des `m` qubits physiques. Les `n` premières positions donnent les qubits affectés au circuit. À chaque essai, échanger une de ces positions avec une autre position de la permutation. L'échange permute deux affectations ou attribue un qubit physique encore disponible.
4. Mélanger la liste des échanges simples et essayer chaque paire au plus une fois tant que le placement courant reste le même. Après une amélioration, reconstituer la liste pour le nouveau placement. Après 20 tentatives infructueuses ou quand la liste est épuisée, essayer un double échange sur trois positions distinctes. Un essai compte toujours pour une seule évaluation. Accepter le voisin uniquement si `fitness` baisse.
5. Affiner le meilleur placement avec huit nouvelles descentes. Avant chacune, perturber ce placement de deux, trois ou quatre échanges, puis essayer 124 voisins. Revenir à deux échanges après une amélioration et exporter le meilleur placement trouvé sur l'ensemble de la recherche.

Les neuf instances utilisent les mêmes paramètres et le même budget de 2 010 appels à `fitness`. La recherche initiale en utilise 1 010, candidats guidés compris. L'affinage en utilise 1 000. `SEED` fixe le tirage des placements et des échanges. La compilation effectuée par Qiskit peut faire varier certains scores entre deux exécutions.

### Liens avec le cours de graphes et d'optimisation combinatoire

- **Association de graphes.** Le premier graphe représente les interactions entre qubits logiques. Le second représente les connexions physiques de la machine. Le placement associe les sommets du premier graphe à des sommets distincts du second. Les portes sont exécutées dans un ordre donné, ce qui explique pourquoi deux placements aux pénalités de distance proches peuvent avoir des profondeurs différentes. [Énoncé, pages PDF 7 et 10](doc/GOC_2026_Qubit_Allocation.pdf)
- **Composantes connexes.** `component_order` suit les liens du graphe des interactions pour identifier les groupes. La construction guidée essaie de terminer l’affectation d’un groupe avant d’entamer le suivant dans deux départs. [Composantes connexes, pages PDF 56 et 57](documents/Graphe/TEAMS-0C-2.pdf)
- **Matrice des plus courts chemins.** La construction guidée utilise les distances fournies par Qiskit entre les qubits physiques. Le cours présente cette représentation sous la forme d'un distancier dans le chapitre sur l'algorithme de Floyd. La pénalité de distance sert à classer les placements partiels, puis `fitness` mesure la profondeur des candidats complets. [Optimisation combinatoire, chapitre 3, page PDF 62](documents/Graphe/TEAMS-OC-3.pdf)
- **Descente et transpositions.** `descend` essaie des échanges de positions et accepte uniquement ceux qui réduisent le coût. Les départs multiples permettent de reprendre la recherche dans d'autres régions quand une descente stagne. [Métaheuristiques, partie 1, pages PDF 20 à 22 et 26](documents/Graphe/TEAMS-META-Partie1.pdf) · [Voisinages sur les permutations, page PDF 11](documents/Graphe/FPMS-OC-8.pdf)
- **Recherche à voisinage variable.** `refine_placement` reprend la séquence du cours. On perturbe le meilleur placement, on relance une descente, puis on agrandit la perturbation en cas d'échec ou on revient à deux échanges après une amélioration. [Métaheuristiques, partie 2, pages PDF 2 à 4](documents/Graphe/TEAMS-META-Partie2.pdf) · [Pseudo-code du cours, pages PDF 30 à 32](documents/Graphe/metaheurisitque.pdf)

## Comparaison des coûts par instance

La colonne Groupe 7 donne les coûts du dernier lot dans `solutions/`, généré avec les départs par groupes de qubits et la descente sans répétition sur toute la recherche. Les neuf fichiers utilisent Qiskit 1.2.4, la graine de recherche 7 et 2 010 évaluations par instance. Les coûts IBM et Jérôme Rouzé proviennent de la dernière diapositive de l’énoncé. [Énoncé du projet, page PDF 15](doc/GOC_2026_Qubit_Allocation.pdf)

| Instance | IBM (SABRE) | Jérôme Rouzé (GRASP) | Groupe 7 (dernier lancement) |
|---|---:|---:|---:|
| 1 | 50 | 31 | 30 |
| 2 | 59 | 59 | 59 |
| 3 | 108 | 113 | 119 |
| 4 | 35 | 30 | 31 |
| 5 | 323 | 308 | 313 |
| 6 | 25 | 25 | 25 |
| 7 | 22 | 22 | 22 |
| 8 | 17 | 17 | 21 |
| 9 | 51 | 36 | 40 |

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

### Classement des échanges par distance, variante testée

Un essai simple sur deux choisissait parmi huit transpositions distinctes tirées au hasard. La sélection évaluait la variation de pénalité seulement sur les arêtes touchées par les qubits déplacés. Le meilleur candidat selon cette pénalité passait ensuite une seule fois dans `fitness`. Les échanges aléatoires et les doubles échanges restaient présents.

| Instance | Graine Qiskit | Descente actuelle | Avec classement par distance |
|---|---:|---:|---:|
| 3 | 7 | 114 | 118 |
| 5 | 7 | 313 | 314 |
| 5 | 17 | 317 | 318 |
| 8 | 7 | 24 | 22 |

Chaque exécution a utilisé 2 010 évaluations. Le classement améliore l'instance 8 sur cet essai, tandis que les scores remontent sur la 3 et sur les deux essais de la 5. La version commune conserve la descente actuelle.

### Départs guidés par groupes de qubits

Deux départs ont traité les composantes connexes l’une après l’autre, dans un ordre puis dans l’autre. Les deux versions ont utilisé 2 010 évaluations par instance et les mêmes graines Qiskit dans chaque comparaison.

| Instance | Graine Qiskit | Ordre d’apparition | Avec groupes |
|---|---:|---:|---:|
| 6 | 7 | 28 | 28 |
| 6 | 17 | 28 | 28 |
| 8 | 7 | 24 | 22 |
| 8 | 17 | 24 | 21 |

Ce changement est conservé dans le code. Sur les sept autres instances, un test avec une fonction de coût fixe a confirmé que les deux versions évaluent les mêmes placements dans le même ordre.

### Tabou et échanges sans répétition sur deux passages d'affinage

Les quatre variantes partagent les six premières descentes d'affinage. Sur les deux derniers passages, la variante tabou choisit le meilleur de quatre voisins autorisés et mémorise les sept derniers placements. La descente sans répétition mélange les échanges simples et essaie chaque paire au plus une fois tant que le placement courant reste le même. La version mixte lance une descente sans répétition, puis une recherche tabou. [Recherche tabou, pages PDF 40 à 44](documents/Graphe/TEAMS-META-Partie1.pdf)

Le tableau donne les médianes sur les graines de compilation Qiskit 7, 17 et 27. La graine de recherche est 7, et chaque variante dispose de 2 010 évaluations. Pour les instances 2 et 7, le test s'arrête dès que la partie commune atteint l'optimum connu, puisque chaque variante conserve ce score.

| Instance | Descente avec répétition | Deux passages tabous | Deux passages sans répétition | Un passage de chaque |
|---|---:|---:|---:|---:|
| 1 | 32 | 32 | 32 | 32 |
| 2 | 59 | 59 | 59 | 59 |
| 3 | 115 | 118 | 115 | 115 |
| 4 | 31 | 31 | 31 | 31 |
| 5 | 317 | 317 | 317 | 317 |
| 6 | 28 | 28 | 28 | 28 |
| 7 | 22 | 22 | 22 | 22 |
| 8 | 21 | 21 | 21 | 21 |
| 9 | 36 | 36 | 36 | 36 |

Les échanges sans répétition améliorent deux essais sur la 1 (34 à 33 et 32 à 30), avec une médiane identique à la référence. Le tabou dégrade deux essais sur la 3, dont la médiane passe de 115 à 118. La variante mixte ne baisse aucune médiane.

### Échanges sans répétition sur toute la recherche

La variante du premier essai a aussi été relancée en remplaçant toutes les descentes, y compris les départs et l'affinage. La comparaison emploie les mêmes trois graines Qiskit et le même budget. Les instances 2 et 7 ont de nouveau atteint leur optimum connu.

| Instance | Médiane avec répétition | Médiane sans répétition | Essais améliorés sur 3 |
|---|---:|---:|---:|
| 1 | 32 | 32 | 1 |
| 2 | 59 | 59 | 0 |
| 3 | 115 | 108 | 2 |
| 4 | 31 | 30 | 2 |
| 5 | 317 | 313 | 3 |
| 6 | 28 | 25 | 3 |
| 7 | 22 | 22 | 0 |
| 8 | 21 | 23 | 0 |
| 9 | 36 | 42 | 0 |

Sur la 3, les trois paires de scores sont **114 → 116**, **115 → 108** et **116 → 107**. Sur la 5, le coût de **309** est reproduit avec la graine 7 et les deux autres graines confirment un gain (**317 → 313** et **317 → 314**). La variante améliore quatre médianes et en dégrade deux. C'est l'option retenue, car elle améliore le plus d'instances. Elle s'applique à tous les départs et à l'affinage sur les neuf instances.

## Pistes d'amélioration

| Priorité | Dernier lot | Objectif |
|---|---|---|
| 3 et 5 | 119 pour une référence de 108, et 313 pour une référence de 308 | Retrouver plus régulièrement les coûts de 107 et 309 obtenus lors d’essais contrôlés. |
| 8 et 9 | 21 pour une référence de 17, et 40 pour une référence de 36 | Rapprocher les deux scores des références. La 9 a déjà atteint 36 dans un lot précédent. |
| 4 | 31 pour une référence de 30 | Vérifier si une amélioration générale suffit à combler le dernier point. |
| 1, 2, 6 et 7 | À la référence ou en dessous | Surveiller ces scores pendant les comparaisons. Les optima de 2 et 7 sont connus. |

1. **Élargir la construction guidée à budget fixe.** Passer `BEAM_WIDTH` de 64 à 128 pour conserver davantage de placements partiels à chaque étape. Garder quatre candidats complets évalués par départ guidé et **2 010 appels à `fitness`**. Mesurer si la diversité supplémentaire améliore les scores médians et combien de temps prend la construction. Garder la même largeur sur les neuf instances. [Matrice des plus courts chemins, page PDF 62](documents/Graphe/TEAMS-OC-3.pdf)
2. **Mesurer le gain d’un affinage plus long.** Passer de huit à seize descentes d’affinage, avec 125 évaluations par passage, soit **3 010 au total**. Comparer dans le même lancement le coût après 2 010 évaluations et après 3 010. Le programme continue depuis le meilleur placement déjà trouvé. On peut ainsi attribuer un gain aux 1 000 évaluations supplémentaires et mesurer le temps qu’elles coûtent. [Recherche à voisinage variable, pages PDF 2 à 4](documents/Graphe/TEAMS-META-Partie2.pdf)
3. **Construire un départ par affectation partielle.** Après avoir fixé quelques qubits, choisir un groupe de qubits logiques non encore placés qui n'interagissent pas entre eux. Pour chaque qubit du groupe, calculer le coût des emplacements libres d'après ses liens avec les qubits déjà placés. Un problème d’affectation attribue alors des emplacements distincts au groupe. Tester cette construction à la place d’un départ guidé et conserver `fitness` pour évaluer la solution complète. [Problème d'affectation, pages PDF 1 à 3](documents/Graphe/TEAMS-MCGT-FlotMaxCoutMin-Affectation.pdf)

**Comment trancher.** Commencer par élargir le faisceau, une modification isolée à budget fixe. Comparer les versions sur les neuf instances avec les mêmes graines de recherche et de compilation, puis répéter sur plusieurs graines. Rapporter le nombre de médianes améliorées et dégradées, les écarts à la référence et le temps de calcul. Tester le budget supplémentaire dans une comparaison séparée.

## Exécution et rendu

Installer Qiskit 1.2.4 dans l'environnement Python utilisé. Dans `src/StudentCode.py`, choisir une valeur de 1 à 9 pour `instance_num`, puis lancer depuis la racine du dépôt.

```sh
python src/StudentCode.py
```

Le chargeur fourni utilise un chemin Windows. Si le lancement échoue sur macOS ou Linux avec `FileNotFoundError`, remplacer localement la définition de `qasmfile` dans `src/source.py` par `qasmfile = f"./Instances/Instance_{instance_num}.qasm"` pour le lancement depuis la racine. Garder cette correction locale en dehors des commits.

Le script écrit `solutions/Groupe7_Challenge_<numéro>.txt` à la racine du dépôt. Le fichier contient une ligne avec les `n` numéros du placement suivis du coût, tous séparés par des espaces. Relancer la même instance remplace son fichier. [Placements exportés et coûts](README.md#solutions-du-groupe-7)
