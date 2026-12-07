# Contexte du cours pour le projet Qubit Allocation

> Synthèse de reprise du 7 décembre 2026 : **17 PDF de `doc/Cours2/`, 748 pages**, texte extrait et examen visuel des pages, schémas, tableaux et pseudo-codes. Les références sont les **pages du PDF depuis 1**, annotations et titres compris, pas les numéros imprimés des diapositives.
> Détails, formules, pseudo-codes, précautions et inventaire : [contexte_cours_detaille.md](contexte_cours_detaille.md). Une adaptation proposée n’est ni une méthode déjà implémentée ni une performance démontrée.

## Préférence et problème réel

- **Préférence d’Eva : un algorithme simple, explicable, fondé sur les méthodes du cours et leurs combinaisons.** Ajouter un mécanisme seulement si son rôle et son bénéfice sont établis par comparaison.
- Solution : liste `x` de `n` valeurs distinctes dans `0..m-1`, `x[i]` étant le physique du virtuel `i`. Objectif unique : `F(x)=fitness(x)`, profondeur après compilation/routage Qiskit ; le placement est initial, les états peuvent ensuite être déplacés.
- Le chargement existe : `instance_selector` fournit `circuit`, `backend`, `n`, `m`. `circuit.data` conserve les opérations dans l’ordre ; `backend.target` décrit les instructions physiques ; `backend.coupling_map` décrit les connexions. Ne pas réécrire un lecteur QASM.
- Pour une estimation d’interactions, considérer **toutes les portes à deux qubits**, dont `cx`, `cz`, `cp`, `rzz`, `swap`, et exclure les barrières. Les H comptent dans la profondeur, même si elles n’exigent pas de connexion entre qubits.
- Distinguer graphe des **qubits** (interactions) et DAG des **opérations** (précédences). Les poids d’interaction et distances ne reconstituent pas exactement les effets temporels du routage.

## Méthodes du cours directement exploitables

| Méthode | Règle à conserver | Source Cours2 | Intérêt et limite pour le projet |
|---|---|---|---|
| Codage et voisinage | Définir solution, mouvement, puis voisins ; optimum local relatif au voisinage | 3.1 p. 15–19, 23–27 | Échanger deux affectations et remplacer une affectation par un physique libre |
| Descente | Accepter seulement `F(x')<F(x)` ; conserver le meilleur | 3.1 p. 20–28 | Intensification simple ; minimum local prouvé seulement après examen complet du voisinage |
| Départs multiples | Relancer depuis plusieurs solutions initiales | 3.1 p. 22 ; 2.8 p. 19 | Diversification simple et référence expérimentale |
| Recuit simulé | Accepter les améliorations et les dégradations avec `exp(-Δ/T)` ; paliers, refroidissement, meilleur séparé du courant | 3.1 p. 29–39 ; 2.8 p. 22–25 | Une évaluation par voisin proposé ; calibrer les paramètres, ne pas recopier les valeurs TSP |
| Recherche tabou | Meilleur voisin non tabou du sous-ensemble examiné, même dégradant ; mémoire FIFO de solutions ou mouvements | 3.1 p. 40–49 | Évite les retours ; plusieurs compilations par mouvement peuvent coûter cher |
| Voisinages variables, VNS | Perturber dans `N_k`, descendre depuis le point perturbé, accepter si amélioration ; varier les voisinages | 3.2 p. 2–5 | Descente + quelques échanges ; préciser changement de `k` et budget |
| GRASP | Répéter construction gloutonne randomisée adaptative puis recherche locale | 3.2 p. 6–14 | Candidat prioritaire pour une méthode lisible : score rapide pour construire, vraie fitness pour améliorer |
| RCL de GRASP | Coûts `c≤c_min+α(c_max-c_min)` ; `α=0` glouton, `α=1` aléatoire | 3.2 p. 9–13 | Recalculer les coûts incrémentaux après chaque affectation ; choisir un physique libre |
| Évolutionnaire/génétique | Population, sélection, croisement, mutation, évaluation, remplacement | 3.2 p. 15–29, 32 | Option à population ; adapter le croisement pour préserver l’unicité des valeurs |
| Mémétique | Évolutionnaire + recherche locale sur enfants ; éliminer doublons et maintenir diversité | 3.2 p. 30–31 | Hybridation explicitement enseignée, plus coûteuse à construire et à évaluer |
| Colonies de fourmis | Construction probabiliste guidée par visibilité/phéromones ; renforcement et évaporation | 3.2 p. 33–41 | Mémoire possible des affectations ; adaptation et paramètres supplémentaires |
| Hybridation | Bas/haut niveau ; relais/coopératif ; homogène/hétérogène ; domaine partiel/global | 3.2 p. 42–53 | GRASP + descente puis éventuellement VNS ; ne pas empiler toutes les méthodes |

## Graphes, modèles et méthodes exactes

