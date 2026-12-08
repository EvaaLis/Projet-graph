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
instance_num= 2     #### Entre 1 et 9 inclue

backend,circuit,n,m = instance_selector(instance_num)

##-------------------------------------------------------
##     A vous de jouer !  
##-------------------------------------------------------

import random
from statistics import median
from time import perf_counter


def calculer_interactions():
    """Compter les opérations à deux qubits entre chaque paire logique."""
    interactions = [[0 for _ in range(n)] for _ in range(n)]

    for instruction in circuit.data:
        if instruction.operation.num_qubits == 2 and instruction.operation.name != "barrier":
            i = circuit.find_bit(instruction.qubits[0]).index
            j = circuit.find_bit(instruction.qubits[1]).index
            interactions[i][j] += 1
            interactions[j][i] += 1

    return interactions


def construire_solution(interactions, distances, alpha, strategie="interactions"):
    """Construire un placement en tirant au hasard parmi les bons choix."""
    if strategie == "aleatoire":
        return random.sample(range(m), n)

    solution = [-1] * n
    disponibles = list(range(m))
    restants = list(range(n))
    random.shuffle(restants)  # Départager les qubits ayant la même priorité.
    places = []

    # Une autre construction suit l'ordre d'apparition dans les portes.
    ordre_portes = []
    if strategie == "chronologique":
        for instruction in circuit.data:
            if instruction.operation.num_qubits == 2 and instruction.operation.name != "barrier":
                for q in instruction.qubits:
                    i = circuit.find_bit(q).index
                    if i not in ordre_portes:
                        ordre_portes.append(i)
        ordre_portes += [i for i in restants if i not in ordre_portes]

    while restants:
        if strategie == "chronologique":
            qubit = next(i for i in ordre_portes if i in restants)
        else:
            # Recalculer la priorité après chaque placement : on choisit d'abord
            # un partenaire des qubits déjà placés, puis le plus connecté.
            qubit = max(restants, key=lambda i: (
                sum(interactions[i][autre] for autre in places),
                sum(interactions[i]),
            ))

        couts = {}
        for physique in disponibles:
            if not places:
                # La stratégie chronologique peut démarrer partout ; l'autre
                # privilégie le centre de la machine pour le premier qubit.
                couts[physique] = sum(distances[physique]) if strategie == "interactions" else 0
            else:
                # On essaie de rapprocher les qubits qui interagissent souvent.
                couts[physique] = sum(
                    interactions[qubit][autre] * distances[physique][solution[autre]]
                    for autre in places
                )

        minimum = min(couts.values())
        maximum = max(couts.values())
        seuil = minimum + alpha * (maximum - minimum)

        # alpha = 0 : uniquement les meilleurs choix ; alpha = 1 : tous les choix.
        candidats = [p for p in disponibles if couts[p] <= seuil]
        choix = random.choice(candidats)
        solution[qubit] = choix
        disponibles.remove(choix)
        restants.remove(qubit)
        places.append(qubit)

    return solution


def recherche_locale(solution, cout, max_evaluations):
    """Accepter la première amélioration trouvée, puis recommencer."""
    evaluations = 0

    while evaluations < max_evaluations:
        voisins = []

        # Échanger les positions physiques de deux qubits logiques.
        for i in range(n):
            for j in range(i + 1, n):
                voisin = solution.copy()
                voisin[i], voisin[j] = voisin[j], voisin[i]
                voisins.append(voisin)

        # Utiliser aussi les qubits physiques libres lorsque n < m.
        libres = [p for p in range(m) if p not in solution]
        for i in range(n):
            for physique in libres:
                voisin = solution.copy()
                voisin[i] = physique
                voisins.append(voisin)

        random.shuffle(voisins)
        amelioration = False

        for voisin in voisins:
            if evaluations >= max_evaluations:
                break

            cout_voisin = fitness(voisin)
            evaluations += 1

            if cout_voisin < cout:
                solution = voisin
                cout = cout_voisin
                amelioration = True
                break

        # Aucun voisin meilleur, ou budget épuisé : on termine cette recherche.
        if not amelioration:
            break

    return solution, cout


def verifier_cout(solution, premier_cout, nb_verifications):
    """Comparer les bons placements sur la médiane de plusieurs scores."""
    scores = [premier_cout]
    for _ in range(nb_verifications - 1):
        scores.append(fitness(solution))
    return median(scores)


def relier_solutions(solution, cout, cible):
    """Explorer un chemin vers un bon placement déjà trouvé (path relinking)."""
    courante = solution.copy()
    meilleure = solution.copy()
    meilleur_cout = cout

    while courante != cible:
        differences = [i for i in range(n) if courante[i] != cible[i]]
        i = random.choice(differences)
        physique = cible[i]

        if physique in courante:
            # Le qubit physique voulu est occupé : échanger les affectations.
            j = courante.index(physique)
            courante[i], courante[j] = courante[j], courante[i]
        else:
            courante[i] = physique

        cout_courant = fitness(courante)
        if cout_courant < meilleur_cout:
            meilleure = courante.copy()
            meilleur_cout = cout_courant

    return meilleure, meilleur_cout


