---
doc_id: exp-algorithmic-paradigms
domain: Algorithmic Paradigms
title: Dynamic Programming, Knapsack, Greedy, Backtracking and Divide and Conquer
source_type: expanded
tags: dynamic programming, dp, memoization, tabulation, knapsack, lcs, lis, coin change, bitmask dp, greedy, backtracking, divide and conquer, state space search
---

# Dynamic Programming, Knapsack, Greedy, Backtracking and Divide and Conquer

## Dynamic Programming (DP)
**Definition:** An optimization paradigm that solves complex problems by decomposing them into **overlapping subproblems** with **optimal substructure**, storing each subproblem's result so it is computed only once.

**Approaches:**
- **Memoization (Top-Down):** Recursive solution caching results in a table/dictionary. Easy to write; computes only reachable states.
- **Tabulation (Bottom-Up):** Iterative filling of a DP table from base cases to the target state. Avoids recursion overhead and enables space optimization.

**Example (Fibonacci):** Naive recursion is $O(2^n)$. With DP, `dp[i] = dp[i-1] + dp[i-2]` runs in $O(n)$ time and $O(1)$ space (rolling two variables).

**Common Mistakes:** Applying DP when optimal substructure does not hold, or missing base cases and state transition boundaries.

## 0/1 Knapsack and Classic DP Patterns
**Definition:** Given $n$ items with weights $w_i$, values $v_i$, and capacity $W$, maximize total value without splitting items or exceeding $W$.

**Transition:** `dp[i][c] = max(dp[i-1][c], v_i + dp[i-1][c - w_i])` if $w_i \le c$, else `dp[i-1][c]`.

**Complexity:** Time $O(n \cdot W)$, Space $O(n \cdot W)$ (reducible to $O(W)$ iterating capacity backward).

**Classic Patterns:** Longest Common Subsequence (LCS, $O(mn)$), Longest Increasing Subsequence (LIS, $O(n \log n)$ with patience sorting), Coin Change, Edit Distance.

## Bitmask DP and State-Space Search
**Definition:** Encodes subsets of up to ~20 items as integer bitmasks (`1 << i`), enabling DP over subsets (e.g., Traveling Salesman Problem in $O(n^2 2^n)$ time and $O(n 2^n)$ space).

## Greedy Algorithms
**Definition:** Builds a solution step-by-step by making the locally optimal choice at each step, hoping it leads to a globally optimal solution. Requires both the **greedy-choice property** and optimal substructure.

**Examples:** Activity Selection, Huffman Coding, Fractional Knapsack, Prim's/Kruskal's MST, Dijkstra's Algorithm.

**Common Mistakes:** Applying greedy to 0/1 Knapsack or arbitrary coin denominations where greedy is suboptimal.

## Backtracking
**Definition:** Systematic depth-first search through a state-space tree that builds candidates incrementally and prunes branches as soon as a constraint is violated.

**Applications:** N-Queens, Sudoku solver, Subset Sum, Permutations/Combinations, Hamiltonian Cycle.

## Divide and Conquer
**Definition:** Splits a problem into independent non-overlapping subproblems, solves them recursively, and merges their results (e.g., Merge Sort, Quick Sort, Binary Search, Strassen's Matrix Multiplication).
