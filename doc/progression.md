# Progression — ce qui a été fait, dans l'ordre

Chiffres : [resultats.md](resultats.md) (lignes E1…N2). Code : anciennes méthodes dans [historique_algos.py](../src/historique_algos.py), méthode actuelle dans [StudentCode.py](../src/StudentCode.py). Suite : [pistes.md](pistes.md).

## Notes de départ (Eva)

- Modéliser : comment coder la solution ? Quel mouvement pour passer d'une solution à une autre ? L'ensemble des mouvements donne le voisinage.
- Lire une instance : quels qubits sont utilisés, quelles opérations leur sont appliquées, quelles paires doivent interagir ?
- Pouvoir régler les paramètres pour jouer sur l'intensification et la diversification ; essayer des méthodes à population et à solution unique.

## Codage commun à toutes les méthodes

- Solution : liste de `n` physiques distincts (`mapping[i] = p`). Deux mouvements : **échanger** deux virtuels, ou **déplacer** un virtuel vers un physique libre. Les solutions restent toujours valides.
- **Cache** des évaluations, **graine** fixée, vérification de validité avant export.
- **Score rapide** (notre adaptation) : `Σ interactions(i,j) × (distance(x_i, x_j) − 1)`, avec les distances de Floyd sur la machine. Il sert à construire des départs, jamais à juger : seule `fitness` décide.

## Étape 1 — Trois méthodes simples du cours (lignes E1–E3)

Descente, GRASP et VNS (cours 3.1 p. 20–28 ; 3.2 p. 2–14), 100 appels, trois graines.
**Retenu :** la descente approfondit bien un départ ; GRASP donne de meilleurs départs sur les grandes instances (4, 7, 8, 9). D'où l'idée de les combiner.

## Étape 2 — Hybride : plusieurs départs, descentes, puis VNS (E4)

Cinq départs (identité, GRASP, aléatoire, GRASP, aléatoire), une descente de 200 appels sur chacun, puis VNS sur le meilleur ; 2 010 appels au total.
**Retenu :** gros progrès par rapport à l'étape 1, mais Tom faisait mieux sur 6 instances.

## Étape 3 — Départs GRASP « préparés » (E5)

Les deux départs GRASP sont d'abord améliorés par un recuit sur le score rapide (10 000 mouvements, aucun appel à `fitness`).
**Retenu :** 5 améliorations, 2 dégradations, 2 égalités. Gain net sur les grandes instances (7 : 34 → 22 ; 8 : 32 → 21).

## Étape 4 — Cinq variantes de la phase finale (E6–E9, E11)

On remplace le VNS final par : recuit sur le vrai coût, descente acceptant les égalités, VNS diversifié, voisins guidés par le score rapide, ou tabou. Exploration avec la graine 7, puis confirmation des deux meilleures (recuit, guidage) avec les graines 17 et 27.
**Retenu :** recuit vrai 10 gains / 4 pertes / 4 égalités, guidage 7 / 3 / 8, face au VNS. Égalités, VNS diversifié et tabou ne sont pas confirmés.

## Étape 5 — Guidage puis recuit (E10) et version du 7 décembre

Combinaison testée : 5 gains, 8 pertes, 14 égalités face au recuit seul, donc non retenue. **Ancienne solution = départs préparés → descentes → recuit vrai** (fonction `recherche_hybride`, phase `recuit_vrai`).

## Ce qu'ont fait les autres branches

- **Tom** (`exp/tom`) : départs guidés par une recherche en faisceau (64 placements partiels, groupes de qubits), descentes sans répétition des échanges, puis affinage par perturbations ; 2 010 appels.
- **Julia** (`exp/Julia`) : beaucoup de recuits sur le score rapide (40 candidats), évaluation des meilleurs, puis recherche locale acceptant les égalités, voisins guidés une fois sur deux, secousses ; 200 s par instance. C'est la meilleure de l'équipe sur 8 et 9.
- `exp/Martin` = `main` : rien de nouveau.

## Étape 6 — Découverte : la fitness est bruitée (8 décembre)

`source.py` ne fixe pas la graine de Qiskit : **un même placement donne des profondeurs différentes** (instance 5 : de 309 à 360 ; instance 3 de Tom : de 119 à 148). Les étapes 2 à 5 fixaient cette graine pendant les tests : on optimisait une seule version figée de la fitness, et beaucoup d'écarts entre variantes (309 / 312 / 315…) étaient plus petits que le bruit. C'est pour ça que les améliorations semblaient ne jamais être nettes.
Autre constat : un appel coûte 0,04 à 0,17 s, et 2 010 appels ne prennent qu'une à cinq minutes. L'énoncé n'impose pas de limite.

## Étape 7 — Méthode actuelle : recuits avec réchauffages + élite réévaluée (N1, N2)

Dans `StudentCode.py`, fonction `recherche_elite` :

1. Départs : identité, deux GRASP préparés, deux aléatoires (repris de l'étape 3).
2. Recuits successifs sur le vrai coût (cours 3.1 p. 29–39), pendant 75 % du temps. Chaque cycle repart du meilleur placement, ou d'un des 5 meilleurs (élitisme, cours 3.2). La température de départ vaut 3 % du coût.
3. Intensification : les 10 meilleurs placements sont recompilés jusqu'à 30 fois ; le coût d'un placement est la plus petite profondeur observée.
4. Budget en **secondes** (240 s par défaut) au lieu d'un nombre d'appels.

**Résultats en conditions réelles :** contre l'ancienne solution, 12 gains / 3 pertes / 3 égalités, et 14 / 2 sur les médianes (placements plus stables). À 600 s, gains surtout sur 8 et 9. Face au prof : meilleure sur 1, 3 et 4, égale sur 2, 6 et 7, en retard sur 5, 8 et surtout 9 (45 contre 36).

**Décision d'Eva :** ne pas réinjecter les meilleurs placements de l'équipe comme départs (ligne X), car l'algorithme doit rester bon sur d'autres instances.

## Étape 8 — Rangement du dépôt (8 décembre)

Il ne reste que trois fichiers Python : `source.py` et `StudentCode.py` (fournis), plus `historique_algos.py` qui contient toutes les anciennes méthodes et l'outil de comparaison. Les résultats bruts sont rangés dans `resultats/`. Les anciens fichiers de doc et de code restent consultables dans l'historique git (commit `f74f84f` et précédents).
