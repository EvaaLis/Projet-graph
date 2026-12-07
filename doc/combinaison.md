# Guidage puis recuit sur le vrai coût

## Protocole fixé avant observation

- Même préparation : cinq départs, dont deux GRASP préparés sur le score rapide, puis descentes de 200 appels maximum chacune.
- Sur le budget restant : moitié pour le VNS guidé testé précédemment, puis tout le reste pour le recuit vrai depuis le meilleur résultat du guidage. Un seul cache ; plafond total de 2 010 évaluations, préparation comprise. Le meilleur est toujours conservé.
- Aucun nouveau réglage : guidage une fois sur deux ; recuit à température initiale 3, refroidissement 0,995, plancher 0,05. Le partage 50/50 est choisi avant les essais.
- Neuf instances, graines Python et Qiskit 7, 17, 27, Qiskit 1.2.4. Les essais des variantes isolées sont déjà disponibles avec ces mêmes graines : ils ne sont pas recalculés. Pour 2/7 avec graine 7, la référence avait atteint les optima 59/22 ; toute variante conservant ce meilleur a nécessairement ce même coût. Les nouvelles recherches contrôlent aussi ces cas et s'arrêtent si l'optimum est dans le cache commun.
- Critère de choix annoncé : retenir la combinaison si elle gagne plus souvent qu'elle ne perd face au recuit seul, au total et sur les graines de confirmation 17/27. Sinon intégrer le recuit seul, qui avait le meilleur bilan de gains des pistes isolées. Les amplitudes des écarts et les régressions seront également présentées.

Le guidage modifie l'ordre des voisins d'une descente stricte ; le recuit peut ensuite accepter une détérioration du vrai coût pour quitter un bassin. Leur complémentarité est une hypothèse : partager le budget peut aussi réduire trop fortement le temps consacré à chaque méthode. Ces trois graines ne suffisent pas à établir une supériorité générale.

## Résultats et décision

**Combinaison non retenue ; recuit vrai seul intégré en phase finale.** Face au recuit seul, la combinaison gagne 5 fois, perd 8 fois et fait 14 égalités sur les 27 couples instance/graine. Sur les seules graines 17/27 : 4 gains, 6 pertes et 8 égalités. Le critère annoncé n'est satisfait dans aucun des deux cas.

| Instance | Recuit 7 | Combinaison 7 | Recuit 17 | Combinaison 17 | Recuit 27 | Combinaison 27 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 32 | 32 | 30 | 30 | 31 | 32 |
| 2 | 59 | 59 | 59 | 59 | 59 | 59 |
| 3 | 116 | 116 | 117 | 117 | 120 | 113 |
| 4 | 29 | 29 | 30 | 31 | 28 | 32 |
| 5 | 309 | 318 | 312 | 316 | 315 | 316 |
| 6 | 25 | 25 | 25 | 25 | 25 | 25 |
| 7 | 22 | 22 | 29 | 34 | 22 | 22 |
| 8 | 22 | 21 | 23 | 19 | 21 | 21 |
| 9 | 42 | 45 | 49 | 39 | 46 | 39 |

Les coûts du recuit sur 2/7 avec graine 7 sont déduits des optima déjà présents dans la partie commune, contrôlés à nouveau dans cette campagne. Les autres valeurs sont des exécutions des variantes. Les 27 combinaisons ont été exécutées, avec l'arrêt commun sur optimum décrit plus haut.

| Méthode face à l'ancien VNS final | Gains | Pertes | Égalités |
|---|---:|---:|---:|
| Recuit vrai seul | **13** | 5 | 9 |
| Guidage seul | 10 | 4 | 13 |
| Guidage puis recuit | 9 | 4 | 14 |

**La combinaison a des gains intéressants, surtout sur la 9.** Elle passe de 49 à 39 face au recuit sur la graine 17 et de 46 à 39 sur la 27. Sur la 3/27, elle obtient 113 contre 120. Mais elle perd sur la 5 aux trois graines, sur la 4 aux deux graines de confirmation, et sur la 7/17 (34 contre 29). Le budget partagé laisse moins d'évaluations à chaque méthode ; le score approché peut aussi orienter vers un autre bassin. Ce sont des explications possibles, pas des causes isolées expérimentalement.

