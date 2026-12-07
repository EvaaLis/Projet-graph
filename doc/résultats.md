# Premiers résultats : descente, GRASP et voisinage variable

## Ce qui a été codé

Les trois méthodes de ce premier essai sont conservées dans [algorithmes_simples.py](../src/algorithmes_simples.py). Elles utilisent des listes de placements, des boucles et quelques fonctions auxiliaires communes. `source.py` et l'en-tête fourni de `StudentCode.py` restent inchangés.

| Fonction | Règle | Référence du cours, pages du PDF |
|---|---|---|
| `descente` | Mélanger les voisins ; accepter la première amélioration stricte ; recommencer. | 3.1, p. 20–28 |
| `grasp` | Construire une allocation avec une liste restreinte de candidats, puis appliquer la descente ; conserver le meilleur des départs. | 3.2, p. 6–14 |
| `voisinage_variable` | Faire une secousse de taille `k`, descendre depuis le point obtenu, accepter seulement une amélioration ; remettre `k=1` si succès, sinon augmenter `k`. | 3.2, p. 2–5 |

GRASP et VNS appellent la descente parce que cette recherche locale fait partie de leur schéma dans le cours. Aucun algorithme évolutionnaire, croisement ou mécanisme supplémentaire de combinaison n'a été ajouté.

Le voisinage de descente contient les échanges entre deux affectations et les déplacements vers un physique libre. Ces mouvements préservent la validité ; ce ne sont pas des portes SWAP ajoutées au circuit.

**Adaptations au problème :** GRASP place les virtuels dans l'ordre `0, 1, …`. Pour chaque physique libre, le score est la somme des nombres d'interactions avec les virtuels déjà placés, multipliés par les distances physiques. Les interactions de toutes les portes à deux qubits sont comptées, hors barrières. Les distances sont calculées par Floyd sur le graphe physique non orienté. Ce score guide seulement la construction : le coût comparé ensuite est toujours la profondeur retournée par `fitness`. La RCL contient les scores inférieurs ou égaux à `minimum + alpha * (maximum - minimum)`, avec `alpha=0.3`. Pour le premier virtuel, tous les scores sont nuls : le physique est tiré au hasard.

VNS utilise de une à trois modifications successives par secousse (`k_max=3`). Une modification échange deux affectations ou utilise un physique libre. Plusieurs modifications peuvent s'annuler : `k` est le nombre de mouvements effectués, pas une distance exacte entre allocations. Après l'échec des trois tailles, un nouveau tour commence ; limite de 20 tours pour garantir l'arrêt même si le cache couvre tout un petit espace de solutions.

## Protocole du premier essai

- Exécution le 7 décembre 2026, Python 3.12, Qiskit 1.2.4, fonction objectif des professeurs inchangée.
- Neuf instances ; trois graines de recherche (`0`, `1`, `2`) ; trois méthodes : **81 essais**.
- Limite de **100 appels réels à `fitness` par essai**. Cache indépendant pour chaque instance, méthode et graine ; un résultat en cache n'utilise pas d'appel supplémentaire.
- Descente seule et VNS partent du mapping identité : `[0, 1, …, n-1]`. GRASP construit ses propres départs ; la comparaison porte donc sur les méthodes complètes, pas seulement sur leur phase de recherche locale.
- GRASP : cinq constructions, chacune suivie d'au plus 20 nouvelles évaluations, allocation construite comprise. VNS : descente initiale puis secousses et descentes, avec au plus 20 nouvelles évaluations par phase. Descente seule : jusqu'à 100 évaluations sur son unique trajectoire.
- Ces limites peuvent interrompre une descente avant l'examen complet du voisinage. **Les solutions obtenues ne sont pas des minima locaux certifiés.** Les paramètres n'ont pas été ajustés après observation des résultats.
- Temps mesuré par essai, préparation des poids et distances de GRASP comprise ; chargement de l'instance exclu.
- La graine Python fixe les choix de recherche. Le code fourni ne fixe pas `seed_transpiler` : Qiskit peut retourner des profondeurs différentes pour le même mapping. Le cache conserve la première observation, et le coût final n'est pas réévalué. Les différences entre essais mélangent donc l'aléa de recherche et celui du routage.

