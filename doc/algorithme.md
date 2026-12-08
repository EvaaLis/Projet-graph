# Algorithme de placement de qubits

[Retour au README](../README.md) · [Code de l’algorithme](../src/StudentCode.py)

## 1. Modéliser l’instance

Chaque instance fournit un **circuit quantique** et un **graphe de couplage** qui décrit les connexions entre les qubits physiques du processeur. Le placement initial associe chaque qubit logique à une position physique distincte. Par exemple, `[2, 0, 3]` place les qubits logiques 0, 1 et 2 aux positions physiques 2, 0 et 3. C’est une **permutation partielle** de `n` positions parmi les `m` disponibles.

La contrainte d’unicité reprend la notion d’**affectation** du cours. Le coût d’une interaction dépend ici des deux positions attribuées à la paire de qubits concernée. On représente ces dépendances par un second graphe dont les sommets sont les qubits logiques. Le poids entre deux qubits correspond au nombre de portes à deux qubits qui les font interagir. [Énoncé du projet](GOC_2026_Qubit_Allocation.pdf) · [Le problème d’affectation](Cours/TEAMS-MCGT-FlotMaxCoutMin-Affectation.pdf)

### Deux façons d’évaluer un placement

- **Coût approximatif.** Pour chaque paire de qubits qui interagit, on multiplie le nombre de portes par `distance entre les positions − 1`, puis on additionne les contributions.
- **Coût réel.** Qiskit transpile le circuit pour le processeur de l’instance avec le placement proposé. La fonction objectif du challenge renvoie la profondeur du circuit transpilé.

Pour le coût approximatif, le programme traite les connexions physiques comme non orientées et calcule les distances entre toutes les positions une seule fois par instance. **Floyd–Warshall** met à jour chaque distance `d[i][j]` en testant si le passage par un sommet intermédiaire `k` donne un chemin plus court. Sur le graphe linéaire `0 — 1 — 2`, le passage par 1 donne une distance de 2 entre 0 et 2. Si trois portes font interagir deux qubits placés aux extrémités, leur contribution vaut `3 × (2 − 1) = 3`. Sur deux positions adjacentes, elle vaut zéro. [Algorithme de Floyd dans le cours](Cours/TEAMS-OC-3.pdf) · [Fonction objectif](../src/source.py)

Cette estimation favorise les placements qui rapprochent les qubits interagissant souvent. Qiskit tient aussi compte de l’ordre des portes et du routage au fil du circuit. Deux placements peuvent donc être classés différemment selon le coût utilisé.

### Voisinage d’un placement

Deux mouvements produisent un placement voisin. On peut échanger les positions de deux qubits ou déplacer un qubit vers une position encore libre. À partir de `[2, 0, 3]`, un échange donne par exemple `[0, 2, 3]`. Sur un processeur qui possède la position libre 1, un déplacement donne `[2, 1, 3]`. Les deux mouvements préservent l’unicité des positions.

## 2. Déroulement de la recherche

### Étape 1 · Produire des candidats par recuit simulé

Chaque recuit commence par un placement aléatoire. La température initiale est estimée à partir des écarts absolus de coût approximatif entre placements voisins, ce qui l’adapte à l’échelle des coûts de l’instance.

```text
Tant que le budget de l’étape permet de lancer un recuit :
    Tirer un placement initial et fixer la température de départ
    À chaque itération :
        Tirer un voisin et calculer son écart de coût approximatif Δ
        Accepter le voisin si Δ ≤ 0, sinon avec la probabilité exp(−Δ / T)
        Enregistrer le meilleur placement du recuit et abaisser T
    Ajouter le meilleur placement de ce recuit aux candidats
Classer les candidats distincts et transmettre les mieux classés
```

Le **recuit simulé** accepte parfois une dégradation pour sortir d’un minimum local. Cette possibilité diminue avec la température. Les départs aléatoires répétés explorent plusieurs régions de l’espace des placements. [Métaheuristiques, partie 1](Cours/TEAMS-META-Partie1.pdf)

### Étape 2 · Sélectionner le point de départ avec Qiskit

Le programme reprend les candidats du recuit et ajoute une solution connue si elle a été renseignée. Il évalue leur profondeur, puis retient le placement de coût réel le plus faible. En cas d’égalité, il garde le premier candidat rencontré.

```text
Pour chaque candidat :
    Récupérer son coût réel dans le cache ou le calculer avec Qiskit
    Garder le candidat si son coût est inférieur au meilleur coût relevé
Transmettre le meilleur placement et son coût à la recherche locale
```

Le même cache est utilisé pendant la recherche locale. Sa clé est le placement complet, ce qui permet de retrouver le coût déjà calculé lorsqu’une suite de mouvements ramène à ce placement.

### Étape 3 · Améliorer le placement par recherche locale

Le **placement courant** sert à générer les voisins. Le **meilleur placement enregistré** est conservé séparément et sert de point de départ aux perturbations.

```text
Initialiser le placement courant et le meilleur placement avec le candidat retenu
Tant que le budget de l’instance et le délai sans nouveau record le permettent :
    Tirer un voisin au hasard ou présélectionner un voisin au coût approximatif
    Évaluer le coût réel du voisin choisi
    Accepter le voisin si son coût est inférieur ou égal au coût courant
    Actualiser le compteur d’essais sans baisse du coût courant
    Enregistrer le meilleur placement si un nouveau record est atteint
    Si le compteur d’essais atteint le seuil prévu :
        Perturber le meilleur placement et reprendre depuis ce nouveau point
Retourner le meilleur placement enregistré et son coût
```

Accepter un voisin de même coût permet de traverser un **plateau** et d’essayer d’autres mouvements. La recherche autour des bons placements relève de l’**intensification**. Les perturbations apportent de la **diversification** en déplaçant la recherche vers de nouveaux placements. [Métaheuristiques, partie 1](Cours/TEAMS-META-Partie1.pdf) · [Métaheuristiques, partie 2](Cours/TEAMS-META-Partie2.pdf)

Le programme distingue deux formes de stagnation. Le nombre d’essais sans amélioration du **placement courant** sert à décider quand perturber le placement. Le temps écoulé depuis le dernier **record** sert à décider quand arrêter la recherche. Un second critère d’arrêt limite le temps total consacré à l’instance.

## 3. Choix de l’approche et limites

Évaluer chaque voisin avec Qiskit mobiliserait une grande partie du temps de calcul. Le coût approximatif sert donc à explorer et à présélectionner rapidement des placements. Le coût réel tranche le choix du candidat de départ et les décisions de la recherche locale.

La méthode est une **métaheuristique**. Elle fournit un placement de bonne qualité selon les évaluations réalisées. L’optimalité reste à établir séparément. Les tirages aléatoires, la transpilation et le temps disponible peuvent faire varier le score d’un lancement à l’autre. Pour situer les résultats, le [README compare un essai archivé aux références du challenge](../README.md#évaluer-lalgorithme).