| Instance | Médiane référence VNS | Médiane guidage | Médiane recuit | Médiane combinaison |
|---|---:|---:|---:|---:|
| 1 | 32 | 32 | 31 | 32 |
| 2 | 59 | 59 | 59 | 59 |
| 3 | 116 | 118 | 117 | 116 |
| 4 | 32 | 31 | 29 | 31 |
| 5 | 316 | 316 | 312 | 316 |
| 6 | 28 | 25 | 25 | 25 |
| 7 | 24 | 22 | 22 | 22 |
| 8 | 21 | 19 | 22 | 21 |
| 9 | 45 | 45 | 46 | 39 |

Le recuit ne domine donc pas la combinaison sur toutes les instances : leurs médianes favorisent chacun trois instances. La somme brute de leurs écarts sur les 27 essais favorise même la combinaison d'un seul point ; cette somme entre instances de difficultés différentes ne sert pas au choix. Nous retenons le **meilleur bilan en fréquence de gains**, annoncé avant les essais, avec moins de code à intégrer. Le partage 50/50 reste disponible dans le fichier expérimental ; aucun réglage après observation.

## Code intégré et vérifications

Dans [StudentCode.py](../src/StudentCode.py), une fonction `recuit_vrai` est ajoutée et l'appel final de `recherche_hybride` utilise cette fonction. Les départs, leur préparation, les descentes et le cache restent identiques. L'ancien VNS reste disponible pour la référence expérimentale ; aucun nouvel assemblage compliqué. Méthode : recuit simulé, cours 3.1 p. 29–39, après une construction multi-départs et des descentes.

La fonction conserve les paramètres testés : température 3, facteur 0,995, plancher 0,05, au plus dix fois le budget restant en propositions. Les paramètres `budget_vns` et `k_max` sont retirés de la signature active, car le VNS n'est plus appelé. `iterations_preparation=0` désactive seulement la préparation rapide ; cela ne réactive pas l'ancien VNS. Exemple actuel dans [résultats.md](résultats.md).

- 48 petits cas : combinaison valide, meilleur conservé et budget respecté.
- 45 autres cas : la fonction intégrée donne exactement les mêmes allocations, coûts et nombres d'appels que la variante `recuit_vrai` expérimentale ; absence de recompilations en cache.
- Essai Qiskit du code intégré sur l'instance 6, graines 7 : **25 en 2 010 appels**, même allocation que le CSV expérimental, 61,776 secondes mesurées.
- Partie professeur de `StudentCode.py`, `source.py` et toutes les anciennes fonctions auxiliaires inchangées (comparaison des arbres syntaxiques). Aucun fichier de rendu généré.

Les 27 recherches combinées représentent **48 992 compilations** ; toutes restent sous le plafond. Arrêts anticipés : 3/7 à 1 652 appels (borne de propositions du recuit), 2/7 à 640, 2/17 à 642, 2/27 à 838 et 7/7 à 1 000 (optimum commun). Ici `instance/graine` désigne le couple de test. L'essai supplémentaire du code intégré est compté séparément.

Sur la graine 7, face à Tom relancé au même plafond : **3 victoires, 0 défaite, 6 égalités**. Face à Julia : 2/3/4 ; face au GRASP de l'assistant : 1/5/3, avec des budgets différents ou inconnus. Le [tableau final](comparaison_finale.md) conserve les coûts par instance et les limites du protocole.

## Reproduction

Depuis la racine, le CSV de combinaison est remplacé :

```bash
.venv312/bin/python src/comparer_experiences.py combinaison
```

Code expérimental : [experiences.py](../src/experiences.py). Données : [combinaison](resultats_cinq_pistes_combinaison.csv), [pistes isolées, graine 7](resultats_cinq_pistes_exploration.csv), [pistes isolées, graines 17/27](resultats_cinq_pistes_confirmation.csv).
