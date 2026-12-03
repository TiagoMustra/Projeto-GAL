# Authors: João Cruz and Tiago Santos.
"""Read program output, validate matchings and compute small exact references."""

import json
import subprocess
from functools import lru_cache
from pathlib import Path

ALGORITHMS = ("greedy", "path-growing")
ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / "matching"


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
    """Exact weight for small graphs."""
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


