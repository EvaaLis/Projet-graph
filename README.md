# Projet-graph

## Solutions du groupe 7

Les placements sont donnés dans l’ordre des qubits logiques du circuit. Dans chaque fichier, le dernier entier est le coût calculé par `fitness`.

| Instance | Fichier de rendu | Placement | Coût |
|---|---|---|---:|
| 1 | [Groupe7_Challenge_1.txt](solutions/Groupe7_Challenge_1.txt) | `10 0 3 15 12 4 9 14 11 6 1 5` | 32 |
| 2 | [Groupe7_Challenge_2.txt](solutions/Groupe7_Challenge_2.txt) | `0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15` | 59 |
| 3 | [Groupe7_Challenge_3.txt](solutions/Groupe7_Challenge_3.txt) | `6 9 10 5 13 3 2 4 12 11` | 116 |
| 4 | [Groupe7_Challenge_4.txt](solutions/Groupe7_Challenge_4.txt) | `12 11 13 7 10 18 8 6 0 3 16 5 4 15 1 19 9 2 17` | 31 |
| 5 | [Groupe7_Challenge_5.txt](solutions/Groupe7_Challenge_5.txt) | `17 18 14 10 5 4 0 19 16 13 11 12` | 317 |
| 6 | [Groupe7_Challenge_6.txt](solutions/Groupe7_Challenge_6.txt) | `18 0 11 12 2 7 8 4 6 5 17 13 1 16` | 28 |
| 7 | [Groupe7_Challenge_7.txt](solutions/Groupe7_Challenge_7.txt) | `14 11 8 5 3 2 1 4 7 10 12 15 18 21 23 24 25 22 19 16` | 22 |
| 8 | [Groupe7_Challenge_8.txt](solutions/Groupe7_Challenge_8.txt) | `5 8 6 7 20 16 22 25 0 1 4 24 10 14 12 26 2 13 11 19` | 21 |
| 9 | [Groupe7_Challenge_9.txt](solutions/Groupe7_Challenge_9.txt) | `20 13 17 4 6 10 12 15 7 18 21 23 24 25 22 19 16 14 11 8 5 3 2 1 0` | 36 |

Ce lot a été généré avec Qiskit 1.2.4 et la même version de l'algorithme pour les neuf instances, à 2 010 évaluations chacune. La recherche combine des départs guidés, dont deux par groupes de qubits, et huit descentes d'affinage. [Guide de l'algorithme](algorithm.md) · [Comparaison avec IBM et Jérôme Rouzé](EXP_TOM.md)
