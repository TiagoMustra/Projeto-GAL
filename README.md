# GALe Topic 10 - Weighted Matching

João Cruz (xcruzjo00) and Tiago Santos (xsantot00).

We compare Greedy and Path Growing for maximum-weight matching in undirected
graphs with positive weights. Both guarantee at least half the optimal weight.

## Files

- `src/matching.hpp`: graph, edge and matching types.
- `src/matching.cpp`: the two algorithms.
- `src/main.cpp`: graph input, algorithm selection, timing and JSON output.
- `scripts/run_experiments.py`: generate the 310 inputs, run and validate the
  C++ results, compute small exact references and save measurements.
- `scripts/plot_results.py`: read measurements and draw four plots.
- `experiments/data/experiments.json`: original measurements used in the report.
- `docs/xcruzjo00.pdf`: report.
- `Makefile`: commands below.

## 1. Compile

A C++17 compiler and Make are required. Extract the ZIP and run commands from
the extracted `Projeto-GAL` folder. All project paths are relative to that folder.

```sh
make
```

This creates the executable `build/matching`.
On Merlin, we built the project with `make CXX=g++` and ran all 310 experiments with `make experiments`.

## 2. Repeat the experiments

Python 3 is required, with no extra packages.

```sh
make experiments
```

This generates 310 inputs using fixed seeds, runs both algorithms and saves
new measurements in `experiments/data/rerun.json`. Each algorithm has one
warm-up and seven timed runs per input. Input graph files are temporary and
are removed when the script finishes. Times depend on the machine and load.
The original `experiments.json` contains the measurements used in the report,
including seven timings and the matching weight for each algorithm and input.
Its protocol and environment fields record how and where they were measured.
`rerun.json` contains a new run; it is not included in the submission.
The original `experiments.json` is preserved. The output name is set by the
Makefile, not chosen according to whether another file exists. Running this
command again replaces `rerun.json`.

The Python script calls `build/matching` automatically for each input. The
C++ program prints its result; Python collects these results and writes the
JSON file.

## 3. Draw plots

Install ReportLab once:

```sh
python3 -m pip install "reportlab>=4,<5"
```

Draw plots from the original measurements:

```sh
make figures
```

Or use the new measurements from step 2:

```sh
make figures DATA=experiments/data/rerun.json
```

Both commands write four PDF plots in `experiments/figures/`,
replacing existing plots. They do not change JSON data or the report.
The plots are runtime-density, runtime-sparse, quality-distributions and
quality-families. No summary JSON file is needed.

## Development tools (repository only)

`tests/` contains the final checks. `make test` runs them after compilation.
`scripts/benchmark.py` runs an optional, smaller 40-input experiment.
`make benchmark` saves its results to `results/benchmark.csv`; these are
separate from the 310-input study in the report. The optional benchmark and
tests import support functions from
`run_experiments.py`. Importing it does not start the experiments.
These development tools are omitted from the submission ZIP.

`make clean` removes `build/` only. Python may create `__pycache__/` folders;
these are automatic caches and are not submitted.
