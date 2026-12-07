# Notes détaillées du cours — Qubit Allocation

Analyse du 7 décembre 2026. Point d’entrée court : [contexte_cours.md](contexte_cours.md).

## 1. Périmètre, traçabilité et mode d’emploi

Les 17 PDF de `doc/Cours2/` ont été examinés : extraction du texte des 748 pages, examen visuel de toutes les pages en planches, et agrandissement des pseudo-codes centraux (VNS, GRASP, tabou et formules des fourmis). Cela inclut les graphes, les tableaux, les arbres de recherche et les annotations manuscrites lisibles. Les longs exemples numériques sont résumés par leur mécanisme, sans recopier chaque calcul.

**Convention de citation :** `[H1 p. 38]` signifie la 38e page physique du PDF identifié H1 dans le tableau, comptée depuis 1. Les titres, pages manuscrites et doublons font partie de la pagination. Les numéros imprimés des diapositives sont parfois décalés ou répétés : ne pas les substituer à ces références.

**Statuts :** « Cours » = contenu réellement présent dans le support ; « Adaptation » = application proposée au projet ; « Prudence » = limite de l’analogie, ambiguïté ou correction de lecture. Les annotations d’examen ne constituent pas une consigne du projet. Les valeurs d’exemples ne sont pas des réglages optimaux pour les neuf instances.

Les anciens noms `TEAMS-*`, `FPMS-*` et les articles de factorisation figurant auparavant dans le fichier de contexte n’étaient pas l’inventaire réel de ce dossier. Ils ne sont pas marqués comme lus ici. Les liens web imprimés dans les diapositives et les ouvrages cités n’ont pas été consultés : cette synthèse porte sur les PDF locaux.

| ID | Support | Pages PDF | Statut | Repères utiles |
|---|---|---:|---|---|
| G1 | [1. Introduction.pdf](<Cours2/1. Introduction.pdf>) | 39 | Texte + visuel examinés | 9–29 définitions ; 30–39 représentations |
| G2 | [1.2. Structure De Données.pdf](<Cours2/1.2. Structure De Données.pdf>) | 98 | Texte + visuel examinés | 8–34 structures ; 35–41 niveaux ; 44–78 explorations ; 79–98 arbres |
| C | [1.3. Complexité.pdf](<Cours2/1.3. Complexité.pdf>) | 15 | Texte + visuel examinés | 3–5 coût ; 6–15 optimisation/décision et classes |
| G3 | [1.4. Chemins Optimaux.pdf](<Cours2/1.4. Chemins Optimaux.pdf>) | 102 | Texte + visuel examinés | 13–69 plus courts chemins ; 70–73 ordonnancement ; 75–102 parcours/coloration |
| G4 | [1.5. Les Indicateurs.pdf](<Cours2/1.5. Les Indicateurs.pdf>) | 20 | Texte + visuel examinés | 1–4 distances ; 7–15 indicateurs globaux ; 16–19 centralités |
| G5 | [1.6. Problèmes De Flots.pdf](<Cours2/1.6. Problèmes De Flots.pdf>) | 71 | Texte + visuel examinés | 3–45 flot maximum/compatible ; 46–56 coût minimum ; 57–71 couplages |
| G6 | [1.7. Problèmes D’affectation.pdf](<Cours2/1.7. Problèmes D’affectation.pdf>) | 13 | Texte + visuel examinés | 1 modèle ; 3–12 affectation par flot de coût minimum |
| O1 | [2.1. Affectation.pdf](<Cours2/2.1. Affectation.pdf>) | 30 | Texte + visuel examinés | 3 intégralité ; 5–10 primal-dual ; 12–30 algorithme et exemple |
| O2 | [2.2. Problèmes De Transport.pdf](<Cours2/2.2. Problèmes De Transport.pdf>) | 25 | Texte + visuel examinés | 3–11 modèle et primal-dual ; 12–25 exemple |
| O3 | [2.3. Branch-and-bound.pdf](<Cours2/2.3. Branch-and-bound.pdf>) | 12 | Texte + visuel examinés | 1–11 branchement, bornes, relaxation et élagage |
| O4 | [2.4. Problèmes De Sac À Dos.pdf](<Cours2/2.4. Problèmes De Sac À Dos.pdf>) | 97 | Texte + visuel examinés | 3–36 sac à dos ; 38–66 couverture ; 68–96 Lagrangien et dual |
| O5 | [2.5. TSP - Modélisation.pdf](<Cours2/2.5. TSP - Modélisation.pdf>) | 17 | Texte + visuel examinés | 2–16 affectation, TSP, élimination des sous-tours |
| O6 | [2.6. TSP.pdf](<Cours2/2.6. TSP.pdf>) | 34 | Texte + visuel examinés | 3–9 affectation/transport/localisation ; 10–34 TSP par AP |
| O7 | [2.7 TSP 2.pdf](<Cours2/2.7 TSP 2.pdf>) | 22 | Texte + visuel examinés | 3–17 TSP symétrique/1-arbre ; 18–22 heuristiques |
| O8 | [2.8 Tournée De Distribution.pdf](<Cours2/2.8 Tournée De Distribution.pdf>) | 49 | Texte + visuel examinés | 3–18 modèles ; 19–25 méthodes/recuit ; 26–49 application MOSA |
| H1 | [3.1 Méthodes Heuristiques.pdf](<Cours2/3.1 Méthodes Heuristiques.pdf>) | 49 | Texte + visuel examinés | 2–19 principes ; 20–28 descente ; 29–39 recuit ; 40–49 tabou |
| H2 | [3.2 Méthodes Heuristiques.pdf](<Cours2/3.2 Méthodes Heuristiques.pdf>) | 55 | Texte + visuel examinés | 2–5 VNS ; 6–14 GRASP ; 15–32 évolutionnaire ; 33–41 fourmis ; 42–53 hybridation |

Les PDF de `Cours2` sont actuellement ignorés par Git. Ces notes sont versionnables, mais une autre personne qui clone le dépôt peut devoir récupérer les supports séparément. Les empreintes en fin de document identifient les éditions analysées.

## 2. Traduire correctement le projet dans le langage du cours

### 2.1 Solution, objectif et espace de recherche

**Cours.** Optimiser revient à minimiser une fonction `f` sur un ensemble discret de solutions réalisables `Ω`. Un minimum local dépend du voisinage choisi ; il n’est pas nécessairement global. Une heuristique est spécialisée ; une métaheuristique fournit une stratégie générique à adapter. [C p. 6–12 ; H1 p. 2–6, 15]

**Application au projet.** Une solution est une injection des `n` qubits virtuels vers les `m` physiques. Elle s’écrit `x=[x_0,…,x_(n-1)]`, avec `0≤x_i<m` et `x_i≠x_j` pour `i≠j`. Le nombre de solutions est `m!/(m-n)!`. Pour `(n,m)=(12,16)`, cela représente 871 782 912 000 placements. L’énumération complète n’est donc pas une base pratique avec une compilation par placement.

`F(x)` est le résultat de la fonction fournie, profondeur du circuit compilé. Le problème ne demande pas de choisir les portes ni de réordonner arbitrairement le programme. Il demande le placement **initial** ; Qiskit gère ensuite le routage.

**Prudence.** La taille de l’espace et l’analogie avec des problèmes difficiles justifient une recherche heuristique, mais ne constituent pas une preuve formelle de NP-difficulté de la fonction précise `fitness_inner` fournie. Ne pas inventer une réduction ou une preuve d’optimalité.

### 2.2 Les trois objets à ne pas confondre

| Objet | Sommets et liens | Ce qu’il conserve | Ce qu’il ne donne pas seul |
|---|---|---|---|
| Graphe physique | Qubits physiques et connexions autorisées | Distances, voisinage, possibilités de déplacement | La séquence des opérations à exécuter |
| Graphe logique d’interaction | Qubits virtuels ; une arête par paire ayant une interaction, éventuellement pondérée | Partenaires, fréquences, composantes | Les précédences fines et l’évolution des placements pendant le routage |
| DAG des opérations | Une opération par sommet ; arcs de précédence | Dépendances et chemin critique d’un circuit fixé | Les portes que le compilateur ajoutera depuis un mapping donné |

Le vocabulaire « circuit » a deux sens : dans le cours de graphes c’est un chemin fermé ; un circuit quantique est un programme dont le graphe des dépendances peut être acyclique. Un graphe logique qui contient des cycles ne signifie pas que le programme possède des dépendances cycliques.

Les portes à un qubit, comme H, ne créent pas d’arête entre deux qubits, mais participent au chemin critique. Les portes `cx`, `cz`, `cp`, `rzz`, `swap` présentes dans les instances nécessitent de considérer deux qubits. Une barrière n’est pas une interaction quantique à compter dans les poids.

### 2.3 Structures déjà fournies et structures utiles à ajouter

