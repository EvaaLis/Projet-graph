"""Evaluate the unchanged GRASP on the nine project instances.

Run from the repository root with its Python 3.12 virtual environment.
Results and logs go under benchmarks/results; submission files are untouched.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import redirect_stdout
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import random
from statistics import median
import sys
import subprocess
from time import perf_counter, sleep
import traceback


sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
REFERENCES = {
    1: (50, 31), 2: (59, 59), 3: (108, 113),
    4: (35, 30), 5: (323, 308), 6: (25, 25),
    7: (22, 22), 8: (17, 17), 9: (51, 36),
}


def run_instance(instance, seed, iterations, budget_factor, rechecks, output):
    os.chdir(ROOT)
    # Stevedore writes here on Windows. The default cache is outside the sandbox.
    cache = ROOT / "tmp" / "benchmark-cache"
    cache.mkdir(parents=True, exist_ok=True)
    os.environ["LOCALAPPDATA"] = str(cache)
    sys.path.insert(0, str(ROOT / "src"))
    code_hash = hashlib.sha256((ROOT / "src/StudentCode.py").read_bytes()).hexdigest()
    source_hash = hashlib.sha256((ROOT / "src/source.py").read_bytes()).hexdigest()
    import qiskit
    import StudentCode as algo
    from source import instance_selector

    output = Path(output)
    prefix = f"instance_{instance}_seed_{seed}"
    with (output / f"{prefix}.log").open("w", encoding="utf-8", buffering=1) as log:
        with redirect_stdout(log):
            algo.instance_num = instance
            algo.backend, algo.circuit, algo.n, algo.m = instance_selector(instance)
            n, m = algo.n, algo.m
            evaluations = 0
            original_fitness = algo.fitness

            def checked_fitness(mapping):
                nonlocal evaluations
                assert len(mapping) == n, (instance, "length", mapping)
                assert len(set(mapping)) == n, (instance, "duplicates", mapping)
                assert all(isinstance(p, int) and 0 <= p < m for p in mapping)
                value = original_fitness(mapping)
                evaluations += 1
                if evaluations % 250 == 0:
                    print(f"Fitness calls: {evaluations}", flush=True)
                return value

            algo.fitness = checked_fitness
            identity_scores = [checked_fitness(list(range(n))) for _ in range(rechecks)]
            neighbors = n * (n - 1) // 2 + n * (m - n)
            budget = budget_factor * neighbors
            random.seed(seed)
            before_search = evaluations
            start = perf_counter()
            solution, score = algo.grasp(iterations, [0.1, 0.3, 0.6, 1.0], budget, 3, 5)
            elapsed = perf_counter() - start
            search_calls = evaluations - before_search
            # Fresh evaluations: do not reuse the score selected during search.
            final_scores = [checked_fitness(solution) for _ in range(rechecks)]
            sabre, grasp = REFERENCES[instance]
            result = {
                "instance": instance, "seed": seed, "n": n, "m": m,
                "iterations": iterations, "local_evaluation_budget": budget,
                "alpha_values": [0.1, 0.3, 0.6, 1.0],
                "verification_count_in_search": 3, "elite_size": 5,
                "identity_scores": identity_scores,
                "identity_median": median(identity_scores),
                "mapping": solution, "search_score": score,
                "fresh_scores": final_scores, "fresh_median": median(final_scores),
                "search_fitness_calls": search_calls, "search_seconds": elapsed,
                "pdf_sabre_reference": sabre, "pdf_grasp_reference": grasp,
                "qiskit_version": qiskit.__version__, "python_version": sys.version,
                "student_code_sha256": code_hash,
                "source_sha256": source_hash,
                "finished_utc": datetime.now(timezone.utc).isoformat(),
                "qiskit_seed_fixed": False,
            }
            (output / f"{prefix}.json").write_text(
                json.dumps(result, indent=2) + "\n", encoding="utf-8"
            )
            return result


def run_isolated(instance, seed, iterations, budget_factor, rechecks, output, force=False):
    # Separate interpreters keep StudentCode's module globals isolated. Regular
    # subprocesses also work when Windows named pipes for multiprocessing do not.
    command = [
        sys.executable, str(Path(__file__).resolve()), "--worker",
        "--instances", str(instance), "--seeds", str(seed),
        "--iterations", str(iterations), "--budget-factor", str(budget_factor),
        "--rechecks", str(rechecks), "--output", output,
    ]
    if force:
        command.append("--force")
    subprocess.run(command, check=True, cwd=ROOT)
    return json.loads((Path(output) / f"instance_{instance}_seed_{seed}.json").read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instances", type=int, nargs="+", default=list(range(1, 10)), choices=range(1, 10))
    parser.add_argument("--seeds", type=int, nargs="+", default=[42])
    parser.add_argument("--iterations", type=int, default=10)
    parser.add_argument("--budget-factor", type=int, default=3)
    parser.add_argument("--rechecks", type=int, default=7)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--output", type=Path, default=ROOT / "benchmarks/results")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--force", action="store_true", help="repeat even matching completed runs")
    args = parser.parse_args()
    if args.iterations < 1 or args.budget_factor < 1 or args.workers < 1:
        parser.error("iterations, budget factor and workers must be positive")
    if args.rechecks < 3 or args.rechecks % 2 == 0:
        parser.error("rechecks must be odd and at least 3")
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.worker:
        if len(args.instances) != 1 or len(args.seeds) != 1:
            parser.error("a worker handles exactly one instance and one seed")
        instance, seed = args.instances[0], args.seeds[0]
        prefix = f"instance_{instance}_seed_{seed}"
        lock = args.output / f"{prefix}.lock"
        start = perf_counter()
        # Concurrent invocations sharing an output folder must not run the same
        # experiment twice or interleave their checkpoint writes.
        while True:
            try:
                with lock.open("x", encoding="utf-8") as handle:
                    handle.write(str(os.getpid()))
                break
            except FileExistsError:
                if perf_counter() - start > 7200:
                    raise TimeoutError(f"Check whether the worker owning {lock} is still running")
                sleep(1)
        try:
            checkpoint = args.output / f"{prefix}.json"
            if checkpoint.exists() and not args.force:
                previous = json.loads(checkpoint.read_text(encoding="utf-8"))
                expected = {
                    "instance": instance, "seed": seed, "iterations": args.iterations,
                    "student_code_sha256": hashlib.sha256((ROOT / "src/StudentCode.py").read_bytes()).hexdigest(),
                    "source_sha256": hashlib.sha256((ROOT / "src/source.py").read_bytes()).hexdigest(),
                    "qiskit_version": version("qiskit"),
                }
                neighbors = previous["n"] * (previous["n"] - 1) // 2 + previous["n"] * (previous["m"] - previous["n"])
                if (all(previous.get(k) == v for k, v in expected.items())
                        and previous["local_evaluation_budget"] == args.budget_factor * neighbors
                        and len(previous["fresh_scores"]) == args.rechecks):
                    return
            run_instance(instance, seed, args.iterations,
                         args.budget_factor, args.rechecks, str(args.output))
        finally:
            lock.unlink()
        return
    failures = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs = {
            pool.submit(run_isolated, i, seed, args.iterations, args.budget_factor,
                        args.rechecks, str(args.output), args.force): (i, seed)
            for seed in args.seeds for i in args.instances
        }
        for job in as_completed(jobs):
            instance, seed = jobs[job]
            try:
                r = job.result()
                print(f"Instance {instance}, seed {seed}: identity {r['identity_median']}, "
                      f"GRASP {r['search_score']}, fresh median {r['fresh_median']}, "
                      f"calls {r['search_fitness_calls']}, seconds {r['search_seconds']:.1f}", flush=True)
            except Exception:
                failures.append((instance, seed))
                traceback.print_exc()
    if failures:
        raise SystemExit(f"Failed: {failures}")


if __name__ == "__main__":
    main()
