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

# Les trois méthodes ci-dessous suivent le cours :
# descente (3.1, p. 20-28), VNS (3.2, p. 2-5), GRASP (3.2, p. 6-14).


def evaluer(mapping, cache):
    """Une seule compilation par allocation pendant un essai."""
    cle = tuple(mapping)
    if cle not in cache:
        assert len(mapping) == n and len(set(mapping)) == n
        assert all(0 <= p < m for p in mapping)
        cache[cle] = fitness(mapping)
    return cache[cle]


def voisins(mapping):
    """Tous les échanges et tous les déplacements vers une place libre."""
    liste = []
    for i in range(n):
        for j in range(i + 1, n):
            voisin = mapping.copy()
            voisin[i], voisin[j] = voisin[j], voisin[i]
            liste.append(voisin)

    libres = [p for p in range(m) if p not in mapping]
    for i in range(n):
        for p in libres:
            voisin = mapping.copy()
            voisin[i] = p
            liste.append(voisin)
    return liste


def descente(mapping, budget, cache, hasard):
    """Première amélioration stricte ; arrêt au blocage ou au budget.

    budget est une limite TOTALE d'appels : len(cache) ne peut pas la dépasser.
    Le cache doit avoir été créé pour l'instance courante uniquement.
    """
    courant = mapping.copy()
    cout = evaluer(courant, cache)
    while len(cache) < budget:
        amelioration = False
        liste = voisins(courant)
        hasard.shuffle(liste)
        for voisin in liste:
            if len(cache) >= budget:
                break
            cout_voisin = evaluer(voisin, cache)
            if cout_voisin < cout:
                courant = voisin
                cout = cout_voisin
                amelioration = True
                break
        if not amelioration:
            break
    return courant, cout


def donnees_construction():
    """Poids d'interactions et distances, utilisés seulement pour construire."""
    poids = [[0 for j in range(n)] for i in range(n)]
    for instruction in circuit.data:
        if instruction.operation.name != "barrier" and len(instruction.qubits) == 2:
            i = circuit.find_bit(instruction.qubits[0]).index
            j = circuit.find_bit(instruction.qubits[1]).index
            poids[i][j] += 1
            poids[j][i] += 1

    # Floyd : distances en nombre de liens, graphe considéré non orienté.
    distances = [[float("inf") for j in range(m)] for i in range(m)]
    for i in range(m):
        distances[i][i] = 0
    for i, j in backend.coupling_map.get_edges():
        distances[i][j] = 1
        distances[j][i] = 1
    for k in range(m):
        for i in range(m):
            for j in range(m):
                distances[i][j] = min(distances[i][j],
                                      distances[i][k] + distances[k][j])
    return poids, distances


def construction_grasp(poids, distances, alpha, hasard):
    """Construction gloutonne randomisée avec une liste restreinte (RCL)."""
    mapping = []
    libres = list(range(m))
    # Ordre simple : virtuels 0, 1, ..., n-1.
    for i in range(n):
        scores = {}
        for p in libres:
            score = 0
            for j in range(i):
                score += poids[i][j] * distances[p][mapping[j]]
            scores[p] = score
        minimum = min(scores.values())
        maximum = max(scores.values())
        seuil = minimum + alpha * (maximum - minimum)
        candidats = [p for p in libres if scores[p] <= seuil]
        choix = hasard.choice(candidats)
        mapping.append(choix)
        libres.remove(choix)
    return mapping


def grasp(budget, cache, hasard, poids, distances, alpha=0.3, nb_departs=5):
    """Répéter construction RCL puis descente ; retenir le meilleur."""
    meilleur = None
    meilleur_cout = float("inf")
    # Une petite part du budget par départ permet de tester plusieurs départs.
    part = max(1, budget // nb_departs)
    for depart in range(nb_departs):
        if len(cache) >= budget:
            break
        mapping = construction_grasp(poids, distances, alpha, hasard)
        limite = min(budget, len(cache) + part)
        mapping, cout = descente(mapping, limite, cache, hasard)
        if cout < meilleur_cout:
            meilleur = mapping
            meilleur_cout = cout
    return meilleur, meilleur_cout


def voisinage_variable(mapping, budget, cache, hasard, k_max=3, nb_tours=20):
    """VNS : secousse de taille k, descente, puis acceptation si amélioration."""
    part = max(1, budget // 5)
    limite = min(budget, len(cache) + part)
    meilleur, meilleur_cout = descente(mapping, limite, cache, hasard)
    for tour in range(nb_tours):
        k = 1
        while k <= k_max and len(cache) < budget:
            candidat = meilleur.copy()
            # k petits mouvements aléatoires : échange ou utilisation d'un libre.
            for mouvement in range(k):
                i = hasard.randrange(n)
                if m < 2:
                    break
                p = hasard.choice([p for p in range(m) if p != candidat[i]])
                if p in candidat:
                    j = candidat.index(p)
                    candidat[i], candidat[j] = candidat[j], candidat[i]
                else:
                    candidat[i] = p
            limite = min(budget, len(cache) + part)
            candidat, cout = descente(candidat, limite, cache, hasard)
            if cout < meilleur_cout:
                meilleur = candidat
                meilleur_cout = cout
                k = 1
            else:
                k += 1
    return meilleur, meilleur_cout
