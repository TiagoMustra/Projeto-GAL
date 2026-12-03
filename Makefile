# Authors: João Cruz (xcruzjo00) and Tiago Santos (xsantot00)
CXXFLAGS ?= -O2 -Wall -Wextra -Wpedantic
CXXFLAGS += -std=c++17
DATA ?= experiments/data/experiments.json

.PHONY: all test benchmark experiments figures clean
all: build/matching

build/matching: src/main.cpp src/matching.cpp src/matching.hpp
	mkdir -p build
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) src/main.cpp src/matching.cpp $(LDFLAGS) $(LDLIBS) -o $@

test: build/matching
	python3 -m unittest discover -s tests

benchmark: build/matching
	python3 scripts/benchmark.py

experiments: build/matching
	python3 scripts/run_experiments.py --output experiments/data/rerun.json

figures:
	python3 scripts/plot_results.py --data $(DATA)

clean:
	rm -rf build
