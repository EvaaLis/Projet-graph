# Projet-graph

## Solutions du groupe 7

Les placements sont donnés dans l’ordre des qubits logiques du circuit. Dans chaque fichier, le dernier entier est le coût calculé par `fitness`.

| Instance | Fichier de rendu | Placement | Coût |
|---|---|---|---:|
| 1 | [Groupe7_Challenge_1.txt](solutions/Groupe7_Challenge_1.txt) | `1 3 9 0 13 7 4 2 5 15 11 12` | 32 |
| 2 | [Groupe7_Challenge_2.txt](solutions/Groupe7_Challenge_2.txt) | `0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15` | 59 |
| 3 | [Groupe7_Challenge_3.txt](solutions/Groupe7_Challenge_3.txt) | `6 9 10 5 13 2 3 4 12 11` | 116 |
| 4 | [Groupe7_Challenge_4.txt](solutions/Groupe7_Challenge_4.txt) | `12 7 13 11 14 10 9 6 8 18 1 17 5 3 15 0 2 19 4` | 31 |
| 5 | [Groupe7_Challenge_5.txt](solutions/Groupe7_Challenge_5.txt) | `15 17 14 0 2 6 3 18 4 11 5 10` | 312 |
| 6 | [Groupe7_Challenge_6.txt](solutions/Groupe7_Challenge_6.txt) | `17 5 13 10 2 7 8 3 1 6 19 15 16 14` | 28 |
| 7 | [Groupe7_Challenge_7.txt](solutions/Groupe7_Challenge_7.txt) | `14 11 8 5 3 2 1 4 7 10 12 15 18 21 23 24 25 22 19 16` | 22 |
| 8 | [Groupe7_Challenge_8.txt](solutions/Groupe7_Challenge_8.txt) | `12 13 23 24 15 18 0 1 16 19 22 4 26 17 21 2 14 6 7 10` | 25 |
| 9 | [Groupe7_Challenge_9.txt](solutions/Groupe7_Challenge_9.txt) | `20 13 17 2 3 6 4 5 1 9 11 16 25 14 22 19 24 23 21 18 15 12 10 7 0` | 39 |

Ce lot a été généré avec Qiskit 1.2.4 et la même version de l'algorithme pour les neuf instances, à 2 010 évaluations chacune. La recherche combine des départs guidés et huit descentes d'affinage. [Guide de l'algorithme](algorithm.md) · [Comparaison avec IBM et Jérôme Rouzé](EXP_TOM.md)
