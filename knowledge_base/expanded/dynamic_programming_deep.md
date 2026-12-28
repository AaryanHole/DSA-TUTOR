---
doc_id: exp-dynamic-programming
domain: Algorithmic Paradigms
title: Dynamic Programming — Overlapping Subproblems, Memoization and Tabulation
source_type: expanded
tags: dynamic programming, dp, overlapping subproblems, optimal substructure, fibonacci, memoization, top-down, tabulation, bottom-up, divide and conquer vs dp
---

# Dynamic Programming — Overlapping Subproblems, Memoization and Tabulation

## Dynamic Programming Fundamentals & Fibonacci
**Definition:** Dynamic Programming (DP) solves problems by combining solutions to **overlapping subproblems** that exhibit **optimal substructure**, storing each subproblem's answer once to avoid exponential recomputation.

**When to Use DP:**
1. **Optimal Substructure:** An optimal solution to a problem can be constructed from optimal solutions to its subproblems.
2. **Overlapping Subproblems:** A naive recursive solution solves the **same** subproblem multiple times.

**Introductory Example — Fibonacci ($F(n) = F(n-1) + F(n-2)$, $F(0)=0, F(1)=1$):**
- **Recursive Baseline:**
  ```
  fib_rec(n):
      if n <= 1: return n
      return fib_rec(n - 1) + fib_rec(n - 2)
  ```
  For `fib_rec(5)`: `fib(3)` is computed **2 times**, `fib(2)` **3 times**, `fib(1)` **5 times**.
  Time: $O(2^n)$, Space: $O(n)$ call stack.

```mermaid
flowchart TD
    F5["F(5)"] --> F4["F(4)"]
    F5 --> F3a["F(3)"]
    F4 --> F3b["F(3) [repeated]"]
    F4 --> F2a["F(2)"]
    F3a --> F2b["F(2) [repeated]"]
    F3a --> F1a["F(1)"]
```

- **State Definition:** `dp[i]` = the $i$-th Fibonacci number.
- **Recurrence Relation:** `dp[i] = dp[i - 1] + dp[i - 2]` for $i \ge 2$.
- **Base Cases:** `dp[0] = 0`, `dp[1] = 1`.

## Top-Down DP (Memoization)
**Definition:** Keeps the natural recursive structure but caches each computed state in a table/dictionary so every state is evaluated at most once.

**Implementation:**
```python
def fib_memo(n: int, memo: dict | None = None) -> int:
    if memo is None:
        memo = {}
    if n <= 1:
        return n
    if n in memo:
        return memo[n]
    memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]
```

**Worked Trace (`n = 5`):** `fib_memo(5)` calls `(4)` → `(3)` → `(2)` → `(1)=1, (0)=0`, stores `memo[2]=1`, `memo[3]=2`, `memo[4]=3`, then `fib_memo(3)` returns cached `2` in $O(1)$, yielding `memo[5]=5`.

**Complexity:** Time $O(n)$, Space $O(n)$ (cache + recursion stack).

## Bottom-Up DP (Tabulation)
**Definition:** Iteratively solves subproblems from base cases upward, filling a DP table in topological dependency order with no recursion.

**Implementation:**
```python
def fib_tab(n: int) -> int:
    if n <= 1:
        return n
    dp = [0] * (n + 1)
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]
```

**Space-Optimized Tabulation ($O(1)$ space):** Track only `prev2 = 0, prev1 = 1` and roll forward.

**Complexity:** Time $O(n)$, Space $O(n)$ (or $O(1)$ with rolling variables).

## Memoization vs. Tabulation
| Aspect | Top-Down (Memoization) | Bottom-Up (Tabulation) |
|---|---|---|
| Direction | Original problem → base cases | Base cases → original problem |
| Mechanism | Recursion + cache | Loops + table |
| States computed | Only reachable states | Usually all states up to $n$ |
| Stack overflow risk | Yes (deep recursion) | No |
| Space optimization | Harder | Straightforward (rolling arrays) |
| Ease of writing | Often more intuitive from recurrence | Requires finding iteration order |

## Divide and Conquer vs. Dynamic Programming
| Aspect | Divide and Conquer | Dynamic Programming |
|---|---|---|
| Subproblems | **Independent** (non-overlapping) | **Overlapping** (shared) |
| Caching / Table | Not needed | Essential (memo or DP table) |
| Goal | Any problem (sort, search, multiply) | Primarily optimization / counting |
| Typical Examples | Merge Sort, Quick Sort, Binary Search | Fibonacci, 0/1 Knapsack, LCS, Edit Distance |

For 0/1 Knapsack, LCS, LIS, and Bitmask DP, see `exp-algorithmic-paradigms`.
