"""Historique de tous les algorithmes essayés, dans l'ordre chronologique.

La version actuelle est dans StudentCode.py. Ce fichier sert à relire et à
relancer les anciennes méthodes pour les comparer (tableau : doc/resultats.md,
récit : doc/progression.md).

Sections :
  0. Outils communs (chargement d'une instance, évaluation, voisinage, construction)
  1. Essai 1 — trois méthodes simples du cours : descente, GRASP, VNS
  2. Essais 2-3 — hybride : départs (dont GRASP préparés) + descentes + VNS
  3. Essai 4 — cinq variantes de la phase finale : recuit vrai, égalités,
     VNS diversifié, guidage, tabou ; puis essai 5 : guidage + recuit
  4. Ancienne solution retenue (7 déc.) : départs préparés + descentes + recuit vrai
  5. Outil de comparaison (écrit un CSV dans resultats/)

Lancer une comparaison depuis la racine du dépôt, par exemple :
  .venv312/bin/python src/historique_algos.py nouvelle recuit_vrai
"""
import csv
import functools
import math
import os
import random
import statistics
import sys
import time

os.environ.setdefault("QISKIT_PARALLEL", "FALSE")
os.environ.setdefault("RAYON_NUM_THREADS", "1")

import source

DOSSIER = os.path.dirname(os.path.abspath(__file__))
PASS_MANAGER_ORIGINAL = source.generate_preset_pass_manager

# Variables de l'instance chargée (remplies par charger_instance).
backend = circuit = None
n = m = 0


# =====================================================================
# 0. Outils communs
# =====================================================================

def charger_instance(numero, graine_qiskit=None):
    """Charger une instance. graine_qiskit fixe le hasard de la compilation.

    Avant le 8 décembre, les tests fixaient cette graine (7, 17, 27) : la
    fitness devenait déterministe, mais ce n'est pas le cas lors du rendu.
    None = conditions réelles (source.py ne fixe pas la graine).
    """
    global backend, circuit, n, m
    if graine_qiskit is None:
        source.generate_preset_pass_manager = PASS_MANAGER_ORIGINAL
    else:
        source.generate_preset_pass_manager = functools.partial(
            PASS_MANAGER_ORIGINAL, seed_transpiler=graine_qiskit)
    backend, circuit, n, m = source.instance_selector(numero)


def fitness(mapping):
    return source.fitness_inner(mapping, circuit, backend)


def evaluer(mapping, cache):
    """Une seule compilation par allocation pendant un essai (cache)."""
    cle = tuple(mapping)
    if cle not in cache:
        assert len(mapping) == n and len(set(mapping)) == n
        assert all(0 <= p < m for p in mapping)
        cache[cle] = fitness(list(mapping))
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


def voisin_aleatoire(mapping, hasard):
    """Un voisin au hasard : échange, ou déplacement vers un physique libre."""
    voisin = mapping.copy()
    i = hasard.randrange(n)
    p = hasard.choice([p for p in range(m) if p != voisin[i]])
    if p in voisin:
        j = voisin.index(p)
        voisin[i], voisin[j] = voisin[j], voisin[i]
    else:
        voisin[i] = p
    return voisin


def descente(mapping, budget, cache, hasard):
    """Descente, cours 3.1 p. 20-28 : première amélioration stricte.

    budget est une limite TOTALE d'appels : len(cache) ne la dépasse pas.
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
                courant, cout = voisin, cout_voisin
                amelioration = True
                break
        if not amelioration:
            break
    return courant, cout


def donnees_construction():
    """Poids d'interactions (portes à 2 qubits) et distances physiques (Floyd)."""
    poids = [[0 for j in range(n)] for i in range(n)]
    for instruction in circuit.data:
        if instruction.operation.name != "barrier" and len(instruction.qubits) == 2:
            i = circuit.find_bit(instruction.qubits[0]).index
            j = circuit.find_bit(instruction.qubits[1]).index
            poids[i][j] += 1
            poids[j][i] += 1
    distances = [[float("inf") for j in range(m)] for i in range(m)]
    for i in range(m):
        distances[i][i] = 0
    for i, j in backend.coupling_map.get_edges():
        distances[i][j] = 1
        distances[j][i] = 1
    for k in range(m):
        for i in range(m):
            for j in range(m):
                distances[i][j] = min(distances[i][j], distances[i][k] + distances[k][j])
    return poids, distances