| Notion ou algorithme | Source Cours2 | Usage et limite |
|---|---|---|
| Matrice/listes d’adjacence, `Head/Succ/Pred`, piles LIFO, files FIFO, tas | 1 p. 30–39 ; 1.2 p. 2–34 | Listes/dictionnaires de voisins pour graphe creux ; petite matrice de distances ; `deque`/`heapq` sont des adaptations Python |
| BFS, DFS, composantes connexes | 1.2 p. 44–64 | Groupes de qubits et distances unitaires en `O(V+E)` ; les groupes se partagent les ressources physiques |
| Tri topologique, décomposition en niveaux | 1.2 p. 35–41 | Respect des précédences dans le DAG des opérations, pas dans le graphe d’interaction |
| Composantes fortement connexes, bipartisme | 1.2 p. 62–78 | Diagnostic ; BFS à deux couleurs pour le bipartisme ; aucune réduction automatique du projet |
| Prim, Kruskal, Union-Find | 1.2 p. 79–98 | Arbre couvrant minimum ; preuve d’optimalité pour cet objectif seulement |
| BFS, Dijkstra, Floyd | 1.4 p. 13–42, 62–67 | Distancier physique : BFS répété si liens unitaires ; Dijkstra si poids non négatifs ; Floyd `O(m³)` simple pour `m≤27` |
| Bellman, FIFO, D’Esopo–Pape ; calcul sur DAG | 1.4 p. 43–61, 68–69 | Poids négatifs ou précédences ; ne pas appliquer Dijkstra aux coûts négatifs |
| Ordonnancement, plus long chemin, chemin critique | 1.4 p. 70–73 | Profondeur via le DAG ; couches ≠ somme de distances ≠ durée physique |
| Degré, centre/rayon/diamètre, éloignement, articulation, indicateurs de connexité | 1.5 p. 1–19 ; 1 p. 19 | Guider la construction : qubit sollicité vers une position favorable ; aucune garantie |
| Coloration, FFS/LFS/SLS, DSatur, backtracking | 1.4 p. 84–102 | Conflits/groupes indépendants ; coloration seule ≠ profondeur avec précédences |
| Ford–Fulkerson, graphe d’écart, flot max/coupe min, flot compatible, coût minimal | 1.6 p. 3–56 | Sous-problèmes et modélisation ; routage Qiskit ≠ flot divisible |
| Couplage biparti, chemins alternés, affectation par flot | 1.6 p. 57–71 ; 1.7 p. 1–12 | Affectation sur coûts fixes ; portes disjointes : condition nécessaire de parallélisme |
| Affectation primal-dual, coûts réduits, écarts complémentaires, unimodularité | 2.1 p. 3–30 | Résout l’affectation linéaire ; notre profondeur n’est pas une somme de coûts indépendants `c_ip` |
| Transport primal-dual | 2.2 p. 3–25 | Affectation de quantités ; intérêt indirect, ne pas fractionner un qubit logique |
| Branch-and-Bound, relaxation, bornes, élagage | 2.3 p. 1–11 | En minimisation : borne inférieure prouvée du sous-problème ≥ meilleur coût réalisable ⇒ élagage ; score de distance ≠ borne |
| Sac à dos, programmation dynamique, couverture, relaxation lagrangienne/sous-gradient, montée duale | 2.4 p. 3–96 | Leçons sur relaxation/récurrence/bornes ; pas de transposition exacte immédiate à une fitness opaque |
| TSP : modèles, sous-tours, relaxation AP, 1-arbre/Held–Karp, construction et r-opt | 2.5 p. 2–16 ; 2.6 p. 3–34 ; 2.7 p. 3–22 | Réutiliser les principes de mouvements ; mapping ≠ tournée, aucune symétrie par rotation/inversion à supposer |
| VRP : construction, échange/insertion, recuit, multicritère MOSA | 2.8 p. 3–49 | Exemple d’adaptation d’une méthode ; conserver ici l’objectif unique imposé |
| Complexité P/NP, réductions, coût des opérations, taille des données | 1.3 p. 3–15 | `m!/(m-n)!` placements ; compter les compilations ; ces notes ne prouvent pas la NP-difficulté de notre fitness |

## Adaptations proposées, à valider

- **Progression conseillée** : descente multi-départs de référence → GRASP + même descente → éventuellement GRASP + VNS. Recuit séparé comme alternative simple ; mémétique si l’on veut comparer une population. Aucun classement sans essais.
- Estimation de construction possible : `P(x)=Σ_{i<j} w_ij*d(x[i],x[j])`, éventuellement `max(0,d-1)` ; coût incrémental vers les qubits déjà placés. Cette formule et toute pondération temporelle sont **nos adaptations**, pas une méthode quantique enseignée. `F` reste le juge final.
- Représentation initiale simple : liste de longueur `n` + ensemble des physiques libres. Alternative : permutation de longueur `m`, affectations dans le préfixe ; clé de cache **seulement** `tuple(x[:n])`.
- Voisinage simple complet : `n(n-1)/2` échanges + `n(m-n)` remplacements. Un échange dans le mapping est une décision de recherche, pas une porte SWAP exécutée.
- Cache, validité, graine de recherche fixée, compteur d’appels réels, temps et meilleur coût ; arrêt au budget même au milieu d’un voisinage. La graine Python ne fixe pas Qiskit : contrôler le protocole sans modifier silencieusement le code fourni.
- Comparer sur les neuf instances à budgets et graines comparables, avec médiane/dispersion et temps ; isoler chaque ajout. Les [notes détaillées](contexte_cours_detaille.md) contiennent l’inventaire complet et les précautions de reprise.
