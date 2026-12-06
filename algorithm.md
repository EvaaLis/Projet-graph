# Comment fonctionne l’algorithme du groupe 7

Le programme choisit **où placer les qubits au début d’un circuit quantique**. Il essaie plusieurs points de départ, les améliore par échanges et exporte le placement de plus faible profondeur qu’il a observé. La méthode et le budget de **2 010 évaluations** sont communs aux neuf instances.

## Le parcours d’un résultat

```mermaid
flowchart TD
    A["Charger le circuit et les connexions de la machine"]
    B["Préparer 10 départs · 1 direct, 4 aléatoires et 5 guidés"]
    C["Améliorer chaque départ par échanges"]
    D["Repartir 8 fois près du meilleur placement"]
    E["Exporter le placement et son coût"]
    A --> B --> C --> D --> E
```

Le reste du guide suit un exemple à trois qubits, puis reprend chaque fonction du [programme](src/StudentCode.py).

## 1. Le problème, sans prérequis

Un **circuit quantique** est une suite d’opérations, appelées **portes**. Une porte peut agir sur un seul qubit ou sur plusieurs. Les **qubits logiques** sont ceux que le circuit nomme. Les **qubits physiques** sont ceux disponibles sur la machine. Certaines portes entre deux qubits physiques exigent une connexion directe entre eux.

On choisit où placer chaque qubit logique **au départ**. Si deux qubits qui doivent interagir sont éloignés, le compilateur peut ajouter des opérations pour déplacer leurs états le long des connexions de la machine. C’est le **routage**. Un bon placement initial peut réduire ces opérations et permettre de terminer le circuit en moins d’étapes successives. [Énoncé du projet, pages PDF 2 et 7 à 10](doc/GOC_2026_Qubit_Allocation.pdf)

Voici ce que représente le placement `[2, 0, 4]` avec **3 qubits logiques** et **5 qubits physiques**.

| Qubit logique | 0 | 1 | 2 |
|---|---:|---:|---:|
| Qubit physique | 2 | 0 | 4 |

Les qubits physiques 1 et 3 sont libres au départ. Le placement `[2, 0, 2]` est invalide, car il affecte deux qubits logiques au qubit physique 2. L’ordre compte aussi. Par exemple, `[2, 0, 4]` et `[0, 2, 4]` sont deux placements différents.

### Pourquoi la profondeur compte

Imagine trois opérations. A et B utilisent des qubits distincts et peuvent se faire en parallèle. C a besoin du résultat de A. On peut donc exécuter les trois opérations en **deux couches**.

```text
Couche 1    A  ──┐
            B    │
Couche 2         C
```

Si le routage ajoute des opérations entre A et C, il peut ajouter des couches. `fitness` mesure la profondeur **après** cette adaptation à la machine.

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

**Exemple.** Dans le bloc « Interactions du circuit », chaque lien indique combien de portes concernent une paire de qubits logiques. Dans le bloc « Connexions de la machine », chaque lien indique que deux qubits physiques peuvent interagir directement.

```mermaid
flowchart LR
    subgraph logical["Interactions du circuit"]
        direction TB
        L0(("0")) ---|2 portes| L1(("1"))
        L0 ---|1 porte| L2(("2"))
    end
    subgraph physical["Connexions de la machine"]
        direction LR
        P0(("0")) --- P1(("1")) --- P2(("2")) --- P3(("3")) --- P4(("4"))
    end
```

Dans le placement `[0, 1, 2]`, le qubit logique 0 se trouve au bout de la chaîne. Pour rejoindre le qubit logique 2, il faut passer par le qubit physique 1. Dans `[1, 0, 2]`, le qubit logique 0 se trouve entre ses deux partenaires. Les deux interactions deviennent directes.

| Placement | Distances pour les paires 0–1 et 0–2 | Calcul de $P$ |
|---|---|---:|
| `[0, 1, 2]` | 1 et 2 | $2(1^2-1)+1(2^2-1)=3$ |
| `[1, 0, 2]` | 1 et 1 | $2(1^2-1)+1(1^2-1)=0$ |

La construction par graphe donne la priorité à `[1, 0, 2]`. On peut retenir deux questions pour suivre le reste du code.

| Question | Valeur utilisée |
|---|---|
| Quels placements méritent d’être essayés ? | La pénalité de distance $P(x)$, rapide à calculer. |
| Quel placement a réellement donné le meilleur score ? | La profondeur $F(x)$, mesurée après compilation avec `fitness`. |

La compilation tient compte des dépendances des portes et du déplacement des qubits pendant le routage. Deux placements de pénalité comparable peuvent donc avoir des profondeurs différentes. [Association de graphes et ordre des opérations, pages PDF 7 à 10](doc/GOC_2026_Qubit_Allocation.pdf)

## 3. Chaque fonction de `StudentCode.py`

### `fitness(mapping)` · évaluer un placement