Les coûts détaillés, les temps, les compteurs d'appels et les allocations sont conservés dans [resultats_bruts.csv](resultats_bruts.csv). Un coût plus petit est meilleur. Les allocations renvoyées sont vérifiées : longueur correcte, physiques distincts et indices dans les bornes.

## Résultats

Coût **médian**, suivi de l’intervalle **[minimum–maximum]** des trois essais. Les meilleures médianes de chaque ligne sont en gras.

| Instance | Descente | GRASP | VNS |
|---|---:|---:|---:|
| 1 | **39 [38–42]** | 41 [40–42] | 46 [42–47] |
| 2 | **59 [59–59]** | 69 [67–79] | **59 [59–59]** |
| 3 | **121 [121–129]** | 137 [136–141] | 124 [120–143] |
| 4 | 41 [37–41] | **36 [35–39]** | 39 [38–44] |
| 5 | **324 [315–345]** | 333 [328–340] | 336 [332–339] |
| 6 | 38 [35–48] | 38 [33–42] | **37 [35–37]** |
| 7 | 63 [62–63] | **52 [40–61]** | 62 [58–63] |
| 8 | 40 [39–49] | **34 [32–38]** | 43 [42–44] |
| 9 | 77 [64–83] | **63 [63–81]** | 82 [79–83] |

| Méthode | Appels réels au total (27 essais) | Temps moyen par essai |
|---|---:|---:|
| Descente | 2700 | 6.08 s |
| GRASP | 2700 | 6.03 s |
| VNS | 2700 | 6.18 s |

Au total : **8100 appels** et **8.2 minutes** de temps mesuré cumulé.

## Comparaison simple

- **Descente** : meilleure médiane sur les instances 1, 2, 3, 5, égalités comprises.
- **GRASP** : meilleure médiane sur les instances 4, 7, 8, 9, égalités comprises.
- **VNS** : meilleure médiane sur les instances 2, 6, égalités comprises.

La descente concentre ses évaluations sur un seul départ : elle peut approfondir davantage cette trajectoire. GRASP explore cinq départs construits, mais ne consacre que 20 évaluations à chacun. Le VNS change de point de départ par secousses, avec la même petite limite de recherche locale par phase. Ces répartitions expliquent des comportements possibles ; ces essais seuls ne permettent pas d’isoler leur effet de celui des choix de départ et de l’aléa Qiskit.

**Ces résultats constituent une première comparaison à petit budget, pas un classement général des méthodes.** Trois essais par instance restent peu nombreux. Avec 100 appels et plusieurs centaines de voisins possibles, une descente interne peut être interrompue très tôt. Un budget plus grand pourrait modifier le classement ; il n’a pas été testé ici. Les médianes doivent se lire instance par instance, sans additionner des profondeurs de circuits différents.

Vérifications effectuées : 36 petits essais avec une fonction de coût artificielle (budgets 1, 5 et 25 ; cas avec et sans places libres), pour contrôler le cache, les limites d’appels, la validité et la conservation du meilleur coût. Les 81 essais Qiskit sont terminés ; les allocations et les compteurs du CSV ont également été vérifiés.

## État du code après les essais

Le bloc `main` de comparaison a été supprimé à la demande d’Eva, ainsi que ses imports devenus inutiles. Les résultats ci-dessus et le CSV sont conservés comme trace de la campagne initiale. Les trois premières méthodes sont désormais sauvegardées dans [algorithmes_simples.py](../src/algorithmes_simples.py). `StudentCode.py` contient la combinaison décrite ci-dessous. Lancer ce fichier ne déclenche pas automatiquement de comparaison ni d’optimisation et ne remplace pas le CSV. Le chargement initial de l’instance fourni par les professeurs reste exécuté.

## Deuxième essai : plusieurs départs, descente, puis VNS

La fonction `recherche_hybride` de [StudentCode.py](../src/StudentCode.py) conserve notre construction GRASP simple et notre descente. Elle utilise cinq départs : identité, GRASP, aléatoire, GRASP, aléatoire. Chaque départ dispose d’au plus 200 nouveaux appels, puis le VNS repart du meilleur avec le budget restant. Ses descentes sont limitées à 125 nouveaux appels, les secousses à un, deux ou trois mouvements. Le budget total est de 2 010 appels, cache partagé entre toutes les phases. Un mouvement peut annuler un précédent : la taille de secousse est un nombre de mouvements, pas une distance exacte.

