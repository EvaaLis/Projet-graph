# -*- coding: utf-8 -*-
"""
Created on Tue Nov 14 11:08:40 2023

@author: Jérôme
"""

from source import instance_selector, fitness_inner

##-------------------------------------------------------
##     Definition de la fonction objetif à minimiser
##-------------------------------------------------------
def fitness(mapping):
    return fitness_inner(mapping, circuit, backend)

##-------------------------------------------------------
##     Pour choisir une instance: 
##     Modifier instance_num ET RIEN D'AUTRE   
##     La fonction instance_selector revoie n et m
##     ainsi que "backend" et "circuit" qui sont 
##     utiliser dans la fonction objectif (voir fitness) 
##-------------------------------------------------------
instance_num=1     #### Entre 1 et 9 inclue

backend,circuit,n,m = instance_selector(instance_num)

##-------------------------------------------------------
##     A vous de jouer !  
##-------------------------------------------------------

from heapq import nsmallest
from pathlib import Path
from random import Random


GROUP_NUMBER = 7

# Les mêmes réglages s'appliquent aux neuf instances.
# Chaque départ dispose de 101 évaluations, placement initial compris.
RESTARTS = 10
TRIALS_PER_START = 100
STAGNATION_LIMIT = 20
REFINEMENT_ROUNDS = 8
REFINEMENT_TRIALS = 124
SEED = 7

# Largeur de la construction en faisceau et nombre de placements complets
# évalués avec fitness avant de choisir le point de départ d'une descente guidée.
BEAM_WIDTH = 64
GUIDED_CANDIDATES = 4


def circuit_interactions():
    """Compte les interactions avec et sans priorité au début du circuit."""
    weights = [{} for _ in range(n)]
    early_weights = [{} for _ in range(n)]
    order = {}
    midpoint = len(circuit.data) // 2
    for index, instruction in enumerate(circuit.data):
        if len(instruction.qubits) != 2 or instruction.operation.name == "barrier":
            continue

        first, second = (circuit.find_bit(qubit).index for qubit in instruction.qubits)
        count = weights[first].get(second, 0) + 1
        weights[first][second] = weights[second][first] = count

        # Le second comptage double le poids des portes de la première moitié.
        weight = 2 if index < midpoint else 1
        early_count = early_weights[first].get(second, 0) + weight
        early_weights[first][second] = early_weights[second][first] = early_count
        order[first] = order[second] = None

    # Les clés du dictionnaire gardent leur ordre d'insertion.
    # Les qubits sans opération à deux qubits seront placés en dernier.
    isolated = [qubit for qubit in range(n) if qubit not in order]
    return weights, early_weights, list(order), isolated


def component_order(order, weights):
    """Regroupe les qubits reliés par une suite d'interactions."""
    remaining = set(order)
    groups = []
    for qubit in order:
        if qubit not in remaining:
            continue

        group = {qubit}
        pending = [qubit]
        remaining.remove(qubit)
        while pending:
            neighbors = remaining.intersection(weights[pending.pop()])
            remaining.difference_update(neighbors)
            group.update(neighbors)
            pending.extend(neighbors)

        # Conserver l'ordre d'apparition des qubits à l'intérieur du groupe.
        groups.append([member for member in order if member in group])

    # Traiter les grands groupes en premier dans le parcours direct.
    groups.sort(key=len, reverse=True)
    return [member for group in groups for member in group]


def graph_candidates(order, weights, penalties, rng):
    """Construit les départs guidés en gardant les 64 meilleurs choix partiels."""
    # Dans chaque placement, l'indice est le numéro du qubit logique.
    # La valeur -1 indique que ce qubit n'a pas encore de qubit physique.
    # Chaque entrée est classée par pénalité, puis par tirage en cas d'égalité.
    partials = [(0, 0, [-1] * n)]
    for logical in order:
        extensions = []
        for penalty, _, placement in partials:
            used = set(placement)
            neighbors = [
                (placement[other], weight)
                for other, weight in weights[logical].items()
                if placement[other] != -1
            ]

            # Essayer les qubits physiques libres. On ajoute uniquement
            # la pénalité des liens vers les qubits déjà placés.
            for physical in range(m):
                if physical in used:
                    continue

                extra = 0
                for neighbor, weight in neighbors:
                    extra += weight * penalties[physical][neighbor]

                candidate = placement.copy()
                candidate[logical] = physical
                extensions.append((penalty + extra, rng.random(), candidate))

        partials = nsmallest(BEAM_WIDTH, extensions)

    candidates = []
    for _, _, placement in partials[:GUIDED_CANDIDATES]:
        # Les n premières positions sont prêtes pour fitness. Les qubits
        # physiques libres vont en fin de liste pour les échanges ultérieurs.
        free_qubits = [physical for physical in range(m) if physical not in placement]
        candidates.append(placement + free_qubits)
    return candidates


