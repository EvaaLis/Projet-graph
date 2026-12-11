# Algorithme de placement de qubits

[Retour au README](../README.md) · [Code de l’algorithme](../src/StudentCode.py)

## 1. Modéliser l’instance

Chaque instance fournit un **circuit quantique** et un **graphe de couplage** qui décrit les connexions directes entre les positions physiques du processeur. Un **placement** indique où se trouve chaque qubit logique au départ. Par exemple, `[2, 0, 3]` place les qubits logiques 0, 1 et 2 aux positions physiques 2, 0 et 3. Chaque qubit occupe une position distincte. C’est une **permutation partielle** de `n` positions parmi les `m` disponibles.

La contrainte d’unicité reprend la notion d’**affectation** du cours. Le coût d’une interaction dépend ici des deux positions attribuées à la paire de qubits concernée. On représente ces dépendances par un second graphe dont les sommets sont les qubits logiques. Le poids entre deux qubits correspond au nombre de portes à deux qubits qui les font interagir. [Énoncé du projet](GOC_2026_Qubit_Allocation.pdf) · [Le problème d’affectation](Cours/TEAMS-MCGT-FlotMaxCoutMin-Affectation.pdf)

### Deux façons d’évaluer un placement

Le **coût réel** est la profondeur du circuit que Qiskit obtient après l’avoir adapté au processeur et au placement de départ. La **profondeur** compte les couches d’opérations qui doivent se succéder. Par exemple, deux portes sur des qubits distincts peuvent partager une première couche. Si une troisième porte utilise ensuite les deux qubits, elle occupe une deuxième couche. Le circuit a donc une profondeur de deux. Quand les qubits nécessaires à une porte sont éloignés, Qiskit peut devoir ajouter des opérations de routage, ce qui peut augmenter la profondeur. C’est la profondeur finale que le projet cherche à minimiser. [Fonction objectif](../src/source.py)

Le **coût approximatif** permet de comparer rapidement les placements avant de les évaluer avec Qiskit. Il attribue une pénalité à chaque paire de qubits qui interagit, en fonction de la distance entre leurs positions. Deux positions voisines sont à une connexion l’une de l’autre. En soustrayant 1 à la distance, on leur donne une pénalité nulle. Plus les positions sont éloignées et plus les deux qubits interagissent souvent, plus la pénalité augmente.

Le programme calcule une seule fois par instance la distance minimale entre toutes les positions, en traitant chaque connexion comme utilisable dans les deux sens. **Floyd–Warshall** teste pour chaque paire si passer par une position intermédiaire raccourcit le trajet connu. Sur le chemin `0 — 1 — 2`, aller de 0 à 2 en passant par 1 demande deux connexions. Si trois portes font interagir les qubits placés en 0 et en 2, leur contribution au score est `3 × (2 − 1) = 3`. Le programme additionne ensuite les contributions de toutes les paires qui interagissent. [Algorithme de Floyd dans le cours](Cours/TEAMS-OC-3.pdf) · [Calcul du coût approximatif](../src/StudentCode.py)

Le score approximatif regroupe les portes par paire. La profondeur obtenue avec Qiskit dépend aussi de l’ordre des portes, des opérations que le routage ajoute et de celles qui peuvent partager une couche. Un placement bien classé par le score approximatif peut donc donner un circuit plus profond qu’un autre.

## 2. Déroulement de la recherche

Cette description correspond à la branche `exp/challenge`. Le budget nominal est de **600 s par instance**. [Code de l’algorithme](../src/StudentCode.py)

### Étape 1 · Produire des candidats par recuit simulé

Chaque recuit commence par un placement aléatoire et explore des **placements voisins**, obtenus en appliquant un seul mouvement au placement courant. Par exemple, à partir de `[2, 0, 3]`, échanger les positions des deux premiers qubits donne `[0, 2, 3]`. Déplacer le deuxième qubit vers la position libre 1 donne `[2, 1, 3]`.

La température initiale est estimée sur 30 paires de placements voisins. Chaque recuit effectue 20 000 itérations et termine à un cinquantième de la température initiale. De nouveaux recuits sont lancés pendant une fenêtre de 30 s. Le programme conserve les 40 meilleurs placements distincts, ou tous les placements trouvés s’il y en a moins.

```text
Tant que le budget de l’étape permet de lancer un recuit :
    Tirer un placement initial et fixer la température de départ
    À chaque itération :
        Tirer un voisin et calculer son écart de coût approximatif Δ
        Accepter le voisin si son coût est inférieur ou égal au coût courant. S’il coûte Δ de plus, l’accepter avec la probabilité exp(−Δ / T), où T est la température.
        Enregistrer le meilleur placement du recuit et abaisser T
    Ajouter le meilleur placement de ce recuit aux candidats
Classer les candidats distincts et transmettre les mieux classés
```

