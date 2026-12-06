# Groupe 7 · Descente à départs multiples sur exp/tom

[Guide illustré et modèle mathématique](algorithm.md) · [Fichiers de rendu](README.md#solutions-du-groupe-7)

## Objectif

Associer les `n` qubits logiques à `n` qubits physiques distincts parmi les `m` disponibles. Le score à minimiser est la profondeur du circuit renvoyée par `fitness` après compilation.

## Algorithme retenu

| Étape | Règle commune aux neuf instances | Budget |
|---|---|---:|
| Départs | Un placement direct, quatre placements aléatoires et cinq départs guidés par le graphe. Chaque départ lance une descente. | 1 010 évaluations |
| Affinage | Huit nouvelles descentes depuis des variantes du meilleur placement, obtenues par deux à quatre échanges. | 1 000 évaluations |
| Export | Écrire le meilleur placement observé avec le coût renvoyé par `fitness`. | 2 010 évaluations au total |

La construction guidée conserve jusqu'à **64 placements partiels** par étape et propose **quatre candidats complets** par départ. Deux départs traitent les groupes de qubits l’un après l’autre. Les deux derniers donnent un poids double aux interactions de la première moitié du circuit. La [construction pas à pas](algorithm.md#3-chaque-fonction-de-studentcodepy) détaille les choix.

La descente essaie chaque échange simple au plus une fois pour un placement courant, puis remélange la liste lorsqu’elle accepte une amélioration. Après 20 échecs ou à l’épuisement de la liste, elle essaie un double échange. Chaque candidat évalué compte pour un appel à `fitness`.

La graine Python `SEED = 7` fixe les tirages de la recherche. Les lancements normaux utilisent la compilation Qiskit fournie. Les graines Qiskit indiquées plus bas servent aux comparaisons contrôlées.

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

Ce tableau répond à la question « qu’a donné le dernier lancement complet ? ». Les tableaux d’essais ci-dessous répondent à une autre question. Ils comparent des variantes avec des graines fixées et, pour les essais de stabilité, utilisent des graines de vérification distinctes.

## Essais à budget égal

Les essais qui ont conduit à la version retenue sont les **départs par groupes**, la **pondération du début du circuit** et les **échanges simples sans répétition sur toute la recherche**. La largeur 64 et les huit passages d’affinage ont été conservés après les comparaisons avec 128 et 3 010 évaluations. Les sections suivantes donnent les résultats et le protocole de chaque essai.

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

### Largeur du faisceau à budget fixe

Chaque version évalue quatre candidats complets par départ guidé et dispose de 2 010 appels à `fitness`. Les médianes comparent les trois mêmes graines Qiskit (7, 17 et 27). Le temps CPU mesure les cinq constructions guidées, compilation exclue, et correspond à la médiane de cinq mesures par largeur. Le test de score s'arrête sur les instances 2 et 7 dès qu'il atteint leur optimum connu.

| Instance | Coût médian, 64 | Coût médian, 128 | Construction à 64 (ms) | Construction à 128 (ms) |
|---|---:|---:|---:|---:|
| 1 | 32 | 30 | 17 | 35 |
| 2 | 59 | 59 | 21 | 44 |
| 3 | 108 | 110 | 21 | 43 |
| 4 | 30 | 29 | 30 | 67 |
| 5 | 313 | 315 | 27 | 58 |
| 6 | 25 | 28 | 27 | 59 |
| 7 | 22 | 22 | 50 | 133 |
| 8 | 23 | 21 | 49 | 120 |
| 9 | 42 | 42 | 58 | 140 |

La largeur 128 améliore trois médianes, en dégrade trois et en laisse trois stables. La construction médiane sur les neuf instances passe de **27,4 à 58,8 ms**. La largeur **64** est retenue pour toutes les instances et sert de base au test d'affinage prolongé.

### Affinage prolongé à 3 010 évaluations

Avec un faisceau de 64, chaque exécution relève le meilleur coût après huit passages d'affinage, à **2 010 évaluations**, puis continue pendant huit passages supplémentaires jusqu'à **3 010 évaluations**. Les mêmes trois graines Qiskit sont utilisées. Les instances 2 et 7 atteignent leur optimum connu et le test s'arrête à ce score.

| Instance | Coût médian à 2 010 | Coût médian à 3 010 | Temps supplémentaire médian (s) |
|---|---:|---:|---:|
| 1 | 32 | 32 | 19,9 |
| 2 | 59 | 59 | — |
| 3 | 108 | 108 | 54,9 |
| 4 | 30 | 30 | 17,3 |
| 5 | 313 | 313 | 78,5 |
| 6 | 25 | 25 | 24,7 |
| 7 | 22 | 22 | — |
| 8 | 23 | 23 | 30,2 |
| 9 | 42 | 42 | 25,1 |

Aucune des **21 exécutions prolongées** n'améliore son score. Les 1 000 évaluations supplémentaires prennent **25,1 s en médiane**, soit **49,6 % de temps en plus** par rapport aux 2 010 premières évaluations. Le budget de **2 010 évaluations** et les huit passages d'affinage sont conservés.

### Départ guidé par affectation partielle

Sur le cinquième départ guidé, la construction expérimentale fixe la première moitié des qubits avec le faisceau de 64. Elle répartit les qubits restants en petits groupes dont les membres n'interagissent pas entre eux. Pour chaque groupe, elle résout une affectation de coût minimum vers les qubits physiques libres, d'après les distances vers les qubits déjà placés. Les quatre candidats complets sont évalués avec `fitness`. [Problème d'affectation, pages PDF 1 à 3](documents/Graphe/TEAMS-MCGT-FlotMaxCoutMin-Affectation.pdf)

Les deux versions ont effectué les **2 010 évaluations complètes** sur les neuf instances, avec les graines Qiskit 7, 17 et 27 et la même graine de recherche. Les médianes sont identiques sur les neuf instances. Le meilleur coût est identique dans 26 comparaisons sur 27. Sur la 4, avec la graine 17, il passe de 30 à 31. Le code de rendu conserve la construction guidée actuelle.

| Instance | Médiane actuelle | Médiane avec affectation partielle |
|---|---:|---:|
| 1 | 32 | 32 |
| 2 | 59 | 59 |
| 3 | 108 | 108 |
| 4 | 30 | 30 |
| 5 | 313 | 313 |
| 6 | 25 | 25 |
| 7 | 22 | 22 |
| 8 | 23 | 23 |
| 9 | 42 | 42 |

#### Placements distincts de coût optimal

Pour les instances 2 et 7, chaque graine a été exécutée jusqu'au bout du budget. Les placements ci-dessous sont dédoublonnés sur l'ensemble des trois graines, en comparant leur liste ordonnée de qubits physiques.

| Instance | Coût optimal connu | Placements trouvés par la version actuelle | Placements trouvés avec affectation | Nouveaux placements propres à l'affectation |
|---|---:|---:|---:|---:|
| 2 | 59 | 49 | 40 | 0 |
| 7 | 22 | 80 | 66 | 0 |

Voici deux exemples de placements différents de ceux des fichiers de rendu. Ils ont été réévalués séparément avec les trois graines.

- **Instance 2, coût 59** · `0 1 2 3 4 5 6 7 8 9 10 11 12 14 13 15`
- **Instance 7, coût 22** · `14 11 8 5 3 2 1 4 6 10 12 15 18 21 23 24 25 22 19 16`

### Sélection des placements par coût médian

La comparaison utilise les trois graines de compilation Qiskit **7, 17 et 27** pour la recherche, avec la graine Python 7. La version actuelle consacre ses 2 010 évaluations à la recherche. Les deux variantes en consacrent 1 965 à la recherche et réévaluent chacun des cinq meilleurs placements distincts sur neuf graines de sélection. Elles gardent le placement dont le coût médian est le plus bas. La deuxième variante remplace aussi les deux derniers départs d'affinage par des placements aléatoires indépendants. Les instances 2 et 7 utilisent le budget complet dans les trois versions.

Les graines de sélection sont **31, 37, 41, 43, 47, 53, 59, 61 et 67**. Après chaque recherche, les trois placements retenus sont comparés sur les mêmes neuf graines de vérification **71, 73, 79, 83, 89, 97, 101, 103 et 107**. Ces vérifications sont hors budget et leurs résultats ne sont pas utilisés pour choisir les placements. Le tableau donne, pour chaque instance, la médiane des trois médianes de vérification.

| Instance | Version actuelle | Réévaluation des finalistes | Réévaluation et deux départs indépendants |
|---|---:|---:|---:|
| 1 | 38 | 35 | 35 |
| 2 | 59 | 59 | 59 |
| 3 | 123 | 123 | 123 |
| 4 | 30 | 30 | 30 |
| 5 | 312 | 314 | 314 |
| 6 | 25 | 25 | 25 |
| 7 | 22 | 22 | 22 |
| 8 | 24 | 24 | 24 |
| 9 | 45 | 45 | 45 |

Chaque variante améliore la médiane de la 1 et dégrade celle de la 5. Les sept autres médianes restent identiques. Les deux départs indépendants ne font baisser aucune médiane supplémentaire. La version actuelle est conservée.

Sur l'instance 3, le placement de la version actuelle obtenu avec la graine de compilation 27 a donné **107** pendant la recherche. Sa recompilation sur les neuf graines de vérification donne **107 à 140**, avec une médiane de **131**. Sur les 27 vérifications de placements de la 3, un coût de 107 ou moins est observé **deux fois** avec la version actuelle et **une fois** par variante.

### Confirmation des améliorations pendant la descente

La variante conserve les **1 760 premières évaluations** de la recherche. Les deux derniers passages d'affinage se partagent les **250 évaluations restantes**. Elle réévalue d'abord le meilleur placement en trois compilations. Elle évalue ensuite chaque départ perturbé de la même façon. Si le premier score d'un voisin est inférieur ou égal au coût médian courant, elle le compile deux fois de plus, dans la limite du budget. Elle accepte le voisin si la médiane des trois mesures baisse. La règle est identique sur les neuf instances.

Les graines Qiskit **7, 17 et 27** servent à la recherche. La confirmation emploie respectivement les triplets **31, 37, 41**, **43, 47, 53** et **59, 61, 67**. Les deux versions sont vérifiées sur les mêmes neuf graines hors budget que dans l'essai de sélection par coût médian. Chaque version a exécuté ses 2 010 évaluations, y compris sur les instances 2 et 7.

| Instance | Médiane de vérification actuelle | Médiane avec confirmation |
|---|---:|---:|
| 1 | 38 | 35 |
| 2 | 59 | 59 |
| 3 | 123 | 126 |
| 4 | 30 | 33 |
| 5 | 312 | 312 |
| 6 | 25 | 25 |
| 7 | 22 | 22 |
| 8 | 24 | 24 |
| 9 | 45 | 45 |

Une médiane baisse, deux remontent et six restent identiques. Sur les 27 vérifications de placements de l'instance 3, le coût de 107 ou moins est observé deux fois avec la version actuelle et zéro fois avec la confirmation. La version actuelle est conservée.

## Pistes d'amélioration

| Priorité | Dernier lot | Objectif |
|---|---|---|
| 3 et 5 | 119 pour une référence de 108, et 313 pour une référence de 308 | Réduire les coûts sur plusieurs graines. Sur la 3, le placement qui a donné 107 avait une médiane de 131 en vérification. |
| 8 et 9 | 21 pour une référence de 17, et 40 pour une référence de 36 | Rapprocher les deux scores des références. La 9 a déjà atteint 36 dans un lot précédent. |
| 4 | 31 pour une référence de 30 | Vérifier si une amélioration générale suffit à combler le dernier point. |
| 1, 2, 6 et 7 | À la référence ou en dessous | Surveiller ces scores pendant les comparaisons. Les optima de 2 et 7 sont connus. |

**Comment trancher.** Comparer chaque changement sur les neuf instances avec les mêmes graines de recherche et de compilation, puis répéter sur plusieurs graines. Rapporter le nombre de médianes améliorées et dégradées, les écarts à la référence et le temps de calcul. Sur les instances 2 et 7, poursuivre jusqu'au bout du budget et compter les placements distincts qui atteignent le coût optimal connu.

## Exécution et rendu

Installer Qiskit 1.2.4 dans l'environnement Python utilisé.

```sh
python -m pip install qiskit==1.2.4
```

Dans `src/StudentCode.py`, choisir une valeur de 1 à 9 pour `instance_num`, puis lancer depuis la racine du dépôt.

```sh
python src/StudentCode.py
```

Le chargeur fourni utilise un chemin Windows. Si le lancement échoue sur macOS ou Linux avec `FileNotFoundError`, remplacer localement la définition de `qasmfile` dans `src/source.py` par `qasmfile = f"./Instances/Instance_{instance_num}.qasm"` pour le lancement depuis la racine. Garder cette correction locale en dehors des commits.

Le script écrit `solutions/Groupe7_Challenge_<numéro>.txt` à la racine du dépôt. Le fichier contient une ligne avec les `n` numéros du placement suivis du coût, tous séparés par des espaces. Relancer la même instance remplace son fichier. [Placements exportés et coûts](README.md#solutions-du-groupe-7)
