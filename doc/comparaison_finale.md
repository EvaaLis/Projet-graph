# Comparaison finale des résultats disponibles — 7 décembre 2026

**Ce tableau rassemble les coûts observés et publiés ; les budgets et les types de mesure diffèrent. Il ne constitue pas un classement des algorithmes à conditions égales.** Une profondeur plus petite est meilleure.

## Dernière version intégrée : recuit sur le vrai coût

Le test guidage puis recuit ne satisfait pas le critère annoncé : 5 victoires, 8 défaites, 14 égalités face au recuit seul sur 27 essais. **Version retenue : départs préparés → descentes → recuit vrai**, à la place du VNS final. [Protocole, comparaison et vérifications](combinaison.md).

| Instance | Notre VNS préparé, graine 7 | Notre version intégrée, graine 7 | Notre version intégrée, médiane 7/17/27 | Tom, graine 7 | Julia, graine 7 | Assistant GRASP | IBM SABRE |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 32 | 32 | 31 | 34 | 30 | 31 | 50 |
| 2 | 59 | 59 | 59 | 59 | 59 | 59* | 59* |
| 3 | 116 | 116 | 117 | 116 | 116 | 113 | 108 |
| 4 | 29 | 29 | 29 | 30 | 30 | 30 | 35 |
| 5 | 310 | 309 | 312 | 309 | 315 | 308 | 323 |
| 6 | 28 | 25 | 25 | 25 | 25 | 25 | 25 |
| 7 | 22 | 22 | 22 | 22 | 22 | 22* | 22* |
| 8 | 21 | 22 | 22 | 24 | 17 | 17 | 17 |
| 9 | 45 | 42 | 46 | 42 | 37 | 36 | 51 |

Les comparaisons ci-dessous utilisent **la graine 7 pour nous et les essais déjà disponibles de Tom/Julia**, pas notre meilleur résultat parmi les graines. La médiane de nos trois graines est donnée séparément ; les autres méthodes n'ont pas été relancées sur 17/27.

| Notre version actuelle face à… | Victoires | Défaites | Égalités |
|---|---:|---:|---:|
| Notre VNS avec départs préparés | 3 | 1 | 5 |
| Tom relancé | **3** | **0** | **6** |
| Julia relancée | 2 | 3 | 4 |
| Assistant, GRASP du PDF | 1 | 5 | 3 |
| IBM, SABRE du PDF | 4 | 2 | 3 |

Face à Tom, nous gagnons sur 1/4/8 ; égalité ailleurs. Face à Julia, gains sur 4/5, pertes sur 1/8/9. Face au GRASP de l'assistant, gain sur 4, égalité sur 2/6/7, pertes sur 1/3/5/8/9. Les principaux retards demeurent donc les instances **3, 8 et 9**, et le petit écart sur la 5. Les nouvelles graines confirment la sensibilité : sur la 9, notre recuit obtient 42, 49 puis 46 ; la référence VNS obtenait 45, 50 puis 37.

Nous et Tom : même plafond de 2 010 appels, graines Python/Qiskit 7. Le recuit peut s'arrêter avant ce plafond sur certains essais ; c'est un plafond égal, pas toujours un nombre identique de compilations. Julia conserve ses 200 secondes et ses arrêts propres ; budget du PDF inconnu. Sur 2/7 avec graine 7, le coût de notre recuit est déduit des optima déjà atteints dans la partie commune, vérifiés de nouveau pendant le test combiné. Les autres coûts du recuit viennent des campagnes isolées ; le code intégré a été contrôlé identique à la variante testée et relancé sur 6/7. La graine de compilation n'est imposée que dans les tests, pas dans `source.py`.

Sources nouvelles : [exploration](resultats_cinq_pistes_exploration.csv), [confirmation](resultats_cinq_pistes_confirmation.csv), [combinaison](resultats_cinq_pistes_combinaison.csv). Versions de Tom (`1f1e388`) et Julia (`c185842`) déjà analysées ci-dessous ; aucune nouvelle exécution de leurs branches pendant cette campagne.

## Historique : trois premières méthodes et versions VNS

