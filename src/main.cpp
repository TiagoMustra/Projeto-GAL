// Starter code generated with Codex. See docs/report-outline.md for attribution.
#include "matching.hpp"

#include <chrono>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {

gal::Graph read_graph(const char* path) {
    std::ifstream input(path);
    if (!input) {
        throw std::runtime_error(std::string("cannot open ") + path);
    }

    int vertices = 0;
    int edge_count = 0;
    if (!(input >> vertices >> edge_count) || vertices < 0 || edge_count < 0) {
        throw std::runtime_error("expected a header with non-negative vertex and edge counts");
    }

    gal::Graph graph{vertices, {}};
    for (int i = 0; i < edge_count; ++i) {
        gal::Edge edge{};
        if (!(input >> edge.u >> edge.v >> edge.weight) ||
            edge.u < 0 || edge.u >= vertices || edge.v < 0 || edge.v >= vertices ||
            edge.u == edge.v || edge.weight <= 0) {
            throw std::runtime_error("invalid edge at position " + std::to_string(i + 1));
        }
        graph.edges.push_back(edge);
    }
    input >> std::ws;
    if (!input.eof()) {
        throw std::runtime_error("unexpected data after the last edge");
    }
    return graph;
}

} // namespace

int main(int argc, char* argv[]) {
    if (argc != 3) {
        std::cerr << "Usage: " << argv[0] << " {greedy|path-growing} GRAPH_FILE\n";
        return 2;
    }

    const std::string algorithm = argv[1];
    if (algorithm != "greedy" && algorithm != "path-growing") {
        std::cerr << "Unknown algorithm: " << algorithm << '\n';
        return 2;
    }

    try {
        const auto graph = read_graph(argv[2]);
        const auto start = std::chrono::steady_clock::now();
        const auto result = algorithm == "greedy" ? gal::greedy(graph) : gal::path_growing(graph);
        const auto elapsed = std::chrono::duration_cast<std::chrono::nanoseconds>(
            std::chrono::steady_clock::now() - start);

        std::cout << "{\"weight\":" << result.weight << ",\"elapsed_ns\":" << elapsed.count()
                  << ",\"edge_ids\":[";
        for (std::size_t i = 0; i < result.edge_ids.size(); ++i) {
            if (i != 0) {
                std::cout << ',';
            }
            std::cout << result.edge_ids[i];
        }
        std::cout << "]}\n";
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
