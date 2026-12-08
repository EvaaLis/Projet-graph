# Résultats — tableau comparatif

Profondeur après compilation : **plus petit = meilleur**. `a / b` = deux lancements (graines Python 1 et 2). `*` = optimum prouvé. `—` = instance non testée.
Ligne `↳ médiane` : médiane de 30 recompilations du placement rendu, c'est-à-dire ce qu'une réévaluation donnerait typiquement (la fitness est bruitée).
**Qiskit 7** = graine de compilation fixée pendant le test (fitness figée, avant le 8 déc.) ; **Qiskit libre** = conditions réelles du rendu.
Fonctions : [historique_algos.py](../src/historique_algos.py) (anciennes) et [StudentCode.py](../src/StudentCode.py) (actuelle). Données brutes : [resultats/](../resultats/).

**Ajouter une méthode** : une ligne (et sa ligne `↳ médiane` si mesurée) avec le nom de la fonction, le protocole et les neuf coûts ; ne pas modifier les lignes existantes.

| # | Méthode (fonction) | Protocole | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R1 | Prof, GRASP (« meilleure solution connue ») | Énoncé, budget inconnu | 31 | 59* | 113 | 30 | 308 | 25 | 22* | 17 | 36 |
| R2 | IBM SABRE | Énoncé, budget inconnu | 50 | 59* | 108 | 35 | 323 | 25 | 22* | 17 | 51 |
| E1 | Descente (`descente`) | 100 appels, Qiskit libre, médiane graines 0/1/2 | 39 | 59 | 121 | 41 | 324 | 38 | 63 | 40 | 77 |
| E2 | GRASP (`grasp`) | idem | 41 | 69 | 137 | 36 | 333 | 38 | 52 | 34 | 63 |
| E3 | VNS (`vns_simple`) | idem | 46 | 59 | 124 | 39 | 336 | 37 | 62 | 43 | 82 |
| E4 | Hybride : départs + descentes + VNS (`hybride_initial`) | 2 010 appels, Qiskit 7, graine 7 | 31 | 59 | 111 | 35 | 313 | 28 | 34 | 32 | 46 |
| E5 | + départs GRASP préparés (`hybride_prepare`) | idem | 32 | 59 | 116 | 29 | 310 | 28 | 22 | 21 | 45 |
| E6 | Variante égalités (`egalites`) | idem | 31 | — | 110 | 31 | 320 | 28 | — | 22 | 45 |
| E7 | Variante VNS diversifié (`vns_diversifie`) | idem | 32 | — | 116 | 30 | 314 | 28 | — | 22 | 44 |
| E8 | Variante tabou (`tabou`) | idem | 32 | — | 116 | 31 | 320 | 28 | — | 22 | 45 |
| E9 | Variante guidage (`guidage`) | 2 010 appels, Qiskit = graine, médiane 7/17/27 | 32 | 59 | 118 | 31 | 316 | 25 | 22 | 19 | 45 |
| E10 | Guidage puis recuit (`combinaison`) | idem | 32 | 59 | 116 | 31 | 316 | 25 | 22 | 21 | 39 |
| E11 | Recuit vrai = ancienne solution (`recuit_vrai`) | idem | 31 | 59 | 117 | 29 | 312 | 25 | 22 | 22 | 46 |
| T1 | Tom, relancé (branche `exp/tom`) | 2 010 appels, Qiskit 7, graine 7 | 34 | 59 | 116 | 30 | 309 | 25 | 22 | 24 | 42 |
| T2 | Tom, ses fichiers exportés | 2 010 appels, son lancement | 30 | 59 | 119 | 31 | 313 | 25 | 22 | 21 | 40 |
| | ↳ médiane | 30 recompilations, Qiskit libre | 30 | 59 | 141 | 38 | 318 | 25 | 22 | 21 | 43 |
| J1 | Julia, relancée (branche `exp/Julia`) | 200 s, Qiskit 7, graine 7 | 30 | 59 | 116 | 30 | 315 | 25 | 22 | 17 | 37 |
| | ↳ médiane | 30 recompilations, Qiskit libre | 30 | 59 | 136 | 35 | 358,5 | 25 | 22 | 21 | 37 |
| A1 | Ancienne solution (`recuit_vrai`) | 2 010 appels, Qiskit libre, graines 1 / 2 | 32 / 33 | 59 | 122 / 105 | 33 / 31 | 313 / 315 | 28 | 25 | 23 | 49 / 47 |
| | ↳ médiane | 30 recompilations | 42 / 39 | 59 | 151 / 124,5 | 39,5 / 33 | 318,5 / 317,5 | 28 | 25 | 23,5 / 23 | 49 / 47 |
| N1 | **Actuelle** : recuits + élite réévaluée (`recherche_elite`) | 240 s, Qiskit libre, graines 1 / 2 | 30 / 26 | 59 | 114 / 112 | 29 / 30 | 314 / 313 | 25 / 27 | 23 / 22 | 19 / 22 | 49 / 53 |
| | ↳ médiane | 30 recompilations | 36 / 26 | 59 | 124 / 115 | 35,5 / 31,5 | 317,5 / 315,5 | 25 / 27 | 23 / 22 | 22 | 55 / 56 |
| N2 | **Actuelle**, même code | 600 s (≈ 470 s utilisées), Qiskit libre, graines 1 / 2 | 27 / 28 | 59 | 110 / 116 | 28 / 30 | 314 / 316 | 25 | 23 / 22 | 18 / 22 | 45 / 48 |
| | ↳ médiane | 30 recompilations | 27 / 28 | 59 | 114 / 136 | 28 / 33 | 319 | 25 | 23 / 22 | 18 / 22 | 48 |
| X | *Abandonné* : actuelle + placements connus de l'équipe en départs | 240 s, Qiskit libre, graine 1 | 28 | 59 | 110 | 28 | 308 | 25 | 22 | 17 | 36 |

Fichiers : E1–E3 `resultats_bruts.csv` ; E4 `resultats_hybride.csv` ; E5 `resultats_preparation.csv` ; E6–E8 `resultats_cinq_pistes_exploration.csv` ; E9, E11 `resultats_cinq_pistes_confirmation.csv` (+ exploration pour la graine 7) ; E10 `resultats_cinq_pistes_combinaison.csv` ; T1 `resultats_hybride.csv` ; J1 `resultats_julia.csv` ; T2, J1 médianes, A1, N1, X `resultats_piste1.csv` ; N2 `resultats_piste1_600s.csv`. Les prochaines comparaisons s'écrivent dans `resultats/comparaison_*.csv`.