| Instance | Ancienne descente | Ancien GRASP | Ancien VNS | Hybride initial | Départs préparés | Tom relancé | Julia relancée | Assistant : GRASP | IBM : SABRE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 39 | 41 | 46 | 31 | 32 | 34 | 30 | 31 | 50 |
| 2 | 59 | 69 | 59 | 59 | 59 | 59 | 59 | 59* | 59* |
| 3 | 121 | 137 | 124 | 111 | 116 | 116 | 116 | 113 | 108 |
| 4 | 41 | 36 | 39 | 35 | 29 | 30 | 30 | 30 | 35 |
| 5 | 324 | 333 | 336 | 313 | 310 | 309 | 315 | 308 | 323 |
| 6 | 38 | 38 | 37 | 28 | 28 | 25 | 25 | 25 | 25 |
| 7 | 63 | 52 | 62 | 34 | 22 | 22 | 22 | 22* | 22* |
| 8 | 40 | 34 | 43 | 32 | 21 | 24 | 17 | 17 | 17 |
| 9 | 77 | 63 | 82 | 46 | 45 | 42 | 37 | 36 | 51 |

`*` : le PDF indique que 59 sur l’instance 2 et 22 sur la 7 sont des optima exacts. Les autres scores du PDF sont des références publiées, pas des bornes d’optimalité.

## Comment lire les colonnes

| Colonne | Mesure et protocole |
|---|---|
| Trois anciennes méthodes | Médiane des trois graines Python 0/1/2, 100 appels maximum par essai ; graine Qiskit non fixée. |
| Notre hybride initial | Un essai, 2 010 appels, graines Python et Qiskit 7 ; départs identité/GRASP/aléatoires, descentes, puis VNS. |
| Tom relancé | Même essai contrôlé à 2 010 appels et mêmes graines que notre hybride initial ; code de `exp/tom`, commit `1f1e388`. Ce ne sont pas ses derniers coûts exportés. |
| Départs préparés | Même protocole que l’hybride initial, avec 10 000 mouvements de recuit sur le score approché pour chacun des deux départs GRASP. Descente et VNS inchangés ; un essai, mêmes graines, 2 010 appels. |
| Julia relancée | Dernier code de `origin/exp/Julia`, commit `c185842` du 7 décembre à 00:57 (Bruxelles) ; un essai par instance, graines Python et Qiskit 7. Réglages du code conservés : 200 secondes par instance, arrêt après 80 secondes sans nouveau record. Nombre d’appels variable, détaillé ci-dessous. |
| Assistant et IBM | Scores de la dernière page du PDF explicatif : Jérôme Rouzé avec GRASP et IBM avec SABRE. Le budget, les graines et la distribution des essais ne sont pas précisés dans ce tableau du PDF. |

Les références distantes ont été actualisées par `git fetch origin` avant l’analyse. La branche locale `exp/Julia` était en retard ; la version étudiée est bien `origin/exp/Julia`. Aucun résultat chiffré versionné n’a été trouvé pour sa dernière version : les chiffres Julia ci-dessus proviennent de nos nouvelles exécutions, pas d’une déclaration de Julia.

## Ce que Julia a fait dans ses derniers commits

- Le 4 décembre (`0fe632c`, `fc28431`, `21f6ab9`), elle développe un recuit à départs multiples sur un score approché, suivi d’une sélection et d’une recherche locale sur la vraie fitness. La version `21f6ab9` prévoyait 300 ou 600 secondes selon l’instance.
- Le 7 décembre (`c185842`), elle simplifie le code, applique 200 secondes à toutes les instances et ajoute un arrêt après 80 secondes sans amélioration du meilleur coût.
- Construction : recuits de 20 000 mouvements sur `Σ interactions × (distance − 1)`, pendant environ 10 secondes ; conservation d’au plus 40 candidats distincts. **Ce recuit optimise le score approché, pas directement `fitness`.**
- Sélection : évaluation des candidats avec la vraie fitness et conservation du meilleur.
- Recherche locale : une fois sur deux, sélectionner par le score approché le meilleur parmi 20 voisins ; sinon tirer un voisin au hasard. Évaluer le voisin retenu avec la vraie fitness.
- Accepter aussi les égalités permet de se déplacer sur les plateaux. Après plus de 80 propositions sans amélioration du courant, secouer le meilleur avec 2 à 5 mouvements. Ce seuil en nombre d’essais est distinct de l’arrêt global après 80 secondes sans nouveau record.
- Cache des vrais coûts présent ; aucune graine fixée dans son script original. Pour notre essai seulement, les graines ont été fixées. Le dictionnaire de solutions initiales connues est vide.

