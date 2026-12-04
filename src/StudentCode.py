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




from source import instance_selector, fitness_inner
import random
import math
import time


TEMPS_MAX = 300
MAX_EVALUATIONS = 500




def optimiser(instance_num):


    backend, circuit, n, m = instance_selector(instance_num)


    debut = time.time()
    memoire = {}


    # 1. Analyser les interactions entre les qubits
    poids = [[0] * n for _ in range(n)]


    for instruction in circuit.data:
        if len(instruction.qubits) == 2:
            if instruction.operation.name != "barrier":
                a, b = [circuit.find_bit(q).index
                        for q in instruction.qubits]


                poids[a][b] += 1
                poids[b][a] += 1


    degres = [sum(ligne) for ligne in poids]


    # 2. Calculer les distances physiques
    dist = backend.coupling_map.distance_matrix


    centralite = [
        sum(dist[p][q] for q in range(m))
        for p in range(m)
    ]


    # 3. Estimer rapidement un placement
    def estimation(sol):
        return sum(
            poids[i][j] * (dist[sol[i]][sol[j]] - 1)
            for i in range(n)
            for j in range(i + 1, n)
            if poids[i][j] > 0
        )


    # 4. Calculer le vrai coût
    def fitness(sol):
        cle = tuple(sol)


        if cle not in memoire:
            memoire[cle] = fitness_inner(
                list(sol), circuit, backend
            )


        return memoire[cle]


    # 5. Construction gloutonne randomisée (GRASP)
    def construire():


        ordre = sorted(
            range(n),
            key=lambda q: degres[q] * random.uniform(0.7, 1.3),
            reverse=True
        )


        sol = [-1] * n
        libres = list(range(m))


        for q in ordre:


            def cout_position(p):
                return sum(
                    poids[q][j] * dist[p][sol[j]]
                    for j in range(n)
                    if sol[j] != -1
                ) + 0.03 * centralite[p]


            positions = sorted(libres, key=cout_position)


            choix = random.choice(
                positions[:min(3, len(positions))]
            )


            sol[q] = choix
            libres.remove(choix)


        return sol


    # 6. Modifier un placement
    def voisin(sol):


        nouvelle = sol.copy()
        libres = [p for p in range(m) if p not in sol]


        if libres and random.random() < 0.35:
            i = random.randrange(n)
            nouvelle[i] = random.choice(libres)


        else:
            i, j = random.sample(range(n), 2)
            nouvelle[i], nouvelle[j] = nouvelle[j], nouvelle[i]


        return nouvelle


    # 7. Créer plusieurs solutions de départ
    candidats = [construire() for _ in range(100)]


    candidats.sort(key=estimation)


    meilleurs = candidats[:10]


    meilleure = min(meilleurs, key=fitness)
    meilleur_cout = fitness(meilleure)


    actuelle = meilleure.copy()
    cout_actuel = meilleur_cout


    temperature = max(1, meilleur_cout * 0.05)
    stagnation = 0


    print("Coût initial :", meilleur_cout)


    # 8. Recuit simulé et mémoire des solutions
    while (
        len(memoire) < MAX_EVALUATIONS
        and time.time() - debut < TEMPS_MAX
    ):


        voisins = [
            voisin(actuelle) for _ in range(20)
        ]


        voisins = [
            s for s in voisins
            if tuple(s) not in memoire
        ]


        if not voisins:
            actuelle = construire()
            cout_actuel = fitness(actuelle)


            if cout_actuel < meilleur_cout:
                meilleure = actuelle.copy()
                meilleur_cout = cout_actuel


            continue


        voisins.sort(key=estimation)


        # Tester un voisin prometteur ou explorer
        if random.random() < 0.8:
            nouvelle = voisins[0]
        else:
            nouvelle = random.choice(voisins)


        nouveau_cout = fitness(nouvelle)
        difference = nouveau_cout - cout_actuel


        # Accepter ou refuser la nouvelle solution
        if (
            difference <= 0
            or random.random() < math.exp(
                -difference / temperature
            )
        ):
            actuelle = nouvelle
            cout_actuel = nouveau_cout


        # Garder la meilleure solution trouvée
        if nouveau_cout < meilleur_cout:


            meilleure = nouvelle.copy()
            meilleur_cout = nouveau_cout
            stagnation = 0


            print("Nouveau meilleur coût :", meilleur_cout)


        else:
            stagnation += 1


        temperature = max(0.1, temperature * 0.98)


        # Redémarrer si l'algorithme est bloqué
        if stagnation >= 25:


            actuelle = meilleure.copy()


            for _ in range(3):
                actuelle = voisin(actuelle)


            if len(memoire) < MAX_EVALUATIONS:
                cout_actuel = fitness(actuelle)


                if cout_actuel < meilleur_cout:
                    meilleure = actuelle.copy()
                    meilleur_cout = cout_actuel


            temperature = max(1, meilleur_cout * 0.05)
            stagnation = 0


    return meilleure, meilleur_cout




# 9. Tester toutes les instances
resultats = []


for instance_num in range(1, 10):


    print("\n==========================")
    print("INSTANCE", instance_num)
    print("==========================")


    debut = time.time()


    placement, cout = optimiser(instance_num)


    duree = round(time.time() - debut, 2)


    resultats.append((instance_num, cout, duree))


    print("Placement :", placement)
    print("Meilleur coût :", cout)
    print("Temps :", duree, "secondes")




# 10. Résumé des résultats
print("\n===== RESULTATS FINAUX =====")


for numero, cout, duree in resultats:
    print(
        "Instance", numero,
        "| Coût :", cout,
        "| Temps :", duree, "s"
    )