def grasp(nb_iterations, valeurs_alpha, max_evaluations, nb_verifications=3, taille_elite=5):
    """Répéter construction et recherche locale, puis garder le meilleur."""
    if nb_verifications < 1 or nb_verifications % 2 == 0:
        raise ValueError("Choisir un nombre de vérifications positif et impair.")
    if taille_elite < 1:
        raise ValueError("La mémoire doit contenir au moins un placement.")
    if not valeurs_alpha or any(a < 0 or a > 1 for a in valeurs_alpha):
        raise ValueError("Les valeurs d'alpha doivent être comprises entre 0 et 1.")

    interactions = calculer_interactions()
    distances = backend.coupling_map.distance_matrix

    # Vérifier la référence, puis essayer aussi de l'améliorer localement.
    meilleure_solution = list(range(n))
    cout_reference = fitness(meilleure_solution)
    meilleur_cout = verifier_cout(meilleure_solution, cout_reference, nb_verifications)
    print(f"Placement de référence : coût = {meilleur_cout}", flush=True)

    solution, cout = recherche_locale(meilleure_solution.copy(), cout_reference, max_evaluations)
    cout = verifier_cout(solution, cout, nb_verifications)
    if cout < meilleur_cout:
        meilleure_solution = solution.copy()
        meilleur_cout = cout
    print(f"Après recherche locale de la référence : meilleur coût = {meilleur_cout}", flush=True)

    elite = [(meilleure_solution.copy(), meilleur_cout)]
    strategies = ["interactions", "chronologique", "aleatoire"]

    for iteration in range(nb_iterations):
        alpha = random.choice(valeurs_alpha)
        strategie = strategies[iteration % len(strategies)]
        solution = construire_solution(interactions, distances, alpha, strategie)
        cout = fitness(solution)
        solution, cout = recherche_locale(solution, cout, max_evaluations)

        # Une itération sur deux, réutiliser un bon placement conservé en mémoire.
        if iteration % 2 == 1:
            cible, _ = random.choice(elite)
            solution, cout = relier_solutions(solution, cout, cible)

        # Les voisins sont évalués une fois ; seul le résultat final de chaque
        # itération est vérifié pour limiter l'effet de l'aléatoire de Qiskit.
        cout = verifier_cout(solution, cout, nb_verifications)
        if cout < meilleur_cout:
            meilleure_solution = solution.copy()
            meilleur_cout = cout

        if all(solution != autre for autre, _ in elite):
            elite.append((solution.copy(), cout))
        elite.sort(key=lambda element: element[1])
        elite = elite[:taille_elite]

        print(
            f"Itération {iteration + 1}/{nb_iterations} : "
            f"stratégie = {strategie}, alpha = {alpha}, "
            f"coût = {cout}, meilleur coût = {meilleur_cout}",
            flush=True,
        )

    return meilleure_solution, meilleur_cout


if __name__ == "__main__":
    # Paramètres à ajuster pour les expériences.
    numero_groupe = 0  # Remplacer par le numéro de votre groupe.
    nb_iterations = 10
    valeurs_alpha = [0.1, 0.3, 0.6, 1.0]
    nb_verifications = 3  # Nombre impair pour conserver un coût médian entier.
    taille_elite = 5  # Nombre de bons placements conservés en mémoire.

    # Un budget proportionnel au nombre d'échanges et de remplacements possibles.
    nb_voisins = n * (n - 1) // 2 + n * (m - n)
    max_evaluations = 3 * nb_voisins

    # Cette graine fixe nos tirages, mais pas l'aléatoire interne de Qiskit.
    random.seed(42)
    print(f"Instance {instance_num} : n = {n}, m = {m}", flush=True)
    print(f"Budget par recherche locale : {max_evaluations} évaluations", flush=True)
    debut = perf_counter()

    solution, cout = grasp(
        nb_iterations, valeurs_alpha, max_evaluations, nb_verifications, taille_elite
    )

    # Une ligne contenant le mapping, suivi de son coût.
    nom_fichier = f"Groupe{numero_groupe}_Challenge_{instance_num}.txt"
    with open(nom_fichier, "w", encoding="utf-8") as fichier:
        fichier.write(" ".join(str(p) for p in solution) + f" {cout}\n")

    print(f"Meilleur placement : {solution}")
    print(f"Coût : {cout}")
    print(f"Temps : {perf_counter() - debut:.1f} secondes")
    print(f"Solution enregistrée dans {nom_fichier}")
