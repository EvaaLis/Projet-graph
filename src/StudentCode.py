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


import math     # pour l'exponentielle du recuit simulé
import random   # pour tous les tirages au hasard
import time     # pour mesurer le temps qui passe




# =====================================================================
#  VOCABULAIRE
#   - placement : liste de n nombres. placement[i] = position choisie pour le qubit i.
#   - coût approximatif : un calcul RAPIDE mais pas exact.
#   - vrai coût : la fonction fitness_inner (lente, passe par Qiskit).
# =====================================================================




# =====================================================================
#  PARTIE 1 : le coût approximatif (rapide)
#  Idée : deux qubits qui doivent interagir doivent être sur des positions
#  voisines. On additionne, pour chaque paire de qubits, (nombre de portes) x (distance - 1).
# =====================================================================


def lire_interactions(circuit):
    """Renvoie un dictionnaire { (qubit_a, qubit_b) : nombre de portes entre ces deux qubits }."""
    interactions = {}                                          # dictionnaire vide au départ
    for instruction in circuit.data:                           # on parcourt toutes les instructions du circuit
        operation = instruction.operation                      # l'opération (cx, h, ...)
        if operation.num_qubits == 2 and operation.name != "barrier":   # seulement les portes à 2 qubits
            qubit_a = circuit.find_bit(instruction.qubits[0]).index     # numéro du premier qubit
            qubit_b = circuit.find_bit(instruction.qubits[1]).index     # numéro du deuxième qubit
            paire = (qubit_a, qubit_b)                         # la paire de qubits
            if paire in interactions:                          # si on a déjà vu cette paire
                interactions[paire] = interactions[paire] + 1  # on ajoute 1 porte
            else:                                              # sinon
                interactions[paire] = 1                        # première porte pour cette paire
    return interactions




def calculer_distances(backend, nb_positions):
    """Renvoie un tableau distances[i][j] = nombre de pas pour aller de la position i à la position j."""
    grand = 99                                                 # "infini" : positions non reliées
    distances = []                                             # tableau vide
    for i in range(nb_positions):                              # pour chaque position i
        ligne = []                                             # une ligne du tableau
        for j in range(nb_positions):                          # pour chaque position j
            if i == j:                                         # même position : distance 0
                ligne.append(0)
            else:                                              # sinon on met "infini" pour l'instant
                ligne.append(grand)
        distances.append(ligne)                                # on ajoute la ligne au tableau


    for lien in backend.coupling_map.get_edges():              # pour chaque lien du processeur
        a = lien[0]                                            # première extrémité
        b = lien[1]                                            # deuxième extrémité
        distances[a][b] = 1                                    # positions voisines : distance 1
        distances[b][a] = 1                                    # (dans les deux sens)


    # Floyd-Warshall : on cherche les plus courts chemins en passant par une position intermédiaire k
    for k in range(nb_positions):
        for i in range(nb_positions):
            for j in range(nb_positions):
                par_k = distances[i][k] + distances[k][j]      # distance de i à j en passant par k
                if par_k < distances[i][j]:                    # si c'est plus court
                    distances[i][j] = par_k                    # on garde ce chemin
    return distances




def preparer_modele(circuit, backend, nb_positions):
    """Prépare les données du coût approximatif. Renvoie (interactions, distances) ou (None, None) si ça échoue."""
    try:
        interactions = lire_interactions(circuit)
        distances = calculer_distances(backend, nb_positions)
        return interactions, distances
    except Exception as erreur:                                # si quelque chose ne marche pas
        print("Coût approximatif impossible :", erreur)
        return None, None




def cout_approximatif(placement, interactions, distances):
    """Coût approximatif d'un placement (calcul très rapide)."""
    if interactions is None:                                   # si le modèle n'existe pas
        return random.random()                                 # on renvoie un nombre au hasard
    total = 0                                                  # le coût commence à 0
    for paire in interactions:                                 # pour chaque paire de qubits qui interagissent
        qubit_a = paire[0]
        qubit_b = paire[1]
        nb_portes = interactions[paire]                        # nombre de portes entre eux
        position_a = placement[qubit_a]                        # où est le qubit a
        position_b = placement[qubit_b]                        # où est le qubit b
        distance = distances[position_a][position_b]           # distance entre ces deux positions
        total = total + nb_portes * (distance - 1)             # voisins (distance 1) = 0, sinon ça coûte
    return total




# =====================================================================
#  PARTIE 2 : les outils pour manipuler un placement
# =====================================================================


