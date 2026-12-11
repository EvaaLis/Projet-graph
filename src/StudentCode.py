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

import math     # exponentielle du recuit simulé
import random   # tirages au hasard
import sys
import time     # mesure du temps
from pathlib import Path

# placement[i] = position du qubit i (liste de n positions toutes différentes)
# coût approximatif = calcul RAPIDE mais pas exact ; vrai coût = fitness_inner (lent, Qiskit)


# ---------------------------------------------------------------------
#  Coût approximatif : pour chaque paire de qubits qui interagissent, nb_portes x (distance - 1)
# ---------------------------------------------------------------------

def preparer_modele(circuit, backend, nb_positions):
    """Renvoie (interactions, distances) : le nombre de portes de chaque paire de qubits, et les distances entre positions."""
    try:
        interactions = {}                                      # { (qubit_a, qubit_b) : nombre de portes }
        for instruction in circuit.data:
            if instruction.operation.num_qubits == 2 and instruction.operation.name != "barrier":
                a = circuit.find_bit(instruction.qubits[0]).index
                b = circuit.find_bit(instruction.qubits[1]).index
                interactions[(a, b)] = interactions.get((a, b), 0) + 1

        # distances[i][j] contient le nombre minimal de connexions à parcourir
        # entre les positions physiques i et j.
        # Les positions sans chemin entre elles restent à une distance infinie.
        distances = [[0 if i == j else math.inf for j in range(nb_positions)] for i in range(nb_positions)]
        for a, b in backend.coupling_map.get_edges():          # positions voisines : distance 1
            distances[a][b] = 1
            distances[b][a] = 1
        # Floyd-Warshall : pour chaque position intermédiaire k, on vérifie
        # si le chemin de i à j est plus court en passant par k.
        for k in range(nb_positions):                          # plus courts chemins (Floyd-Warshall)
            for i in range(nb_positions):
                for j in range(nb_positions):
                    distances[i][j] = min(distances[i][j], distances[i][k] + distances[k][j])
        return interactions, distances
    except Exception as erreur:
        print("Coût approximatif impossible :", erreur)
        return None, None


def cout_approximatif(placement, interactions, distances):
    """Coût approximatif d'un placement (calcul très rapide)."""
    if interactions is None:
        return random.random()                                 # pas de modèle : coût au hasard
    # On pénalise les interactions entre qubits éloignés, en tenant compte
    # de leur fréquence dans le circuit. Deux positions voisines ne sont
    # pas pénalisées, car leur distance vaut 1.
    # Cette estimation sert à comparer rapidement les placements ;
    # elle ne donne pas le coût exact calculé par Qiskit.
    total = 0
    for (a, b), nb_portes in interactions.items():             # voisins (distance 1) = 0, sinon ça coûte
        total = total + nb_portes * (distances[placement[a]][placement[b]] - 1)
    return total


def vrai_cout(placement, memoire, circuit, backend):
    """Vrai coût (lent). La mémoire évite de recalculer deux fois le même placement."""
    # Un tuple peut servir de clé de dictionnaire, contrairement à une liste.
    # On peut ainsi retrouver le coût d'un placement déjà évalué.
    cle = tuple(placement)
    if cle not in memoire:
        memoire[cle] = fitness_inner(list(placement), circuit, backend)
    return memoire[cle]


def creer_voisin(placement, nb_positions):
    """UN petit changement : déplacer un qubit vers une place libre, ou échanger deux qubits."""
    nouveau = list(placement)
    libres = [p for p in range(nb_positions) if p not in placement]

    if len(libres) > 0 and random.random() < 0.5:
        nouveau[random.randrange(len(nouveau))] = random.choice(libres)

    else:
        i, j = random.sample(range(len(nouveau)), 2)
        nouveau[i], nouveau[j] = nouveau[j], nouveau[i]
    return nouveau


# ---------------------------------------------------------------------
#  ÉTAPE 1 : recuit simulé sur le coût approximatif, répété (multi-start)
# ---------------------------------------------------------------------

