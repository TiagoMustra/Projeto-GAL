CXXFLAGS ?= -O2 -Wall -Wextra -Wpedantic
CXXFLAGS += -std=c++17

.PHONY: all test benchmark clean
all: build/matching

build/matching: src/main.cpp src/matching.cpp src/matching.hpp
	mkdir -p build
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) src/main.cpp src/matching.cpp $(LDFLAGS) $(LDLIBS) -o $@

test: build/matching
	python3 -m unittest discover -s tests

benchmark: build/matching
	python3 scripts/benchmark.py

clean:
	rm -rf build
