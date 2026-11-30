# GALe Topic 10 · General Weighted Matching

This project compares two approximation algorithms for maximum-weight matching in an undirected graph with positive integer edge weights. Every vertex can belong to at most one selected edge. The objective is to maximise the sum of the selected weights. The graph may contain odd cycles.

| Algorithm | Running time | Worst-case guarantee |
|---|---:|---:|
| Greedy by descending edge weight | O(n + m log m) | At least half the optimal weight |
| Path Growing by Drake and Hougardy | O(n + m) | At least half the optimal weight |

Here, `n` is the number of vertices and `m` the number of edges. See [the original paper](https://www.or.uni-bonn.de/~hougardy/paper/maxmatch.pdf) for pseudocode and guarantees.

## Build and run

Use a C++17 compiler and Make. Python 3 is required for the tests and experiments.

```sh
make
./build/matching greedy examples/weighted-path.txt
./build/matching path-growing examples/weighted-path.txt
make test
make benchmark
```

In the example, Greedy returns weight 7 and Path Growing returns weight 8. The program writes JSON containing the total weight, runtime in nanoseconds, and zero-based indices of the selected edges in input order.

The graph file starts with `n m`, followed by `m` lines of `u v weight`. Vertices are indexed from 0 to `n - 1`. Edge weights are positive 32-bit integers. Self-loops are rejected. The experiments use simple graphs, and the executable can also read parallel edges.

## Experiments

`make benchmark` generates 40 graphs from four sizes, two target densities, and five seeds per combination. For each graph it runs both algorithms five times, checks that their outputs are valid matchings, and writes the median runtime and total weight to `results/benchmark.csv`. The timer includes sorting or building the adjacency lists, and covers the algorithm call only. Graphs of up to 20 vertices include an exact reference computed independently in Python.

The script accepts size, density, repetition, and seed options. Use `python3 scripts/benchmark.py --help` for details.

See the [report and presentation outline](docs/report-outline.md) for what to document and which comparisons to make.