Cette fonction reçoit les `n` qubits physiques choisis dans l’ordre des qubits logiques. Elle transmet le placement, le circuit et la machine à `fitness_inner`. Qiskit compile le circuit à partir de cette affectation et la fonction renvoie sa profondeur. C’est l’évaluation qui compte pour le budget, les décisions de la descente et le score du fichier final. [Fonction dans StudentCode.py](src/StudentCode.py#L13) · [Calcul fourni](src/source.py#L125)

### `circuit_interactions()` · relever qui interagit avec qui

La fonction lit les instructions du circuit dans leur ordre d’apparition. Pour chaque porte sur exactement deux qubits, elle incrémente le poids de la paire dans les deux sens. Elle écarte les barrières, qui servent à marquer des séparations dans le circuit. Elle renvoie quatre éléments.

- `weights` compte chaque interaction avec un poids de 1.
- `early_weights` compte avec un poids de 2 les portes à deux qubits situées avant le milieu de la liste complète des instructions, et avec un poids de 1 les autres. Une paire utilisée une fois au début et deux fois ensuite a donc un poids de 3 dans `weights` et de 4 dans `early_weights`.
- `order` donne l’ordre de première apparition des qubits dans ces interactions.
- `isolated` contient les qubits sans interaction à deux qubits. La construction les place en dernier.

L’ordre de placement et les poids ont des rôles distincts. L’ordre indique **quel qubit placer ensuite**. Les poids indiquent **quels liens privilégier** quand plusieurs qubits physiques sont disponibles. Les deux derniers départs guidés favorisent le début du circuit, au moment où le routage a encore peu déplacé les qubits. [Fonction dans StudentCode.py](src/StudentCode.py#L53)

### `component_order(order, weights)` · regrouper les qubits qui interagissent

Une **composante connexe** est un groupe de qubits reliés par une suite d’interactions. Par exemple, si A interagit avec B et B avec C, les trois appartiennent au même groupe. La fonction part d’un qubit, suit ses liens jusqu’à avoir visité tout son groupe, puis recommence sur les qubits restants.

Elle garde l’ordre d’apparition des qubits à l’intérieur de chaque groupe et trie les groupes du plus grand au plus petit. Deux départs guidés utilisent cette liste et son inverse. Par exemple, avec deux groupes entrelacés dans l’ordre `[0, 3, 1, 4, 2]`, les regrouper peut donner `[0, 1, 2, 3, 4]`. Les qubits isolés sont ajoutés à la fin par `search_placement`. Avec un seul groupe, on retrouve l’ordre d’origine. [Fonction dans StudentCode.py](src/StudentCode.py#L79) · [Composantes connexes, pages PDF 56 et 57](documents/Graphe/TEAMS-0C-2.pdf)

### `graph_candidates(order, weights, penalties, rng)` · construire des départs guidés

Au départ, toutes les positions logiques valent `-1`, ce qui signifie « encore libre ». La fonction choisit le prochain qubit logique selon `order`, puis essaie chaque qubit physique encore disponible. À chaque choix, elle ajoute la pénalité des interactions avec les qubits déjà placés.

Si le prochain qubit logique est $i$ et qu’on l’essaie sur le qubit physique $a$, on ajoute la pénalité suivante.

$$
\Delta P=\sum_{j\ \text{déjà placé}} w_{ij}\bigl(d(a,x_j)^2-1\bigr).
$$

Chaque arête est comptée une fois, au moment où son deuxième sommet est placé. Après chaque qubit, la fonction garde au maximum **64 placements partiels**. On appelle cela une **recherche en faisceau**. Garder plusieurs choix laisse la possibilité de reprendre un placement partiel qui semble moins intéressant au début et qui s’avère meilleur une fois complété. La pénalité sert de premier critère de tri et un tirage départage les égalités.

```mermaid
flowchart TD
    A["Placement vide"]
    B["Placer le prochain qubit sur chaque emplacement libre"]
    C["Classer par pénalité et garder jusqu'à 64 candidats"]
    D{"Tous les qubits sont placés ?"}
    E["Transmettre les 4 premiers candidats à search_placement"]
    F["Évaluer les 4 candidats avec fitness et retenir le meilleur départ"]
    A --> B --> C --> D
    D -->|Non| B
    D -->|Oui| E --> F
```

La fonction ajoute à chaque candidat complet la liste des qubits physiques libres. Sur les neuf instances, `search_placement` appelle `fitness` sur quatre candidats par départ guidé. [Fonction dans StudentCode.py](src/StudentCode.py#L104)

### `descend(placement, cost, trials, rng)` · améliorer un départ

Une **transposition** est l’échange de deux positions. La fonction construit et mélange la liste des paires admissibles. Dans chaque paire, au moins une position est affectée. Si les deux le sont, deux qubits logiques échangent leurs emplacements. Si l’une est libre, un seul qubit logique change de qubit physique. Comme la liste est une permutation, les numéros restent distincts après l’échange.

Par exemple, dans `[2, 0, 4, 1, 3]`, échanger les positions 1 et 3 donne `[2, 1, 4, 0, 3]`. Pour `fitness`, le placement passe donc de `[2, 0, 4]` à `[2, 1, 4]`.

```text
Positions          0  1  2     3  4
Avant l’échange   [2, 0, 4  |  1, 3]
Après l’échange   [2, 1, 4  |  0, 3]
                   affectés    libres
```

La descente retire chaque paire après l’avoir essayée et garde un voisin $x'$ uniquement si $F(x')<F(x)$. Après une amélioration, elle remélange la liste complète pour explorer les voisins du nouveau placement. Après 20 échanges simples refusés de suite ou quand la liste est épuisée, elle propose un double échange sur trois positions distinctes et évalue le résultat une seule fois. Ce double échange remet le compteur de refus à zéro. Le mot **voisinage** désigne l’ensemble des placements qu’un type de mouvement permet d’atteindre. Pour un placement donné, il existe $n(n-1)/2$ échanges entre deux affectations et $n(m-n)$ échanges entre une affectation et une position libre. [Fonction dans StudentCode.py](src/StudentCode.py#L145) · [Voisinages sur les permutations, page PDF 11](documents/Graphe/FPMS-OC-8.pdf)

```mermaid
flowchart TD
    A{"Budget restant ?"}
    B{"20 échecs ou liste épuisée ?"}
    C["Prendre une paire et la retirer de la liste"]
    D["Essayer un double échange"]
    E["Évaluer le voisin avec fitness"]
    F{"Coût plus bas ?"}
    G["Accepter et remélanger tous les échanges"]
    H["Garder le placement courant"]
    I["Renvoyer le placement atteint"]
    A -->|Oui| B
    A -->|Non| I
    B -->|Non| C --> E
    B -->|Oui| D --> E
    E --> F
    F -->|Oui| G --> A
    F -->|Non| H --> A
```

### `refine_placement(best, best_cost)` · repartir près du meilleur

La fonction reçoit la meilleure solution trouvée jusque-là et lance **huit passages**, chacun en trois étapes.

1. Copier le meilleur placement et appliquer deux, trois ou quatre échanges **avant de l’évaluer**. Le point de départ ainsi obtenu peut avoir un coût plus élevé.
2. Évaluer ce nouveau départ, puis lancer une descente de 124 essais.
3. Si le résultat améliore le meilleur connu, le garder et revenir à deux échanges. Sinon, garder le meilleur connu et passer à la taille suivante de perturbation. Après quatre échanges, revenir à deux.

La perturbation permet d’atteindre une zone que la descente stricte pourrait manquer. C’est l’idée de **recherche à voisinage variable** vue au cours. [Fonction dans StudentCode.py](src/StudentCode.py#L181) · [Pseudo-code du cours, pages PDF 30 à 32](documents/Graphe/metaheurisitque.pdf)

```text
Perturber le meilleur placement → lancer une descente → comparer au meilleur
                                                              │
                         amélioration → garder le résultat et revenir à 2 échanges
                         sinon        → garder le meilleur et passer de 2 à 3,
                                        de 3 à 4 ou de 4 à 2 échanges
```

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

Les **1 010 premières évaluations** couvrent les dix départs. Les **1 000 suivantes** servent à l’affinage. La fonction renvoie le meilleur placement observé, son coût et le coût du placement direct, qui sert de point de comparaison. Tous les départs et les huit passages d’affinage utilisent la même descente sans répétition sur les neuf instances. [Fonction dans StudentCode.py](src/StudentCode.py#L204)

### Chargement et export

`instance_selector(instance_num)`, fourni dans `source.py`, lit le fichier de circuit, choisit la machine simulée qui lui correspond et renvoie la machine, le circuit, `n` et `m`. Le bloc final de `StudentCode.py` lance la recherche, puis écrit le placement suivi de son coût sur une ligne dans `solutions/Groupe7_Challenge_<numéro>.txt`. Par exemple, pour le placement fictif `[2, 0, 4]` et le coût 37, la ligne serait `2 0 4 37`. [Chargement de l’instance](src/source.py#L104) · [Export](src/StudentCode.py#L256)

## 4. Lire les résultats

La graine Python `SEED = 7` fixe les tirages de la recherche. Pendant un lancement normal, Qiskit compile avec sa configuration fournie et sa propre part d’aléatoire. Dans les comparaisons, on fixe plusieurs graines Qiskit pour reproduire les essais et comparer les variantes dans les mêmes conditions.

Une ligne de résultat peut désigner trois mesures différentes.

| Mesure | Comment la lire |
|---|---|
| Dernier coût exporté | Le meilleur coût observé lors du dernier lancement complet de cette instance. |
| Médiane d'un essai | Un score typique sur les graines de cet essai. Certains essais mesurent séparément la stabilité avec des graines de vérification. |
| Optimum connu | Le plus petit coût possible lorsqu’il est établi. L’énoncé en donne deux, 59 sur la 2 et 22 sur la 7. |

Sur l’instance 3, le placement qui a donné 107 avec une graine de compilation a donné entre 107 et 140 lors de neuf vérifications du même placement. Cet exemple montre pourquoi les tableaux des essais indiquent les graines et la façon de calculer les scores. [Comparaison et essais](EXP_TOM.md#essais-à-budget-égal) · [Derniers fichiers exportés](README.md#solutions-du-groupe-7) · [Références de l’énoncé, page PDF 15](doc/GOC_2026_Qubit_Allocation.pdf)