Le lecteur QASM existe déjà dans `source.py`. `instance_selector` retourne `backend, circuit, n, m`. Garder `circuit.data` comme source ordonnée des opérations ; retrouver les indices des qubits avec `circuit.find_bit(qubit).index`. Ne pas supposer que les numéros physiques sont déjà encodés dans le fichier QASM.

**Adaptations Python proposées :**

| Donnée | Structure simple | Motif |
|---|---|---|
| Solution | Liste de `n` entiers | Lecture directe `x[i]=p` |
| Physiques inutilisés | Ensemble `set(range(m))-set(x)` | Choisir un remplacement valide |
| Poids d’interaction | Liste de dictionnaires de voisins, ou matrice `n×n` | Parcourir les interactions réelles ou simplifier les accès pour `n≤25` |
| Distances physiques | Matrice `m×m` calculée une seule fois | Accès constant pendant la construction |
| Cache des évaluations | Dictionnaire `tuple(x) → coût` | Éviter les compilations répétées sous un protocole fixé |
| Frontière BFS / liste tabou | `collections.deque` | FIFO sans décalage d’une liste entière |
| Ensemble visité / doublons | Ensemble de tuples | Test d’appartenance rapide |
| Population éventuelle | Liste de solutions et de leurs coûts | Ne pas recalculer la fitness à chaque tri |

Alternative au couple mapping/libres : permutation complète `p` de longueur `m`, dont seuls les `n` premiers éléments représentent le mapping. Exemple `[2,0,4 | 1,3]`. Les permutations du suffixe représentent le même placement ; pour dédoublonner et cacher, utiliser **`tuple(p[:n])`**, pas la liste complète.

## 3. Fiches des chapitres de théorie des graphes

### G1 — Introduction : notions et représentations

**Cours, p. 9–18.** Graphe orienté/non orienté, simple/multiple, boucle ; graphe pondéré ; prédécesseurs/successeurs ; degré entrant, sortant et total ; densité. Sous-graphe induit : on choisit des sommets et tous les liens entre eux ; graphe partiel : on conserve les sommets et choisit des liens. Chemin/circuit pour l’orienté et chaîne/cycle pour le non orienté ; parcours élémentaire sans répétition des sommets.

**Cours, p. 19–29.** Connexité et composantes connexes maximales, forte connexité ; articulation et isthme ; parcours eulérien (arêtes) versus hamiltonien (sommets). Graphes complets, cliques, bipartis, planaires. Arbre = connexe et sans cycle, avec `V-1` arêtes ; arbre recouvrant utilise les sommets et des arêtes du graphe d’origine.

**Cours, p. 30–39.** Une matrice d’adjacence est simple à interroger, symétrique en non orienté, mais stocke beaucoup de zéros pour un graphe creux. Les listes d’adjacence `Head/Succ` sont compactes ; les poids sont rangés en parallèle. Pour le sommet `i`, les successeurs occupent `Succ[Head[i]:Head[i+1]]` en notation Python, donc `Head[i+1]-Head[i]` voisins. Les exemples du cours utilisent souvent des indices depuis 1 : adapter proprement à Python depuis 0. Construire aussi les prédécesseurs si on les interroge fréquemment.

**Adaptation.** Garder un graphe physique creux pour les parcours et un distancier dense pour les évaluations rapides. L’agrégation symétrique des interactions est une simplification de construction ; elle ne supprime pas le sens contrôle/cible des portes du circuit original ni les contraintes du `target` physique.

### G2 — Structures de données, explorations et arbres

**Cours, p. 8–21.** Pile LIFO pour DFS ; file FIFO pour BFS ; représentation circulaire d’un ensemble par `Next`, `Last`, `Num`. Tas binaire pour extraire le minimum : relation parent/enfants dans un tableau, insertion par remontée et extraction par descente ; illustration de heap-sort. Le tas est une file de priorité, pas une liste complètement triée.

**Cours, p. 22–34.** Construction des listes de prédécesseurs en comptant les degrés entrants, réservant les positions par sommes cumulées, puis distribuant les arcs. C’est une transformation linéaire en `O(V+E)`.

**Cours, p. 35–41.** Décomposition en niveaux / tri topologique : prendre les sommets sans prédécesseur restant, les retirer, décrémenter les degrés entrants des successeurs. Une file et le tableau `InDeg` évitent de rechercher tous les sommets à chaque étape. Si certains sommets restent sans qu’aucun nouveau sommet soit disponible, un circuit orienté bloque le classement.

**Adaptation.** Dans un DAG d’opérations, la couche d’une porte ordinaire vaut `1+max(couches de ses prédécesseurs)` ; les premières opérations ont couche 1. Pour un circuit fixé sans complications classiques, cela explique la profondeur. Ce n’est pas une mise en niveaux des **qubits**.

**Cours, p. 44–58.** Exploration depuis une source ; marquage pour ne pas revisiter inutilement ; BFS par file, DFS par pile. Avec listes d’adjacence, coût `O(V+E)` ; le cours abrège parfois en `O(arcs)` dans les situations considérées. Pour détecter un circuit orienté par DFS, un successeur déjà **dans la pile active** révèle un retour ; être seulement « déjà visité » ne suffit pas.

**Cours, p. 59–73.** Composantes connexes par explorations successives, avec marques conservées entre les sources : coût global linéaire, et non un parcours complet pour chaque sommet. Composantes fortement connexes : version par intersection des accessibles dans le graphe et son inverse, puis version DFS avec numéros de visite, valeurs `Low` et deux piles. Les dessins montrent la contraction des composantes en un graphe acyclique.

**Cours, p. 74–78.** Bipartisme ⇔ 2-colorabilité ⇔ absence de cycle impair, pour le graphe non orienté. BFS : colorer les voisins avec la couleur opposée ; conflit si les deux extrémités d’une arête portent la même couleur. Répéter sur chaque composante.

**Cours, p. 79–98.** Arbres, forêts et arbres couvrants. Prim agrandit un arbre par la liaison de coût minimal vers un sommet extérieur ; version simple `O(V²)`. Kruskal considère les arêtes par coûts croissants et rejette celles qui créent un cycle, puis fusionne les composantes. Union-Find fournit `Find` et `Union` ; un tas/tri évite la sélection répétée naïve des minima. La propriété de coupe justifie le choix glouton d’une arête sûre ; en cas d’égalité, ne pas interpréter le support comme imposant que tout arbre optimal contienne toutes les arêtes minimales d’une coupe.

**Adaptation.** Les composantes du graphe logique peuvent guider l’ordre de construction. Elles ne rendent pas l’optimisation globale séparable : elles consomment les mêmes qubits physiques et les routes peuvent utiliser des ressources communes. Un arbre couvrant minimum sert éventuellement de squelette, mais ne minimise pas automatiquement la profondeur ; ne pas supprimer du graphe logique toutes les autres interactions comme si elles étaient inutiles.

### C — Complexité

**Cours, p. 3–5.** Mesurer une opération caractéristique de l’algorithme et sa croissance avec la taille des données, pas seulement le temps sur une machine. Comparaison polynomial/exponentiel ; pire cas versus efficacité pratique.

**Cours, p. 6–15.** Optimisation et décision `f(x)≤k` ; classes P, NP, NP-complet, NP-difficile et coNP ; certificat vérifiable ; réduction polynomiale et sens de la réduction. Pour établir la difficulté de X, réduire un problème difficile connu **vers X**. NP ne signifie pas « non polynomial », et l’absence d’algorithme connu n’est pas une preuve d’impossibilité.

**Adaptation.** L’opération caractéristique dominante est une compilation `fitness`. Compter appels demandés et compilations réelles après cache, en plus du temps. Le nombre d’itérations d’une méthode ne permet pas de comparer les budgets : un mouvement tabou peut évaluer plusieurs voisins alors qu’un essai de recuit n’en évalue qu’un.

### G3 — Chemins optimaux, ordonnancement, parcours et coloration

**Cours, p. 3–15.** Chemin de coût minimal, somme des poids ; circuit de coût négatif (« absorbant »). Problèmes A (source-destination), B (une source vers tous), C (toutes les paires, distancier). Inverser les arcs traite la variante « tous vers une destination ». Les algorithmes de plus court chemin standard ne donnent pas un optimum fini si un circuit négatif exploitable rend le coût arbitrairement petit ; imposer des chemins élémentaires change le problème.

