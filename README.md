# Projet-graph

## Installation (Windows / PowerShell)

Utiliser Python 3.12 et Qiskit 1.2.4 (version imposee par l'enonce).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\Activate.ps1
```

Dans VS Code, selectionner `.venv\Scripts\python.exe` avec **Python: Select Interpreter**.

## Lancer GRASP

Choisir l'instance dans `src/StudentCode.py`. Par exemple, pour l'instance 1 :

```python
instance_num = 1
```

Depuis la racine du projet (le dossier contenant `Instances`, `src` et ce README) :

```powershell
.\.venv\Scripts\python.exe src\StudentCode.py
```

Il n'est pas necessaire d'activer l'environnement si on utilise cette commande.

Le programme affiche le cout du placement de reference, puis le cout obtenu a
chaque iteration et le meilleur cout rencontre. Il indique aussi la strategie de
construction et la valeur d'alpha utilisees. Plus le cout est petit, mieux c'est.
La solution est ecrite a la racine dans `Groupe0_Challenge_X.txt`, ou `X` est le numero
de l'instance, sous la forme `qubit_0 qubit_1 ... qubit_n-1 cout`.
Le fichier est remplace a chaque execution.
Remplacer `numero_groupe = 0` par votre numero de groupe avant le rendu.
Le nom suit la consigne du PDF : `Groupe[ numero du groupe ]_Challenge_[ numero de l'instance ].txt`
(sans espaces ni crochets).

## Principe et parametres de GRASP

Chaque iteration construit un placement, puis l'ameliore par recherche locale.
Trois constructions sont utilisees a tour de role :

- `interactions` : choisir a chaque etape le qubit qui interagit le plus avec les
  qubits deja places. Les egalites sont departagees par le nombre total
  d'interactions, puis au hasard. Le premier qubit privilegie le centre physique.
- `chronologique` : suivre l'ordre d'apparition dans les portes a deux qubits,
  avec une position de depart physique aleatoire.
- `aleatoire` : tirer directement un placement valide au hasard.

Les deux premieres constructions choisissent au hasard parmi les positions ayant
un bon score de distance. La valeur d'alpha est tiree dans `valeurs_alpha` a chaque
iteration. Ce score guide seulement la construction : les placements complets
sont evalues avec la fonction `fitness` fournie.

La recherche locale essaie des echanges de deux positions et des remplacements
par un qubit physique libre. Elle accepte la premiere amelioration trouvee.
Elle s'arrete lorsqu'aucun voisin n'ameliore le cout ou que son budget est epuise.
Le placement de reference est lui aussi ameliore par recherche locale.

Une petite memoire conserve les meilleurs placements distincts. Une iteration sur
deux, le path relinking explore un chemin vers l'un de ces placements : on corrige
progressivement les affectations et on evalue les placements intermediaires.
Les mouvements conservent des qubits physiques distincts.

Le cout de la reference et celui du resultat de chaque iteration sont verifies
plusieurs fois. Leur mediane sert a comparer les candidats et a choisir le meilleur
placement. Les voisins restent evalues une fois pour limiter le temps de calcul.
La mediane reduit l'effet de l'aleatoire sans garantir un score identique a chaque
execution. C'est ce cout median observe qui est ecrit apres le mapping dans le
fichier resultat.

Les parametres se trouvent a la fin de `src/StudentCode.py` :

| Parametre | Valeur | Role |
| --- | --- | --- |
| `nb_iterations` | `10` | Nombre de constructions et de recherches locales |
| `valeurs_alpha` | `[0.1, 0.3, 0.6, 1.0]` | Valeurs possibles du compromis entre choix glouton et aleatoire |
| `max_evaluations` | `3 * nb_voisins` | Nombre maximal d'appels a `fitness` par recherche locale |
| `nb_verifications` | `3` | Nombre impair d'evaluations pour calculer le cout median |
| `taille_elite` | `5` | Nombre maximal de bons placements distincts en memoire |

Le nombre de voisins vaut `n * (n - 1) // 2 + n * (m - n)` : echanges de deux
affectations, plus remplacements par les qubits physiques libres. Le budget suit
ainsi la taille de l'instance. Par exemple, il vaut 342 evaluations pour l'instance 1
et 1050 pour l'instance 9.

Pour un essai plus court, utiliser `nb_iterations = 2` et `max_evaluations = 30`.
Ces parametres sont ajustes dans le bloc `if __name__ == "__main__"`.
Le budget de recherche locale s'applique a la reference, puis a chaque construction.
Les evaluations initiales, les verifications et les chemins entre placements
s'ajoutent a ce budget. Les appels a Qiskit peuvent prendre du temps.

`random.seed(42)` fixe les tirages du GRASP. Qiskit peut cependant produire des
couts differents pour un meme placement, car sa graine n'est pas fixee dans
`source.py`. Ce fichier n'a pas ete modifie.

## Verifier les neuf instances

Depuis la racine du depot :

```powershell
.\.venv\Scripts\python.exe benchmarks\verify_instances.py
```

Ce programme teste les neuf instances avec les parametres actuels (10 iterations,
budget local de `3 * nb_voisins`, graine Python 42), dans trois processus separes.
Il verifie la validite de chaque placement evalue et compare le resultat aux
references SABRE et GRASP du PDF. Il reevalue independamment le placement final
sept fois : cette mediane est plus representative que le seul score retenu pendant
la recherche, qui peut etre favorise par un tirage chanceux de Qiskit.

Les placements, scores individuels, temps et nombres d'evaluations sont conserves
dans `benchmarks/results/instance_X_seed_42.json`, avec un journal `.log` par essai.
Les fichiers de rendu du challenge ne sont pas remplaces. Les temps mesures avec
plusieurs recherches simultanees ne representent pas une execution isolee.
Le cache technique de Qiskit utilise `tmp/benchmark-cache` pendant ces tests.
Les essais deja termines sont reutilises si le code et les parametres correspondent.
Ajouter `--force` pour les recalculer, ou choisir un autre dossier avec `--output`.

Pour examiner la variabilite entre plusieurs recherches completes :

```powershell
.\.venv\Scripts\python.exe benchmarks\verify_instances.py --seeds 42 7 123 --output benchmarks/results_multiseed
```

Cette seconde commande est plus longue. Une seule recherche par instance permet
d'evaluer les parametres actuels, sans garantir les memes performances a chaque
execution.

## Resultats de la verification du 8 decembre 2026

Un essai complet par instance avec les parametres ci-dessus, sous Python 3.12.10
et Qiskit 1.2.4. Au total, 46 576 evaluations (recherche et controles independants)
ont ete effectuees sans placement invalide ni echec de la fonction objectif.
Le fichier [summary.json](benchmarks/results/summary.json) regroupe les placements,
les scores individuels et les parametres des neuf essais.

La reference est le minimum des deux colonnes SABRE et GRASP du tableau final de
[l'enonce](doc/GOC_2026_Qubit_Allocation.pdf). Les couts publies servent de reperes :
ils n'ont pas ete reevalues avec notre protocole de sept appels independants.
Un ecart positif indique un cout plus eleve que cette reference.

| Instance | Placement initial (mediane de 7) | Cout retenu par GRASP | Cout reevalue (mediane de 7) | Reference du PDF | Ecart a la reference |
| --- | --- | --- | --- | --- | --- |
| 1 | 57 | 28 | 28 | 31 | -9,7 % |
| 2 | 59 | 59 | 59 | 59 | 0 % |
| 3 | 150 | 114 | 122 | 108 | +13,0 % |
| 4 | 62 | 30 | 32 | 30 | +6,7 % |
| 5 | 385 | 318 | 319 | 308 | +3,6 % |
| 6 | 98 | 28 | 28 | 25 | +12,0 % |
| 7 | 107 | 27 | 27 | 22 | +22,7 % |
| 8 | 74 | 28 | 28 | 17 | +64,7 % |
| 9 | 137 | 44 | 44 | 36 | +22,2 % |

Les neuf instances fonctionnent, mais les performances ne sont pas uniformement
proches des meilleures references du sujet. L'instance 2 atteint l'optimum indique
dans le PDF ; l'instance 1 obtient une mediane inferieure a la reference publiee.
Les instances 4 et 5 sont proches des references. Les instances 7, 8 et 9 sont
prioritaires pour ameliorer la qualite, en particulier la 8.

Les reevaluations montrent aussi le bruit de Qiskit : pour l'instance 3, le score
retenu de 114 devient une mediane independante de 122 ; pour la 4, 30 devient 32.
Les voisins sont actuellement compares sur une evaluation unique, ce qui peut
faire accepter une amelioration chanceuse et bloquer ensuite la recherche locale.
Revalider les ameliorations acceptees et diversifier les constructions sont deux
pistes a mesurer avant d'augmenter simplement le budget de calcul.

Les recherches ont dure entre 2,4 et 31 minutes selon l'instance dans cet essai,
avec plusieurs executions simultanees. Ces durees ne sont pas des mesures isolees.
Cette campagne couvre une recherche par instance, avec sept nouveaux scores du
placement final ; elle ne mesure pas la variabilite entre plusieurs recherches
completes. Les graines internes de Qiskit restent libres.
