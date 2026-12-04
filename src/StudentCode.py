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


# -*- coding: utf-8 -*-

from source import instance_selector, fitness_inner
import random
import time

GROUPE = "Groupe18"
NB_CALCULS = 500
TEMPS_MAX = 300
INSTANCES = range(1, 10)


def optimiser(numero):

    backend, circuit, n, m = instance_selector(numero)
    memoire = {}
    debut = time.time()

    def cout(p):
        cle = tuple(p)
        if cle not in memoire:
            if len(memoire) >= NB_CALCULS:
                return None
            memoire[cle] = fitness_inner(p, circuit, backend)
        return memoire[cle]

    # Recherche locale
    def ameliorer(p):
        valeur = cout(p)
        amelioration = True

        while amelioration and len(memoire) < NB_CALCULS:
            amelioration = False
            voisins = []

            for i in range(n):
                for j in range(i + 1, n):
                    v = p.copy()
                    v[i], v[j] = v[j], v[i]
                    voisins.append(v)

                for pos in range(m):
                    if pos not in p:
                        v = p.copy()
                        v[i] = pos
                        voisins.append(v)

            random.shuffle(voisins)

            for v in voisins:
                if time.time() - debut >= TEMPS_MAX:
                    break
                c = cout(v)
                if c is not None and c < valeur:
                    p, valeur = v, c
                    amelioration = True
                    break

        return p, valeur

    # GRASP + redémarrages
    meilleur = None
    meilleur_cout = float("inf")

    while len(memoire) < NB_CALCULS and time.time() - debut < TEMPS_MAX:

        # Construction d'un placement aléatoire
        placement = random.sample(range(m), n)

        # Amélioration du placement
        placement, valeur = ameliorer(placement)

        if valeur is not None and valeur < meilleur_cout:
            meilleur = placement.copy()
            meilleur_cout = valeur
            print("Nouveau meilleur :", meilleur_cout)

    return meilleur, meilleur_cout, len(memoire)


# EXECUTION DES 9 INSTANCES

resultats = {}

for numero in INSTANCES:

    print("\n===== INSTANCE", numero, "=====")
    random.seed(42 + numero)

    try:
        placement, cout, calculs = optimiser(numero)
        resultats[numero] = (placement, cout)

        print("Association :", placement)
        print("Coût :", cout)
        print("Calculs :", calculs)

    except Exception as erreur:
        print("Erreur :", erreur)


# RESULTATS FINAUX

print("\n========== RESUME FINAL ==========")

for numero in INSTANCES:

    if numero in resultats:
        placement, cout = resultats[numero]
        association = " ".join(str(p) for p in placement)

        print(
            "Instance", numero,
            "|", GROUPE + "_Challenge_" + str(numero),
            "|", association, cout
        )
    else:
        print("Instance", numero, ": aucun résultat")

print("\nInstances réussies :", len(resultats), "/ 9")