| Algorithme enseigné | Conditions / principe | Pages | Rôle envisageable |
|---|---|---|---|
| BFS | Coûts unitaires ; progression par nombre d’arcs | 13 et G2 p. 47–50 | Distance en connexions sur le matériel |
| Dijkstra simple | Poids non négatifs ; fixer l’étiquette provisoire minimale, relâcher les successeurs | 16–32 | Plus courts chemins pondérés ; `O(V²)` dans la version simple |
| Dijkstra avec tas | Même hypothèse ; file de priorité | 33–34 | Graphe creux ; coût usuel `O((V+E) log V)` |
| Sedgewick–Vitter | Graphe euclidien ; priorité `distance déjà parcourue + distance à vol d’oiseau restante` | 35–37 | Exemple de recherche guidée par minorant ; aucune géométrie euclidienne à inventer pour notre fitness |
| Buckets | Variante pour poids entiers non négatifs de valeurs bornées | 38–42 | Intérêt secondaire ; BFS suffit aux connexions unitaires |
| Bellman | Corrections d’étiquettes, poids éventuellement négatifs, test de circuit négatif accessible | 43–57 | `O(VE)` ; inutile de le préférer à BFS pour des liens unitaires |
| FIFO | Bellman en propageant les améliorations via une file | 58–59 | Même cadre de coûts ; pas une garantie de meilleur pire cas |
| D’Esopo–Pape | Première visite en queue, nouvelle amélioration en tête d’une pile-file | 60–61 | Variante présentée comme rapide en pratique, non polynomiale dans le support |
| Floyd | `D[i,j]←min(D[i,j],D[i,k]+D[k,j])`, boucle `k` extérieure | 62–67 | Distancier complet ; temps `O(V³)`, mémoire `O(V²)` |
| Bellman sur DAG | Traiter dans l’ordre topologique, une propagation par arc | 68–69 | Calcul de chemins dans les précédences |

**Adaptation.** Pour `m≤27`, Floyd est assez petit et pédagogique. Sur une topologie unitaire, BFS depuis chaque physique donne aussi le distancier, en `O(m(m+E))`. Prétraiter une seule fois. La distance minimale de connexions n’est pas la profondeur de la compilation ni un nombre exact de SWAP.

**Cours, p. 70–73.** Ordonnancement de projet par graphe potentiels-tâches : contraintes de précédence, tâches fictives de début/fin, dates au plus tôt et au plus tard. Le plus long enchaînement fixe la durée totale : chemin critique. Une tâche non critique peut absorber un retard dans sa marge.

**Adaptation.** Remplacer les durées des portes ordinaires par une unité explique les couches du circuit fixé. Des opérations sur des ressources différentes peuvent être parallèles seulement si leurs prédécesseurs sont terminés. Des déplacements sur une branche non critique peuvent ne pas augmenter la profondeur, alors que sur le chemin critique ils peuvent la dégrader. La compilation peut aussi simplifier le circuit : ne pas annoncer la profondeur du circuit original comme borne inférieure automatique de la fitness compilée.

**Cours, p. 75–83.** Parcours eulérien : compter les degrés impairs, construire des circuits et les greffer pour visiter les arêtes une seule fois. Hamiltonien : visiter chaque sommet une fois, lien avec TSP ; problème du postier chinois pour visiter toutes les arêtes à coût minimal. Ces parcours ne décrivent pas directement l’affectation logique→physique.

**Cours, p. 84–102.** Coloration des sommets et des arêtes ; nombres chromatiques, bornes par clique/degré, planéité. Graphe des arêtes : un sommet par arête et adjacence lorsqu’elles se touchent. Heuristique séquentielle : prendre un ordre de sommets et attribuer la première couleur disponible. FFS = ordre naturel ; LFS = degrés décroissants, Welsh–Powell ; SLS = retirer successivement un sommet de degré minimal puis utiliser l’ordre inverse ; DSatur = degré de saturation maximal (nombre de **couleurs distinctes** des voisins déjà colorés), départage par degré. Backtracking : explorer les couleurs admissibles, éliminer les permutations de noms des couleurs et couper avec le meilleur nombre connu.

**Adaptation.** Un ensemble de portes à deux qubits sans qubit commun est un couplage ; une coloration des conflits peut illustrer les ressources disponibles. Mais une coloration peut proposer un ordre qui viole les précédences : elle ne remplace ni le DAG ni la vraie fitness. Ne pas supposer le graphe logique planaire parce que la machine l’est.

### G4 — Indicateurs de structure et de position

**Cours, p. 1–4, 16–19.** Distancier ; écartement/excentricité `e(v)=max_u d(v,u)` ; diamètre `max_v e(v)`, rayon `min_v e(v)`, centre = sommets d’excentricité minimale. Centralité de degré = nombre de voisins ; éloignement moyen et éloignement maximal. La moyenne peut être normalisée par `V` en incluant la distance nulle ou par `V-1` : annoncer sa convention, car les exemples annotés ne sont pas tous homogènes.

Le support présente l’intermédiarité par les liaisons passant **obligatoirement** par un sommet (p. 19). Ne pas assimiler sans explication cet indicateur au décompte usuel de fractions de plus courts chemins. Les articulations et isthmes expriment ici plus directement les passages obligés.

**Cours, p. 7–15.** Avec `S` sommets, `L` liens, `k` composantes de tailles `S_i` :

- Connexité simple `ICS=(S-k)/(S-1)`, pour `S>1`.
- Connexité pondérée `ICP=Σ S_i²/S²` : probabilité de même composante pour deux tirages indépendants avec remise. Elle vaut `1/S`, et non exactement zéro, si tous les sommets sont isolés.
- Fréquence des liens `β=L/S` ; densité normalisée `γ=L/L_max`.
- Nombre cyclomatique `μ=L-S+k`, nombre de cycles indépendants. Le cours le note `m` ; utiliser ici `μ` pour ne pas confondre avec les physiques.
- Pour un graphe simple non orienté, `L_max=S(S-1)/2`. En planaire simple et `S≥3`, la borne générale est `3S-6`. Le support normalise aussi les cycles par `2S-5` dans le cas planaire connexe ; ne pas utiliser cette normalisation hors hypothèses sans adaptation.

**Adaptation.** Degrés/fréquences logiques pour choisir les qubits à placer tôt ; degré et éloignement physique pour choisir des emplacements centraux. Ce sont des guides pour construire des candidats, pas des critères garantis. Un centre minimax et un sommet de degré maximal ne sont pas nécessairement les mêmes. Les indices globaux décrivent la structure mais n’ont pas besoin d’être tous calculés dans l’algorithme final.

### G5 et G6 — Flots, couplages et affectation par réseau

**Cours G5, p. 3–18.** Réseau orienté, source/puits, capacités et conservation. Graphe d’écart : arc avant si capacité résiduelle positive, arc arrière si du flot peut être retiré. Coupe source-puits et capacité des arcs sortants. Flot maximum ⇔ absence de chaîne augmentante ; valeur du flot maximum = capacité de la coupe minimale ; capacités entières ⇒ existence d’un optimum entier.

**Cours G5, p. 19–40.** Ford–Fulkerson part d’un flot nul, trouve une chaîne augmentante et augmente de son goulot `δ`, en ajoutant sur les arcs avant et retirant sur les arcs arrière. Avec BFS pour les plus courtes chaînes en nombre d’arcs, complexité `O(VE²)` de la variante présentée. Les dessins p. 27–35 montrent pourquoi il faut pouvoir **annuler des choix précédents** ; un arc saturé n’est pas nécessairement un arc critique de coupe minimale. Exemple d’ordonnancement de tâches morcelables p. 39–40.

**Cours G5, p. 41–45.** Flot compatible avec bornes inférieures `b_ij` et supérieures `c_ij` : remplacer les capacités par `c-b`, ajouter les sommets source/puits auxiliaires et les arcs d’équilibrage ; vérifier leur saturation pour établir la faisabilité ; reconstruire le flot par réaddition des bornes inférieures.

**Cours G5, p. 46–56.** Flot de coût minimal à valeur donnée ; graphe d’écart avec coût négatif sur les arcs arrière. Optimalité à valeur fixée ⇔ absence de circuit négatif résiduel. Plus courts chemins augmentants successifs depuis le flot nul dans le cadre du cours ; Bellman/FIFO pour accepter les coûts résiduels négatifs. Arrêt à la quantité demandée ou à l’absence de chemin. Ne pas employer directement Dijkstra sans traitement des coûts négatifs.

**Cours G5, p. 57–71.** Couplage = arêtes sans sommet commun ; parfait = sature tous les sommets ; chaîne alternée/augmentante et opération de transfert. Codage `Mate`, recherche BFS dans le biparti ; lien avec flot et couverture minimale de sommets dans le biparti. Le support utilise « maximal » pour « de cardinal maximal » : dans les notes du projet, distinguer **maximum** (meilleur cardinal) et **maximal par inclusion** (aucun ajout isolé possible).

**Cours G6, p. 1–12.** Affectation d’une ressource à une activité à coût fixe minimal : réseau `source→ressources→activités→puits`, capacités unitaires, coût sur les arcs ressources→activités. Le parcours du graphe d’écart peut défaire une affectation pour en améliorer plusieurs ; l’exemple finit à un flot de 3 et un coût de 14.

**Adaptation.** Le graphe biparti « virtuels ↔ physiques possibles » exprime bien l’injectivité, mais on ne connaît pas de coût indépendant fixe pour chaque affectation qui restitue `F`. Un flot d’information classique divisible ne représente ni l’état quantique ni toutes les contraintes de SWAP. Réserver ces méthodes à un sous-problème réellement linéaire ou à une construction approchée clairement annoncée.

