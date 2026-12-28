---
doc_id: exp-advanced-graphs
domain: Graphs
title: Shortest Paths, MST, Topological Sort, DSU, SCC, Bridges and Network Flow
source_type: expanded
tags: dijkstra, bellman-ford, floyd-warshall, prim, kruskal, mst, minimum spanning tree, topological sort, kahn, dsu, union-find, scc, kosaraju, tarjan, bridges, articulation points, network flow, ford-fulkerson
---

# Shortest Paths, MST, Topological Sort, DSU, SCC, Bridges and Network Flow

## Topological Sorting
**Definition:** A linear ordering of vertices in a Directed Acyclic Graph (DAG) such that for every directed edge $u \to v$, $u$ appears before $v$.

**Algorithms:** **Kahn's Algorithm (BFS)** repeatedly pops vertices with in-degree 0 and decrements neighbors' in-degrees; if fewer than $V$ vertices are output, a cycle exists. **DFS Post-order** pushes a vertex onto a stack after exploring all outgoing edges.

**Complexity:** Time $O(V + E)$, Space $O(V)$.

## Dijkstra's Algorithm
**Definition:** Greedy single-source shortest path algorithm for graphs with **non-negative** edge weights.

**Working Principle:** Maintain `dist[]` initialized to $\infty$ (`dist[src] = 0`) and a min-priority queue `(dist, vertex)`. Pop the minimum-distance vertex $u$, skip stale entries, and relax each outgoing edge $(u, v, w)$ if `dist[u] + w < dist[v]`.

**Pseudocode:**
```
dist[src] = 0, push (0, src) into min_heap
while min_heap not empty:
    (d, u) = pop_min()
    if d > dist[u]: continue
    for (v, w) in adj[u]:
        if dist[u] + w < dist[v]:
            dist[v] = dist[u] + w
            push (dist[v], v)
```

**Complexity:** Time $O((V + E) \log V)$ with binary heap, Space $O(V + E)$.

**Common Mistakes:** Using Dijkstra with negative edge weights produces incorrect distances because settled vertices may later be improved.

## Bellman-Ford Algorithm
**Definition:** Single-source shortest path algorithm that supports **negative edge weights** and detects reachable negative-weight cycles by relaxing all $E$ edges $V - 1$ times. An extra pass that still relaxes an edge confirms a negative cycle.

**Complexity:** Time $O(V \cdot E)$, Space $O(V)$.

## Floyd-Warshall Algorithm
**Definition:** Dynamic programming algorithm for **all-pairs shortest paths** using `dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])` over intermediate vertices $k$.

**Complexity:** Time $O(V^3)$, Space $O(V^2)$.

## Minimum Spanning Trees: Prim's vs Kruskal's
**Definition:** A spanning tree of a connected, undirected, weighted graph with minimum total edge weight ($V - 1$ edges, no cycles).

- **Prim's Algorithm:** Grows one tree from a starting vertex using a min-heap of crossing edges. Time $O((V + E) \log V)$. Preferred for **dense graphs**.
- **Kruskal's Algorithm:** Sorts all edges by weight and adds each edge if its endpoints are in different components (checked with DSU). Time $O(E \log E)$. Preferred for **sparse graphs**.

## Disjoint Set Union (DSU / Union-Find)
**Definition:** Tracks partitioned disjoint sets with near-constant-time `find(x)` and `union(x, y)` operations.

**Optimizations:** **Path compression** (flatten parent pointers during `find`) + **Union by rank/size** (attach smaller tree under larger tree).

**Complexity:** $O(\alpha(n))$ amortized per operation (inverse Ackermann function, effectively constant). Space $O(n)$.

## Strongly Connected Components (SCC)
**Definition:** Maximal subgraphs of a directed graph where every vertex is reachable from every other vertex in the subgraph. Found in $O(V + E)$ using **Kosaraju's algorithm** (two DFS passes on $G$ and $G^T$) or **Tarjan's algorithm** (single DFS with discovery and low-link arrays).

## Bridges and Articulation Points
**Definition:** A **bridge** is an edge whose removal increases the number of connected components; an **articulation point** is a vertex whose removal does the same. Computed in $O(V + E)$ with Tarjan-style `tin[]` and `low[]` arrays.

## Network Flow Fundamentals
**Definition:** Given a directed graph with edge capacities, source $s$, and sink $t$, find the maximum flow from $s$ to $t$ respecting capacity and flow-conservation constraints. **Ford-Fulkerson** augments paths in the residual graph; **Edmonds-Karp** chooses shortest augmenting paths via BFS in $O(V E^2)$. By the **Max-Flow Min-Cut Theorem**, maximum flow equals the minimum capacity of an $s$-$t$ cut.