Le **recuit simulé** accepte parfois une dégradation pour sortir d’un minimum local. Cette possibilité diminue avec la température. Les départs aléatoires répétés explorent plusieurs régions de l’espace des placements. [Métaheuristiques, partie 1](Cours/TEAMS-META-Partie1.pdf)

### Étape 2 · Sélectionner jusqu’à quatre départs avec Qiskit

Le programme reprend les candidats du recuit et ajoute une solution connue si elle a été renseignée. Il consacre jusqu’à 45 s à l’évaluation des candidats distincts. Le premier départ est le placement de profondeur minimale. En cas d’égalité, il garde le premier candidat évalué.

Pour choisir chaque départ suivant, le programme compte combien d’affectations diffèrent entre le candidat et chacun des départs déjà retenus. Il privilégie le candidat dont la plus petite de ces distances est la plus grande. Il applique cette règle aux candidats dont la profondeur se situe dans une marge de **5 %** du meilleur, puis élargit la marge à **10 %** si nécessaire. Il complète les quatre départs avec les meilleurs candidats restants selon la profondeur, dans la limite des placements distincts évalués.

Le cache des coûts réels est partagé entre la sélection et tous les départs de la recherche locale. Sa clé est le placement complet.

### Étape 3 · Améliorer le placement par recherche locale

Avec quatre départs, les échéances tombent à 4, 6, 8 et 10 min après le début de l’instance. Les étapes 1 et 2 sont comprises dans les quatre premières minutes. Chaque départ s’arrête à son échéance ou après **80 s sans nouveau record**. Le suivant démarre immédiatement et dispose aussi du temps économisé, sous réserve de garder 120 s par départ encore à lancer. Le résultat de l’instance est le meilleur placement obtenu sur l’ensemble des départs.

Le **placement courant** sert à générer les voisins. Le meilleur placement enregistré est conservé séparément et sert de point de départ aux perturbations. Un **nouveau record** est atteint quand la profondeur du circuit obtenu avec le placement courant descend en dessous de la meilleure profondeur enregistrée jusque-là. Après une perturbation, le placement courant peut s’améliorer plusieurs fois avant de battre ce record.

```text
Initialiser le placement courant et le meilleur placement avec le candidat retenu
Tant que le budget de ce départ et le délai sans nouveau record le permettent :
    Avec une probabilité de 50 %, tirer 20 voisins et garder celui de plus faible coût approximatif
    Sinon, tirer un seul voisin au hasard
    Évaluer le coût réel du voisin choisi
    Accepter le voisin si son coût est inférieur ou égal au coût courant
    Actualiser le compteur d’essais sans baisse du coût courant
    Enregistrer le meilleur placement si un nouveau record est atteint
    Si le compteur dépasse 80 essais :
        Appliquer 2 à 5 mouvements au meilleur placement, puis reprendre depuis ce nouveau point
Retourner le meilleur placement enregistré et son coût
```

Accepter un voisin de même coût permet de traverser un **plateau** et d’essayer d’autres mouvements. La recherche autour des bons placements relève de l’**intensification**. Les perturbations apportent de la **diversification** en déplaçant la recherche vers de nouveaux placements. [Métaheuristiques, partie 1](Cours/TEAMS-META-Partie1.pdf) · [Métaheuristiques, partie 2](Cours/TEAMS-META-Partie2.pdf)

Le compteur est remis à zéro après une baisse du coût du placement courant ou une perturbation. Si les mouvements de perturbation ramènent au meilleur placement, le programme applique un mouvement supplémentaire. Le délai de 80 s repart à chaque baisse du meilleur coût de ce départ.

## 3. Choix de l’approche et limites

Évaluer chaque voisin avec Qiskit mobiliserait une grande partie du temps de calcul. Le coût approximatif sert donc à explorer et à présélectionner rapidement des placements. Le coût réel tranche le choix du candidat de départ et les décisions de la recherche locale.

La méthode est une **métaheuristique**. Elle fournit un placement de bonne qualité selon les évaluations réalisées. L’optimalité reste à établir séparément. Les tirages aléatoires, la transpilation et le temps disponible peuvent faire varier le score d’un lancement à l’autre. [Essai à cinq minutes et résultats archivés dans le README](../README.md#évaluer-lalgorithme)