## 4. Fiches des chapitres d’optimisation combinatoire

### O1 — Affectation et algorithme primal-dual

**Cours, p. 3–10.** Variables `x_ij` : ressource `i` affectée à activité `j` ; objectif `min Σ c_ij x_ij` ; chaque ligne et chaque colonne somme à 1. Les sommets du polytope de la relaxation sont entiers, par totale unimodularité et seconds membres entiers : on peut obtenir un optimum entier sans imposer explicitement la binarité. Cela ne veut pas dire que **toute** solution admissible continue est entière.

Dual : `max Σu_i+Σv_j`, avec `u_i+v_j≤c_ij` ; les potentiels sont libres en signe pour les contraintes d’égalité. Coûts réduits `r_ij=c_ij-u_i-v_j≥0`. Complémentarité : une affectation sélectionnée doit avoir coût réduit nul. Une affectation complète sur des zéros réduits certifie l’optimalité.

**Cours, p. 12–30.** Initialiser `u_i=min_j c_ij`, puis `v_j=min_i(c_ij-u_i)`. Marquer des zéros indépendants, au plus un par ligne/colonne. Depuis une ligne non affectée, repérer alternativement colonnes sur zéros non marqués et lignes sur zéros marqués. Si une colonne libre est atteinte, inverser les marquages le long du chemin et augmenter le nombre d’affectations. Sinon, avec `I` lignes atteintes et `J` colonnes atteintes, prendre `δ=min_{i∈I,j∉J} r_ij`, augmenter `u` sur `I`, diminuer `v` sur `J` ; cela crée un nouveau zéro sans perdre l’admissibilité duale. Reprendre jusqu’à l’affectation complète. L’exemple final donne un coût de 76.

**Adaptation.** Pour `n<m`, l’injectivité devient `Σ_p y_ip=1` et `Σ_i y_ip≤1`. On peut rendre un problème de coûts fixes carré en ajoutant des ressources/activités fictives adaptées. Cette astuce n’invente pas les coûts manquants de la fitness.

Une construction peut fixer un ensemble `A` de qubits et affecter les autres avec `c_ip=Σ_{j∈A} w_ij d(p,x_j)`. C’est exact pour les interactions vers `A` dans ce **modèle approché**, mais cela omet les interactions entre qubits encore libres. Même s’ils sont indépendants entre eux, ce sous-problème ne devient pas une résolution exacte de la profondeur Qiskit.

### O2 — Transport

**Cours, p. 3–11.** Quantités `x_ij≥0`, offres `q_i`, demandes `d_j`, coûts unitaires `c_ij`, avec `Σq_i=Σd_j`. Objectif `min Σ c_ij x_ij`, égalités d’offre et de demande ; intégralité d’un optimum de base si les données sont entières. Même logique primal-dual que l’affectation, avec potentiels et coûts réduits, mais plusieurs unités peuvent occuper une case. Les repères portent la quantité transférable et les chemins alternés déplacent des quantités, pas seulement des choix 0/1.

**Cours, p. 12–25.** Exemple complet : initialiser les coûts réduits et les allocations, repérer les chemins, augmenter, modifier le dual si aucun chemin de zéros ne complète l’allocation ; optimum final 184. Les schémas de modification des coûts sont ceux du primal-dual d’affectation.

**Adaptation.** Utile pour comprendre l’extension d’un modèle et les contraintes de conservation. Notre mapping ne partage pas un qubit logique en fractions entre plusieurs physiques ; ne pas utiliser la relaxation fractionnaire comme solution directement admissible.

### O3 — Branch-and-Bound

**Cours, p. 1–11.** Méthode exacte d’énumération intelligente. Maintenir une liste de sous-problèmes actifs et la meilleure solution réalisable connue. Brancher en sous-ensembles couvrant les solutions restantes ; borner leur meilleur objectif possible. Politiques de parcours : profondeur, largeur, sélection dynamique ; le choix de variable et de branche influence fortement le nombre de nœuds.

En **minimisation** : une solution réalisable donne une borne supérieure `U`. Une relaxation résolue donne une borne inférieure `L` si elle conserve toutes les solutions du sous-problème et ne surestime pas leur optimum. Élaguer si le sous-problème est impossible, déjà résolu, ou si `L≥U`. Si la relaxation linéaire a un optimum entier admissible au modèle d’origine, il résout aussi ce sous-problème. En maximisation, les sens des bornes sont inversés.

**Adaptation et limite.** Un préfixe de placement pourrait définir un nœud de recherche, mais il faudrait un minorant valide de la profondeur de **tous** ses complétions. Une somme pondérée de distances n’en est pas automatiquement un. Une recherche en faisceau qui élimine les candidats au score approximatif est une heuristique ; elle ne devient pas un Branch-and-Bound exact parce qu’elle construit un arbre. Ne pas annoncer une preuve d’optimalité à partir de ce score.

### O4 — Sac à dos, couverture, relaxation lagrangienne

Ce support dépasse son titre : il contient trois ensembles de méthodes qu’il faut conserver dans le contexte.

**Cours, p. 3–31 : sac à dos 0/1.** Maximiser `Σp_jx_j` sous `Σw_jx_j≤W`. Le problème reste difficile avec une seule contrainte. Trier par rendement `p_j/w_j`. La relaxation fractionnaire remplit dans cet ordre jusqu’à l’objet critique et fournit une **borne supérieure** au problème de maximisation ; une sélection entière réalisable fournit une borne inférieure. Brancher prendre/ne pas prendre, retirer les objets impossibles, calculer une borne à chaque nœud et effectuer le retour arrière. Les pages 16–25 illustrent toute l’arborescence. Le « core » se concentre autour de l’objet critique ; les pages 27–30 montrent un raffinement de borne et la variabilité de difficulté des instances.

**Cours, p. 32–36 : programmation dynamique.** État `f_j(u)` = meilleur profit avec les objets 1 à `j` et capacité `u`. Récurrence `max(f_(j-1)(u), p_j+f_(j-1)(u-w_j))` si le second choix est admissible, sinon premier choix. Coût `O(nW)` : pseudo-polynomial car `W` est une valeur numérique, pas sa longueur en bits.

**Adaptation.** Le cours enseigne à trouver un état et une récurrence avec sous-structure optimale. Pour une compilation opaque, « qubits déjà placés » seul ne donne pas une telle récurrence de profondeur. Le cache d’une fitness ne constitue pas à lui seul un algorithme de programmation dynamique résolvant le problème.

**Cours, p. 38–66 : couverture d’ensembles, SCP.** Choisir des sous-ensembles `P_j` à coût minimal de façon à couvrir chaque élément au moins une fois ; variables binaires et contraintes `Σ_j t_ijx_j≥1`. Réductions : élément couvert par un unique ensemble ⇒ choix forcé ; contraintes de couverture dominées ; ensemble dont les éléments sont couverts par une union moins chère ⇒ suppression possible sous les hypothèses du modèle. La relaxation linéaire fournit un minorant, mais peut être fractionnaire. Une heuristique choisit le meilleur rapport coût / nombre d’éléments **nouvellement** couverts, avec mise à jour après chaque choix ; dans l’exemple enseigné elle se restreint au support positif de la solution de relaxation. Branch-and-Bound utilise les bornes, la faisabilité et le retour arrière.

**Adaptation.** Retenir le principe d’un score incrémental recalculé, pas les contraintes de couverture pour le mapping. Une simplification par dominance doit être prouvée pour l’objectif concerné : deux physiques de même degré ne sont pas forcément interchangeables.

**Cours, p. 68–96 : relaxation lagrangienne et montée duale.** Pour une minimisation avec `Ax≥b`, transférer ces contraintes dans `f(x)+λᵀ(b-Ax)`, `λ≥0`, et garder les autres contraintes. Pour tout multiplicateur fixé, résoudre la relaxation donne une borne inférieure ; maximiser cette borne est le dual lagrangien. Il peut rester un saut de dualité. Pour des égalités, multiplicateurs libres en signe. Une solution réalisable du problème initial et optimale de la relaxation n’est pas suffisante seule : la condition de complémentarité du terme ajouté importe aussi (p. 84).

Sous-gradient (p. 85–90) : `g=b-Ax_λ`, puis `λ←max(0,λ+K*g)`, avec par exemple `K=α(U-L)/Σg_i²`. Adapter le pas, réduire `α` si stagnation et gérer les cas `g=0`. Les p. 91–92 donnent une heuristique d’ajustement spécialisée ; p. 93–94, une montée duale construisant une solution duale réalisable. L’exemple de sac à dos p. 95–96 illustre une borne lagrangienne et son saut de dualité.