def placement_aleatoire(nb_qubits, nb_positions):
    """Place les qubits sur des positions différentes tirées au hasard."""
    positions = list(range(nb_positions))                      # [0, 1, 2, ..., nb_positions-1]
    random.shuffle(positions)                                  # on mélange
    placement = []                                             # liste vide
    for i in range(nb_qubits):                                 # on prend les nb_qubits premières positions
        placement.append(positions[i])
    return placement




def trouver_positions_libres(placement, nb_positions):
    """Renvoie la liste des positions qu'aucun qubit n'utilise."""
    libres = []                                                # liste vide
    for position in range(nb_positions):                       # pour chaque position possible
        if position not in placement:                          # si aucun qubit ne l'utilise
            libres.append(position)                            # elle est libre
    return libres




def creer_voisin(placement, nb_positions):
    """Fait UN petit changement : déplacer un qubit vers une place libre, ou échanger deux qubits."""
    nouveau = list(placement)                                  # copie (on ne touche pas à l'original)
    nb_qubits = len(nouveau)
    libres = trouver_positions_libres(nouveau, nb_positions)
    if len(libres) > 0 and random.random() < 0.5:              # une fois sur deux, si une place est libre
        qubit = random.randrange(nb_qubits)                    # on choisit un qubit au hasard
        nouveau[qubit] = random.choice(libres)                 # on le met sur une place libre
    else:                                                      # sinon : échange de deux qubits
        qubit_1 = random.randrange(nb_qubits)                  # premier qubit
        qubit_2 = random.randrange(nb_qubits)                  # deuxième qubit
        while qubit_2 == qubit_1:                              # il doit être différent du premier
            qubit_2 = random.randrange(nb_qubits)
        temporaire = nouveau[qubit_1]                          # on échange leurs positions
        nouveau[qubit_1] = nouveau[qubit_2]
        nouveau[qubit_2] = temporaire
    return nouveau




# =====================================================================
#  ÉTAPE 1 : chercher RAPIDEMENT de bonnes dispositions
#  = Recuit simulé (sur le coût approximatif) répété plusieurs fois (Multi-Start)
# =====================================================================


def calculer_temperature_depart(nb_qubits, nb_positions, interactions, distances):
    """Température de départ = écart de coût typique entre deux placements voisins."""
    somme = 0                                                  # somme des écarts
    nb_mesures = 30                                            # on fait 30 mesures
    for mesure in range(nb_mesures):
        placement = placement_aleatoire(nb_qubits, nb_positions)
        voisin = creer_voisin(placement, nb_positions)
        ecart = cout_approximatif(voisin, interactions, distances) - cout_approximatif(placement, interactions, distances)
        if ecart < 0:                                          # valeur absolue (écart toujours positif)
            ecart = -ecart
        somme = somme + ecart
    temperature = somme / nb_mesures                           # moyenne des écarts
    if temperature == 0:                                       # on évite une température nulle
        temperature = 1
    return temperature




def recuit_simule(nb_qubits, nb_positions, interactions, distances, temperature_depart, nb_iterations):
    """Un recuit simulé : on part d'un placement au hasard et on l'améliore peu à peu."""
    courant = placement_aleatoire(nb_qubits, nb_positions)     # placement de départ au hasard
    cout_courant = cout_approximatif(courant, interactions, distances)
    meilleur = list(courant)                                   # meilleur placement vu
    cout_meilleur = cout_courant
    temperature = temperature_depart                           # la température baissera peu à peu
    facteur = (1.0 / 50.0) ** (1.0 / nb_iterations)            # à la fin, température = départ / 50


    for iteration in range(nb_iterations):                     # on répète nb_iterations fois
        candidat = creer_voisin(courant, nb_positions)         # un petit changement
        cout_candidat = cout_approximatif(candidat, interactions, distances)
        difference = cout_candidat - cout_courant              # est-ce mieux ou moins bien ?
        if difference <= 0:                                    # mieux (ou égal) : on accepte toujours
            accepter = True
        else:                                                  # moins bien : on accepte parfois
            probabilite = math.exp(-difference / temperature)  # plus T est grand, plus c'est probable
            accepter = random.random() < probabilite
        if accepter:                                           # si on accepte le changement
            courant = candidat
            cout_courant = cout_candidat
            if cout_courant < cout_meilleur:                   # nouveau record ?
                meilleur = list(courant)
                cout_meilleur = cout_courant
        temperature = temperature * facteur                    # on refroidit


    return meilleur, cout_meilleur




