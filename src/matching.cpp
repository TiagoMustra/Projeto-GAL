// Starter code generated with Codex. See docs/report-outline.md for attribution.
#include "matching.hpp"

#include <algorithm>
#include <numeric>
#include <utility>

namespace gal {

Matching greedy(const Graph& graph) {
    std::vector<std::size_t> order(graph.edges.size());
    std::iota(order.begin(), order.end(), std::size_t{0});
    std::sort(order.begin(), order.end(), [&graph](std::size_t a, std::size_t b) {
        if (graph.edges[a].weight != graph.edges[b].weight) {
            return graph.edges[a].weight > graph.edges[b].weight;
        }
        return a < b;
    });

    Matching result;
    std::vector<bool> used(graph.vertex_count, false);
    for (const auto id : order) {
        const auto& edge = graph.edges[id];
        if (used[edge.u] || used[edge.v]) {
            continue;
        }
        used[edge.u] = true;
        used[edge.v] = true;
        result.weight += edge.weight;
        result.edge_ids.push_back(id);
    }
    return result;
}

Matching path_growing(const Graph& graph) {
    std::vector<std::vector<std::size_t>> adjacency(graph.vertex_count);
    for (std::size_t id = 0; id < graph.edges.size(); ++id) {
        const auto& edge = graph.edges[id];
        adjacency[edge.u].push_back(id);
        adjacency[edge.v].push_back(id);
    }

    std::vector<bool> removed(graph.vertex_count, false);
    Matching candidates[2];
    for (int start = 0; start < graph.vertex_count; ++start) {
        int current = start;
        int candidate = 0;
        while (!removed[current]) {
            // Removing the current vertex prevents a later path from reusing it.
            removed[current] = true;
            auto best = graph.edges.size();
            int next = current;
            for (const auto id : adjacency[current]) {
                const auto& edge = graph.edges[id];
                const int neighbour = edge.u == current ? edge.v : edge.u;
                if (!removed[neighbour] &&
                    (best == graph.edges.size() || edge.weight > graph.edges[best].weight)) {
                    best = id;
                    next = neighbour;
                }
            }
            if (best == graph.edges.size()) {
                break;
            }

            candidates[candidate].weight += graph.edges[best].weight;
            candidates[candidate].edge_ids.push_back(best);
            candidate = 1 - candidate;
            current = next;
        }
    }

    const int heavier = candidates[1].weight > candidates[0].weight ? 1 : 0;
    return std::move(candidates[heavier]);
}

} // namespace gal
