# GALe Topic 10 - Weighted Matching

João Cruz (xcruzjo00) and Tiago Santos (xsanto00).

We compare Greedy and Path Growing for maximum-weight matching in undirected
graphs with positive weights. Both guarantee at least half the optimal weight.

## Files

- `src/matching.hpp`: graph, edge and matching types.
- `src/matching.cpp`: the two algorithms.
- `src/main.cpp`: graph input, algorithm selection, timing and JSON output.
- `scripts/experiment_utils.py`: shared functions for calling the C++ program,
  checking matchings and computing the exact optimum on small graphs.
- `scripts/run_experiments.py`: generate the 310 inputs and record measurements.
- `scripts/plot_results.py`: read measurements and draw four plots.
- `experiments/data/experiments.json`: original measurements used in the report.
- `docs/xcruzjo00.pdf`: report.
- `Makefile`: commands below.

## 1. Compile

A C++17 compiler and Make are required. Run commands from the project folder.

```sh
make
```

This creates the executable `build/matching`.
On Merlin, use `make CXX=g++` if needed. Remote execution has not been confirmed.
On the Mac used for the measurements, compilation required SDK 26.5:

```sh
make CPPFLAGS="-isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk" \
     LDFLAGS="-isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk"
```

## 2. Run the example

Create a small input with path weights 4, 7, 4:

```sh
mkdir -p examples
cat > examples/weighted-path.txt <<'EOF'
4 3
0 1 4
1 2 7
2 3 4
EOF
```

Then run both algorithms:

```sh
./build/matching greedy examples/weighted-path.txt
./build/matching path-growing examples/weighted-path.txt
```

The weights are 7 and 8. Each command prints JSON to the terminal; it does not
create a result file. Input starts with `n m`, followed by `m` lines of
`u v weight`. Vertices and input edge IDs start at 0.

## 3. Repeat the experiments

Python 3 is required, with no extra packages.

```sh
make experiments
```

This generates 310 inputs using fixed seeds, runs both algorithms and saves
new measurements in `experiments/data/rerun.json`. Each algorithm has one
warm-up and seven timed runs per input. Input graph files are temporary and
are removed when the script finishes. Times depend on the machine and load.
The original `experiments.json` is preserved.

## 4. Draw plots

Install ReportLab once:

```sh
python3 -m pip install "reportlab>=4,<5"
```

Draw plots from the original measurements:

```sh
make figures
```

Or use the new measurements from step 3:

```sh
make figures DATA=experiments/data/rerun.json
```

Both commands write four plots as PDF and SVG in `experiments/figures/`,
replacing existing plots. They do not change JSON data or the report.
The plots are runtime-density, runtime-sparse, quality-distributions and
quality-families. No summary JSON file is needed.

## Development tools (repository only)

`tests/` contains the final checks. `make test` runs them after compilation.
`scripts/benchmark.py` runs an optional, smaller 40-input experiment.
`make benchmark` saves its results to `results/benchmark.csv`; these are
separate from the 310-input study in the report. Both experiment scripts
use `experiment_utils.py` rather than importing one another.
These development tools are omitted from the submission ZIP.

`make clean` removes `build/` only. Python may create `__pycache__/` folders;
these are automatic caches and are not submitted.