Sa différence principale avec notre méthode est donc l’effort consacré à préparer les départs par recuit sur un score rapide, puis à guider certains voisins et à accepter les déplacements à coût égal. Ces mécanismes peuvent aider, mais notre tableau ne permet pas d’attribuer les gains à l’un d’eux.

## Budget réellement utilisé par Julia

Les quatre instances exécutées simultanément partagent les ressources de la machine. Une limite en secondes ne donne donc pas un budget indépendant de la charge ou de la machine, même avec une graine fixée. Les limites de temps sont vérifiées entre des blocs de travail et peuvent être légèrement dépassées.

| Instance | Appels réels à fitness | Temps mesuré |
|---|---:|---:|
| 1 | 4367 | 122.0 s |
| 2 | 442 | 97.8 s |
| 3 | 2602 | 200.0 s |
| 4 | 4599 | 111.4 s |
| 5 | 1597 | 167.9 s |
| 6 | 2647 | 93.4 s |
| 7 | 3479 | 90.8 s |
| 8 | 2317 | 91.4 s |
| 9 | 3744 | 121.7 s |

## Constats

- Julia face à notre hybride initial : un coût inférieur sur 6 instances, supérieur sur 2 et égal sur 1. Comparaison descriptive, avec les différences de budget indiquées ci-dessus.
- Julia face à Tom relancé : un coût inférieur sur 3 instances, supérieur sur 1 et égal sur 5. Comparaison descriptive, avec les différences de budget indiquées ci-dessus.
- Julia face à l’assistant (GRASP) : un coût inférieur sur 1 instance, supérieur sur 3 et égal sur 5. Comparaison descriptive, avec les différences de budget indiquées ci-dessus.

Notre comparaison contrôlée précédente reste inchangée : notre hybride initial gagne sur les instances 1 et 3 face à Tom, perd sur 4/5/6/7/8/9 et fait égalité sur 2. Face au GRASP de l’assistant, notre hybride initial obtient un coût inférieur sur 3 (111 contre 113), le même sur 1 et 2, et un coût supérieur sur les six autres. Sur 3, IBM reste à 108.

Pour comparer les méthodes elles-mêmes, la prochaine expérience devrait donner à Julia, Tom et notre hybride initial le même plafond d’appels à fitness, compter la préparation des départs et utiliser plusieurs graines communes. Les anciens essais à 100 appels ne permettent pas d’isoler l’effet de l’hybridation des effets du budget et du protocole.

## Sources et données

- [PDF explicatif](<GOC_2026_Qubit_Allocation(1).pdf>), page physique 15, diapositive 14/14 ; tableau vérifié visuellement.
- [Premiers essais : données brutes](resultats_bruts.csv) ; [notre hybride initial et Tom relancé](resultats_hybride.csv) ; [Julia relancée](resultats_julia.csv).
- [Code récent de Julia](https://github.com/EvaaLis/Projet-graph/blob/c1858429c98e9b7f980c981f00fa7907068786eb/src/StudentCode.py) ; [branche de Tom](https://github.com/EvaaLis/Projet-graph/tree/1f1e388).
- Fonction objectif et machines identiques à celles du code fourni, Qiskit 1.2.4. Pour Julia, le chargeur Linux déjà présent dans notre `source.py` est utilisé à la place du chemin Windows de sa branche. Les graines de compilation sont imposées uniquement dans les processus de test ; aucun algorithme ni `source.py` n’a été modifié.

## Mise à jour : départs préparés

| Instance | Hybride avant préparation | Avec préparation | Constat |
|---|---:|---:|---|
| 1 | 31 | 32 | Dégradation |
| 2 | 59 | 59 | Égalité |
| 3 | 111 | 116 | Dégradation |
| 4 | 35 | 29 | Amélioration |
| 5 | 313 | 310 | Amélioration |
| 6 | 28 | 28 | Égalité |
| 7 | 34 | 22 | Amélioration |
| 8 | 32 | 21 | Amélioration |
| 9 | 46 | 45 | Amélioration |

**Bilan de cet essai : 5 améliorations (4, 5, 7, 8, 9), 2 dégradations (1, 3), 2 égalités (2, 6).** La préparation du score approché ne garantit donc pas une meilleure fitness sur chaque instance. Un seul couple de graines a été testé ; cette comparaison n’établit pas une supériorité générale.

[Données de cette nouvelle campagne](resultats_preparation.csv) ; détails dans le troisième essai de [résultats.md](résultats.md).
