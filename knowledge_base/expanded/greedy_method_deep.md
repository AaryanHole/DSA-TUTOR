---
doc_id: exp-greedy-method
domain: Algorithmic Paradigms
title: Greedy Method — Fundamentals and Classic Problems
source_type: expanded
tags: greedy, greedy method, greedy-choice property, optimal substructure, fractional knapsack, assign cookies, assign holes to mice, job sequencing, deadlines, policemen catch thieves, dijkstra, prim, kruskal, mst
---

# Greedy Method — Fundamentals and Classic Problems

## Greedy Method Fundamentals
**Definition:** A greedy algorithm constructs a solution incrementally by selecting the choice that looks locally best at each step, without reconsidering past choices.

**Intuition:** Commit early to the best immediate option (e.g., highest value-to-weight ratio, earliest deadline, smallest edge) and hope those choices compose into a globally optimal solution.

**General Structure:**
```
greedy(candidates):
    sort or organize candidates by greedy criterion
    solution = empty
    for each candidate in order:
        if adding candidate is feasible:
            add candidate to solution
    return solution
```

**Two Required Properties for Optimality:**
1. **Greedy-Choice Property:** A globally optimal solution can be reached by making a locally optimal choice first.
2. **Optimal Substructure:** An optimal solution to the problem contains optimal solutions to its remaining subproblems.

**When Greedy Fails:** Greedy fails when a locally attractive choice blocks a better global combination—for example, **0/1 Knapsack** (items cannot be split) or arbitrary coin denominations (coins `{1, 3, 4}`, target `6`: greedy picks `4+1+1 = 3` coins, optimal is `3+3 = 2` coins).

## Fractional Knapsack
**Problem Statement:** Given $n$ items with weights $w_i$, values $v_i$, and knapsack capacity $W$, maximize total value when **fractions** of items are allowed.

**Greedy Choice:** Take items in decreasing order of value-to-weight ratio $v_i / w_i$.

**Worked Example:** Capacity $W = 50$. Items: A `(w=10, v=60, r=6)`, B `(w=20, v=100, r=5)`, C `(w=30, v=120, r=4)`.
1. Take all of A (`w=10`, remaining `40`, value `60`).
2. Take all of B (`w=20`, remaining `20`, value `160`).
3. Take `20/30` of C (value `+80`). Total optimal value = **240**.

**Pseudocode:**
```
fractional_knapsack(items, W):
    sort items by (v / w) descending
    total = 0.0
    for item in items:
        if W == 0: break
        take = min(item.w, W)
        total += take * (item.v / item.w)
        W -= take
    return total
```

**Correctness Intuition (Exchange Argument):** Replacing any unit of lower-ratio weight in an optimal solution with a unit of higher-ratio weight can only increase or preserve total value.

**Why Fractional Works While 0/1 Fails:** In 0/1 Knapsack, items cannot be split, so picking a high-ratio item may leave unusable wasted capacity. For example, $W = 50$, items `(10,60,r=6)`, `(20,100,r=5)`, `(30,120,r=4)`: greedy picks A+B = `160` (`w=30`, `20` wasted), whereas optimal 0/1 solution is B+C = `220` (`w=50`).

**Complexity:** Time $O(n \log n)$ (sorting), Space $O(1)$ extra (or $O(n)$).

## Assign Maximum Cookies
**Problem Statement:** Given children with greed factors `g[i]` and cookies with sizes `s[j]`, assign at most one cookie per child such that `s[j] >= g[i]`. Maximize the number of content children.

**Greedy Choice:** Sort both arrays ascending; satisfy the **least greedy** remaining child with the **smallest** cookie that fits.

**Worked Example:** `g = [1, 2, 3]`, `s = [1, 1]`. Sorted. `s[0]=1 >= g[0]=1` (match child 0). `s[1]=1 < g[1]=2` (skip cookie 1). Total content children = **1**.

**Pseudocode:**
```
assign_cookies(g, s):
    sort(g); sort(s)
    i = 0, j = 0
    while i < len(g) and j < len(s):
        if s[j] >= g[i]: i += 1
        j += 1
    return i
```

**Correctness Intuition:** Giving a larger cookie than necessary to a less greedy child wastes size that could satisfy a greedier child later.

**Complexity:** Time $O(n \log n + m \log m)$, Space $O(1)$ auxiliary.

## Assign Holes to Mice
**Problem Statement:** Given $n$ mice positions and $n$ hole positions on a 1D line, assign each mouse to a distinct hole (all mice move at speed 1) to minimize the **maximum** time any mouse takes to reach its hole.

**Assumptions:** Same number of mice and holes; 1D straight-line movement; each hole holds exactly one mouse; unit speed.

**Greedy Choice:** Sort mice and holes ascending and match `mice[i]` with `holes[i]`.

**Worked Example:** `mice = [4, -4, 2]`, `holes = [4, 0, 5]`. Sorted: `mice = [-4, 2, 4]`, `holes = [0, 4, 5]`. Distances: `|-4-0|=4`, `|2-4|=2`, `|4-5|=1`. Minimum maximum time = **4**.

