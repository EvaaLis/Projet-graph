"""Pistes isolées et combinaison, avec la même préparation des départs.

Chaque piste remplace seulement le VNS final, après les mêmes cinq départs.
Les budgets comptent aussi les évaluations déjà présentes dans le cache commun.
"""
import math
import random

import StudentCode as base


PISTES = ["reference", "recuit_vrai", "egalites", "vns_diversifie", "guidage", "tabou"]


def voisin_aleatoire(mapping, hasard):
    """Échanger deux affectations ou utiliser un physique libre."""
    voisin = mapping.copy()
    if base.m < 2:
        return voisin
    i = hasard.randrange(base.n)
    p = hasard.choice([p for p in range(base.m) if p != voisin[i]])
    if p in voisin:
        j = voisin.index(p)
        voisin[i], voisin[j] = voisin[j], voisin[i]
    else:
        voisin[i] = p
    return voisin


def preparer_experience(graine, budget=2010):
    """Partie commune, identique à la référence : cinq départs et descentes."""
    hasard = random.Random(graine)
    cache = {}
    poids, distances = base.donnees_construction()
    placements = []
    for depart in range(5):
        if len(cache) >= budget:
            break
        if depart == 0:
            mapping = list(range(base.n))
        elif depart % 2 == 1:
            mapping = base.construction_grasp(poids, distances, 0.3, hasard)
            mapping = base.preparer_depart(mapping, poids, distances,
                                           random.Random(graine + depart), 10000)
        else:
            mapping = hasard.sample(range(base.m), base.n)
        limite = min(budget, len(cache) + 200)
        mapping, cout = base.descente(mapping, limite, cache, hasard)
        placements.append(mapping)
    meilleur = min(placements, key=lambda x: cache[tuple(x)])
    return meilleur, placements, cache, hasard, poids, distances


# Piste 1 — Recuit sur le VRAI coût (cours 3.1, p. 29–39).
def recuit_vrai(mapping, budget, cache, hasard):
    courant = mapping.copy()
    cout_courant = base.evaluer(courant, cache)
    meilleur, meilleur_cout = courant.copy(), cout_courant
    temperature = 3.0
    # Une borne en propositions évite de boucler si tout est déjà en cache.
    maximum = 10 * max(0, budget - len(cache))
    for proposition in range(maximum):
        if len(cache) >= budget:
            break
        voisin = voisin_aleatoire(courant, hasard)
        cout = base.evaluer(voisin, cache)
        difference = cout - cout_courant
        if difference <= 0 or hasard.random() < math.exp(-difference / temperature):
            courant, cout_courant = voisin, cout
        if cout < meilleur_cout:
            meilleur, meilleur_cout = voisin.copy(), cout
        temperature = max(0.05, temperature * 0.995)
    return meilleur, meilleur_cout


# Piste 2 — Au plus cinq égalités acceptées entre deux améliorations strictes.
def descente_egalites(mapping, budget, cache, hasard):
    courant = mapping.copy()
    cout = base.evaluer(courant, cache)
    deja_visites = {tuple(courant)}
    egalites = 0
    while len(cache) < budget:
        avance = False
        liste = base.voisins(courant)
        hasard.shuffle(liste)
        for voisin in liste:
            if len(cache) >= budget:
                break
            if tuple(voisin) in deja_visites:
                continue
            cout_voisin = base.evaluer(voisin, cache)
            if cout_voisin < cout or (cout_voisin == cout and egalites < 5):
                egalites = 0 if cout_voisin < cout else egalites + 1
                courant, cout = voisin, cout_voisin
                deja_visites.add(tuple(courant))
                avance = True
                break
        if not avance:
            break
    return courant, cout


# Piste 4 — Une fois sur deux, essayer d'abord les voisins au bon score approché.
def descente_guidee(mapping, budget, cache, hasard, poids, distances):
    courant = mapping.copy()
    cout = base.evaluer(courant, cache)
    while len(cache) < budget:
        avance = False
        liste = base.voisins(courant)
        hasard.shuffle(liste)
        if hasard.random() < 0.5:
            liste.sort(key=lambda x: base.cout_approche(x, poids, distances))
        for voisin in liste:
            if len(cache) >= budget:
                break
            cout_voisin = base.evaluer(voisin, cache)
            if cout_voisin < cout:
                courant, cout = voisin, cout_voisin
                avance = True
                break
        if not avance:
            break
    return courant, cout


def choisir_allocations(placements, cache):
    """Piste 3 : garder au plus trois bonnes allocations suffisamment différentes.

    Diversité inspirée du mémétique (cours 3.2, p. 30–31), sans population évolutive.
    Deux allocations doivent différer sur au moins un quart des affectations.
    """
    tries = sorted(placements, key=lambda x: cache[tuple(x)])
    retenus = []
    for mapping in tries:
        different = True
        for autre in retenus:
            distance = sum(a != b for a, b in zip(mapping, autre))
            if distance < max(1, (base.n + 3) // 4):
                different = False
        if different:
            retenus.append(mapping.copy())
        if len(retenus) == 3:
            break
    return retenus


def vns_experimental(points, budget, cache, hasard, locale, poids, distances):
    """Même secousse/VNS que la référence, avec la seule variation demandée.

    Pour la piste 3, chaque tour repart d'une autre allocation retenue.
    Pour les pistes 2 et 4, un seul point et une autre recherche locale.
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
            # Secouer le point choisi, puis descendre depuis le résultat.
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
                candidat, cout = base.descente(candidat, limite, cache, hasard)
            # Accepter une amélioration du point courant, conserver le meilleur global.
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


# Piste 5 — Meilleur de cinq voisins autorisés, même dégradant ; mémoire FIFO de sept.
# Recherche tabou du cours 3.1, p. 40–49 ; aucune règle d'aspiration supplémentaire.
def recherche_tabou(mapping, budget, cache, hasard):
    courant = mapping.copy()
    meilleur = courant.copy()
    meilleur_cout = base.evaluer(courant, cache)
    tabous = [tuple(courant)]
    maximum = 10 * max(0, budget - len(cache))
    for mouvement in range(maximum):
        if len(cache) >= budget:
            break
        liste = base.voisins(courant)
        hasard.shuffle(liste)
        candidats = [x for x in liste if tuple(x) not in tabous][:5]
        choix = None
        cout_choix = float("inf")
        for voisin in candidats:
            if len(cache) >= budget:
                break
            cout = base.evaluer(voisin, cache)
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


def terminer_experience(piste, meilleur, placements, budget, cache, hasard,
                       poids, distances):
    """Comparer les pistes isolées et le partage guidage puis recuit."""
    assert piste in PISTES + ["combinaison"]
    if len(cache) >= budget:
        return meilleur.copy(), cache[tuple(meilleur)]
    if piste == "reference":
        return base.voisinage_variable(meilleur, budget, cache, hasard)
    if piste == "recuit_vrai":
        return recuit_vrai(meilleur, budget, cache, hasard)
    if piste == "combinaison":
        # La moitié du budget restant au guidage, puis le reste au recuit vrai.
        limite = len(cache) + (budget - len(cache)) // 2
        if limite > len(cache):
            meilleur, cout = vns_experimental(
                [meilleur], limite, cache, hasard, "guidage", poids, distances)
        return recuit_vrai(meilleur, budget, cache, hasard)
    if piste == "tabou":
        return recherche_tabou(meilleur, budget, cache, hasard)
    if piste == "vns_diversifie":
        points = choisir_allocations(placements, cache)
        return vns_experimental(points, budget, cache, hasard, "standard", poids, distances)
    return vns_experimental([meilleur], budget, cache, hasard, piste, poids, distances)
