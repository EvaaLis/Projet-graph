# Groupe 7 · Descente à départs multiples sur exp/tom

[Guide pas à pas et modèle mathématique](algorithm.md)

## Objectif

Associer les `n` qubits logiques à `n` qubits physiques distincts parmi les `m` disponibles. Le score à minimiser est la profondeur du circuit renvoyée par `fitness` après compilation.

## Algorithme

1. Évaluer le placement initial `[0, 1, …, n−1]`. Lancer la première descente depuis ce placement, puis alterner entre cinq départs guidés par le graphe et quatre départs aléatoires.
2. Construire les départs guidés à partir de l’ordre d’apparition des qubits et alterner le sens du parcours. Les deuxième et troisième départs traitent les groupes reliés par des interactions l’un après l’autre. Avec un seul groupe, l’ordre d’apparition suffit. Les trois premiers départs guidés comptent chaque opération à deux qubits avec un poids de 1. Les deux derniers donnent un poids de 2 aux opérations de la première moitié du circuit et de 1 aux autres. Une affectation à distance physique `d` ajoute une pénalité pondérée de `d² − 1`. Garder jusqu’à 64 placements partiels à chaque étape, puis évaluer les quatre premiers placements complets avec `fitness`.
3. Représenter le placement par une permutation des `m` qubits physiques. Les `n` premières positions donnent les qubits affectés au circuit. À chaque essai, échanger une de ces positions avec une autre position de la permutation. L'échange permute deux affectations ou attribue un qubit physique encore disponible.
4. Après 20 échanges simples sans amélioration, essayer deux échanges d'un coup sur trois positions distinctes, puis revenir aux échanges simples. Un essai compte toujours pour une seule évaluation. Accepter le voisin uniquement si `fitness` baisse.
5. Affiner le meilleur placement avec huit nouvelles descentes. Avant chacune, perturber ce placement de deux, trois ou quatre échanges, puis essayer 124 voisins. Revenir à deux échanges après une amélioration et exporter le meilleur placement trouvé sur l'ensemble de la recherche.

Les neuf instances utilisent les mêmes paramètres et le même budget de 2 010 appels à `fitness`. La recherche initiale en utilise 1 010, candidats guidés compris. L'affinage en utilise 1 000. `SEED` fixe le tirage des placements et des échanges. La compilation effectuée par Qiskit peut faire varier certains scores entre deux exécutions.

### Liens avec le cours de graphes et d'optimisation combinatoire

- **Association de graphes.** Le premier graphe représente les interactions entre qubits logiques. Le second représente les connexions physiques de la machine. Le placement associe les sommets du premier graphe à des sommets distincts du second. Les portes sont exécutées dans un ordre donné, ce qui explique pourquoi deux placements aux pénalités de distance proches peuvent avoir des profondeurs différentes. [Énoncé, pages PDF 7 et 10](doc/GOC_2026_Qubit_Allocation.pdf)
- **Composantes connexes.** `component_order` suit les liens du graphe des interactions pour identifier les groupes. La construction guidée essaie de terminer l’affectation d’un groupe avant d’entamer le suivant dans deux départs. [Composantes connexes, pages PDF 56 et 57](documents/Graphe/TEAMS-0C-2.pdf)
- **Matrice des plus courts chemins.** La construction guidée utilise les distances fournies par Qiskit entre les qubits physiques. Le cours présente cette représentation sous la forme d'un distancier dans le chapitre sur l'algorithme de Floyd. La pénalité de distance sert à classer les placements partiels, puis `fitness` mesure la profondeur des candidats complets. [Optimisation combinatoire, chapitre 3, page PDF 62](documents/Graphe/TEAMS-OC-3.pdf)
- **Descente et transpositions.** `descend` essaie des échanges de positions et accepte uniquement ceux qui réduisent le coût. Les départs multiples permettent de reprendre la recherche dans d'autres régions quand une descente stagne. [Métaheuristiques, partie 1, pages PDF 20 à 22 et 26](documents/Graphe/TEAMS-META-Partie1.pdf) · [Voisinages sur les permutations, page PDF 11](documents/Graphe/FPMS-OC-8.pdf)
- **Recherche à voisinage variable.** `refine_placement` reprend la séquence du cours. On perturbe le meilleur placement, on relance une descente, puis on agrandit la perturbation en cas d'échec ou on revient à deux échanges après une amélioration. [Métaheuristiques, partie 2, pages PDF 2 à 4](documents/Graphe/TEAMS-META-Partie2.pdf) · [Pseudo-code du cours, pages PDF 30 à 32](documents/Graphe/metaheurisitque.pdf)

## Comparaison des coûts par instance