Comparaison : les neuf instances, notre hybride contre le code original de la branche locale `exp/tom` au commit `1f1e388`, sans recopier sa recherche en faisceau ni ses pondérations. Même budget maximal (2 010), graine Python 7 et graine de compilation Qiskit 7 pour les deux. **Un seul essai par méthode et par instance**, suffisant pour un premier constat, pas pour un classement général. La graine de compilation est imposée uniquement dans les processus de test ; aucun changement de `source.py` ni de la fonction objectif permanente. Qiskit 1.2.4, parallélisme interne désactivé pour les deux ; quatre instances testées simultanément. Les temps ne sont donc pas des mesures de performance isolées.

Tom utilise ses propres opérateurs et sa représentation complète, avec un départ identité, quatre aléatoires, cinq guidés, puis huit affinages. Notre cache économise les allocations déjà évaluées ; son code peut recompiler un même mapping. Le budget compte les compilations réellement exécutées, pas seulement les allocations distinctes. Les résultats contrôlés de Tom peuvent différer de ses fichiers exportés, car leur graine de compilation n’était pas fixée.

Données complètes dans [resultats_hybride.csv](resultats_hybride.csv).

| Instance | Après les descentes des départs | Après VNS (notre résultat) | Tom, relancé | Meilleur |
|---|---:|---:|---:|---|
| 1 | 35 | 31 | 34 | Notre hybride |
| 2 | 59 | 59 | 59 | Égalité |
| 3 | 116 | 111 | 116 | Notre hybride |
| 4 | 35 | 35 | 30 | Tom |
| 5 | 321 | 313 | 309 | Tom |
| 6 | 32 | 28 | 25 | Tom |
| 7 | 37 | 34 | 22 | Tom |
| 8 | 34 | 32 | 24 | Tom |
| 9 | 49 | 46 | 42 | Tom |

**Sur cet essai contrôlé : notre hybride gagne sur 2 instances (1, 3), Tom sur 6 (4, 5, 6, 7, 8, 9), avec 1 égalité (2).** Notre combinaison simple ne dépasse donc pas Tom sur la majorité des instances de cet essai.

La phase VNS a amélioré le coût trouvé après les départs sur les instances 1, 3, 5, 6, 7, 8, 9 ; sur les autres, elle a conservé le même coût. Ce constat montre des améliorations pendant cette phase, mais ne prouve pas qu’elle utilise mieux le budget qu’une descente prolongée ou de nouveaux départs.

Les chiffres de la première colonne utilisent seulement les appels des départs, dont le nombre exact figure dans le CSV ; ce n’est pas une référence à budget égal face à la colonne finale. Les données brutes incluent les allocations, les appels réels, le nombre d’allocations distinctes et les temps. **Un seul couple de graines a été testé : il faudra plusieurs graines pour confirmer les écarts.** Aucun paramètre n’a été retouché après observation des résultats.
 Les anciens essais à 100 appels ne permettent pas d’attribuer un éventuel gain à la combinaison seule : le budget est aussi beaucoup plus grand.

Dans la version VNS testée ici, `nb_departs`, `alpha` et `k_max` réglaient la diversification ; `budget_depart` et `budget_vns` réglaient la durée des descentes. À budget total fixé, davantage de départs réduit la part disponible pour la phase finale. Augmenter `alpha` autorise plus de candidats dans la RCL, sans garantir que les allocations finales seront toutes différentes.

Pour utiliser la version **actuelle**, dont la phase finale est désormais le recuit vrai, depuis un script qui importe `StudentCode` :

```python
mapping, cout, appels = StudentCode.recherche_hybride(
    budget=2010, graine=7, nb_departs=5,
    budget_depart=200, alpha=0.3,
    iterations_preparation=10000)
```

Les essais contrôlent aussi les contraintes de validité et les budgets ; 12 petits cas artificiels ont vérifié le cache, la conservation du meilleur coût et la reproductibilité avec un objectif déterministe. Aucun fichier de rendu de groupe n’est généré à cette étape.

