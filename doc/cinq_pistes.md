# Cinq pistes séparées — protocole et résultats

Pendant les deux campagnes ci-dessous, `StudentCode.py` et `source.py` ont été conservés sans modification. Les fonctions expérimentales sont dans [experiences.py](../src/experiences.py), le lancement dans [comparer_experiences.py](../src/comparer_experiences.py). **Suite : [test de la combinaison et intégration du recuit vrai](combinaison.md).** La piste `reference` continue de reproduire l'ancienne phase VNS, même après l'intégration.

## Les cinq modifications

| Piste | Changement limité à la phase finale | Paramètres fixés avant les tests | Source / justification |
|---|---|---|---|
| `recuit_vrai` | Remplacer le VNS par un recuit qui évalue les voisins avec la vraie fitness | T initiale 3 ; facteur 0,995 par proposition ; plancher 0,05 | Recuit, cours 3.1 p. 29–39 ; accepter des dégradations pour quitter une vallée |
| `egalites` | VNS habituel, dont les descentes acceptent des mouvements à coût égal | Au plus 5 égalités entre améliorations strictes ; ne pas revisiter une allocation acceptée dans la même descente | Exploration des plateaux ; extension explicitement annoncée de la descente stricte |
| `vns_diversifie` | Alterner les tours de VNS depuis plusieurs résultats des descentes initiales | Au plus 3 allocations, différentes sur au moins un quart des affectations ; même budget global | VNS (3.2 p. 2–5), diversité inspirée du mémétique (p. 30–31) ; sans croisement ni population évolutive |
| `guidage` | VNS habituel, dont les descentes essaient parfois les voisins classés par score approché | Un parcours de voisins sur deux est trié ; seule la vraie fitness décide d’accepter | Idée étudiée par Julia et Tom ; vérifier si le score économise des compilations ou biaise trop la recherche |
| `tabou` | Remplacer le VNS par une trajectoire tabou, même dégradante | Meilleur de 5 voisins admissibles ; FIFO des 7 dernières allocations ; pas d’aspiration | Recherche tabou, cours 3.1 p. 40–49 |

Le meilleur coût rencontré est toujours conservé. Les fonctions de recuit et tabou ont une borne de propositions égale à dix fois le budget restant, pour arrêter même si toutes les propositions sont déjà en cache. Les VNS conservent les 20 tours, les secousses de 1 à 3 mouvements et les descentes de 125 appels de la référence. Les égalités et le guidage ne modifient pas les descentes initiales : on teste leur effet dans le VNS final uniquement.

## Comparaison prévue avant observation

1. **Exploration** : instances 1/3/4/5/6/8/9, graine Python et compilation Qiskit 7 ; référence actuelle et cinq variantes. Plafond de 2 010 évaluations attribuées à chaque recherche.
2. **Confirmation** : les deux pistes au meilleur bilan « victoires moins défaites » lors de l’exploration, face à la même référence, sur les neuf instances et deux nouvelles graines communes : 17 et 27. En cas d’égalité pour sélectionner les pistes, priorité à la simplicité : égalités, guidage, recuit, VNS diversifié, tabou. Aucun paramètre ajusté entre les deux campagnes.
3. Les graines de confirmation ne servent pas à régler les paramètres. Les recommandations finales distingueront les résultats exploratoires et ceux de confirmation, et tiendront compte de la simplicité d’intégration.

Les instances 2 et 7 ne sont pas retestées lors de l’exploration : avec la graine 7, les optima prouvés (59 et 22) sont déjà dans la partie commune de la campagne précédente. Elles seront en revanche contrôlées pendant la confirmation. Si la partie commune contient déjà l’optimum prouvé, toutes les variantes peuvent s’arrêter à ce coût : elles conservent le meilleur rencontré et aucun gain n’est possible. Le CSV indique alors le budget réellement utilisé, inférieur au plafond.