def etape1_chercher_candidats(nb_qubits, nb_positions, interactions, distances, duree, nb_a_garder):
    """Multi-Start : on relance le recuit depuis des placements différents pendant `duree` secondes."""
    temperature = calculer_temperature_depart(nb_qubits, nb_positions, interactions, distances)
    trouves = {}                                               # { placement : coût approximatif }
    heure_fin = time.time() + duree
    while time.time() < heure_fin:                             # tant qu'il reste du temps
        placement, cout = recuit_simule(nb_qubits, nb_positions, interactions, distances, temperature, 20000)
        trouves[tuple(placement)] = cout                       # on le mémorise (tuple = clé de dictionnaire)


    liste = []                                                 # on prépare une liste (coût, placement)
    for placement in trouves:
        liste.append((trouves[placement], placement))
    liste.sort()                                               # tri du meilleur (coût le plus bas) au moins bon


    candidats = []
    for i in range(min(nb_a_garder, len(liste))):              # on garde les nb_a_garder meilleurs
        candidats.append(list(liste[i][1]))
    return candidats




# =====================================================================
#  ÉTAPE 2 : évaluer les meilleures dispositions avec le VRAI coût
# =====================================================================


def vrai_cout(placement, memoire, circuit, backend):
    """Vrai coût d'un placement. `memoire` retient les résultats pour ne jamais recalculer deux fois."""
    cle = tuple(placement)                                     # une liste ne peut pas être une clé : on la convertit
    if cle in memoire:                                         # déjà calculé ?
        return memoire[cle]                                    # on renvoie le résultat mémorisé
    cout = fitness_inner(list(placement), circuit, backend)    # sinon on appelle la vraie fonction (lent)
    memoire[cle] = cout                                        # on le mémorise
    return cout




def etape2_evaluer_candidats(candidats, memoire, circuit, backend):
    """Calcule le vrai coût de chaque candidat et renvoie le meilleur."""
    meilleur = None
    cout_meilleur = float("inf")                               # "infini" : tout coût sera plus petit
    for placement in candidats:                                # pour chaque candidat
        cout = vrai_cout(placement, memoire, circuit, backend)
        if cout < cout_meilleur:                               # meilleur que le précédent ?
            meilleur = list(placement)
            cout_meilleur = cout
    return meilleur, cout_meilleur




# =====================================================================
#  ÉTAPE 3 : améliorer la meilleure disposition avec le vrai coût (Recherche locale)
# =====================================================================


def choisir_voisin_guide(placement, nb_positions, interactions, distances, nb_essais):
    """Fabrique nb_essais voisins et garde celui qui a le meilleur coût approximatif."""
    meilleur_voisin = None
    cout_meilleur = float("inf")
    for essai in range(nb_essais):
        voisin = creer_voisin(placement, nb_positions)
        cout = cout_approximatif(voisin, interactions, distances)
        if cout < cout_meilleur:
            meilleur_voisin = voisin
            cout_meilleur = cout
    return meilleur_voisin




def secouer(placement, nb_positions):
    """Quand on est bloqué : on fait 2 à 5 changements au hasard pour sortir de l'impasse."""
    resultat = list(placement)
    nb_changements = random.randint(2, 5)
    for i in range(nb_changements):
        resultat = creer_voisin(resultat, nb_positions)
    return resultat




def etape3_recherche_locale(depart, cout_depart, nb_positions, interactions, distances,
                            memoire, circuit, backend, heure_fin, part_guidee, limite_blocage):
    """Teste des petits changements autour du meilleur placement, avec le vrai coût."""
    courant = list(depart)                                     # placement sur lequel on travaille
    cout_courant = cout_depart
    meilleur = list(depart)                                    # meilleur placement jamais vu
    cout_meilleur = cout_depart
    essais_sans_progres = 0                                    # compteur pour détecter qu'on est bloqué


    while time.time() < heure_fin:                             # tant qu'il reste du temps
        if random.random() < part_guidee:                      # parfois : voisin choisi par le coût approximatif
            voisin = choisir_voisin_guide(courant, nb_positions, interactions, distances, 20)
        else:                                                  # sinon : voisin au hasard
            voisin = creer_voisin(courant, nb_positions)


        cout_voisin = vrai_cout(voisin, memoire, circuit, backend)   # le vrai coût (lent)


        if cout_voisin < cout_courant:                         # strictement meilleur : on l'accepte
            courant = voisin
            cout_courant = cout_voisin
            essais_sans_progres = 0                            # il y a eu un progrès
        elif cout_voisin == cout_courant:                      # égal : on l'accepte aussi (pour se déplacer)
            courant = voisin
            essais_sans_progres = essais_sans_progres + 1
        else:                                                  # moins bon : on le refuse
            essais_sans_progres = essais_sans_progres + 1


        if cout_courant < cout_meilleur:                       # nouveau record absolu ?
            meilleur = list(courant)
            cout_meilleur = cout_courant
            print("   nouveau meilleur coût :", cout_meilleur)


        if essais_sans_progres > limite_blocage:               # bloqué depuis trop longtemps ?
            courant = secouer(meilleur, nb_positions)          # on secoue le meilleur placement
            cout_courant = vrai_cout(courant, memoire, circuit, backend)
            essais_sans_progres = 0


    return meilleur, cout_meilleur




