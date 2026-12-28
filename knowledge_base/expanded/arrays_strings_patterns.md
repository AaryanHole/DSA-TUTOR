---
doc_id: exp-arrays-patterns
domain: Arrays and Strings
title: Prefix Sums, Sliding Window, Two Pointers and Kadane's Algorithm
source_type: expanded
tags: prefix sum, sliding window, two pointers, kadane, maximum subarray, range sum, difference array
---

# Prefix Sums, Sliding Window, Two Pointers and Kadane's Algorithm

## Prefix Sums
**Definition:** A prefix sum array $P$ stores cumulative sums where $P[i] = \sum_{k=0}^{i-1} A[k]$ (with $P[0] = 0$).

**Working Principle:** Any contiguous subarray sum $A[l..r]$ is answered in $O(1)$ as $P[r+1] - P[l]$ after $O(n)$ preprocessing. Difference arrays invert this idea to support $O(1)$ range-add updates before rebuilding with a prefix sum.

**Complexity:** Build $O(n)$, range sum query $O(1)$, space $O(n)$.

## Sliding Window
**Definition:** A technique that maintains a contiguous subarray/substring $[l..r]$ as indices move forward, reusing the previous window's state instead of recomputing from scratch.

**Working Principle:** Expand $r$ to include a new element; shrink $l$ while the window violates the constraint (variable-size) or exceeds fixed size $k$. Each element enters and leaves the window at most once.

**Complexity:** $O(n)$ time, $O(1)$–$O(k)$ auxiliary space.

**Common Mistakes:** Applying sliding window to negative numbers when the monotonicity condition (expanding increases sum) breaks.

## Two Pointers
**Definition:** Two indices traverse a sequence together (opposite ends or same direction) to eliminate nested loops.

**Applications:** Pair sum in sorted array, container with most water, removing duplicates in-place, partitioning.

**Complexity:** $O(n)$ time, $O(1)$ space (after sorting if required).

## Kadane's Algorithm
**Definition:** A linear-time dynamic programming algorithm that finds the maximum sum of a contiguous subarray.

**Pseudocode:**
```
best_ending = arr[0]
max_sum = arr[0]
for i from 1 to n - 1:
    best_ending = max(arr[i], best_ending + arr[i])
    max_sum = max(max_sum, best_ending)
return max_sum
```

**Complexity:** Time $O(n)$, Space $O(1)$.

**Common Mistakes:** Initializing `max_sum = 0` fails when all elements in the array are negative.