Les cinq départs préparés et leurs descentes sont identiques pour les six recherches. Ils sont calculés une seule fois par instance/graine, puis chaque variante reçoit sa **copie indépendante du cache** et le même état du générateur aléatoire. Ces évaluations communes sont comptées dans le budget de chaque méthode, même si leur compilation physique n’est pas répétée. Les caches des phases finales ne sont pas partagés entre variantes. Ainsi, chaque recherche dispose exactement du résultat qu’elle aurait obtenu en recalculant seule sa partie commune, sans payer six fois ce travail pour les expériences.

Les CSV indiquent les évaluations attribuées, la partie commune et les nouveaux appels réellement effectués pour chaque phase finale. Les budgets ne sont pas des nombres de propositions : un résultat en cache n’utilise pas d’appel. Certaines méthodes peuvent s’arrêter avant le plafond ; les comptes réels seront conservés. Une seconde campagne indépendante ne partage pas son cache avec la première.

Qiskit 1.2.4 ; même graine de compilation imposée temporairement dans les processus de test pour toutes les méthodes, sans modifier `source.py`. Parallélisme interne désactivé ; quatre instances/graine testées simultanément. Les temps sont descriptifs et sensibles à la charge de la machine. Les graines Python et Qiskit varient ensemble : ces essais évaluent leur effet combiné, pas séparément.

Contrôles préalables : 72 petits cas ont vérifié validité, budgets, cache, conservation du meilleur coût et identité de la référence expérimentale avec `recherche_hybride` sur une fonction déterministe. Les résultats réels de la référence avec la graine 7 seront comparés à la campagne précédente.

## Résultats

### Exploration, graine 7

| Instance | Référence | Recuit vrai | Égalités | VNS diversifié | Guidage | Tabou |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 32 | 32 | 31 | 32 | 32 | 32 |
| 3 | 116 | 116 | 110 | 116 | 116 | 116 |
| 4 | 29 | 29 | 31 | 30 | 28 | 31 |
| 5 | 310 | 309 | 320 | 314 | 320 | 320 |
| 6 | 28 | 25 | 28 | 28 | 25 | 28 |
| 8 | 21 | 22 | 22 | 22 | 19 | 22 |
| 9 | 45 | 42 | 45 | 44 | 45 | 45 |

| Piste | Victoires | Défaites | Égalités | Bilan |
|---|---:|---:|---:|---:|
| recuit_vrai | 3 | 1 | 3 | +2 |
| egalites | 2 | 3 | 2 | -1 |
| vns_diversifie | 1 | 3 | 3 | -2 |
| guidage | 3 | 1 | 3 | +2 |
| tabou | 0 | 3 | 4 | -3 |

Les sept coûts de la référence reproduisent exactement la campagne précédente. Les deux pistes sélectionnées par la règle annoncée sont **guidage et recuit_vrai**. Leurs paramètres restent inchangés pour la confirmation sur les graines 17 et 27.

Les coûts sont des observations uniques sur cette graine. Les gains sont comptés instance par instance ; les profondeurs de circuits différents ne sont pas additionnées pour classer les pistes. Les CSV indiquent les éventuels arrêts avant 2 010 évaluations attribuées.

### Confirmation sur les graines 17 et 27

| Instance | Graine | Référence | Guidage | Recuit vrai |
|---|---:|---:|---:|---:|
| 1 | 17 | 30 | 30 | 30 |
| 1 | 27 | 32 | 32 | 31 |
| 2 | 17 | 59 | 59 | 59 |
| 2 | 27 | 59 | 59 | 59 |
| 3 | 17 | 112 | 118 | 117 |
| 3 | 27 | 117 | 119 | 120 |
| 4 | 17 | 32 | 31 | 30 |
| 4 | 27 | 32 | 32 | 28 |
| 5 | 17 | 316 | 316 | 312 |
| 5 | 27 | 317 | 313 | 315 |
| 6 | 17 | 28 | 25 | 25 |
| 6 | 27 | 28 | 25 | 25 |
| 7 | 17 | 30 | 34 | 29 |
| 7 | 27 | 24 | 22 | 22 |
| 8 | 17 | 22 | 19 | 23 |
| 8 | 27 | 21 | 21 | 21 |
| 9 | 17 | 50 | 48 | 49 |
| 9 | 27 | 37 | 37 | 46 |

