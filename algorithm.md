# Comment fonctionne l’algorithme du groupe 7

## 1. Le problème, sans prérequis

Un **circuit quantique** est une suite d’opérations, appelées **portes**. Une porte peut agir sur un seul qubit ou sur plusieurs. Les **qubits logiques** sont ceux que le circuit nomme. Les **qubits physiques** sont ceux disponibles sur la machine. Certaines portes entre deux qubits physiques exigent une connexion directe entre eux.

On choisit où placer chaque qubit logique **au départ**. Si deux qubits qui doivent interagir sont éloignés, le compilateur peut ajouter des opérations pour déplacer leurs états le long des connexions de la machine. C’est le **routage**. Un bon placement initial peut réduire ces opérations et permettre de terminer le circuit en moins d’étapes successives. [Énoncé du projet, pages PDF 2 et 7 à 10](doc/GOC_2026_Qubit_Allocation.pdf)

Voici ce que représente le placement `[2, 0, 4]` avec **3 qubits logiques** et **5 qubits physiques**.

| Qubit logique | 0 | 1 | 2 |
|---|---:|---:|---:|
| Qubit physique | 2 | 0 | 4 |

Les qubits physiques 1 et 3 sont libres au départ. Le placement `[2, 0, 2]` est invalide, car il affecte deux qubits logiques au qubit physique 2. L’ordre compte aussi. Par exemple, `[2, 0, 4]` et `[0, 2, 4]` sont deux placements différents.

## 2. Le modèle mathématique

### Les placements possibles

Soient `n` le nombre de qubits logiques et `m` le nombre de qubits physiques, avec `n ≤ m`. Un placement $x$ associe au qubit logique $i$ un numéro physique $x_i$.

$$
x=(x_0,\ldots,x_{n-1}),
\qquad x_i\in\{0,\ldots,m-1\},
\qquad x_i\ne x_j\ \text{si } i\ne j.
$$

Cette règle d’unicité s’appelle une **affectation injective**. Pour le premier qubit, il y a $m$ choix. Pour le suivant, il en reste $m-1$, et ainsi de suite. Il y a donc $m!/(m-n)!$ placements possibles. Avec $n=3$ et $m=5$, cela fait $5\times4\times3=60$ placements. Pour l’instance 1, avec $n=12$ et $m=16$, il y en a déjà **871 782 912 000**. Le programme sélectionne des candidats à évaluer en respectant un budget. [Énoncé du projet, pages PDF 2 et 15](doc/GOC_2026_Qubit_Allocation.pdf)

### Le score à minimiser

On note $F(x)$ le résultat de `fitness(x)`. Ce score est la **profondeur du circuit compilé** depuis le placement $x$. La profondeur mesure le nombre de couches successives d’opérations en tenant compte de leurs dépendances. Deux opérations indépendantes sur des qubits distincts peuvent appartenir à la même couche. Une profondeur plus faible donne un meilleur score.

$$
\underset{x\ \text{admissible}}{\operatorname{minimiser}}\quad F(x).
$$