def recuit_simule(nb_qubits, nb_positions, interactions, distances, temperature, nb_iterations):
    """On part d'un placement au hasard ; on accepte parfois un placement moins bon, de moins en moins souvent avec la température qui baisse."""
    courant = random.sample(range(nb_positions), nb_qubits)
    cout_courant = cout_approximatif(courant, interactions, distances)
    meilleur, cout_meilleur = courant, cout_courant
    # Le même facteur est appliqué à chaque itération :
    # après nb_iterations, la température initiale est divisée par 50.
    facteur = (1.0 / 50.0) ** (1.0 / nb_iterations)            # à la fin, température = départ / 50
    for iteration in range(nb_iterations):
        candidat = creer_voisin(courant, nb_positions)
        cout_candidat = cout_approximatif(candidat, interactions, distances)
        # Une amélioration est toujours acceptée. Une dégradation peut aussi
        # être acceptée pour sortir d'un minimum local. Cette possibilité
        # diminue lorsque la température baisse.
        if (cout_candidat <= cout_courant
                or random.random() < math.exp((cout_courant - cout_candidat) / temperature)):
            courant, cout_courant = candidat, cout_candidat
            if cout_courant < cout_meilleur:
                meilleur, cout_meilleur = courant, cout_courant
        temperature = temperature * facteur                    # on refroidit
    return meilleur, cout_meilleur


def etape1(nb_qubits, nb_positions, interactions, distances, duree):
    """Relance le recuit depuis des placements différents pendant `duree` secondes ; garde les 40 meilleurs."""
    # On estime l'écart de coût moyen entre placements voisins pour choisir
    # une température initiale adaptée à l'échelle des coûts de l'instance.
    somme = 0
    nb_ecarts = 0
    for mesure in range(30):
        p = random.sample(range(nb_positions), nb_qubits)
        cout = cout_approximatif(p, interactions, distances)
        cout_voisin = cout_approximatif(creer_voisin(p, nb_positions), interactions, distances)
        if math.isfinite(cout) and math.isfinite(cout_voisin):
            somme += abs(cout_voisin - cout)
            nb_ecarts += 1
    temperature = somme / nb_ecarts if somme else 1

    trouves = {}                                               # { placement : coût approximatif }
    fin = time.monotonic() + duree
    while time.monotonic() < fin:
        placement, cout = recuit_simule(nb_qubits, nb_positions, interactions, distances, temperature, 20000)
        trouves[tuple(placement)] = cout
    classes = sorted((cout, placement) for placement, cout in trouves.items())   # du meilleur au moins bon
    return [list(placement) for cout, placement in classes[:40]]


# ---------------------------------------------------------------------
#  ÉTAPE 2 : sélection des départs selon le vrai coût
# ---------------------------------------------------------------------

def etape2(candidats, memoire, circuit, backend, heure_fin):
    places_distinctes = dict.fromkeys(tuple(placement) for placement in candidats)
    total = len(places_distinctes)
    prochain_log = time.monotonic() + INTERVALLE_LOG
    classes = []
    for numero, placement in enumerate(places_distinctes, start=1):
        if classes and time.monotonic() >= heure_fin:
            break
        cout = vrai_cout(placement, memoire, circuit, backend)
        classes.append((placement, cout))
        maintenant = time.monotonic()
        if maintenant >= prochain_log and numero < total:
            cout_meilleur = min(cout for _, cout in classes)
            print(f"   [Étape 2] Candidats évalués : {numero}/{total} | Meilleur coût : {cout_meilleur}", flush=True)
            prochain_log = maintenant + INTERVALLE_LOG

    classes.sort(key=lambda candidat: candidat[1])
    departs = [classes[0]]
    profondeur_min = departs[0][1]
    restants = classes[1:]

    def distance_minimale(candidat):
        placement, _ = candidat
        return min(
            sum(a != b for a, b in zip(placement, depart))
            for depart, _ in departs
        )

    for marge in (5, 10):
        proches = [candidat for candidat in restants
                   if 100 * candidat[1] <= (100 + marge) * profondeur_min]
        while proches and len(departs) < NB_DEPARTS_MAX:
            choisi = max(proches, key=distance_minimale)
            departs.append(choisi)
            proches.remove(choisi)
            restants.remove(choisi)

    departs.extend(restants[:NB_DEPARTS_MAX - len(departs)])
    return departs


# ---------------------------------------------------------------------
#  ÉTAPE 3 : recherche locale avec le vrai coût
# ---------------------------------------------------------------------