| Piste | Comparaisons | Victoires | Défaites | Égalités |
|---|---|---:|---:|---:|
| guidage | Graines 17 | 4 | 2 | 3 |
| guidage | Graines 27 | 3 | 1 | 5 |
| guidage | Graines 17/27 | 7 | 3 | 8 |
| recuit_vrai | Graines 17 | 5 | 2 | 2 |
| recuit_vrai | Graines 27 | 5 | 2 | 2 |
| recuit_vrai | Graines 17/27 | 10 | 4 | 4 |

Le bilan cumulé porte sur **18 couples instance/graine** par variante ; ce ne sont pas 18 instances distinctes. Les résultats des nouvelles graines servent à confirmer les pistes ; ceux de l’exploration ne sont pas mélangés à ce bilan.

### Utilisation du budget

| Piste | Évaluations attribuées, confirmation | Minimum par recherche |
|---|---:|---:|
| reference | 33640 | 642 |
| guidage | 33640 | 642 |
| recuit_vrai | 32184 | 642 |

Les arrêts communs sur optimum déjà atteint ne doivent pas être interprétés comme un avantage propre à une variante. Un nombre d’appels inférieur au plafond hors de ces cas peut venir de la borne de propositions : le CSV permet de le vérifier.

## Propositions pour choisir le futur code final

| Piste | Exploration : victoires / défaites / égalités (7 cas) | Confirmation : victoires / défaites / égalités (18 cas) | Simplicité d’intégration | Proposition |
|---|---|---|---|---|
| Recuit sur le vrai coût | 3 / 1 / 3 | **10 / 4 / 4** | Simple : une fonction séparée à appeler à la place du VNS final ; température et refroidissement à expliquer | **Option performance/exploration** : meilleur bilan de gains dans cette campagne, avec des risques de régression importants |
| Guidage partiel | 3 / 1 / 3 | **7 / 3 / 8** | Très simple : modifier parfois l’ordre d’examen des voisins ; transmettre les poids/distances aux descentes du VNS | **Option modification minimale** : conserver le VNS et sa descente stricte, intégrer un mécanisme court |
| Égalités limitées | 2 / 3 / 2 | Non confirmée | Simple, mais ajouter un compteur et la mémoire des allocations acceptées | Pas prioritaire en l’état : gains sur 1/3, pertes sur 4/5/8 ; intérêt à recontrôler seulement si cette piste est choisie |
| VNS depuis plusieurs allocations | 1 / 3 / 3 | Non confirmée | Moyenne : conserver une réserve et distinguer le meilleur global des points locaux | Différer : davantage de gestion pour un seul gain initial, d’un point sur la 9 |
| Tabou | 0 / 3 / 4 | Non confirmée | Moyenne : sélection de voisins, interdictions et mémoire FIFO | Différer : aucun gain exploratoire dans cette configuration ; cela ne disqualifie pas la méthode tabou en général |

### Ce qui paraît le plus utile

**Recuit vrai — meilleur bilan de gains, davantage de variabilité.** Les instances 4, 5 et 6 progressent sur les deux graines de confirmation. Sur la 5 : 316 → 312 et 317 → 315. Sur la 6 : 28 → 25 sur les trois graines testées, exploration comprise. En revanche, la 3 se dégrade sur les deux graines de confirmation, et la 9 passe de 37 à 46 sur la graine 27 malgré un petit gain sur la graine 17 (50 → 49). Il ne faut donc pas résumer le résultat à « 10 victoires ». La température testée n’a pas été calibrée selon l’instance ; une autre configuration reste une hypothèse non testée ici.

