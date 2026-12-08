# Pistes

Où on en est : [progression.md](progression.md), étape 7. Chiffres : [resultats.md](resultats.md).
Contraintes : rester sur des méthodes du cours et leurs combinaisons, avec un code simple ; ne pas réinjecter de placements trouvés lors de lancements précédents.

## Questions à poser au professeur

1. Recompile-t-il notre placement ? Si oui, c'est la **médiane** qui compte, pas le coût rendu (la fitness est bruitée).
2. Y a-t-il une limite de temps par instance ?
3. Pour ses chiffres « GRASP » : quel budget, combien de lancements ?

Nom du fichier de rendu : `Groupe7_Challenge_k.txt`, comme sur la diapositive 12 de l'énoncé. `StudentCode.py` l'écrit dans `resultats/`.

## Piste 1 — Recuits avec réchauffages + élite réévaluée ✅ implémentée

C'est la méthode actuelle (`recherche_elite`). Son point faible : les grandes instances 8 et 9 (n = 20–25, m = 27). Améliorations à tester, une par une, avec `historique_algos.py` :

| Amélioration | Idée | Cours | Pourquoi |
|---|---|---|---|
| 1a. Plus de départs préparés | Construire ~30 GRASP préparés sur le score rapide (aucun appel à fitness) et n'évaluer que les 5–10 meilleurs | GRASP 3.2 p. 6–14 | C'est ce qui réussit à Julia sur 8 et 9 (17, 37) |
| 1b. Descente courte après chaque cycle | Finir chaque recuit par une descente limitée | Descente 3.1 p. 20–28, hybridation 3.2 p. 42–53 | L'ancienne solution, qui fait des descentes, est meilleure sur la 9 |
| 1c. Plusieurs graines en parallèle | Lancer 8 recherches en même temps (16 cœurs) et garder la meilleure | Départs multiples 3.1 p. 22 | Même durée en temps d'horloge, plus d'essais ; à comparer à temps de calcul égal |

## Piste 2 — Mémétique (population)

Population de 10–12 placements (GRASP préparés et aléatoires) ; sélection par tournoi de 2 ; **croisement qui garde les placements valides** : conserver les affectations communes aux deux parents, compléter avec le parent 1 si le physique est libre, sinon avec le parent 2, sinon avec un physique libre au hasard ; mutation de 1–2 mouvements ; courte descente sur l'enfant ; il remplace le pire s'il est meilleur et différent. Même évaluation et même intensification finale que la piste 1.

- Cours : évolutionnaire et mémétique, 3.2 p. 15–31. Jamais essayé dans l'équipe.
- Intérêt : combiner des morceaux de bons placements, utile pour 8 et 9.
- Risque : plus de code et de paramètres ; le croisement est notre adaptation.

## Piste 3 — Colonie de fourmis sur les affectations

Phéromone `τ[i][p]` pour « virtuel i sur physique p » ; visibilité `η = 1 / (1 + coût GRASP incrémental)` ; chaque fourmi construit un placement en tirant `p` avec une probabilité ∝ `τ^a · η^b` parmi les physiques libres ; évaporation `ρ = 0,1` ; dépôt par les meilleures fourmis ; courte descente sur la meilleure.

- Cours : 3.2 p. 33–41.
- Intérêt face au bruit : la phéromone fait la moyenne de centaines d'évaluations, elle est moins trompée par un tirage chanceux.
- Risque : paramètres `a`, `b`, `ρ` à régler ; plus lent à converger.

## Comment tester une piste

1. Ajouter la fonction dans `StudentCode.py`, ou dans `historique_algos.py` si c'est une variante.
2. Ajouter son nom dans `METHODES` et dans `lancer()` de `historique_algos.py`.
3. Depuis la racine : `.venv312/bin/python src/historique_algos.py nouvelle ma_methode`. Le CSV s'écrit dans `resultats/`.
4. Ajouter une ligne à [resultats.md](resultats.md), et une étape à [progression.md](progression.md).
