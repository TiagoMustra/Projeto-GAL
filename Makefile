CXXFLAGS ?= -O2 -Wall -Wextra -Wpedantic
CXXFLAGS += -std=c++17

.PHONY: all test benchmark experiments report clean
all: build/matching

build/matching: src/main.cpp src/matching.cpp src/matching.hpp
	mkdir -p build
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) src/main.cpp src/matching.cpp $(LDFLAGS) $(LDLIBS) -o $@

test: build/matching
	python3 -m unittest discover -s tests

benchmark: build/matching
	python3 scripts/benchmark.py

experiments: build/matching
	python3 scripts/run_experiments.py

report:
	python3 scripts/build_report.py

clean:
	rm -rf build