def descend(placement, cost, trials, rng):
    """Essaie chaque échange simple au plus une fois par placement courant."""
    # La première position est affectée. La seconde peut être affectée ou libre.
    swaps = [(first, second) for first in range(n) for second in range(first + 1, m)]
    remaining = swaps.copy()
    rng.shuffle(remaining)
    rejected = 0

    for _ in range(trials):
        # Passer au double échange après un blocage ou après le dernier échange simple.
        double_swap = m > 2 and (rejected == STAGNATION_LIMIT or not remaining)
        if double_swap:
            first = rng.randrange(n)
            second, third = rng.sample([pos for pos in range(m) if pos != first], 2)
        elif remaining:
            first, second = remaining.pop()
        else:
            break

        neighbor = placement.copy()
        neighbor[first], neighbor[second] = placement[second], placement[first]
        if double_swap:
            neighbor[first], neighbor[third] = neighbor[third], neighbor[first]

        neighbor_cost = fitness(neighbor[:n])
        improved = neighbor_cost < cost
        if improved:
            placement, cost = neighbor, neighbor_cost
            # Depuis ce nouveau placement, les mêmes paires donnent de nouveaux voisins.
            remaining = swaps.copy()
            rng.shuffle(remaining)
        rejected = 0 if improved or double_swap else rejected + 1

    return placement, cost


def refine_placement(best, best_cost):
    """Perturbe le meilleur placement, puis relance une descente."""
    rng = Random(SEED + RESTARTS)
    strength = 2
    for _ in range(REFINEMENT_ROUNDS):
        candidate = best.copy()
        for _ in range(strength):
            first = rng.randrange(n)
            second = (first + rng.randrange(1, m)) % m
            candidate[first], candidate[second] = candidate[second], candidate[first]

        cost = fitness(candidate[:n])
        candidate, cost = descend(candidate, cost, REFINEMENT_TRIALS, rng)
        if cost < best_cost:
            best, best_cost = candidate, cost
            strength = 2
        else:
            # Essayer des perturbations de 2, 3 puis 4 échanges.
            strength = 2 if strength == 4 else strength + 1

    return best, best_cost


def search_placement():
    """Lance plusieurs descentes, puis affine le meilleur résultat."""
    initial = list(range(m))
    best_placement = initial
    baseline_cost = fitness(initial[:n])
    best_cost = baseline_cost
    if m == 1:
        return best_placement[:n], best_cost, baseline_cost

    random_rng = Random(SEED)
    weights, early_weights, order, isolated = circuit_interactions()
    grouped_order = component_order(order, weights)
    distances = backend.coupling_map.distance_matrix.tolist()
    # Une connexion directe a une distance de 1 et une pénalité nulle.
    penalties = [[distance ** 2 - 1 for distance in row] for row in distances]

    for restart in range(RESTARTS):
        # 1. Préparer les candidats de départ et leur coût.
        rng = random_rng
        if restart == 0:
            starts = [(initial.copy(), baseline_cost)]
        elif restart % 2 == 0:
            shuffled = initial.copy()
            rng.shuffle(shuffled)
            starts = [(shuffled, fitness(shuffled[:n]))]
        else:
            # Les départs guidés ont leurs propres tirages. Ils alternent
            # entre le parcours inverse du circuit et le parcours direct.
            guided_number = restart // 2
            rng = Random(SEED + guided_number)
            # Les deuxième et troisième départs guidés placent un groupe à la fois.
            base_order = grouped_order if guided_number in (1, 2) else order
            traversal = base_order[::-1] if guided_number % 2 == 0 else base_order
            # Les deux derniers départs guidés favorisent les portes précoces.
            guided_weights = early_weights if guided_number in (3, 4) else weights
            candidates = graph_candidates(traversal + isolated, guided_weights, penalties, rng)
            starts = [(candidate, fitness(candidate[:n])) for candidate in candidates]

        # 2. Partir du candidat le moins coûteux. Le choix du départ et
        # la descente se partagent les 101 évaluations de ce passage.
        placement, cost = min(starts, key=lambda start: start[1])
        trials = TRIALS_PER_START + 1 - len(starts)
        placement, cost = descend(placement, cost, trials, rng)

        # 3. Comparer le résultat de cette descente au meilleur déjà trouvé.
        if cost < best_cost:
            best_placement, best_cost = placement, cost

    best_placement, best_cost = refine_placement(best_placement, best_cost)
    return best_placement[:n], best_cost, baseline_cost


if __name__ == "__main__":
    mapping, cost, baseline_cost = search_placement()

    # La ligne contient les n numéros des qubits physiques, puis leur coût.
    # Le dossier de rendu se trouve à la racine du projet.
    solutions_dir = Path(__file__).resolve().parents[1] / "solutions"
    solutions_dir.mkdir(exist_ok=True)
    output = solutions_dir / f"Groupe{GROUP_NUMBER}_Challenge_{instance_num}.txt"
    values = " ".join(map(str, [*mapping, cost]))
    output.write_text(f"{values}\n", encoding="utf-8")
    print(f"Instance {instance_num} — coût initial {baseline_cost}, meilleur coût {cost}")
    print(f"Résultat écrit dans {output}")
