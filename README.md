# Projet-graph

## Solutions du groupe 7

Les placements sont donnés dans l’ordre des qubits logiques du circuit. Dans chaque fichier, le dernier entier est le coût calculé par `fitness`.

| Instance | Fichier de rendu | Placement | Coût |
|---|---|---|---:|
| 1 | [Groupe7_Challenge_1.txt](solutions/Groupe7_Challenge_1.txt) | `13 9 11 1 6 14 10 15 5 0 4 12` | 30 |
| 2 | [Groupe7_Challenge_2.txt](solutions/Groupe7_Challenge_2.txt) | `0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15` | 59 |
| 3 | [Groupe7_Challenge_3.txt](solutions/Groupe7_Challenge_3.txt) | `12 2 3 13 6 9 10 5 4 11` | 119 |
| 4 | [Groupe7_Challenge_4.txt](solutions/Groupe7_Challenge_4.txt) | `12 11 13 7 16 9 8 19 6 2 1 17 10 4 18 15 3 0 14` | 31 |
| 5 | [Groupe7_Challenge_5.txt](solutions/Groupe7_Challenge_5.txt) | `13 18 16 10 2 0 19 4 7 14 15 11` | 313 |
| 6 | [Groupe7_Challenge_6.txt](solutions/Groupe7_Challenge_6.txt) | `12 8 5 10 17 18 14 16 2 3 7 11 9 6` | 25 |
| 7 | [Groupe7_Challenge_7.txt](solutions/Groupe7_Challenge_7.txt) | `14 11 8 5 3 2 1 4 7 10 12 15 18 21 23 24 25 22 19 16` | 22 |
| 8 | [Groupe7_Challenge_8.txt](solutions/Groupe7_Challenge_8.txt) | `5 8 6 7 20 19 24 25 0 1 4 23 10 14 12 26 2 13 11 16` | 21 |
| 9 | [Groupe7_Challenge_9.txt](solutions/Groupe7_Challenge_9.txt) | `9 12 20 21 6 4 1 3 5 13 11 14 16 2 22 25 23 19 24 18 15 8 10 7 0` | 40 |

Ce lot a été généré avec Qiskit 1.2.4 et la même version de l'algorithme pour les neuf instances, à 2 010 évaluations chacune. La recherche combine des départs guidés, dont deux par groupes de qubits, et huit passages d'affinage. Chaque descente utilise les échanges simples sans répétition. [Guide de l'algorithme](algorithm.md) · [Comparaison avec IBM et Jérôme Rouzé](EXP_TOM.md)
