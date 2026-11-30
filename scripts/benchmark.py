"""Generate weighted graphs, run both C++ algorithms, and record their results.

Starter code generated with Codex. See docs/report-outline.md for attribution.
"""

import argparse
import csv
import itertools
import json
import random
import statistics
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path


ALGORITHMS = ("greedy", "path-growing")
ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / "matching"
CSV_FIELDS = (
    "vertices", "edges", "target_density", "seed", "algorithm", "repeats",
    "median_ns", "weight", "optimal_weight", "fraction_of_optimum",
)


def write_graph(path, vertices, edges):
    with path.open("w") as file:
        file.write(f"{vertices} {len(edges)}\n")
        for u, v, weight in edges:
            file.write(f"{u} {v} {weight}\n")


def run_matching(algorithm, path):
    output = subprocess.run(
        [str(BINARY), algorithm, str(path)], check=True, capture_output=True, text=True,
    )
    return json.loads(output.stdout)


def validate_matching(result, edges):
    used = set()
    weight = 0
    for edge_id in result["edge_ids"]:
        if not 0 <= edge_id < len(edges):
            raise ValueError(f"invalid edge ID: {edge_id}")
        u, v, value = edges[edge_id]
        if u in used or v in used:
            raise ValueError("two selected edges share a vertex")
        used.update((u, v))
        weight += value
    if weight != result["weight"]:
        raise ValueError(f"expected matching weight {weight}, got {result['weight']}")


def exact_weight(vertices, edges):
    """Return the optimum for a small graph using a subset recurrence."""
    adjacency = [[] for _ in range(vertices)]
    for u, v, weight in edges:
        adjacency[u].append((v, weight))
        adjacency[v].append((u, weight))

    @lru_cache(maxsize=None)
    def best(remaining):
        if not remaining:
            return 0
        first_bit = remaining & -remaining
        u = first_bit.bit_length() - 1
        without_u = remaining ^ first_bit
        optimum = best(without_u)
        for v, weight in adjacency[u]:
            partner_bit = 1 << v
            if without_u & partner_bit:
                optimum = max(optimum, weight + best(without_u ^ partner_bit))
        return optimum

    return best((1 << vertices) - 1)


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
        parser.error("sizes must be at least 2 and densities must be in (0, 1]")
    if min(args.instances, args.repeats) < 1:
        parser.error("instances and repeats must be positive")

    rows = list(benchmark(args))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(CSV_FIELDS)
        writer.writerows(rows)
    print(f"Wrote {len(rows)} measurements to {args.output}")


if __name__ == "__main__":
    main()
