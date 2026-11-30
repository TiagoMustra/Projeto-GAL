// Starter code generated with Codex. See docs/report-outline.md for attribution.
#ifndef GAL_MATCHING_HPP
#define GAL_MATCHING_HPP

#include <cstddef>
#include <cstdint>
#include <vector>

namespace gal {

struct Edge {
    int u;
    int v;
    int weight;
};

struct Graph {
    int vertex_count;
    std::vector<Edge> edges;
};

struct Matching {
    std::int64_t weight = 0;
    std::vector<std::size_t> edge_ids;
};

Matching greedy(const Graph& graph);
Matching path_growing(const Graph& graph);

} // namespace gal

#endif
