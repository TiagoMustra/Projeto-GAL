# Authors: João Cruz (xcruzjo00) and Tiago Santos (xsantot00)
"""Run the optional 40-graph benchmark and save a CSV table."""

import argparse
import csv
import itertools
import random
import statistics
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.run_experiments import (
    ALGORITHMS, exact_weight, run_matching, validate_matching, write_graph,
)

CSV_FIELDS = (
    "vertices", "edges", "target_density", "seed", "algorithm", "repeats",
    "median_ns", "weight", "optimal_weight", "fraction_of_optimum",
)


def benchmark(args):
    with tempfile.TemporaryDirectory() as directory:
        graph_path = Path(directory) / "graph.txt"
        graph_seeds = random.Random(args.seed)
        for vertices in args.sizes:
            possible_edges = list(itertools.combinations(range(vertices), 2))
            for density in args.densities:
                edge_count = round(density * len(possible_edges))
                for _ in range(args.instances):
                    seed = graph_seeds.getrandbits(32)
                    rng = random.Random(seed)
                    pairs = rng.sample(possible_edges, edge_count)
                    edges = [(u, v, rng.randint(1, 100)) for u, v in pairs]
                    write_graph(graph_path, vertices, edges)
                    optimum = exact_weight(vertices, edges) if vertices <= 20 else None
                    for algorithm in ALGORITHMS:
                        timings = []
                        for _ in range(args.repeats):
                            result = run_matching(algorithm, graph_path)
                            validate_matching(result, edges)
                            timings.append(result["elapsed_ns"])
                        weight = result["weight"]
                        yield (
                            vertices, edge_count, density, seed, algorithm, args.repeats,
                            statistics.median(timings), weight, optimum,
                            weight / optimum if optimum else None,
                        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", nargs="+", type=int, default=[16, 128, 512, 1024])
    parser.add_argument("--densities", nargs="+", type=float, default=[0.02, 0.15])
    parser.add_argument("--instances", type=int, default=5)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--seed", type=int, default=10)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "benchmark.csv")
    args = parser.parse_args()
    if min(args.sizes) < 2 or not all(0 < density <= 1 for density in args.densities):
        parser.error("Sizes must be at least 2 and densities must be in (0, 1]")
    if min(args.instances, args.repeats) < 1:
        parser.error("Instances and repeats must be positive")

    rows = list(benchmark(args))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(CSV_FIELDS)
        writer.writerows(rows)
    print(f"Wrote {len(rows)} measurements to {args.output}")


if __name__ == "__main__":
    main()
