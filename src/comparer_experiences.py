"""Lancer les expériences sans modifier StudentCode.py.

Depuis la racine :
  .venv312/bin/python src/comparer_experiences.py
Confirmation d'une sélection :
  .venv312/bin/python src/comparer_experiences.py confirmation egalites guidage
Guidage puis recuit, budget partagé, trois graines :
  .venv312/bin/python src/comparer_experiences.py combinaison
"""
import csv
import functools
import multiprocessing
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import os

# Même configuration de compilation pour toutes les méthodes.
os.environ["QISKIT_PARALLEL"] = "FALSE"
os.environ["RAYON_NUM_THREADS"] = "1"

DOSSIER = Path(__file__).resolve().parents[1]
COLONNES = ["phase", "instance", "graine", "piste", "budget", "cout",
            "evaluations_attribuees", "evaluations_communes", "nouveaux_appels",
            "secondes_communes", "secondes_phase", "mapping", "allocations_retenues"]


def comparer_instance(numero, graine, pistes, phase):
    import source
    import experiences as e
    b = e.base
    b.instance_num = numero
    b.backend, b.circuit, b.n, b.m = source.instance_selector(numero)
    source.generate_preset_pass_manager = functools.partial(
        source.generate_preset_pass_manager, seed_transpiler=graine)

    # 1. Calculer une seule fois les départs communs à toutes les variantes.
    debut = time.perf_counter()
    meilleur, placements, cache_commun, hasard, poids, distances = e.preparer_experience(graine)
    secondes_communes = time.perf_counter() - debut
    etat = hasard.getstate()
    communs = len(cache_commun)
    lignes = []

    # 2. Chaque variante reçoit sa copie du cache et le même état aléatoire.
    for piste in pistes:
        cache = cache_commun.copy()
        rng = random.Random()
        rng.setstate(etat)
        debut = time.perf_counter()
        optimum = {2: 59, 7: 22}.get(numero)
        if cache[tuple(meilleur)] == optimum:
            # Aucun gain possible ; les méthodes conservent toutes ce meilleur.
            mapping, cout = meilleur.copy(), optimum
        else:
            mapping, cout = e.terminer_experience(
                piste, meilleur, placements, 2010, cache, rng, poids, distances)
        secondes_phase = time.perf_counter() - debut
        assert len(mapping) == len(set(mapping)) == b.n
        assert all(0 <= p < b.m for p in mapping)
        assert cout == cache[tuple(mapping)] == min(cache.values())
        assert len(cache) <= 2010
        ligne = dict(phase=phase, instance=numero, graine=graine, piste=piste,
                     budget=2010, cout=cout, evaluations_attribuees=len(cache),
                     evaluations_communes=communs, nouveaux_appels=len(cache)-communs,
                     secondes_communes=round(secondes_communes, 3),
                     secondes_phase=round(secondes_phase, 3),
                     mapping=" ".join(map(str, mapping)),
                     allocations_retenues=len(e.choisir_allocations(placements, cache_commun)))
        lignes.append(ligne)
        print(f"{phase}, instance {numero}, graine {graine}, {piste} : "
              f"coût {cout}, {len(cache)} appels attribués", flush=True)
    return lignes


def lancer(phase, graines, pistes):
    instances = [5, 3, 8, 9, 6, 1, 4]
    if phase in ("confirmation", "combinaison"):
        # Contrôler aussi les instances dont la référence atteint l'optimum.
        instances += [2, 7]
    fichier = DOSSIER / "doc" / f"resultats_cinq_pistes_{phase}.csv"
    with fichier.open("w", newline="", encoding="utf-8") as sortie:
        tableau = csv.DictWriter(sortie, fieldnames=COLONNES, lineterminator="\n")
        tableau.writeheader()
        sortie.flush()
        with ProcessPoolExecutor(max_workers=4,
                                 mp_context=multiprocessing.get_context("spawn")) as pool:
            travaux = [pool.submit(comparer_instance, i, graine, pistes, phase)
                       for graine in graines for i in instances]
            for travail in as_completed(travaux):
                tableau.writerows(travail.result())
                sortie.flush()
    return fichier


if __name__ == "__main__":
    os.chdir(DOSSIER)
    if len(sys.argv) > 1 and sys.argv[1] == "combinaison":
        lancer("combinaison", [7, 17, 27], ["combinaison"])
    elif len(sys.argv) > 1 and sys.argv[1] == "confirmation":
        pistes = ["reference"] + sys.argv[2:]
        if len(pistes) != 3:
            raise SystemExit("Indiquer les deux pistes à confirmer après 'confirmation'.")
        lancer("confirmation", [17, 27], pistes)
    else:
        from experiences import PISTES
        lancer("exploration", [7], PISTES)