def construction_grasp(poids, distances, alpha, hasard):
    """Construction GRASP, cours 3.2 p. 6-14 : liste restreinte de candidats."""
    mapping = []
    libres = list(range(m))
    for i in range(n):
        scores = {}
        for p in libres:
            scores[p] = sum(poids[i][j] * distances[p][mapping[j]] for j in range(i))
        minimum, maximum = min(scores.values()), max(scores.values())
        seuil = minimum + alpha * (maximum - minimum)
        choix = hasard.choice([p for p in libres if scores[p] <= seuil])
        mapping.append(choix)
        libres.remove(choix)
    return mapping


def cout_approche(mapping, poids, distances):
    """Score rapide : interactions x (distance - 1). Ne remplace pas fitness."""
    cout = 0
    for i in range(n):
        for j in range(i + 1, n):
            cout += poids[i][j] * (distances[mapping[i]][mapping[j]] - 1)
    return cout


def preparer_depart(mapping, poids, distances, hasard, nb_iterations=10000):
    """Recuit sur le score rapide, sans appel à fitness (ajouté à l'essai 3)."""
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


# =====================================================================
# 1. Essai 1 — trois méthodes simples (100 appels, graines 0/1/2)
# =====================================================================

def grasp(budget, cache, hasard, poids, distances, alpha=0.3, nb_departs=5):
    """GRASP : répéter construction RCL puis descente ; retenir le meilleur."""
    meilleur, meilleur_cout = None, float("inf")
    part = max(1, budget // nb_departs)
    for depart in range(nb_departs):
        if len(cache) >= budget:
            break
        mapping = construction_grasp(poids, distances, alpha, hasard)
        mapping, cout = descente(mapping, min(budget, len(cache) + part), cache, hasard)
        if cout < meilleur_cout:
            meilleur, meilleur_cout = mapping, cout
    return meilleur, meilleur_cout


def vns_simple(mapping, budget, cache, hasard, k_max=3, nb_tours=20):
    """VNS, cours 3.2 p. 2-5 : secousse de k mouvements, descente, acceptation."""
    part = max(1, budget // 5)
    meilleur, meilleur_cout = descente(mapping, min(budget, len(cache) + part), cache, hasard)
    for tour in range(nb_tours):
        k = 1
        while k <= k_max and len(cache) < budget:
            candidat = meilleur.copy()
            for mouvement in range(k):
                candidat = voisin_aleatoire(candidat, hasard)
            candidat, cout = descente(candidat, min(budget, len(cache) + part), cache, hasard)
            if cout < meilleur_cout:
                meilleur, meilleur_cout, k = candidat, cout, 1
            else:
                k += 1
    return meilleur, meilleur_cout


# =====================================================================
# 2. Essais 2-3 — hybride : départs + descentes + VNS final
# =====================================================================

def voisinage_variable(mapping, budget, cache, hasard,
                       budget_descente=125, k_max=3, nb_tours=20):
    """VNS final de l'hybride : descentes limitées à budget_descente appels."""
    meilleur = mapping.copy()
    meilleur_cout = evaluer(meilleur, cache)
    for tour in range(nb_tours):
        k = 1
        while k <= k_max and len(cache) < budget:
            candidat = meilleur.copy()
            for mouvement in range(k):
                candidat = voisin_aleatoire(candidat, hasard)
            limite = min(budget, len(cache) + budget_descente)
            candidat, cout = descente(candidat, limite, cache, hasard)
            if cout < meilleur_cout:
                meilleur, meilleur_cout, k = candidat, cout, 1
            else:
                k += 1
        if len(cache) >= budget:
            break
    return meilleur, meilleur_cout


def departs_et_descentes(budget, cache, hasard, poids, distances, graine,
                         nb_departs=5, budget_depart=200, alpha=0.3,
                         iterations_preparation=10000):
    """Départs identité, GRASP, aléatoire, GRASP, aléatoire ; descente sur chacun.

    iterations_preparation=0 : départs GRASP bruts (essai 2) ;
    10000 : départs GRASP préparés par recuit sur le score rapide (essai 3).
    Retourne la liste des placements obtenus après descente.
    """
    placements = []
    for depart in range(nb_departs):
        if len(cache) >= budget:
            break
        if depart == 0:
            mapping = list(range(n))
        elif depart % 2 == 1:
            mapping = construction_grasp(poids, distances, alpha, hasard)
            if iterations_preparation > 0:
                mapping = preparer_depart(mapping, poids, distances,
                                          random.Random(graine + depart),
                                          iterations_preparation)
        else:
            mapping = hasard.sample(range(m), n)
        mapping, cout = descente(mapping, min(budget, len(cache) + budget_depart),
                                 cache, hasard)
        placements.append(mapping)
    return placements


# =====================================================================
# 3. Essai 4 — cinq variantes de la phase finale ; essai 5 — combinaison
# =====================================================================

def recuit_vrai(mapping, budget, cache, hasard):
    """Recuit simulé sur le vrai coût, cours 3.1 p. 29-39 (T 3 -> 0,05)."""
    courant = mapping.copy()
    cout_courant = evaluer(courant, cache)
    meilleur, meilleur_cout = courant.copy(), cout_courant
    temperature = 3.0
    maximum = 10 * max(0, budget - len(cache))  # évite de boucler sur le cache
    for proposition in range(maximum):
        if len(cache) >= budget:
            break
        voisin = voisin_aleatoire(courant, hasard)
        cout = evaluer(voisin, cache)
        difference = cout - cout_courant
        if difference <= 0 or hasard.random() < math.exp(-difference / temperature):
            courant, cout_courant = voisin, cout
        if cout < meilleur_cout:
            meilleur, meilleur_cout = voisin.copy(), cout
        temperature = max(0.05, temperature * 0.995)
    return meilleur, meilleur_cout


def descente_egalites(mapping, budget, cache, hasard):
    """Variante : accepter au plus 5 égalités entre deux améliorations."""
    courant = mapping.copy()
    cout = evaluer(courant, cache)
    deja_visites = {tuple(courant)}
    egalites = 0
    while len(cache) < budget:
        avance = False
        liste = voisins(courant)
        hasard.shuffle(liste)
        for voisin in liste:
            if len(cache) >= budget:
                break
            if tuple(voisin) in deja_visites:
                continue
            cout_voisin = evaluer(voisin, cache)
            if cout_voisin < cout or (cout_voisin == cout and egalites < 5):
                egalites = 0 if cout_voisin < cout else egalites + 1
                courant, cout = voisin, cout_voisin
                deja_visites.add(tuple(courant))
                avance = True
                break
        if not avance:
            break
    return courant, cout


def descente_guidee(mapping, budget, cache, hasard, poids, distances):
    """Variante : une fois sur deux, essayer d'abord les voisins au bon score rapide."""
    courant = mapping.copy()
    cout = evaluer(courant, cache)
    while len(cache) < budget:
        avance = False
        liste = voisins(courant)
        hasard.shuffle(liste)
        if hasard.random() < 0.5:
            liste.sort(key=lambda x: cout_approche(x, poids, distances))
        for voisin in liste:
            if len(cache) >= budget:
                break
            cout_voisin = evaluer(voisin, cache)
            if cout_voisin < cout:
                courant, cout = voisin, cout_voisin
                avance = True
                break
        if not avance:
            break
    return courant, cout


def choisir_allocations(placements, cache):
    """VNS diversifié : au plus 3 bonnes allocations différentes d'au moins n/4."""
    retenus = []
    for mapping in sorted(placements, key=lambda x: cache[tuple(x)]):
        if all(sum(a != b for a, b in zip(mapping, autre)) >= max(1, (n + 3) // 4)
               for autre in retenus):
            retenus.append(mapping.copy())
        if len(retenus) == 3:
            break
    return retenus


def vns_experimental(points, budget, cache, hasard, locale, poids, distances):
    """VNS de l'essai 4 : recherche locale 'standard', 'egalites' ou 'guidage'.

    Avec plusieurs points (VNS diversifié), chaque tour repart d'un autre point.
    """
    points = [x.copy() for x in points]
    meilleur = min(points, key=lambda x: cache[tuple(x)]).copy()
    meilleur_cout = cache[tuple(meilleur)]
    for tour in range(20):
        indice = tour % len(points)
        courant = points[indice].copy()
        cout_courant = cache[tuple(courant)]
        k = 1
        while k <= 3 and len(cache) < budget:
            candidat = courant.copy()
            for mouvement in range(k):
                candidat = voisin_aleatoire(candidat, hasard)
            limite = min(budget, len(cache) + 125)
            if locale == "egalites":
                candidat, cout = descente_egalites(candidat, limite, cache, hasard)
            elif locale == "guidage":
                candidat, cout = descente_guidee(candidat, limite, cache, hasard,
                                                 poids, distances)
            else:
                candidat, cout = descente(candidat, limite, cache, hasard)
            if cout < cout_courant:
                courant, cout_courant = candidat, cout
                points[indice] = candidat.copy()
                k = 1
            else:
                k += 1
            if cout < meilleur_cout:
                meilleur, meilleur_cout = candidat.copy(), cout
        if len(cache) >= budget:
            break
    return meilleur, meilleur_cout


def recherche_tabou(mapping, budget, cache, hasard):
    """Tabou, cours 3.1 p. 40-49 : meilleur de 5 voisins non tabous, FIFO de 7."""
    courant = mapping.copy()
    meilleur, meilleur_cout = courant.copy(), evaluer(courant, cache)
    tabous = [tuple(courant)]
    for mouvement in range(10 * max(0, budget - len(cache))):
        if len(cache) >= budget:
            break
        liste = voisins(courant)
        hasard.shuffle(liste)
        choix, cout_choix = None, float("inf")
        for voisin in [x for x in liste if tuple(x) not in tabous][:5]:
            if len(cache) >= budget:
                break
            cout = evaluer(voisin, cache)
            if cout < cout_choix:
                choix, cout_choix = voisin, cout
        if choix is None:
            break
        courant = choix
        tabous.append(tuple(courant))
        if len(tabous) > 7:
            tabous.pop(0)
        if cout_choix < meilleur_cout:
            meilleur, meilleur_cout = courant.copy(), cout_choix
    return meilleur, meilleur_cout


# =====================================================================
# 4. Point d'entrée commun des essais 2 à 5 (ancienne solution = "recuit_vrai")
# =====================================================================

PHASES_FINALES = ["vns", "recuit_vrai", "egalites", "vns_diversifie",
                  "guidage", "tabou", "combinaison"]


def recherche_hybride(budget=2010, graine=7, phase_finale="recuit_vrai",
                      iterations_preparation=10000):
    """Départs (GRASP préparés) -> descentes -> phase finale. 2 010 appels.

    phase_finale="vns" et iterations_preparation=0 : hybride initial (essai 2).
    phase_finale="vns" : départs préparés (essai 3).
    phase_finale="recuit_vrai" : ancienne solution retenue le 7 décembre.
    Les autres valeurs : variantes de l'essai 4 et combinaison de l'essai 5.
    Retourne (placement, coût, nombre d'appels).
    """
    assert phase_finale in PHASES_FINALES
    hasard = random.Random(graine)
    cache = {}
    poids, distances = donnees_construction()
    placements = departs_et_descentes(budget, cache, hasard, poids, distances, graine,
                                      iterations_preparation=iterations_preparation)
    meilleur = min(placements, key=lambda x: cache[tuple(x)])
    cout = cache[tuple(meilleur)]
    if len(cache) < budget:
        if phase_finale == "vns":
            meilleur, cout = voisinage_variable(meilleur, budget, cache, hasard)
        elif phase_finale == "recuit_vrai":
            meilleur, cout = recuit_vrai(meilleur, budget, cache, hasard)
        elif phase_finale == "tabou":
            meilleur, cout = recherche_tabou(meilleur, budget, cache, hasard)
        elif phase_finale == "vns_diversifie":
            meilleur, cout = vns_experimental(choisir_allocations(placements, cache),
                                              budget, cache, hasard, "standard",
                                              poids, distances)
        elif phase_finale == "combinaison":
            # Moitié du budget restant au VNS guidé, le reste au recuit vrai.
            limite = len(cache) + (budget - len(cache)) // 2
            meilleur, cout = vns_experimental([meilleur], limite, cache, hasard,
                                              "guidage", poids, distances)
            meilleur, cout = recuit_vrai(meilleur, budget, cache, hasard)
        else:  # "egalites" ou "guidage"
            meilleur, cout = vns_experimental([meilleur], budget, cache, hasard,
                                              phase_finale, poids, distances)
    return meilleur, cout, len(cache)


# =====================================================================
# 5. Outil de comparaison
# =====================================================================

METHODES = ["descente", "grasp", "vns_simple", "hybride_initial", "hybride_prepare",
            "recuit_vrai", "egalites", "vns_diversifie", "guidage", "tabou",
            "combinaison", "nouvelle"]
DUREE_NOUVELLE = 240   # secondes, méthode actuelle de StudentCode.py
BUDGET = 2010          # appels, anciennes méthodes (100 pour l'essai 1)
CONTROLES = 30         # recompilations du placement final (médiane = robustesse)


def lancer(methode, instance, graine, graine_qiskit=None):
    """Lancer une méthode sur une instance ; retourne une ligne de résultats."""
    charger_instance(instance, graine_qiskit)
    hasard = random.Random(graine)
    cache = {}
    debut = time.time()
    if methode == "nouvelle":
        import StudentCode
        StudentCode.backend, StudentCode.circuit = backend, circuit
        StudentCode.n, StudentCode.m, StudentCode.instance_num = n, m, instance
        mapping, cout, _ = StudentCode.recherche_elite(duree=DUREE_NOUVELLE, graine=graine)
        appels = StudentCode.nb_appels
    elif methode in ("descente", "grasp", "vns_simple"):
        if methode == "descente":
            mapping, cout = descente(list(range(n)), 100, cache, hasard)
        elif methode == "grasp":
            mapping, cout = grasp(100, cache, hasard, *donnees_construction())
        else:
            mapping, cout = vns_simple(list(range(n)), 100, cache, hasard)
        appels = len(cache)
    else:
        phase = {"hybride_initial": "vns", "hybride_prepare": "vns"}.get(methode, methode)
        preparation = 0 if methode == "hybride_initial" else 10000
        mapping, cout, appels = recherche_hybride(BUDGET, graine, phase, preparation)
    secondes = time.time() - debut

    assert len(mapping) == n and len(set(mapping)) == n and all(0 <= p < m for p in mapping)
    charger_instance(instance, None)  # contrôle toujours en conditions réelles
    controle = sorted(fitness(list(mapping)) for _ in range(CONTROLES))
    return dict(methode=methode, instance=instance, graine=graine,
                graine_qiskit="libre" if graine_qiskit is None else graine_qiskit,
                cout_rendu=cout, min_controle=controle[0],
                mediane_controle=statistics.median(controle), max_controle=controle[-1],
                appels=appels, secondes=round(secondes, 1),
                mapping=" ".join(str(p) for p in mapping))


def comparer(methodes, instances=range(1, 10), graines=(1, 2), graine_qiskit=None,
             processus=14):
    """Lancer toutes les combinaisons en parallèle ; CSV dans resultats/."""
    from concurrent.futures import ProcessPoolExecutor, as_completed
    taches = [(me, i, g, graine_qiskit) for me in methodes for i in instances for g in graines]
    nom = "comparaison_" + "_".join(methodes) + time.strftime("_%Y%m%d_%H%M") + ".csv"
    sortie = os.path.join(DOSSIER, "..", "resultats", nom)
    colonnes = ["methode", "instance", "graine", "graine_qiskit", "cout_rendu",
                "min_controle", "mediane_controle", "max_controle", "appels",
                "secondes", "mapping"]
    with ProcessPoolExecutor(max_workers=min(processus, len(taches))) as pool, \
            open(sortie, "w", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=colonnes)
        ecrivain.writeheader()
        for futur in as_completed([pool.submit(lancer, *t) for t in taches]):
            ligne = futur.result()
            ecrivain.writerow(ligne)
            fichier.flush()
            print(ligne["methode"], ligne["instance"], ligne["graine"],
                  ligne["cout_rendu"], ligne["mediane_controle"], flush=True)
    print("Résultats :", sortie)


if __name__ == "__main__":
    choisies = sys.argv[1:] or ["nouvelle"]
    assert all(x in METHODES for x in choisies), f"méthodes possibles : {METHODES}"
    comparer(choisies)
