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

# Combinaison : plusieurs départs, descentes, puis recuit sur le vrai coût.
import math
import random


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


def cout_approche(mapping, poids, distances):
    """Score rapide : rapprocher les qubits qui interagissent souvent."""
    cout = 0
    for i in range(n):
        for j in range(i + 1, n):
            cout += poids[i][j] * (distances[mapping[i]][mapping[j]] - 1)
    return cout


def preparer_depart(mapping, poids, distances, hasard, nb_iterations):
    """Recuit sur le score approché, sans aucun appel à fitness."""
    courant = mapping.copy()
    cout_courant = cout_approche(courant, poids, distances)
    meilleur = courant.copy()
    meilleur_cout = cout_courant
    temperature = 10.0

    for iteration in range(nb_iterations):
        if m < 2:
            break
        # 1. Proposer un échange ou un déplacement vers un physique libre.
        candidat = courant.copy()
        i = hasard.randrange(n)
        p = hasard.choice([p for p in range(m) if p != candidat[i]])
        if p in candidat:
            j = candidat.index(p)
            candidat[i], candidat[j] = candidat[j], candidat[i]
        else:
            candidat[i] = p

        # 2. Accepter les améliorations et parfois une dégradation.
        cout = cout_approche(candidat, poids, distances)
        difference = cout - cout_courant
        if difference <= 0 or hasard.random() < math.exp(-difference / temperature):
            courant = candidat
            cout_courant = cout
            if cout < meilleur_cout:
                meilleur = candidat.copy()
                meilleur_cout = cout

        # 3. Refroidir ; conserver le meilleur score rencontré, pas le dernier.
        temperature = max(0.001, temperature * 0.9995)
    return meilleur


# Ancienne phase finale, conservée pour les comparaisons expérimentales.
def voisinage_variable(mapping, budget, cache, hasard,
                       budget_descente=125, k_max=3, nb_tours=20):
    """Perturber le meilleur, descendre, et garder seulement les améliorations."""
    meilleur = mapping.copy()
    meilleur_cout = evaluer(meilleur, cache)

    for tour in range(nb_tours):
        k = 1
        while k <= k_max and len(cache) < budget:
            # Étape 1 : quitter le meilleur placement avec k petits mouvements.
            candidat = meilleur.copy()
            for mouvement in range(k):
                if m < 2:
                    break
                i = hasard.randrange(n)
                p = hasard.choice([p for p in range(m) if p != candidat[i]])
                if p in candidat:
                    j = candidat.index(p)
                    candidat[i], candidat[j] = candidat[j], candidat[i]
                else:
                    candidat[i] = p

            # Étape 2 : améliorer le placement perturbé par une descente.
            limite = min(budget, len(cache) + budget_descente)
            candidat, cout = descente(candidat, limite, cache, hasard)

            # Étape 3 : garder le résultat s'il est meilleur ; sinon agrandir k.
            if cout < meilleur_cout:
                meilleur = candidat
                meilleur_cout = cout
                k = 1
            else:
                k += 1
        if len(cache) >= budget:
            break
    return meilleur, meilleur_cout


def recuit_vrai(mapping, budget, cache, hasard):
    """Recuit simulé du cours : accepter parfois une hausse de la profondeur."""
    courant = mapping.copy()
    cout_courant = evaluer(courant, cache)
    meilleur, meilleur_cout = courant.copy(), cout_courant
    temperature = 3.0
    # Limiter aussi les propositions : les voisins en cache ne dépensent pas d'appel.
    maximum = 10 * max(0, budget - len(cache))
    for proposition in range(maximum):
        if len(cache) >= budget or m < 2:
            break

        # 1. Proposer un échange ou utiliser un qubit physique libre.
        voisin = courant.copy()
        i = hasard.randrange(n)
        p = hasard.choice([p for p in range(m) if p != voisin[i]])
        if p in voisin:
            j = voisin.index(p)
            voisin[i], voisin[j] = voisin[j], voisin[i]
        else:
            voisin[i] = p

        # 2. Comparer les vrais coûts ; la température autorise des détours.
        cout = evaluer(voisin, cache)
        difference = cout - cout_courant
        if difference <= 0 or hasard.random() < math.exp(-difference / temperature):
            courant, cout_courant = voisin, cout

        # 3. Garder le meilleur séparément, puis refroidir progressivement.
        if cout < meilleur_cout:
            meilleur, meilleur_cout = voisin.copy(), cout
        temperature = max(0.05, temperature * 0.995)
    return meilleur, meilleur_cout


def recherche_hybride(budget=2010, graine=7, nb_departs=5,
                     budget_depart=200, alpha=0.3,
                     iterations_preparation=10000):
    """Départs préparés → descentes → recuit vrai. Retourne mapping, coût, appels.

    Diversité : nb_departs et alpha ; le recuit final peut quitter un minimum local.
    Intensité : budget_depart (appels maximum pour chaque descente).
    iterations_preparation : mouvements du recuit rapide ; 0 désactive la préparation.
    budget est le maximum TOTAL d'appels réels, toutes étapes comprises.
    """
    assert budget >= 1 and nb_departs >= 1
    assert budget_depart >= 1
    assert 0 <= alpha <= 1 and iterations_preparation >= 0
    hasard = random.Random(graine)
    cache = {}
    poids, distances = donnees_construction()
    meilleur = None
    meilleur_cout = float("inf")

    # Étape 1 : varier les départs : identité, GRASP, aléatoire, GRASP, ...
    for depart in range(nb_departs):
        if len(cache) >= budget:
            break
        if depart == 0:
            mapping = list(range(n))
        elif depart % 2 == 1:
            mapping = construction_grasp(poids, distances, alpha, hasard)
            # Préparer les deux départs GRASP avec un recuit sur le score rapide.
            # Une graine séparée évite de consommer les tirages de la descente.
            if iterations_preparation > 0:
                hasard_preparation = random.Random(graine + depart)
                mapping = preparer_depart(mapping, poids, distances,
                                          hasard_preparation, iterations_preparation)
        else:
            mapping = hasard.sample(range(m), n)

        # Étape 2 : descendre depuis chaque départ et retenir le meilleur.
        limite = min(budget, len(cache) + budget_depart)
        mapping, cout = descente(mapping, limite, cache, hasard)
        if cout < meilleur_cout:
            meilleur = mapping
            meilleur_cout = cout

    # Étape 3 : explorer le vrai coût par recuit depuis le meilleur départ amélioré.
    if len(cache) < budget:
        meilleur, meilleur_cout = recuit_vrai(meilleur, budget, cache, hasard)

    return meilleur, meilleur_cout, len(cache)
