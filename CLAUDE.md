# Projet Graphes & Optimisation Combinatoire — Qubit Allocation (FPMs 2026)

Ce fichier est chargé automatiquement par Claude Code à chaque session.
Il doit rester **court** : chaque ligne coûte des tokens à chaque prompt.
Détails → `doc/`. Méthodes vues en cours → `doc/contexte_cours.md` (importé ci-dessous).

## Le problème (résumé de doc/GOC_2026_Qubit_Allocation.pdf)
- **Permutation partielle** : choisir une liste ordonnée de `n` entiers **deux à deux distincts** dans `{0..m-1}` (n ≤ m).
  `mapping[i] = p` ⇔ qubit virtuel `i` du circuit placé sur le qubit physique `p`.
- **Objectif : minimiser** `fitness(mapping)` = profondeur du circuit après routage Qiskit (SWAP ajoutés quand deux qubits liés par une CNOT ne sont pas voisins sur la machine).
- La fitness est une **boîte noire coûteuse** (transpilation Qiskit niveau 3, ~0,1–1 s/appel) → le nombre d'évaluations est LE budget à surveiller.
- ⚠ La fitness est **bruitée** : `seed_transpiler` non fixé → un même mapping peut donner 309 puis 353 (inst. 5). Appels mesurés 0,04–0,17 s. Comparer sur min ET médiane de plusieurs tirages. Voir `doc/progression.md` (étape 6).
- Ce n'est **pas** exactement de l'association de graphes pondérée : les besoins de connexion varient dans le temps (on peut casser puis reconstruire une connexion). Une heuristique « graphe d'interaction pondéré » est un bon point de départ / une bonne solution initiale, pas l'objectif réel.
- Graphes physiques : instances 1-3 → 16 qubits (anneau + cordes, défini dans `source.py`), 4-6 → `Fake20QV1` (20), 7-9 → `Fake27QPulseV1` (27).

| Inst | n  | m  | SABRE (IBM) | Prof. (GRASP) |
|------|----|----|-------------|---------------|
| 1    | 12 | 16 | 50          | 31            |
| 2    | 16 | 16 | 59*         | 59*           |
| 3    | 10 | 16 | 108         | 113           |
| 4    | 19 | 20 | 35          | 30            |
| 5    | 12 | 20 | 323         | 308           |
| 6    | 14 | 20 | 25          | 25            |
| 7    | 20 | 27 | 22*         | 22*           |
| 8    | 20 | 27 | 17          | 17            |
| 9    | 25 | 27 | 51          | 36            |
(* = optimum prouvé)

## Contraintes de l'énoncé (NE PAS ENFREINDRE)
- **Ne pas modifier `src/source.py`** (sauf le chemin ligne 122, voir ci-dessous).
- Dans `src/StudentCode.py` : ne rien modifier au-dessus de « A vous de jouer ! », à part `instance_num`.
- `qiskit==1.2.4` exactement (ne pas changer de version).
- Méthode attendue : une **métaheuristique** (cf. méthodes du cours).
- Rendu : fichier texte contenant exactement la solution puis son coût, séparés par des espaces, ex. `1 0 2 53`.
  Nom : `Groupe7_Challenge_[instance].txt` (diapositive 12 de l'énoncé), écrit dans `resultats/`.

## Environnement / pièges connus
- venv : `.venv312` (Python 3.12, qiskit 1.2.4). Lancer : `.venv312/bin/python src/StudentCode.py`.
- `source.py:122` utilise `.\Instances\...` (Windows) → sous Linux remplacer par `./Instances/Instance_{instance_num}.qasm` (autorisé par le commentaire de StudentCode.py).
- Le chemin est relatif au **répertoire courant** : lancer depuis la racine du repo : `python src/StudentCode.py`.

## Arborescence
- `src/source.py` — chargement instances + `fitness_inner` (fourni, ne pas toucher)
- `src/StudentCode.py` — notre méthode actuelle (point d'entrée, `recherche_elite`)
- `src/historique_algos.py` — toutes les anciennes méthodes + outil de comparaison (`python src/historique_algos.py <méthodes>`)
- `resultats/` — CSV bruts des campagnes et fichiers de rendu
- `Instances/Instance_{1..9}.qasm` — circuits OpenQASM 2.0
- `doc/` : `contexte_cours.md`, `prompt.md` (usage de l'IA), `progression.md` (ce qui a été fait), `pistes.md` (suite), `resultats.md` (tableau comparatif unique : ajouter une ligne par nouvelle méthode) ; énoncé et cours en PDF
- Garder cette structure : pas de nouveaux fichiers .py ou .md sans demande d'Eva.
- Branches : `main`, `exp/Eva`, `exp/Julia`

## Règles de travail pour l'IA
- Répondre en **français**. Code/commentaires : français ou anglais, mais cohérent dans un fichier.
- Privilégier les méthodes **vues en cours** (voir contexte ci-dessous) et dire explicitement laquelle on utilise.
- **Ne pas relire les PDF** de `doc/Cours2/` sauf demande explicite : utiliser `doc/contexte_cours.md`.
- Toujours : cacher les évaluations (dict `tuple(mapping) → coût`), fixer une graine aléatoire, logger meilleur coût / nb d'évaluations / temps.
- Toute solution produite doit être vérifiée valide (longueur n, valeurs distinctes, dans `[0, m-1]`).
- Changements de code minimaux et ciblés ; ne pas réécrire ce qui marche.

## Contexte du cours
@doc/contexte_cours.md