def perturber_placement(placement, nb_positions):
    perturbe = list(placement)
    for _ in range(random.randint(2, 5)):
        perturbe = creer_voisin(perturbe, nb_positions)
    if perturbe == list(placement):
        perturbe = creer_voisin(perturbe, nb_positions)
    return perturbe


def etape3(depart, cout_depart, nb_positions, interactions, distances, memoire, circuit, backend, heure_fin):
    """Petits changements autour du meilleur placement. Si on est bloqué : on secoue. Arrêt si plus aucun progrès."""
    courant, cout_courant = list(depart), cout_depart
    meilleur, cout_meilleur = list(depart), cout_depart
    sans_progres = 0                                           # essais depuis le dernier progrès
    dernier_record = time.monotonic()
    prochain_log = dernier_record + INTERVALLE_LOG
    while (maintenant := time.monotonic()) < heure_fin and time.monotonic() - dernier_record < ARRET_SANS_PROGRES:
        if maintenant >= prochain_log:
            print(f"   [Étape 3] Meilleur coût : {cout_meilleur} | Budget restant : {heure_fin - maintenant:.0f} s",
                  flush=True)
            prochain_log = maintenant + INTERVALLE_LOG

        if random.random() < PART_GUIDEE:                      # parfois : parmi 20 voisins, celui que le coût approximatif préfère
            voisins = [creer_voisin(courant, nb_positions) for essai in range(20)]
            voisin = min(voisins, key=lambda v: cout_approximatif(v, interactions, distances))
        else:                                                  # sinon : un voisin au hasard
            voisin = creer_voisin(courant, nb_positions)

        if time.monotonic() >= heure_fin:
            break
        cout_voisin = vrai_cout(voisin, memoire, circuit, backend)
        # Accepter aussi les coûts égaux permet d'explorer plusieurs placements
        # sur un plateau, avec la possibilité de trouver ensuite une amélioration.
        if cout_voisin <= cout_courant:                        # meilleur OU égal : on l'accepte (égal = pour se déplacer)
            if cout_voisin < cout_courant:
                sans_progres = 0
            else:
                sans_progres = sans_progres + 1
            courant, cout_courant = voisin, cout_voisin
        else:                                                  # moins bon : on le refuse
            sans_progres = sans_progres + 1

        if cout_courant < cout_meilleur:                       # nouveau record
            meilleur, cout_meilleur = list(courant), cout_courant
            dernier_record = time.monotonic()

        # Après plus de 80 essais sans amélioration du placement courant,
        # on repart du meilleur placement trouvé et on le perturbe.
        # Ce compteur est distinct du délai d'arrêt ARRET_SANS_PROGRES,
        # qui mesure le temps écoulé depuis le dernier meilleur coût.
        if sans_progres > 80:
            courant = perturber_placement(meilleur, nb_positions)
            if time.monotonic() >= heure_fin:
                break
            cout_courant = vrai_cout(courant, memoire, circuit, backend)
            sans_progres = 0

    if time.monotonic() >= heure_fin:
        print("   [Arrêt] Budget de temps de ce départ atteint.", flush=True)
    else:
        print(f"   [Arrêt] Aucune amélioration du meilleur coût depuis {ARRET_SANS_PROGRES} s.", flush=True)
    return meilleur, cout_meilleur


# ---------------------------------------------------------------------
#  Une instance = 3 étapes
# ---------------------------------------------------------------------

def optimiser_instance(numero, solution_connue, heure_fin):
    backend_i, circuit_i, nb_qubits, nb_positions = instance_selector(numero)
    memoire = {}                                               # mémoire des vrais coûts déjà calculés
    interactions, distances = preparer_modele(circuit_i, backend_i, nb_positions)

    print("   [Étape 1] Recherche des candidats avec le coût approximatif.", flush=True)
    candidats = etape1(nb_qubits, nb_positions, interactions, distances, TEMPS_RECUIT)
    if solution_connue is not None:
        candidats.append(list(solution_connue))

    print(f"   [Étape 2] Évaluation du coût réel de {len(candidats)} candidat(s).", flush=True)
    heure_fin_selection = min(time.monotonic() + TEMPS_SELECTION, heure_fin)
    departs = etape2(candidats, memoire, circuit_i, backend_i, heure_fin_selection)
    meilleur, cout_meilleur = departs[0]

    for indice, (depart, cout_depart) in enumerate(departs):
        maintenant = time.monotonic()
        if indice == 2 and heure_fin - maintenant < TEMPS_MIN_TROISIEME_DEPART:
            break

        heure_fin_depart = heure_fin
        if indice == 0 and len(departs) > 1:
            heure_fin_depart -= TEMPS_RESERVE_SECOND_DEPART
        if maintenant >= heure_fin_depart:
            continue
        print(f"   [Étape 3] Départ {indice + 1}/{len(departs)} | Coût : {cout_depart}", flush=True)
        placement, cout = etape3(depart, cout_depart, nb_positions, interactions, distances,
                                 memoire, circuit_i, backend_i, heure_fin_depart)
        if cout < cout_meilleur:
            meilleur, cout_meilleur = placement, cout

    return list(meilleur), cout_meilleur


