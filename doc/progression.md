# Progression

- Essai initial : 100 appels, trois graines ; descente meilleure sur 1/2/3/5, GRASP sur 4/7/8/9, VNS sur 2/6 (égalité sur 2).
- Choix : plusieurs départs → descente sur chacun → VNS depuis le meilleur.
- Version simple : identité + deux départs GRASP + deux aléatoires ; 200 appels par départ, puis descentes VNS de 125 appels, budget total 2 010.
- Les trois premières méthodes sont conservées dans `src/algorithmes_simples.py`.
- Comparaison à budget égal (2 010 appels maximum), graines Python/Qiskit 7 : 2 victoires, 6 défaites, 1 égalité face à Tom. Un seul essai par instance.
- Le VNS améliore les départs sur 7 instances ; cela ne démontre pas qu’il vaut mieux que d’autres usages du budget.
- Tableau et limites : [résultats.md](résultats.md). Avant tout nouvel ajout, confirmer sur plusieurs graines ; aucun réglage après observation.
- Dernier code de Julia testé avec ses 200 s par instance ; comparaison avec les références du PDF : [tableau final](comparaison_finale.md). Budgets différents, aucun classement général.
- Préparation des deux départs GRASP par recuit rapide (10 000 mouvements), descente/VNS inchangés : 5 gains, 2 pertes, 2 égalités à 2 010 appels (graines 7). Un seul essai ; pas de gain garanti.