**Guidage — meilleur choix si la priorité est de modifier très peu le code.** Le VNS reste inchangé dans son principe ; seule une partie des parcours de voisins est ordonnée par le score rapide. La 6 passe de 28 à 25 sur les trois graines. Sur la 8 : 21 → 19, 22 → 19, puis égalité à 21. Mais la 3 se dégrade sur les deux graines de confirmation et la 7 passe de 30 à 34 sur la graine 17 (puis de 24 à 22 sur la 27). Le guidage peut concentrer les essais sur des voisins prometteurs selon la distance et moins bons pour la profondeur réelle.

**Le gain n’est pas universel ni radical.** Aucun finaliste ne domine la référence sur toutes les instances et toutes les graines. Les résultats des non-finalistes ne reposent que sur une graine : ils justifient leur faible priorité dans cette campagne, pas un jugement définitif sur leurs méthodes. Deux graines de confirmation restent peu nombreuses ; aucune garantie statistique générale n’est revendiquée.

### Choix à proposer à Eva

- **A — Guidage seul** : le plus petit changement, conserver l’architecture actuelle ; mon premier choix si la simplicité du code final prime.
- **B — Recuit vrai seul en phase finale** : davantage de gains observés et une règle du cours claire, avec davantage de sensibilité ; mon choix si l’exploration et le bilan de gains priment.
- **C — Conserver la référence pour l’instant** : pertinent si l’on veut d’abord réduire les régressions observées sur les instances 3 et 9.

À ce stade, associer guidage et recuit demandait un essai séparé avec un partage explicite du budget ; les résultats ci-dessus concernent des variantes indépendantes. Eva a ensuite demandé de tester cette combinaison et d'intégrer la meilleure option : [décision et résultats](combinaison.md).

## Données et limites pratiques

- [Exploration, données brutes](resultats_cinq_pistes_exploration.csv) : 42 recherches, sept instances, six méthodes.
- [Confirmation, données brutes](resultats_cinq_pistes_confirmation.csv) : 54 recherches, neuf instances, trois méthodes et deux graines nouvelles.
- Les trois arrêts partiels du recuit en confirmation hors optimum sont 1/17 (1 646 évaluations attribuées), 3/17 (1 644), 3/27 (1 284). La borne de propositions a été atteinte avant le plafond d’évaluations. En exploration, le recuit sur 3 s’arrêtait à 949 évaluations attribuées. Les comparaisons portent donc sur un **même plafond**, pas toujours un nombre identique de compilations.
- Sur l’instance 2, les optima sont déjà présents dans les caches communs : arrêt commun à 642 évaluations sur la graine 17 et 838 sur la 27. Sur la 7, les parties communes de confirmation ne contenaient pas l’optimum : les trois méthodes ont donc été exécutées et leurs écarts conservés.
- Les empreintes de `StudentCode.py` et `source.py` sont identiques avant/après les campagnes. Aucun fichier de rendu de groupe n’a été généré.


## Relancer

Depuis la racine du dépôt (le CSV correspondant est remplacé) :

```bash
.venv312/bin/python src/comparer_experiences.py
.venv312/bin/python src/comparer_experiences.py confirmation guidage recuit_vrai
```

Empreintes avant expériences :

- `StudentCode.py` : `ff4219a62ee5c6a1e5bf8613ab46361c24dad574bafc141523ed2b4ed85dbb14`
- `source.py` : `153bcc1a7e7f44dc919f0589af5ea0b4b944779e43a8c7f9a730e3519c73239a`

Après réutilisation de la partie commune, les campagnes ont exécuté **114481 compilations réelles**, pour **182823 évaluations attribuées** aux 96 recherches comparées. La différence correspond exclusivement au recalcul évité des parties communes.