# ---------------------------------------------------------------------
#  Lancement (mêmes réglages pour toutes les instances à cause des consignes, à voir pour le challenge)
# ---------------------------------------------------------------------

GROUPE = "Groupe7"          # <- notre numéro de groupe : 7
TEMPS = 600                       # budget commun aux trois instances, en secondes
TEMPS_RECUIT = 10                 # durée de lancement des recuits
TEMPS_SELECTION = 20              # budget de l’évaluation des candidats avec Qiskit
NB_DEPARTS_MAX = 3
TEMPS_RESERVE_SECOND_DEPART = 80  # secondes gardées pour le deuxième départ
TEMPS_MIN_TROISIEME_DEPART = 90   # temps restant nécessaire au troisième départ
ARRET_SANS_PROGRES = 80           # délai sans nouveau record pour le départ courant
PART_GUIDEE = 0.5            # part des essais choisis avec le coût approximatif
INTERVALLE_LOG = 30          # secondes entre deux points d’avancement

# Nos meilleures solutions déjà trouvées (facultatif) : numéro d'instance : [liste]
MEILLEURS = {
    # 1: [2, 4, 15, 10, 7, 0, 6, 1, 13, 12, 11, 3],
}

def traiter_instance(numero, heure_fin, dossier_sortie):
    placement, cout = optimiser_instance(numero, MEILLEURS.get(numero), heure_fin)
    fichier = dossier_sortie / f"{GROUPE}_Challenge_{numero}.txt"
    contenu = " ".join(str(position) for position in placement)
    fichier.write_text(f"{contenu} {cout}", encoding="utf-8")
    print("Association :", placement, flush=True)
    print("Coût :", cout, flush=True)
    return cout, fichier.stem, contenu


def main():
    usage = "Usage: StudentCode.py [--output DIRECTORY]"
    arguments = sys.argv[1:]
    if arguments in (["-h"], ["--help"]):
        print(usage)
        return
    if arguments and (len(arguments) != 2 or arguments[0] not in ("--output", "--sortie")):
        raise SystemExit(usage)

    src = Path(__file__).resolve().parent
    instances = (1, 2, 3)
    dossier_instances = src / "Instances"
    attendus = {f"Instance_{numero}.qasm" for numero in instances}
    fichiers = {fichier.name for fichier in dossier_instances.glob("*.qasm") if fichier.is_file()}
    if fichiers != attendus:
        raise SystemExit(
            "Placer uniquement Instance_1.qasm, Instance_2.qasm et Instance_3.qasm dans src/Instances."
        )

    dossier_sortie = Path(arguments[1]) if arguments else src.parent / "outputs"
    dossier_sortie.mkdir(parents=True, exist_ok=True)

    heure_fin_serie = time.monotonic() + TEMPS
    resultats = {}
    for indice, numero in enumerate(instances):
        maintenant = time.monotonic()
        instances_restantes = len(instances) - indice
        budget = (heure_fin_serie - maintenant) / instances_restantes
        if budget <= 0:
            raise SystemExit(f"Budget écoulé avant l’instance {numero}.")
        print()
        print(f"===== Démarrage de l’instance {numero} =====", flush=True)
        heure_fin_instance = min(heure_fin_serie, maintenant + budget)
        resultats[numero] = traiter_instance(numero, heure_fin_instance, dossier_sortie)

    print()
    print("===== RÉSUMÉ =====")
    for numero, (cout, nom, contenu) in resultats.items():
        print("Instance", numero, ": coût", cout, "|", nom, ":", contenu, cout)


if __name__ == "__main__":
    main()
