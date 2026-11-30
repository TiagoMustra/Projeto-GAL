"""Integration tests for the matching executable.

Starter code generated with Codex. See docs/report-outline.md for attribution.
"""

import itertools
import random
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.benchmark import (
    ALGORITHMS, BINARY, exact_weight, run_matching, validate_matching, write_graph,
)


class MatchingTests(unittest.TestCase):
    def solve(self, algorithm, vertices, edges):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.txt"
            write_graph(path, vertices, edges)
            result = run_matching(algorithm, path)
        validate_matching(result, edges)
        return result["weight"]

    def test_weighted_path(self):
        edges = [(0, 1, 4), (1, 2, 7), (2, 3, 4)]
        self.assertEqual(self.solve("greedy", 4, edges), 7)
        self.assertEqual(self.solve("path-growing", 4, edges), 8)

    def test_empty_graph_and_isolated_vertices(self):
        for algorithm in ALGORITHMS:
            self.assertEqual(self.solve(algorithm, 0, []), 0)
            self.assertEqual(self.solve(algorithm, 5, []), 0)

    def test_large_weight_sum(self):
        edges = [(0, 1, 2_000_000_000), (2, 3, 2_000_000_000)]
        for algorithm in ALGORITHMS:
            self.assertEqual(self.solve(algorithm, 4, edges), 4_000_000_000)

    def test_small_random_graphs_against_exact_solver(self):
        pairs = list(itertools.combinations(range(8), 2))
        for seed in range(20):
            rng = random.Random(seed)
            edges = [(u, v, rng.randint(1, 20)) for u, v in rng.sample(pairs, 12)]
            optimum = exact_weight(8, edges)
            for algorithm in ALGORITHMS:
                with self.subTest(seed=seed, algorithm=algorithm):
                    weight = self.solve(algorithm, 8, edges)
                    self.assertLessEqual(weight, optimum)
                    self.assertGreaterEqual(2 * weight, optimum)

    def test_rejects_self_loop(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.txt"
            write_graph(path, 2, [(0, 0, 1)])
            result = subprocess.run(
                [str(BINARY), "greedy", str(path)], capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("invalid edge", result.stderr)


if __name__ == "__main__":
    unittest.main()