**Pseudocode:**
```
assign_holes_to_mice(mice, holes):
    sort(mice); sort(holes)
    return max(abs(mice[i] - holes[i]) for i in range(len(mice)))
```

**Correctness Intuition:** Crossing assignments (`mice[a] -> holes[b]`, `mice[b] -> holes[a]` where `mice[a] <= mice[b]` and `holes[a] <= holes[b]`) never improve the maximum distance compared to uncrossed matching (exchange argument).

**Complexity:** Time $O(n \log n)$, Space $O(1)$ auxiliary.

## Job Sequencing with Deadlines
**Problem Statement:** Given $n$ jobs, each taking **1 unit of time**, with a deadline `d[i]` and profit `p[i]`, schedule a subset of jobs to maximize total profit (only one job per time slot).

**Greedy Choice:** Sort jobs by profit **descending**, and assign each job to the **latest available** slot `t <= d[i]` (leaving earlier slots open for tighter-deadline jobs).

**Worked Example:** Jobs: `(J1, d=2, p=100)`, `(J2, d=1, p=19)`, `(J3, d=2, p=27)`, `(J4, d=1, p=25)`, `(J5, d=3, p=15)`.
Sorted by profit: `J1(100,d=2), J3(27,d=2), J4(25,d=1), J2(19,d=1), J5(15,d=3)`.
- `J1` -> slot 2 (profit `100`).
- `J3` -> slot 1 (profit `127`).
- `J4`, `J2` -> no free slot $\le 1$ (skip).
- `J5` -> slot 3 (profit `142`).
Result: `[J3, J1, J5]`, total profit = **142**.

**Pseudocode:**
```
job_sequencing(jobs):
    sort jobs by profit descending
    max_d = max(job.deadline for job in jobs)
    slot = array[1..max_d] initialized to EMPTY
    total_profit = 0
    for job in jobs:
        for t from job.deadline down to 1:
            if slot[t] == EMPTY:
                slot[t] = job.id
                total_profit += job.profit
                break
    return total_profit, slot
```

**Complexity:** Time $O(n^2)$ naive slot scan (or $O(n \log n)$ using Disjoint Set Union to jump to the latest free slot). Space $O(\max d)$.

**Edge Cases:** Zero/negative profits (ignore), deadlines larger than $n$ (cap at $n$).

## Policemen Catch Thieves
**Problem Statement:** Given an array of `'P'` (policeman) and `'T'` (thief) and an integer $k$, each policeman can catch **at most one** thief located within distance $k$ (`|pos_p - pos_t| <= k`). Maximize the number of thieves caught.

**Assumptions:** 1D array; each policeman catches at most 1 thief; each thief can be caught by at most 1 policeman.

**Greedy Choice:** Record sorted index lists `police[]` and `thieves[]`. Match the earliest unmatched policeman and earliest unmatched thief whenever `|police[i] - thieves[j]| <= k`; otherwise advance whichever index is further left (it can never match any future partner).

**Worked Example:** `arr = ['P','T','T','P','T']`, $k = 1$. `police = [0, 3]`, `thieves = [1, 2, 4]`.
- `|0-1|=1 <= 1`: match `(0, 1)` (count=1).
- `|3-2|=1 <= 1`: match `(3, 2)` (count=2).
Maximum thieves caught = **2**.

**Pseudocode:**
```
catch_thieves(arr, k):
    police = [i for i, c in enumerate(arr) if c == 'P']
    thieves = [i for i, c in enumerate(arr) if c == 'T']
    i = j = caught = 0
    while i < len(police) and j < len(thieves):
        if abs(police[i] - thieves[j]) <= k:
            caught += 1; i += 1; j += 1
        elif police[i] < thieves[j]:
            i += 1
        else:
            j += 1
    return caught
```

**Complexity:** Time $O(n)$, Space $O(n)$ (index lists).

## Key Distinctions: Shortest Path vs. MST & Prim vs. Kruskal
Full algorithm descriptions, pseudocode, and complexities for **Dijkstra**, **Prim's**, and **Kruskal's** live in `exp-advanced-graphs` (not duplicated here). Key distinctions:
- **Dijkstra's Non-Negative Weight Requirement:** Dijkstra greedily finalizes the closest unsettled vertex assuming future paths through unsettled vertices cannot decrease its distance. Negative edge weights break that invariant (use Bellman-Ford instead).
- **Shortest Path (Dijkstra) vs. Minimum Spanning Tree (Prim/Kruskal):**
  - **Objective:** Shortest path minimizes distance from a single source to *every individual vertex*; MST minimizes the *sum of all $V-1$ edge weights* connecting the graph.
  - **Graph Type:** Dijkstra works on directed or undirected graphs (non-negative weights); MST is defined for connected, undirected, weighted graphs.
  - **Greedy Key:** Dijkstra orders priority queue by `dist[u] + w` (cumulative distance from source); Prim orders by edge weight `w` alone (distance to current tree).
- **Prim's vs. Kruskal's:** Prim grows one tree vertex-by-vertex (`O((V+E) log V)`, better for **dense** graphs); Kruskal sorts all edges and merges components via DSU (`O(E log E)`, better for **sparse** graphs).