La colonne Groupe 7 donne les coûts du dernier lot dans `solutions/`, généré avec les départs par groupes de qubits. Les neuf fichiers utilisent Qiskit 1.2.4, la graine de recherche 7 et 2 010 évaluations par instance. Les coûts IBM et Jérôme Rouzé proviennent de la dernière diapositive de l’énoncé. [Énoncé du projet, page PDF 15](doc/GOC_2026_Qubit_Allocation.pdf)

| Instance | IBM (SABRE) | Jérôme Rouzé (GRASP) | Groupe 7 (dernier lancement) |
|---|---:|---:|---:|
| 1 | 50 | 31 | 32 |
| 2 | 59 | 59 | 59 |
| 3 | 108 | 113 | 116 |
| 4 | 35 | 30 | 31 |
| 5 | 323 | 308 | 317 |
| 6 | 25 | 25 | 28 |
| 7 | 22 | 22 | 22 |
| 8 | 17 | 17 | 21 |
| 9 | 51 | 36 | 36 |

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

## Pistes d'amélioration

Les plus grands écarts du dernier lot sont sur les instances **5** (317 contre 308) et **3** (116 contre 108). La construction par groupes a amélioré la 8 dans deux essais contrôlés. L’instance **5** a montré un gain lors de l’essai sans répétition (317 à 309 à graine de compilation fixe).

| Instance | Structure du graphe des interactions | Piste prioritaire |
|---|---|---|
| 3 | Les 45 paires possibles de ses 10 qubits interagissent. | Tester des échanges qui permettent de quitter un plateau de profondeur. |
| 5 | 148 portes à deux qubits se répartissent sur 31 paires. | Retester les échanges sans répétition sur plusieurs graines. |
| 6 | Trois groupes de 6, 4 et 4 qubits sans interaction entre groupes. | Tester une affectation partielle pour proposer d'autres placements. |
| 8 | Deux groupes de 16 et 4 qubits sans interaction entre groupes. | Confirmer sur plusieurs graines le gain des départs par groupes. |

Les tailles des groupes et les nombres de paires sont calculés à partir des opérations à deux qubits des [circuits fournis](Instances).

1. **Tester une courte recherche tabou.** Sur une partie de l'affinage, évaluer un petit lot de voisins et choisir le meilleur autorisé, même s'il a le même coût ou un coût supérieur. Garder une liste courte des placements récents pour éviter les allers-retours, et mémoriser le meilleur score séparément. Prélever son budget sur les descentes existantes et mesurer l'effet en priorité sur la 3. [Recherche tabou, pages PDF 40 à 44](documents/Graphe/TEAMS-META-Partie1.pdf)
2. **Mesurer la répétabilité des échanges sans répétition.** Reprendre la variante qui a obtenu 309 sur l'instance 5 et la comparer à la descente actuelle sur plusieurs graines. Comparer aussi l'instance 3, dont le premier essai avait donné un coût supérieur.
3. **Résoudre une petite affectation pour proposer un départ.** Après avoir fixé quelques qubits, choisir des qubits logiques restants qui n'interagissent pas entre eux. Pour chacun, calculer le coût de chaque emplacement libre à partir de ses liens avec les qubits fixés, puis résoudre l'affectation de ce groupe. Le cours donne un modèle par flot de coût minimum. Cette étape minimise le coût local de distance pour les liens pris en compte. Le placement complet reste évalué avec `fitness`. [Problème d'affectation, pages PDF 1 à 3](documents/Graphe/TEAMS-MCGT-FlotMaxCoutMin-Affectation.pdf)

**Comment comparer.** Tester une modification à la fois à **2 010 appels à `fitness` par instance**. Comparer les versions avec les mêmes graines de recherche et de compilation, puis répéter avec plusieurs graines. Relever le meilleur score, le score médian et le temps de calcul. Utiliser les instances 2 et 7, dont les optima sont connus, comme contrôles. Vérifier les neuf instances avec les mêmes paramètres avant de générer un nouveau lot d'exports.

## Exécution et rendu

Installer Qiskit 1.2.4 dans l'environnement Python utilisé. Dans `src/StudentCode.py`, choisir une valeur de 1 à 9 pour `instance_num`, puis lancer depuis la racine du dépôt.

```sh
python src/StudentCode.py
```

Le chargeur fourni utilise un chemin Windows. Si le lancement échoue sur macOS ou Linux avec `FileNotFoundError`, remplacer localement la définition de `qasmfile` dans `src/source.py` par `qasmfile = f"./Instances/Instance_{instance_num}.qasm"` pour le lancement depuis la racine. Garder cette correction locale en dehors des commits.

Le script écrit `solutions/Groupe7_Challenge_<numéro>.txt` à la racine du dépôt. Le fichier contient une ligne avec les `n` numéros du placement suivis du coût, tous séparés par des espaces. Relancer la même instance remplace son fichier. [Placements exportés et coûts](README.md#solutions-du-groupe-7)