**Adaptation.** Ces méthodes demandent une structure algébrique exploitable et une relaxation effectivement résoluble. Ajouter une pénalité arbitraire à la fitness n’est pas une relaxation lagrangienne prouvée. Le mapping peut rester admissible par construction, ce qui évite d’introduire des pénalités d’invalidité et leurs paramètres.

### O5 et O6 — TSP, modélisation et résolution par affectation

**Cours O5, p. 2–16.** Le TSP cherche un tour unique passant par toutes les villes. Les contraintes « une entrée, une sortie » définissent une affectation mais autorisent plusieurs sous-tours. Ajouter les contraintes de coupe ou d’élimination des sous-tours ; autre formulation avec variables d’ordre et implications de type grand-M. Les dessins p. 5–15 montrent qu’une affectation complète peut rester déconnectée. Les modèles supposent les boucles exclues ; ne pas recopier des sommes sans vérifier les domaines et les contraintes auxiliaires.

**Cours O6, p. 3–9.** Rappels d’affectation et transport, variante **bottleneck** : minimiser le coût maximal d’une affectation au lieu de sa somme. L’exemple p. 6 oppose les affectations de sommes 13 et 14 : la seconde a un maximum 5 au lieu de 10. Les modèles de localisation ajoutent une décision d’ouverture de dépôt, des coûts fixes et éventuellement des capacités. Ils illustrent que changer l’objectif ou les contraintes change réellement le problème.

**Cours O6, p. 10–34.** Pour le TSP, supprimer les sous-tours donne une relaxation par affectation. Son optimum fournit une borne inférieure ; s’il est déjà un tour, il est optimal pour le TSP. Sinon, brancher pour casser un sous-tour, interdire certains arcs par coût infini, réoptimiser l’affectation, et sélectionner un nœud selon sa borne. Les restrictions de branchement évitent les recouvrements entre sous-problèmes. L’exemple p. 19–34 évolue de borne 232 vers un tour optimal de coût 251.

**Adaptation.** Même si le mapping est une liste ordonnée, ses positions représentent des **identités de qubits**, pas des étapes successives d’une tournée. Deux physiques consécutifs dans la liste n’ont pas à être voisins. Une rotation ou une inversion du mapping change les affectations et ne constitue pas une symétrie gratuite. Le bottleneck peut inspirer un score de construction, mais la profondeur réelle n’est ni le maximum des distances ni leur somme.

### O7 — TSP symétrique, bornes et heuristiques

**Cours, p. 3–17.** TSP asymétrique, symétrique et euclidien ; hypothèse d’inégalité triangulaire pour les garanties métriques. Relaxation par **1-arbre** : arbre couvrant minimum sur tous les sommets sauf un, plus deux arêtes incidentes au sommet exclu. Tout tour est un 1-arbre, mais l’inverse est faux. Ajuster les coûts par multiplicateurs des contraintes de degré 2 donne la borne lagrangienne de Held–Karp ; brancher sur arêtes imposées/interdites, garder les bornes et les tours réalisables. Il s’agit ici de la méthode de borne/Branch-and-Bound de Held–Karp, pas d’une présentation de la programmation dynamique par sous-ensembles portant aussi ce nom.

**Cours, p. 18–22.** Carte des méthodes exactes, constructives et métaheuristiques. Construction : glouton, plus proche voisin, insertion à faible surcoût ou selon éloignement, collage de sous-tours asymétriques. Amélioration : r-opt, Lin–Kernighan (taille variable des échanges), Or (déplacement de chaînes). Les deux derniers sont cités, pas développés en pseudo-code dans ce support.

Les p. 19–20 illustrent : doubler un arbre couvrant minimum, effectuer un parcours, raccourcir en sautant les sommets déjà visités. Sous symétrie et inégalité triangulaire, le tour obtenu est au plus deux fois l’optimum. Cette garantie est attachée au TSP métrique. Les remarques générales du support sur les garanties ne doivent pas être transformées en impossibilités universelles hors de ce cadre.

**Adaptation.** Importer le principe d’un voisinage de permutation, pas la formule de gain d’un 2-opt : en TSP elle dépend des arêtes du tour, alors que changer deux affectations peut modifier une grande partie de la compilation. Renverser une tranche du mapping préserve les valeurs distinctes mais constitue un mouvement différent d’un simple échange ; expliquer son effet et mesurer son intérêt.

### O8 — Tournées de distribution et application du recuit

**Cours, p. 3–18.** VRP : clients, dépôt, véhicules, coûts, capacités et autonomie. Modèles avec un passage par client, conservation des routes, départ/retour, élimination des sous-tours ; variantes de clients facultatifs, fenêtres temporelles, véhicules compatibles et livraisons fractionnées. La dimension du modèle croît vite. Objectifs multiples possibles, agrégation pondérée ou traitement multicritère. Méthodes exactes (programmation dynamique, Branch-and-Bound, approches polyédrales) et approchées.

**Cours, p. 19–25.** Classification : construction, recherche locale, évolution ; recuit, seuil, multi-départs, tabou et autres méthodes citées. Le recuit est détaillé : différence de coût, température, paliers, refroidissement, courant et meilleur. La convergence théorique évoquée dépend de conditions asymptotiques ; elle ne prouve pas l’optimalité sous un budget fini.

**Cours, p. 26–49.** Étude de transport belge avec ramassage/livraison, chargements complets, fenêtres de temps, compatibilité de véhicules et plusieurs objectifs. Construction initiale par méthode des économies (« savings ») adaptée aux contraintes. Voisinage par insertion et échange de clients entre routes ; limiter les paires de routes trop éloignées, recalculer la faisabilité après déplacement, choisir parfois le meilleur mouvement d’un sous-ensemble plutôt qu’un mouvement totalement aléatoire. Ajouter une route vide permet de faire varier le nombre de camions.

MOSA (p. 40–43) : plusieurs vecteurs de poids, fonction de scalarisation, recuit par direction, archivage des solutions potentiellement efficaces puis filtrage des dominées. Les tableaux p. 44–48 distinguent objectifs et contraintes.

**Adaptation.** C’est un exemple concret d’heuristique adaptée au problème tout en gardant un mécanisme de cours reconnaissable. On peut réutiliser construction + échange + recuit. Ne pas importer le modèle VRP ou MOSA intégralement : notre rendu a un objectif unique, la profondeur. Temps de recherche et diversité sont des mesures de comparaison, pas des objectifs supplémentaires à substituer à la fitness.

## 5. Métaheuristiques du cours : mécanismes réutilisables

### 5.1 Principes communs, codage et voisinage

**Cours H1, p. 2–19.** Une méthode de trajectoire maintient un point courant ; une méthode à population maintient plusieurs individus. Intensification = exploiter les régions prometteuses ; diversification = chercher ailleurs. Leur compromis dépend du temps et de la structure de l’instance. Les p. 17–19 montrent le codage d’une tournée par permutation, puis trois mouvements : inversion, transposition et déplacement. Les p. 23–27 comparent les échanges consécutifs aux échanges quelconques : un plus grand voisinage permet d’éviter certains blocages, mais exige davantage de calculs.

**Adaptation au mapping.** Deux mouvements simples suffisent à rendre l’espace des injections accessible :

1. **Échange** : choisir `i≠j<n`, échanger `x[i]` et `x[j]`.
2. **Remplacement** : choisir `i<n` et un physique `p` inutilisé, remplacer `x[i]` par `p`, remettre l’ancien physique parmi les libres.

Pour `n=m`, seul l’échange reste nécessaire. Pour `n<m`, des échanges limités aux `n` positions ne changent jamais l’ensemble des physiques utilisés : ils n’explorent pas toutes les solutions. Le voisinage contient `n(n-1)/2+n(m-n)` voisins distincts. En permutation complète, échanger une position affectée avec une position libre réalise le remplacement ; ne pas évaluer les échanges entre deux positions libres.

**Exemple.** `x=[2,0,4]`, libres `{1,3}`. Échanger les virtuels 0 et 1 donne `[0,2,4]`. Remplacer le physique de virtuel 1 par 3 donne `[2,3,4]`. Ces modifications sont des décisions d’optimisation du placement ; elles n’ajoutent pas directement une porte quantique SWAP.

Le codage doit préserver les contraintes, sans pénalités d’invalidité. Un mouvement plus large peut être une composition de plusieurs échanges. Attention : deux échanges peuvent s’annuler ; « effectuer k échanges » ne signifie pas une distance exacte k au sens du nombre minimal de transpositions.

### 5.2 Descente et départs multiples

**Cours H1, p. 20–28.** Depuis une solution initiale, remplacer le courant par un voisin strictement meilleur jusqu’à l’absence d’amélioration. L’exemple montre qu’un chemin purement descendant peut s’arrêter à un minimum local, et qu’une dégradation temporaire peut ouvrir l’accès au global. Le support propose aussi plusieurs départs et avertit de leurs rendements décroissants.

**Pseudo-code de travail, adaptation explicite :**