# =====================================================================
#  PROGRAMME PRINCIPAL pour UNE instance : les 3 étapes
# =====================================================================


def optimiser_instance(numero, temps_total, part_guidee, solution_connue):
    """Applique les 3 étapes sur l'instance `numero` et renvoie (meilleur placement, son coût)."""
    heure_debut = time.time()
    backend_i, circuit_i, nb_qubits, nb_positions = instance_selector(numero)   # on charge l'instance
    memoire = {}                                               # mémoire des vrais coûts déjà calculés
    interactions, distances = preparer_modele(circuit_i, backend_i, nb_positions)


    # ---- Étape 1 : coût approximatif + recuit simulé + multi-start
    duree_etape1 = temps_total / 10
    if duree_etape1 > 10:                                      # l'étape 1 ne dépasse pas 10 secondes
        duree_etape1 = 10
    candidats = etape1_chercher_candidats(nb_qubits, nb_positions, interactions, distances, duree_etape1, 40)
    if solution_connue is not None:                            # si on connaît déjà une bonne solution
        candidats.append(list(solution_connue))                # on l'ajoute aux candidats


    # ---- Étape 2 : vrai coût sur les meilleurs candidats
    meilleur, cout_meilleur = etape2_evaluer_candidats(candidats, memoire, circuit_i, backend_i)
    print("   départ de l'étape 3 : coût", cout_meilleur)


    # ---- Étape 3 : recherche locale avec le vrai coût
    heure_fin = heure_debut + temps_total
    meilleur, cout_meilleur = etape3_recherche_locale(meilleur, cout_meilleur, nb_positions, interactions,
                                                      distances, memoire, circuit_i, backend_i,
                                                      heure_fin, part_guidee, 80)
    return meilleur, cout_meilleur




# =====================================================================
#  RÉGLAGES ET LANCEMENT
# =====================================================================


GROUPE = "Groupe18"          # <- ton numéro de groupe


# numéro d'instance : (temps en secondes, part_guidee)
#   part_guidee = proportion d'essais choisis avec le coût approximatif (0.2 = peu, 0.8 = beaucoup)
REGLAGES = {
    1: (300, 0.5), 2: (300, 0.5), 3: (600, 0.2),
    4: (300, 0.5), 5: (300, 0.5), 6: (300, 0.5),
    7: (300, 0.5), 8: (600, 0.5), 9: (300, 0.5),
}


# Tes MEILLEURES solutions déjà trouvées (le programme repart d'elles et ne peut donc pas faire pire).
# Format :  numéro d'instance : [liste d'association]
MEILLEURS = {
    # 1: [2, 4, 15, 10, 7, 0, 6, 1, 13, 12, 11, 3],
}


resultats = {}                                                 # on gardera ici le résultat de chaque instance
for numero in REGLAGES:                                        # pour chaque instance
    temps_total = REGLAGES[numero][0]
    part_guidee = REGLAGES[numero][1]
    solution_connue = None
    if numero in MEILLEURS:
        solution_connue = MEILLEURS[numero]


    print()
    print("===== Instance", numero, "=====")
    placement, cout = optimiser_instance(numero, temps_total, part_guidee, solution_connue)
    resultats[numero] = (placement, cout)
    print("Association :", placement)
    print("Coût :", cout)


print()
print("===== RÉSUMÉ =====")
for numero in resultats:
    placement = resultats[numero][0]
    cout = resultats[numero][1]
    texte = ""
    for position in placement:
        texte = texte + str(position) + " "
    print("Instance", numero, ": coût", cout, "|", GROUPE + "_Challenge_" + str(numero), ":", texte + str(cout))