Le [tableau comparatif final](comparaison_finale.md) regroupe aussi les trois premières méthodes, le dernier code de Julia testé et les références GRASP/SABRE du PDF.

## Troisième essai : préparation des départs par recuit

Seul changement : les deux départs construits par GRASP sont affinés par un recuit sur `Σ poids × (distance − 1)` avant leur descente. Les départs identité et aléatoires, la descente stricte, le VNS et les budgets restent inchangés. Le recuit conserve le meilleur **score approché**, sans garantir une meilleure profondeur Qiskit. Aucun guidage des voisins de la descente ni déplacement à coût égal sur la vraie fitness n’a été ajouté.

Paramètres fixés avant les essais : 10 000 mouvements par départ préparé, température initiale 10, refroidissement `T *= 0.9995` avec un plancher de 0.001. Ce sont des choix simples non calibrés, pas des valeurs imposées par le cours. Une graine séparée (`graine + numéro du départ`) est utilisée pour la préparation. Le score approché ne nécessite aucun appel à `fitness`, mais son temps de calcul est compté. `iterations_preparation=0` désactive ce changement et retrouve la version précédente. Référence : recuit du cours 3.1 p. 29–39, adapté au score rapide plutôt qu’à la vraie fitness.

Protocole : neuf instances, un essai par instance, graine Python 7 et graine Qiskit 7 dans les processus de test, budget maximal 2 010 appels réels. Même configuration Qiskit 1.2.4, parallélisme interne désactivé et quatre instances exécutées simultanément que lors de l’essai précédent. Les données de l’ancienne combinaison sont conservées dans `resultats_hybride.csv` ; les nouvelles sont dans [resultats_preparation.csv](resultats_preparation.csv). Aucun paramètre n’est ajusté après observation des résultats. Les temps de campagnes différentes restent sensibles à la charge de la machine.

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

La préparation des deux départs prend en moyenne **0.218 seconde par instance** dans cette campagne, incluse dans le temps total. Elle utilise zéro appel à `fitness` ; les neuf recherches ont chacune effectué 2 010 appels réels. Contrôles : validité des placements, absence de recompilations en cache et respect du budget. Les six fonctions préexistantes de construction, évaluation, descente et VNS ont été comparées syntaxiquement et restent inchangées. Sur trois petits budgets avec un coût déterministe, désactiver la préparation redonne les mêmes allocations, coûts et compteurs que la version précédente.

## Cinq pistes expérimentales séparées

Le [rapport des cinq pistes](cinq_pistes.md) compare recuit vrai, égalités limitées, VNS diversifié, guidage et tabou à la référence VNS. Exploration sur sept instances, puis confirmation des deux finalistes sur neuf instances et deux nouvelles graines. Bilan de confirmation : recuit 10 victoires / 4 défaites / 4 égalités ; guidage 7 / 3 / 8. Les régressions restent visibles et les budgets réels sont détaillés. Aucune modification du programme pendant ces deux campagnes ; l'intégration décidée ensuite est décrite ci-dessous.

## Choix après essai de la combinaison

Guidage puis recuit, chacun recevant la moitié du budget restant : **5 victoires, 8 défaites, 14 égalités face au recuit seul**, sur neuf instances et trois graines, à plafond total de 2 010 appels. Le critère de sélection fixé avant les essais n'est pas satisfait. Le gain marqué sur la 9 ne compense pas une fréquence de pertes supérieure ; détails et amplitudes dans [combinaison.md](combinaison.md).

**Intégration retenue : départs préparés → descentes → recuit sur la vraie fitness.** La préparation, les descentes et le cache ne changent pas. `recuit_vrai` remplace seulement l'appel final au VNS. L'ancienne fonction VNS est conservée pour comparer ; les trois algorithmes initiaux restent dans `algorithmes_simples.py`. Les paramètres propres au VNS sont retirés de la signature active de `recherche_hybride`.

Sur les trois graines, le recuit seul gagne 13 fois, perd 5 fois et fait 9 égalités face à la référence ; sur les seules graines 17/27, bilan 10/4/4. Le code reste court et utilise le recuit du cours 3.1 p. 29–39, avec les paramètres déjà testés. Comparaison mise à jour avec Tom, Julia et le PDF dans [comparaison_finale.md](comparaison_finale.md).