```text
courant ← solution initiale valide ; coût ← évaluer(courant)
tant que budget disponible :
    parcourir les mouvements dans un ordre défini ou mélangé
    chercher un voisin avec coût strictement inférieur
    si trouvé : accepter et recommencer le parcours depuis ce nouveau courant
    si aucun voisin améliorant après parcours complet : arrêter
retourner courant et coût
```

Choix à documenter : première amélioration (arrêter le parcours au premier meilleur) ou meilleure amélioration (examiner tous les voisins). Ce sont des politiques d’implémentation compatibles avec la descente, pas deux mécanismes de diversification.

**Budget.** Si l’on ne teste que quelques voisins, dire « descente limitée/échantillonnée » et non « minimum local certifié ». Un nombre d’échecs consécutifs n’est pas une preuve d’absence d’amélioration. Ne pas accepter les égalités sans décider comment éviter les cycles de plateau.

**Départs multiples.** Refaire la descente depuis plusieurs placements valides indépendants, conserver le meilleur. Une construction informative peut remplacer certains départs aléatoires. C’est une référence simple pour juger si les ajouts plus sophistiqués améliorent réellement le résultat.

### 5.3 Recuit simulé

**Cours H1, p. 29–39 ; O8, p. 22–25.** Un voisin est proposé ; pour une minimisation `Δ=F(voisin)-F(courant)`. Accepter si `Δ≤0` ; sinon avec probabilité `exp(-Δ/T)`. À haute température, les dégradations sont plus facilement acceptées ; à basse température, la recherche s’intensifie. Garder une copie séparée du meilleur observé, car le dernier courant peut être moins bon.

```text
courant ← départ ; meilleur ← courant ; T ← T0
répéter des paliers tant que T > Tf et budget disponible :
    répéter L essais à température constante :
        voisin ← mouvement valide(courant)
        calculer Δ avec la vraie fitness
        si Δ ≤ 0 ou uniforme(0,1) < exp(-Δ/T) : courant ← voisin
        mettre à jour meilleur si amélioration
    T ← r*T, avec 0 < r < 1
retourner meilleur
```

Les valeurs **d’exemple** H1 p. 33–34 sont `T0=100`, `Tf=0,01`, palier 10, facteur 0,9 ; elles ne sont pas prescrites pour Qubit Allocation. Définir aussi le voisinage, le budget et la graine. Les commentaires de synthèse p. 39 sur « paramètres petits/grands » ne doivent pas être appliqués uniformément : augmenter T0 favorise les remontées, tandis que diminuer le facteur de refroidissement fait baisser T plus vite.

**Adaptation proposée.** Échanges/remplacements, une compilation par nouveau voisin non caché. Si besoin, calibrer T0 d’après quelques écarts positifs représentatifs et une probabilité initiale cible `p0`, via `T0=-Δ_typique/log(p0)` ; cette calibration est une proposition de projet, pas une formule prescrite dans les slides. Comptabiliser ces essais dans le budget. Une courte descente finale est une hybridation possible, à comparer séparément.

### 5.4 Recherche tabou

**Cours H1, p. 40–49.** Choisir le meilleur voisin admissible parmi un ensemble examiné, même s’il dégrade le courant. Interdire temporairement les retours avec une liste FIFO de taille `k`, stockant solutions ou mouvements. Les p. 46–47 illustrent le choix non tabou améliorant puis dégradant. Les paramètres d’exemple sont `k=7`, 1 000 itérations, voisinage choisi par l’utilisateur.

```text
courant ← départ ; meilleur ← courant ; mémoire ← vide
jusqu’à la limite :
    générer/évaluer un sous-ensemble de voisins non tabous
    choisir celui de plus faible coût
    avancer courant vers ce voisin, même si son coût augmente
    mettre à jour meilleur
    insérer l’interdiction ; expirer la plus ancienne si nécessaire
retourner meilleur
```

**Prudence de lecture.** Le pseudo-code compact H1 p. 43 n’écrit pas explicitement toutes les affectations du courant et de la mémoire ; l’organigramme p. 44 et les exemples fixent le sens. Il faut réellement avancer le courant. Le texte p. 41 autorise un sous-ensemble : ne pas exiger une compilation de tous les voisins à chaque itération.

**Adaptation.** Liste de tuples de mappings, ou mémoire d’un mouvement inverse pour éviter l’annulation immédiate. Pour les remplacements, une interdiction par positions seule peut être insuffisante : préciser ce qui est interdit, par exemple le retour d’un virtuel vers son ancien physique. La règle d’aspiration (autoriser un tabou améliorant le meilleur global) est une extension possible, **pas développée dans ces supports**. Choisir et documenter une sortie si tous les candidats sont interdits. Une mémoire tabou n’est pas un cache : l’une contrôle la trajectoire, l’autre évite des compilations.

### 5.5 Recherche à voisinage variable, VNS

**Cours H2, p. 2–5.** Choisir plusieurs voisinages `N_1,…,N_kmax`. Combiner une secousse aléatoire et une recherche locale ; augmenter la diversification avec d’autres voisinages quand la recherche ne progresse pas. Le schéma p. 4 montre explicitement `shaking`, `LocalSearch` et le test d’amélioration.

**Adaptation simple proposée :** une descente par échanges/remplacements, avec secousse de `k` échanges valides depuis le meilleur courant. Évaluer le point perturbé même s’il est moins bon, puis y lancer la descente ; accepter le résultat seulement s’il améliore la solution de référence. Fixer un petit `kmax` et le budget de descente.

```text
référence ← départ amélioré
k ← 1
jusqu’au budget :
    perturbé ← secousse(référence, k)
    candidat ← descente limitée depuis perturbé
    si candidat améliore référence : référence ← candidat ; k ← 1
    sinon : passer au voisinage suivant
    si tous les voisinages ont été essayés : appliquer l’arrêt ou le redémarrage prévu
retourner la meilleure référence
```

**Prudence.** Ce pseudo-code est une version opérationnelle annoncée pour le projet. La diapositive compacte p. 4 ne remet pas explicitement `k` à 1 après toute amélioration et son test `until k=kmax` peut se lire de plusieurs façons. Il faut préciser notre politique et s’assurer que le dernier voisinage est réellement essayé. Une secousse n’est utile que si la descente part du point perturbé, et non de l’ancien point par erreur. Ne pas appeler VNS une simple descente qui change occasionnellement de mouvement sans expliquer ses phases.

### 5.6 GRASP : construction adaptative et descente

**Cours H2, p. 6–14.** Greedy Randomized Adaptive Search Procedure : répéter une construction gloutonne randomisée et une recherche locale ; conserver le meilleur résultat. Le pseudo-code p. 8 contient les deux phases. Les exemples p. 10–13 montrent le seuil de la liste de candidats restreinte, RCL/LCR.

En minimisation, pour les coûts incrémentaux `c(e)` des choix admissibles :

`RCL={e : c(e)≤c_min+α(c_max-c_min)}`, avec `0≤α≤1`.

Tirer un élément dans cette liste, l’ajouter à la solution, actualiser les possibilités/coûts puis recommencer. `α=0` choisit parmi les meilleurs ex æquo ; `α=1` autorise tous les candidats du stade considéré. Le cours suggère des valeurs proches mais non égales à zéro, tout en demandant une calibration : il ne donne pas une valeur universelle.

**Adaptation proposée au projet :**

1. Prétraiter les interactions et les distances physiques.
2. Fixer un ordre explicable de placement des virtuels, par exemple degré/fréquence décroissant, ou ordre d’apparition. Ce choix est une adaptation, pas une règle imposée du GRASP.
3. Pour le prochain virtuel `i` et chaque physique libre `p`, calculer `c(i,p)=Σ_{j déjà placé}w_ij*d(p,x_j)`.
4. Former la RCL de ces physiques, tirer un candidat, l’affecter et mettre à jour les libres.
5. Une fois la liste complète, l’évaluer avec `fitness`, puis appliquer la descente sur la vraie fitness.
6. Répéter tant que le budget global permet de nouvelles évaluations.

**Prudence.** Le coût incrémental vers les qubits déjà placés est une estimation, pas une compilation partielle. Recalculer les coûts à chaque étape : c’est le sens d’« adaptative », même si la diapositive p. 8 abrège cette mise à jour. Pour le premier qubit, tous ces coûts sont nuls : prévoir un tirage parmi les égalités ou un critère physique secondaire clairement annoncé. Utiliser une RCL de physiques pour un virtuel fixé n’est pas la même variante que tirer des couples virtuel-physique.

GRASP est une piste prioritaire parce qu’elle combine déjà deux mécanismes du cours sans imposer population ni croisement. Cela n’établit aucune supériorité expérimentale sur le recuit ou VNS.

### 5.7 Algorithmes évolutionnaires/génétiques

