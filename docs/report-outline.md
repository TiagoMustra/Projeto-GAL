# Report and presentation outline

## 1. Problem

Define maximum-weight matching for undirected graphs with positive integer weights. Use the four-vertex example in the repository to explain how two valid matchings can have different total weights.

State the research question. How do the runtimes and total weights of Greedy and Path Growing vary with graph size and density?

## 2. Algorithms and implementation

- Include concise pseudocode for both algorithms. Cite Drake and Hougardy's paper.
- Explain the half-optimum guarantee for each algorithm and analyse time and auxiliary space in terms of vertices and edges.
- Describe the edge list, the adjacency lists, and the tie-breaking and path-start rules used in the implementation.

## 3. Experimental method

- Record the machine, operating system, compiler version, compilation flags, Python version, and benchmark command.
- Describe the graph sizes and densities, generation seeds, weight distribution, and number of independent graphs and repetitions.
- Explain what the timer covers and how timings were aggregated.
- Explain how the matching validation and exact reference for small graphs work.

## 4. Results and conclusions

- Plot runtime against vertex count for each target density, with a curve for each algorithm. Include the number of instances per data point and report how much runtime varies.
- Compare the total weights returned for the same graph. On small graphs, also compare each result with the exact optimum.
- Explain how the measurements agree with or differ from the theoretical expectations. State the limitations of the graph families tested and the size range with an exact reference.

## Submission

- Turn this outline into a 2–5 page English PDF named `<login>.pdf`. List the team members and cover how to build and run the code, including any Merlin-specific steps.
- Add the responsible team members' full names and university logins to the submission source headers. Credit copied or generated code as required by the assignment.
- Codex generated the starter implementation, benchmark, tests, and draft outline. In the final report, record which material the team used and how it checked that material.
- Package the code, documentation, and small input data within the 5 MB archive limit. Verify the archive deadline in StudIS.

## Eight-minute presentation

1. Problem and worked example.
2. The two algorithms, their guarantees, and the time complexities.
3. Experiment design and the main runtime and quality plots.
4. Conclusion and limitations.
