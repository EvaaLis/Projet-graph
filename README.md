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
La solution est ecrite a la racine dans `Groupe0_Instance_X.txt`, ou `X` est le numero
de l'instance, sous la forme `qubit_0 qubit_1 ... qubit_n-1 cout`.
Le fichier est remplace a chaque execution.
Remplacer `numero_groupe = 0` par votre numero de groupe avant le rendu.
Le nom suit la consigne de `StudentCode.py` ; le PDF utilise aussi un nom avec
`Challenge`, a verifier pour le rendu final.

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