**Cours H2, p. 15–29, 32.** Initialiser une population, évaluer, sélectionner les parents, croiser, muter, évaluer les enfants et sélectionner la population suivante. Les p. 17–18 présentent génotype/phénotype et une convention pédagogique « AG binaire / AE réel ». Ne pas en déduire qu’un algorithme évolutionnaire de permutations doit obligatoirement passer par un codage binaire : les exemples TSP manipulent bien des listes.

Sélections citées : aléatoire, élitisme, roulette, rang, tournoi ; illustrations roulette/tournoi p. 24. Croisements un point, deux points et uniforme p. 25–26. Mutation par échange dans l’exemple de permutation p. 27 ; mutation d’un bit p. 28. Paramètres : taille de population, générations, probabilités de croisement/mutation. Les plages `Pc∈[0,5;0,9]` et `Pm∈[0,05;0,1]` p. 21 sont des valeurs indicatives du support ; les exemples pédagogiques emploient aussi 1/2.

**Adaptation.** Représenter les individus par mappings valides. Une coupure naïve suivie d’une concaténation de parents peut répéter un physique : invalide. Si cette piste est choisie, définir un croisement préservant les permutations ou une réparation explicable ; les opérateurs nommés OX/PMX ne sont **pas détaillés dans ces PDF**, ne pas les présenter comme un pseudo-code enseigné. Une permutation complète sur `m` valeurs simplifie le domaine commun aux parents ; le cache et le dédoublonnage restent sur le préfixe de longueur `n`.

En minimisation, une roulette directement proportionnelle au coût favoriserait les pires solutions ; le schéma p. 24 utilise une préférence inverse. Un tournoi sur les coûts est une adaptation simple évitant cette transformation, à paramétrer. Conserver un peu d’élitisme sans éliminer toute diversité. Évaluer seulement les nouveaux individus ; budget en compilations, pas uniquement en générations.

### 5.8 Mémétique et diversité

**Cours H2, p. 30–31.** Deux défauts des évolutionnaires : enfants encore améliorables localement, et population qui converge vers des clones. Réponse : recherche locale sur les enfants, suppression des doublons et rejet d’individus trop semblables. Le schéma montre la recherche locale à la place de la mutation.

**Adaptation.** Petite population + mutation/combinaison valide + courte descente est une combinaison défendable si l’on veut une population. Définir clairement si la recherche locale remplace ou complète la mutation ; la seconde option est notre variante. Mesure simple possible de diversité : distance de Hamming `Σ_i[x_i≠y_i]` sur les `n` affectations utiles. Aucun seuil de diversité universel n’est fourni. Une grande population multipliée par des descentes longues peut épuiser le budget avant de diversifier.

### 5.9 Colonies de fourmis

**Cours H2, p. 33–41.** Population construisant des solutions, information heuristique statique (« visibilité ») et mémoire de phéromones. Pour le TSP, `η_ij=1/d_ij`, liste des villes encore admissibles `J_i^k`. Choix probabiliste proportionnel à `τ_ij^a * η_ij^b`, normalisé sur les candidats autorisés. Dépôt d’une fourmi `Q/L_k` sur les arêtes de son tour ; évaporation `τ←(1-ρ)τ+Σ_k dépôt_k`. Les images p. 35 expliquent la découverte de chemins alternatifs ; p. 37–40 portent le pseudo-code et les formules absents de l’extraction texte.

**Adaptation.** Apprendre des associations virtuel→physique, ou des choix conditionnels dans une construction, plutôt que réutiliser aveuglément les phéromones sur des arêtes de tournée. Une visibilité fondée sur le surcoût de distance peut être envisagée, en évitant les divisions par zéro. Définir les candidats libres pour préserver l’injectivité, l’initialisation, l’évaporation et la récompense d’après la qualité finale. C’est plus de décisions et de paramètres que GRASP ; pas un premier choix nécessaire pour obtenir une solution claire.

### 5.10 Hybridation et méthodes seulement citées

**Cours H2, p. 42–53.** Pas de recette miracle pour choisir une méthode ou ses paramètres ; analyser le paysage et essayer plusieurs méthodes. Les schémas distinguent :

| Axe | Catégories du cours | Exemple possible au projet |
|---|---|---|
| Niveau | Bas : méthode intégrée dans une autre ; haut : méthodes indépendantes | Recherche locale dans un mémétique ; recuit suivi d’un module de descente séparé |
| Mode | Relais : sortie de X utilisée par Y ; coopératif : échange de données | Construction GRASP puis descente ; plusieurs recherches partageant leurs bons placements |
| Type | Homogène : méthodes similaires ; hétérogène : différentes | Plusieurs recuits ; GRASP et VNS |
| Domaine | Partiel : sous-espaces distincts ; global : même espace de solutions | Recherche avec quelques affectations fixées ; méthodes libres sur toutes les injections |

Le support présente aussi l’algorithme **insulaire** (p. 50) : populations sur plusieurs îles et migration, avec topologie, nombre de migrants et condition de migration. La page 47 illustre une division en sous-problèmes, chacun traité par une métaheuristique, puis choix du meilleur. Cela décrit des architectures possibles ; ce n’est ni une obligation de parallélisme ni une preuve d’efficacité sur nos instances.

**Méthodes citées sans développement suffisant pour une implémentation directement fidèle :** essaims particulaires dans la classification H1 p. 8 ; algorithme à seuil, recherche dispersée et méthode des chemins O8 p. 19 ; Lin–Kernighan, Or, CACAO et GENIUS O7 p. 18–22. Les mentionner comme pistes secondaires, ne pas inventer des détails de cours absents. Aucune recherche en faisceau de largeur 64, pondération temporelle précise ou recette d’optimisation quantique n’est enseignée dans les supports analysés.

## 6. Choisir une combinaison simple pour notre projet

Cette section est une **proposition de démarche**, pas un résultat de benchmark ni une décision d’implémentation. La préférence utilisateur est de pouvoir expliquer chaque élément avec le cours et de retirer facilement un mécanisme inutile.

| Étape | Méthode à construire ou comparer | Pourquoi elle reste lisible | Ce que l’essai doit déterminer |
|---|---|---|---|
| 1 | Descente par échanges/remplacements, plusieurs départs | Codage et voisinage H1, départs multiples H1 p. 22 | Niveau de référence et coût d’une amélioration locale |
| 2 | GRASP + exactement la même descente | Construction RCL H2 puis amélioration H1 | Les départs guidés compensent-ils leur biais par rapport à des départs aléatoires ? |
| 3 | Recuit simple avec le même voisinage et budget | Acceptation de Metropolis, température, paliers H1 | Les dégradations contrôlées explorent-elles mieux que les redémarrages ? |
| 4, option | GRASP + affinage VNS du meilleur | Deux phases identifiables, H2 p. 2–14 | Une perturbation structurée apporte-t-elle un gain à budget total constant ? |
| 5, option population | Petit évolutionnaire/mémétique | Population et recherche locale explicitement enseignées | Diversité et combinaison apportent-elles assez de gain pour leur coût et leurs opérateurs ? |

Tabou et fourmis restent des méthodes du cours recevables. Elles ne sont pas déclarées moins bonnes en général ; elles demandent davantage de choix pour un budget de compilations coûteuses. On peut les comparer ensuite si un besoin précis apparaît : cycles fréquents pour tabou, intérêt d’une mémoire de construction pour fourmis.

**Règle de complexité du code :** un rôle identifiable par fonction (construire, proposer un voisin, évaluer, améliorer, contrôler le budget, sauvegarder), un petit ensemble de paramètres regroupés, aucun réglage spécifique à une instance sans justification annoncée. Ne pas cacher une succession de mécanismes sous un nom de cours qui ne les décrit pas.

## 7. Construire une estimation sans remplacer la fitness

**Adaptation.** Compter `w_ij`, nombre d’opérations à deux qubits entre les virtuels `i,j`, puis utiliser un score rapide pour choisir des départs :

`P(x)=Σ_{i<j} w_ij*d(x_i,x_j)`.

On peut employer `max(0,d-1)` pour donner une pénalité nulle aux voisins physiques. Pour des mappings complets valides à distances finies, ces deux scores diffèrent d’une constante `Σw_ij` et classent donc les mappings de la même façon. Pour une construction avec un virtuel fixé et ses partenaires déjà placés, leur différence est également indépendante du physique candidat. Des carrés de distances changeraient vraiment le classement : ce serait un choix supplémentaire à tester.

Le score incrémental vers les qubits déjà placés suit le principe glouton du cours. Une pondération des premières interactions, une préférence pour des composantes ou un ordre par degrés sont des **adaptations** inspirées des graphes, pas des prescriptions du cours sur le quantique.

Limites à conserver dans toute reprise :

- Le routage modifie les positions des états au fil du circuit.
- Les portes à deux qubits ne se décomposent pas nécessairement de la même façon en instructions natives ; les compter uniformément est une simplification.
- Les portes à un qubit et leurs simplifications influencent le coût final.
- Des opérations ajoutées sur un chemin non critique peuvent ne pas augmenter la profondeur.
- Un bon score statique ne garantit ni une bonne fitness ni un minorant utilisable en méthode exacte.
- Le sous-graphe induit par les physiques initialement utilisés n’a pas à être connexe pour qu’un mapping soit valide ; ne pas ajouter cette contrainte au problème. Les physiques initialement libres peuvent intervenir dans le routage.