En interne, la recherche prolonge chaque placement en une permutation de longueur `m`. Les `n` premières positions constituent le placement et les suivantes contiennent les qubits physiques libres. Par exemple, `[2, 0, 4, 1, 3]` représente `[2, 0, 4]` avec les qubits libres 1 et 3. Seul le préfixe de longueur `n` est transmis à `fitness`. [Rôle de `fitness_inner`](src/source.py#L125)

### Les graphes aident à choisir des candidats

Un **graphe** contient des sommets et des liens entre eux, appelés **arêtes**. Le programme utilise deux graphes.

| Graphe | Sommets | Arêtes et poids |
|---|---|---|
| Interactions du circuit | Qubits logiques | Une arête relie deux qubits qui participent ensemble à une porte. Son poids $w_{ij}$ compte ces portes. |
| Connexions de la machine | Qubits physiques | Une arête représente une connexion directe. La distance $d(a,b)$ compte les connexions sur le plus court chemin entre $a$ et $b$. |

Pour une paire logique $(i,j)$, le programme préfère les placements où $x_i$ et $x_j$ sont proches, surtout si les deux qubits interagissent souvent. Il calcule ainsi la **pénalité de construction** $P(x)$.

$$
P(x)=\sum_{i<j} w_{ij}\bigl(d(x_i,x_j)^2-1\bigr).
$$

Une connexion directe a une distance de 1 et contribue 0. Une distance de 2 contribue $3w_{ij}$, et une distance de 3 contribue $8w_{ij}$. Le carré pénalise donc davantage les longues distances. La matrice des distances est fournie par Qiskit. Le cours présente cette représentation dans le chapitre sur l’algorithme de Floyd. [Plus courts chemins, page PDF 62](documents/Graphe/TEAMS-OC-3.pdf)

**Exemple.** Sur une machine en chaîne `0 — 1 — 2 — 3 — 4`, supposons que les qubits logiques 0 et 1 interagissent deux fois, et que 0 et 2 interagissent une fois.

| Placement | Distances pour les paires 0–1 et 0–2 | Calcul de $P$ |
|---|---|---:|
| `[0, 1, 2]` | 1 et 2 | $2(1^2-1)+1(2^2-1)=3$ |
| `[1, 0, 2]` | 1 et 1 | $2(1^2-1)+1(1^2-1)=0$ |

La construction par graphe donne la priorité à `[1, 0, 2]`. Une fois les candidats construits, **seul $F(x)$ décide** de leur classement. La compilation tient compte des dépendances des portes et du déplacement des qubits pendant le routage. La pénalité $P(x)$ sert de guide. [Association de graphes et ordre des opérations, pages PDF 7 à 10](doc/GOC_2026_Qubit_Allocation.pdf)

## 3. Chaque fonction de `StudentCode.py`

Le programme enchaîne les étapes suivantes.

```text
Charger l’instance → choisir plusieurs placements de départ
→ améliorer chacun par des échanges → affiner le meilleur
→ écrire son placement et son coût
```

### `fitness(mapping)` · évaluer un placement

Cette fonction reçoit les `n` qubits physiques choisis dans l’ordre des qubits logiques. Elle transmet le placement, le circuit et la machine à `fitness_inner`. Qiskit compile le circuit à partir de cette affectation et la fonction renvoie sa profondeur. C’est l’évaluation qui compte pour le budget, les décisions de la descente et le score du fichier final. [Fonction dans StudentCode.py](src/StudentCode.py#L13) · [Calcul fourni](src/source.py#L125)

### `circuit_interactions()` · relever qui interagit avec qui

La fonction lit les instructions du circuit dans leur ordre d’apparition. Pour chaque porte sur exactement deux qubits, elle incrémente le poids de la paire dans les deux sens. Elle écarte les barrières, qui servent à marquer des séparations dans le circuit. Elle renvoie quatre éléments.

- `weights` compte chaque interaction avec un poids de 1.
- `early_weights` compte avec un poids de 2 les portes à deux qubits situées avant le milieu de la liste complète des instructions, et avec un poids de 1 les autres. Une paire utilisée une fois au début et deux fois ensuite a donc un poids de 3 dans `weights` et de 4 dans `early_weights`.
- `order` donne l’ordre de première apparition des qubits dans ces interactions.
- `isolated` contient les qubits sans interaction à deux qubits. La construction les place en dernier.

L’ordre de placement et les poids ont des rôles distincts. L’ordre indique **quel qubit placer ensuite**. Les poids indiquent **quels liens privilégier** quand plusieurs qubits physiques sont disponibles. [Fonction dans StudentCode.py](src/StudentCode.py#L53)

### `component_order(order, weights)` · regrouper les qubits qui interagissent

Une **composante connexe** est un groupe de qubits reliés par une suite d’interactions. Par exemple, si A interagit avec B et B avec C, les trois appartiennent au même groupe. La fonction part d’un qubit, suit ses liens jusqu’à avoir visité tout son groupe, puis recommence sur les qubits restants.

Elle garde l’ordre d’apparition des qubits à l’intérieur de chaque groupe et trie les groupes du plus grand au plus petit. Deux départs guidés utilisent cette liste et son inverse. Les qubits isolés sont toujours ajoutés à la fin par `search_placement`. Avec un seul groupe, on retrouve l’ordre d’origine. [Fonction dans StudentCode.py](src/StudentCode.py#L79) · [Composantes connexes, pages PDF 56 et 57](documents/Graphe/TEAMS-0C-2.pdf)

### `graph_candidates(order, weights, penalties, rng)` · construire des départs guidés

Au départ, toutes les positions logiques valent `-1`, ce qui signifie « encore libre ». La fonction choisit le prochain qubit logique selon `order`, puis essaie chaque qubit physique encore disponible. À chaque choix, elle ajoute la pénalité des interactions avec les qubits déjà placés.

Si le prochain qubit logique est $i$ et qu’on l’essaie sur le qubit physique $a$, on ajoute la pénalité suivante.

$$
\Delta P=\sum_{j\ \text{déjà placé}} w_{ij}\bigl(d(a,x_j)^2-1\bigr).
$$

Chaque arête est comptée une fois, au moment où son deuxième sommet est placé. Après chaque qubit, la fonction garde au maximum **64 placements partiels**. On appelle cela une **recherche en faisceau**. Garder plusieurs choix laisse la possibilité de reprendre un placement partiel qui semble moins intéressant au début et qui s’avère meilleur une fois complété. La pénalité sert de premier critère de tri et un tirage départage les égalités.

À la fin, la fonction rend au maximum **quatre placements complets** et ajoute à chacun la liste des qubits physiques libres. `search_placement` appelle ensuite `fitness` sur ces quatre candidats. [Fonction dans StudentCode.py](src/StudentCode.py#L104)

### `descend(placement, cost, trials, rng)` · améliorer un départ

Une **transposition** est l’échange de deux positions. La fonction construit et mélange la liste des paires admissibles. Dans chaque paire, au moins une position est affectée. Si les deux le sont, deux qubits logiques échangent leurs emplacements. Si l’une est libre, un seul qubit logique change de qubit physique. Comme la liste est une permutation, les numéros restent distincts après l’échange.

Par exemple, dans `[2, 0, 4, 1, 3]`, échanger les positions 1 et 3 donne `[2, 1, 4, 0, 3]`. Pour `fitness`, le placement passe donc de `[2, 0, 4]` à `[2, 1, 4]`.

La descente retire chaque paire après l’avoir essayée et garde un voisin $x'$ uniquement si $F(x')<F(x)$. Après une amélioration, elle remélange la liste complète pour explorer les voisins du nouveau placement. Après 20 échecs consécutifs ou quand la liste est épuisée, elle propose un double échange sur trois positions distinctes et évalue le résultat une seule fois. Le mot **voisinage** désigne l’ensemble des placements qu’un type de mouvement permet d’atteindre. Pour un placement donné, il existe $n(n-1)/2$ échanges entre deux affectations et $n(m-n)$ échanges entre une affectation et une position libre. [Fonction dans StudentCode.py](src/StudentCode.py#L145) · [Voisinages sur les permutations, page PDF 11](documents/Graphe/FPMS-OC-8.pdf)

### `refine_placement(best, best_cost)` · repartir près du meilleur

La fonction reçoit la meilleure solution trouvée jusque-là et lance **huit passages**, chacun en trois étapes.

1. Copier le meilleur placement et appliquer deux, trois ou quatre échanges **avant de l’évaluer**. Le point de départ ainsi obtenu peut avoir un coût plus élevé.
2. Évaluer ce nouveau départ, puis lancer une descente de 124 essais.
3. Si le résultat améliore le meilleur connu, le garder et revenir à deux échanges. Sinon, garder le meilleur connu et passer à la taille suivante de perturbation. Après quatre échanges, revenir à deux.

La perturbation permet d’atteindre une zone que la descente stricte pourrait manquer. C’est l’idée de **recherche à voisinage variable** vue au cours. [Fonction dans StudentCode.py](src/StudentCode.py#L181) · [Pseudo-code du cours, pages PDF 30 à 32](documents/Graphe/metaheurisitque.pdf)

### `search_placement()` · répartir le budget et choisir la solution finale

Cette fonction coordonne l’ensemble. Elle évalue d’abord le placement direct `[0, 1, …, n−1]`, puis calcule les graphes et la matrice des pénalités. Chaque départ lance sa propre descente.

| Types de départ | Nombre | Évaluations du départ et des voisins |
|---|---:|---|
| Placement direct | 1 | Coût déjà calculé au début, puis 100 voisins |
| Placements aléatoires | 4 | 1 candidat, puis 100 voisins |
| Placements construits avec le graphe | 5 | 4 candidats, puis 97 voisins |

Les cinq départs guidés alternent le sens du parcours des interactions. Les deuxième et troisième traitent les groupes l’un après l’autre. Les trois premiers utilisent le comptage uniforme, les deux derniers le comptage qui favorise le début du circuit. Pour chaque départ, seul le candidat de plus faible profondeur lance la descente. Le meilleur résultat passe ensuite à l’affinage.

$$
10\times101+8\times(1+124)=2\,010\ \text{évaluations de }F.
$$

La fonction renvoie le placement optimisé, le meilleur coût observé et le coût du placement direct. Le programme utilise le placement direct comme résultat de référence et conserve toujours le meilleur coût **observé pendant ce lancement**. La graine Python fixe les tirages de la recherche. Qiskit peut faire varier le score d’un lancement à l’autre. Tous les départs et les huit passages d’affinage utilisent la même descente sans répétition sur les neuf instances. [Fonction dans StudentCode.py](src/StudentCode.py#L204)

### Chargement et export

`instance_selector(instance_num)`, fourni dans `source.py`, lit le fichier de circuit, choisit la machine simulée qui lui correspond et renvoie la machine, le circuit, `n` et `m`. Le bloc final de `StudentCode.py` lance la recherche, puis écrit le placement suivi de son coût sur une ligne dans `solutions/Groupe7_Challenge_<numéro>.txt`. Par exemple, pour le placement fictif `[2, 0, 4]` et le coût 37, la ligne serait `2 0 4 37`. [Chargement de l’instance](src/source.py#L104) · [Export](src/StudentCode.py#L256)

Les scores mesurés et les variantes essayées sont consignés dans les documents du dépôt. [Derniers placements exportés](README.md#solutions-du-groupe-7) · [Comparaison et pistes d’amélioration](EXP_TOM.md)
