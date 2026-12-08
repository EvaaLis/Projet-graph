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

# =====================================================================
# Piste 1 : recuits avec réchauffages, puis élite réévaluée.
#
# Constat qui motive cette version : fitness est BRUITÉE. source.py ne fixe
# pas la graine de Qiskit, donc un même placement peut donner 309 puis 353
# (instance 5). Toutes les observations d'un placement sont donc conservées ;
# son coût est la plus petite profondeur que fitness a renvoyée pour lui.
#
# Méthodes du cours utilisées (doc/contexte_cours.md) :
#   - départs multiples + construction GRASP (3.2 p. 6-14), départs préparés
#     par un recuit sur un score rapide (3.1 p. 29-39) : repris tels quels ;
#   - recuit simulé sur le vrai coût (3.1 p. 29-39), modifié : température
#     proportionnelle au coût, et plusieurs cycles (réchauffage) ;
#   - élitisme (3.2 p. 24, 30-31) : on garde les meilleurs placements et on
#     les réévalue à la fin pour profiter du bruit sans se faire piéger.
# Les versions précédentes sont dans src/historique_algos.py
# (récit : doc/progression.md, tableau : doc/resultats.md).
# =====================================================================
import math
import random
import statistics
import time

nb_appels = 0  # compilations Qiskit réellement effectuées


def verifier(mapping):
    """Une solution valide : n physiques distincts dans 0..m-1."""
    assert len(mapping) == n and len(set(mapping)) == n
    assert all(0 <= p < m for p in mapping)


def evaluer(mapping, observations):
    """Compiler un placement la première fois qu'on le rencontre.

    observations : dictionnaire tuple(placement) -> liste des profondeurs.
    Retourne le coût du placement = plus petite profondeur observée.
    """
    global nb_appels
    cle = tuple(mapping)
    if cle not in observations:
        verifier(mapping)
        observations[cle] = [fitness(list(mapping))]
        nb_appels += 1
    return min(observations[cle])


def reevaluer(cle, observations):
    """Un tirage de plus pour un placement déjà vu (seule source de répétition)."""
    global nb_appels
    observations[cle].append(fitness(list(cle)))
    nb_appels += 1


def meilleurs(observations, k):
    """Les k placements de plus petit coût ; à égalité, plus petite médiane."""
    cles = sorted(observations, key=lambda c: (min(observations[c]),
                                               statistics.median(observations[c])))
    return cles[:k]


# ---------- Construction des départs (reprise de l'ancienne version) ----------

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


def voisin_aleatoire(mapping, hasard):
    """Échanger deux virtuels, ou déplacer un virtuel vers un physique libre."""
    voisin = mapping.copy()
    i = hasard.randrange(n)
    p = hasard.choice([p for p in range(m) if p != voisin[i]])
    if p in voisin:
        j = voisin.index(p)
        voisin[i], voisin[j] = voisin[j], voisin[i]
    else:
        voisin[i] = p
    return voisin


def preparer_depart(mapping, poids, distances, hasard, nb_iterations=10000):
    """Recuit sur le score rapide, sans aucun appel à fitness."""
    courant = mapping.copy()
    cout_courant = cout_approche(courant, poids, distances)
    meilleur, meilleur_cout = courant.copy(), cout_courant
    temperature = 10.0
    for iteration in range(nb_iterations):
        candidat = voisin_aleatoire(courant, hasard)
        cout = cout_approche(candidat, poids, distances)
        difference = cout - cout_courant
        if difference <= 0 or hasard.random() < math.exp(-difference / temperature):
            courant, cout_courant = candidat, cout
            if cout < meilleur_cout:
                meilleur, meilleur_cout = candidat.copy(), cout
        temperature = max(0.001, temperature * 0.9995)
    return meilleur


# ---------- Recherche sur le vrai coût ----------

def recuit_cycle(depart, observations, hasard, fin, nb_propositions=600):
    """Un cycle de recuit simulé sur le vrai coût.

    Modifié par rapport à l'ancien recuit_vrai : la température initiale vaut
    3 % du coût de départ (les profondeurs vont de 17 à 350 selon l'instance)
    et décroît jusqu'à 1/50 de cette valeur en nb_propositions propositions.
    Le meilleur n'a pas besoin d'être suivi : il reste dans observations.
    """
    courant = list(depart)
    cout_courant = evaluer(courant, observations)
    temperature = max(1.0, 0.03 * cout_courant)
    facteur = (1 / 50) ** (1 / nb_propositions)
    for proposition in range(nb_propositions):
        if time.time() >= fin:
            break
        voisin = voisin_aleatoire(courant, hasard)
        cout = evaluer(voisin, observations)
        difference = cout - cout_courant
        if difference <= 0 or hasard.random() < math.exp(-difference / temperature):
            courant, cout_courant = voisin, cout
        temperature *= facteur


def intensifier(observations, fin, taille_elite=10, tirages=30):
    """Réévaluer les meilleurs placements jusqu'à `tirages` observations.

    Un tirage de plus ne peut que baisser (ou garder) le coût d'un placement.
    Après 10 tirages identiques, le placement n'est pas bruité : on passe.
    """
    for cle in meilleurs(observations, taille_elite):
        while len(observations[cle]) < tirages and time.time() < fin:
            reevaluer(cle, observations)
            if len(observations[cle]) >= 10 and len(set(observations[cle])) == 1:
                break


def recherche_elite(duree=240, graine=7, part_intensification=0.25, alpha=0.3):
    """Départs -> cycles de recuit -> élite réévaluée. Budget en SECONDES.

    Retourne (meilleur placement, son coût, observations).
    """
    global nb_appels
    nb_appels = 0
    hasard = random.Random(graine)
    debut = time.time()
    fin_recherche = debut + (1 - part_intensification) * duree
    fin = debut + duree
    observations = {}
    poids, distances = donnees_construction()

    # 1. Départs : identité, deux GRASP préparés, deux aléatoires.
    departs = [list(range(n))]
    for k in range(2):
        grasp = construction_grasp(poids, distances, alpha, hasard)
        departs.append(preparer_depart(grasp, poids, distances,
                                       random.Random(graine + k)))
        departs.append(hasard.sample(range(m), n))
    for depart in departs:
        evaluer(depart, observations)

    # 2. Recuits successifs : un cycle sur deux depuis le meilleur placement,
    #    sinon depuis un autre membre des 5 meilleurs (diversification).
    cycle = 0
    while time.time() < fin_recherche:
        elite = meilleurs(observations, 5)
        depart = elite[0] if cycle % 2 == 0 else hasard.choice(elite)
        recuit_cycle(depart, observations, hasard, fin_recherche)
        cycle += 1

    # 3. Intensification : réévaluer l'élite, puis choisir le meilleur.
    intensifier(observations, fin)
    meilleur = meilleurs(observations, 1)[0]
    return list(meilleur), min(observations[meilleur]), observations


if __name__ == "__main__":
    debut = time.time()
    mapping, cout, observations = recherche_elite(duree=240, graine=7)
    verifier(mapping)
    tirages = observations[tuple(mapping)]
    print(f"Instance {instance_num} : coût {cout} (médiane {statistics.median(tirages)} "
          f"sur {len(tirages)} tirages), {nb_appels} appels, "
          f"{len(observations)} placements, {time.time() - debut:.0f} s")
    print(mapping)
    # Nom imposé par l'énoncé (diapositive 12) : [GROUPE]_Challenge_[instance].txt
    with open(f"resultats/Groupe7_Challenge_{instance_num}.txt", "w") as fichier:
        fichier.write(" ".join(str(p) for p in mapping) + f" {cout}\n")