Ne pas appeler `fitness` sur une liste incomplète pour construire GRASP : le score de préfixe et le coût complet sont deux objets différents. Ne pas modifier le circuit évalué en supprimant des portes jugées « peu utiles ».

## 8. Protocole expérimental et détails pratiques de reprise

### 8.1 Évaluations, budget et reproductibilité

Ces consignes sont des adaptations d’ingénierie au projet ; les principes de comparaison et de coût d’opérations sont liés à C p. 3–5 et les réglages au compromis H1 p. 11–14 / H2 p. 43, 52–53.

- Fixer la graine du générateur de recherche et transmettre explicitement ce générateur aux fonctions aléatoires.
- La graine Python ne fixe pas les parties stochastiques de la compilation Qiskit. Un coût observé peut dépendre de la graine du transpileur. Décrire le protocole de compilation avec les résultats.
- `source.py` est fourni et ne doit pas être modifié, sauf la correction de chemin explicitement permise. Ne pas fixer silencieusement une graine en réécrivant la fitness de référence. Un harnais de comparaison contrôlé doit être identifié et séparé du rendu.
- Pour un protocole de compilation déterministe fixé, cache par `(instance, protocole, tuple(mapping))`, ou cache local neuf pour chaque instance/protocole. Un seul dictionnaire global de mappings sans identité d’instance peut mélanger des problèmes différents.
- Si l’on conserve l’évaluation stochastique fournie, un cache stocke une observation et fige ce score pour la recherche ; il ne rend pas le coût mathématiquement déterministe. Une estimation de stabilité par plusieurs compilations demande de conserver les observations et de préciser l’agrégat. Ne pas mélanger meilleur observé et médiane de vérification.
- Compter les compilations **réelles**, les accès cache et le temps ; inclure départs, calibration, sélection des candidats et vérifications dans le budget annoncé, ou signaler explicitement les vérifications hors recherche.
- Vérifier le budget avant chaque compilation, y compris au milieu d’une descente ou d’un palier. Prévoir un arrêt si la recherche ne propose plus que des candidats déjà vus : le cache ne doit pas permettre une boucle infinie sans consommer le budget.
- Préserver la meilleure solution séparément du courant pour recuit, tabou et secousses. Sauvegarder la liste utile et le coût qui lui correspond.

### 8.2 Comparaisons qui permettent une décision

1. Même objectif, même version Qiskit, mêmes instances, même budget de compilations ou même limite temporelle annoncée.
2. Plusieurs graines de recherche et, si le protocole l’autorise, plusieurs graines de compilation. Distinguer ces deux sources d’aléatoire.
3. Rapporter meilleur observé **et** médiane/dispersion ; signaler une absence de répétitions. L’optimum connu sur une instance ne transforme pas les autres meilleurs connus en optima prouvés.
4. Comparer les ajouts isolément : aléatoire vs construction GRASP ; descente seule vs VNS ; même voisinage et budget pour les méthodes de trajectoire. Les appels consacrés à un ajout doivent être retirés ailleurs pour rester à budget constant.
5. Observer le coût en fonction des compilations, pas uniquement le résultat final. Un algorithme peut être préférable sous petit budget et moins performant sous grand budget.
6. Conserver paramètres, graines, mapping, score, temps, compteur, version et règle d’arrêt pour pouvoir reproduire.

Une courte expérience défavorable ne démontre pas qu’une famille entière est inefficace. Les essais de la branche Tom, s’ils sont repris, sont des résultats propres à ce code et à ce protocole, pas des résultats du cours. Ils doivent être relus sur la version de branche effectivement comparée.

### 8.3 Contexte logiciel connu au moment de ces notes

- Version imposée : `qiskit==1.2.4` ; environnement préparé et vérifié précédemment dans `.venv312` avec Python 3.12. L’ancien `.venv` était en Python 3.14.
- Depuis la racine : Bash `source .venv312/bin/activate` ; Fish `source .venv312/bin/activate.fish`, puis `python src/StudentCode.py`. Pour installer dans l’interpréteur choisi : `python -m pip`.
- Le chemin Windows QASM a été corrigé précédemment en `./Instances/Instance_{instance_num}.qasm`. Le chemin est relatif au répertoire courant ; lancer depuis la racine.
- Au moment de la préparation de ces notes, `StudentCode.py` contient encore le test fourni qui boucle sur les neuf instances ; ne pas confondre ce test et une métaheuristique existante.
- Modifier l’algorithme après « A vous de jouer ! », à part le choix `instance_num` autorisé au-dessus. Aucune implémentation d’optimisation n’est ajoutée par cette analyse documentaire.
- Le contexte court et ces notes priment pour l’état des cours analysés. Les anciennes indications de `doc/IA_workflow.md` visant un PDF par conversation décrivent l’ancien mode de remplissage ; l’inventaire réel traité ici est Cours2.

## 9. Points à vérifier avant de présenter l’algorithme final

| Question | Réponse attendue dans l’explication ou le code |
|---|---|
| Quelle méthode du cours ? | Un nom précis, une référence de pages et un mécanisme reconnaissable |
| Que représente la liste ? | Position = virtuel, valeur = physique ; aucune interprétation de tournée |
| Peut-on changer le sous-ensemble des physiques ? | Oui, remplacement ou échange avec le suffixe libre lorsque `n<m` |
| Quelle fonction décide des améliorations ? | La vraie fitness, sauf phase de construction approchée annoncée |
| Comment sort-on d’un blocage ? | Départs, température, mémoire tabou ou secousse VNS, selon la méthode choisie |
| Pourquoi les solutions restent-elles valides ? | Mouvements injectifs par construction + vérification avant export |
| Quand s’arrête-t-on ? | Budget explicite ; absence d’amélioration locale seulement si voisinage complet |
| Comment sait-on que cela aide ? | Comparaison répétée à budget comparable, ajout étudié isolément |
| Est-ce optimal ? | Seulement si une preuve ou une référence d’optimum applicable l’établit |
| Qu’est-ce qui vient du cours et de nous ? | Séparer stratégie générique enseignée, codage du mapping et estimation par distances |

**Décision à conserver :** préférer une combinaison courte et défendable. GRASP + descente et, si les essais le justifient, un affinage VNS sont des propositions directement reliées aux supports. Le recuit simple constitue une alternative du cours. Le choix final demeure ouvert jusqu’à l’expérimentation et à la discussion avec Eva.

## 10. Empreintes des sources

Pour détecter un remplacement du PDF et un éventuel décalage de pagination :

| ID | SHA-256 |
|---|---|
| G1 | `d75f4710d90f004fd61242014b6c1650b4f09aa709dbd28f2a3565f92b2fd239` |
| G2 | `e3b29578483f915e409b78258a4f1aa7e045c3f45c7703d887b1392ecfed2fde` |
| C | `d0d938ba253c89fd5c6319c3e0c23055fa6f5b02a63076e1ce13a0d299275981` |
| G3 | `9fadfbb25a15466019162ee4078042f21842ae3ddf8038c7ad5666c69d11ad4e` |
| G4 | `53f15db80979aa4499d0ff9bff8e4589f2a1b44aa2978b082500e1bdc43c2413` |
| G5 | `ed28b122ebecd1a0ecbca4c5e2e9aed42ee5d894e2572fbcd660ab4cbfe257a1` |
| G6 | `1f6a812916fd681fe6b68061ee642522ae567a928cfd3ee39912251226bdb802` |
| O1 | `a184387ac1c1b55087e898c565b4c17a8814e3cff33808706769c3c7b9cc06d4` |
| O2 | `cde837b145384c0c0682013a8183d7d09b79c467be57ac08e910f7db23c1d5e1` |
| O3 | `7e3b330f66b58cbe8a90501274a8fc328a637812d2106805065c2c02c6addbad` |
| O4 | `120603e6fb4f41298c77651d81f9dde4f0d82eb46b1e696e6380b099b84b64d5` |
| O5 | `d43c8e3cb4409657534afe90abdbe2276273662a0c5c2f18ba045eae3396186f` |
| O6 | `8c91960a2e0aabfd59ba92bb269585016245bacb68c32ab66007df959954edd9` |
| O7 | `8349dda6fb101895d05edd663ea2ce2c2111142fd2ca5686311af5360e513186` |
| O8 | `a4ca6f0568910e4adda98e63d56ceb235f6295e4782cbbba1fb204aa713b7cf2` |
| H1 | `a0cc8a8e11f3a633e751ce4b2000904dfbdda83c2ca5fd82373074002f3e2784` |
| H2 | `9b429f9916f704ba421b5646dcf7fa4145e69ec77224b2872d85269ee266d293` |
