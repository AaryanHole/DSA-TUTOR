---
doc_id: exp-advanced-trees
domain: Trees
title: Red-Black Trees, Tries, Segment Trees, Fenwick Trees, B-Trees and LCA
source_type: expanded
tags: red-black tree, rbt, avl vs red-black, trie, prefix tree, segment tree, fenwick tree, binary indexed tree, bit, b-tree, lca, lowest common ancestor
---

# Red-Black Trees, Tries, Segment Trees, Fenwick Trees, B-Trees and LCA

## Red-Black Trees (RBT)
**Definition:** A self-balancing binary search tree where every node is colored red or black and obeys invariants guaranteeing height $h \le 2\log_2(n + 1)$.

**Invariants:** (1) Every node is red or black. (2) Root is black. (3) All null leaves are black. (4) No two adjacent nodes are both red. (5) Every root-to-leaf path contains the same number of black nodes.

**AVL vs Red-Black Trees:**
- **Balance:** AVL is strictly balanced ($|BF| \le 1$, $h \le 1.44\log_2 n$); RBT is loosely balanced ($h \le 2\log_2 n$).
- **Rotations on insert/delete:** RBT performs at most 2 rotations on insert and 3 on delete; AVL can perform $O(\log n)$ rotations on deletion.
- **Best fit:** AVL for lookup-heavy workloads; RBT for frequent inserts/deletes (`std::map`, `std::set`, Java `TreeMap`, Linux CFS).

**Complexity:** Search, Insert, Delete: $O(\log n)$ worst-case; Space $O(n)$.

## Tries (Prefix Trees)
**Definition:** A multiway tree storing strings character-by-character along edges from the root, sharing common prefixes.

**Complexity:** Insert, Search, Prefix-match: $O(L)$ where $L$ is word length (independent of dictionary size $N$). Space $O(\text{alphabet} \times \text{total chars})$ (or compact with hash maps).

**Applications:** Autocomplete, spell checking, IP routing (longest prefix match).

## Segment Trees
**Definition:** A complete binary tree over an array $A[0..n-1]$ where each node stores an aggregate (sum, min, max, gcd) over a contiguous interval $[l..r]$.

**Working Principle:** Build recursively in $O(n)$. Point updates update the leaf and bubble up in $O(\log n)$. Range queries combine $O(\log n)$ disjoint node intervals. **Lazy propagation** defers range updates to achieve $O(\log n)$ range updates and range queries.

**Complexity:** Build $O(n)$, Query $O(\log n)$, Update $O(\log n)$, Space $O(4n)$.

## Fenwick Tree (Binary Indexed Tree / BIT)
**Definition:** A compact 1-indexed array structure using lowest-set-bit arithmetic (`i & -i`) to compute prefix sums and point updates in $O(\log n)$ time.

**Operations:** `update(i, delta)`: while `i <= n`: `bit[i] += delta; i += i & -i`. `query(i)`: while `i > 0`: `sum += bit[i]; i -= i & -i`.

**Complexity:** Build $O(n)$ (or $O(n \log n)$), Query/Update $O(\log n)$, Space $O(n)$ (smaller constant factor than Segment Tree, but requires invertible operations like sum/XOR for arbitrary ranges).

## B-Trees and B+ Trees
**Definition:** Multiway self-balancing search trees optimized for disk/SSD block I/O, keeping hundreds of keys per node to minimize tree height and disk seeks. B+ trees store all data records in linked leaf nodes for fast range scans.

**Complexity:** Search, Insert, Delete: $O(\log_m n)$ where $m$ is branching factor. Widely used in databases and filesystems.

## Lowest Common Ancestor (LCA)
**Definition:** The deepest node in a rooted tree that is an ancestor of both nodes $u$ and $v$.

**Binary Lifting Approach:** Precompute `up[v][j]` (the $2^j$-th ancestor of $v$). Lift the deeper node to equal depth, then lift both in decreasing powers of 2 until just below the LCA.

**Complexity:** Preprocessing $O(n \log n)$, Query $O(\log n)$, Space $O(n \log n)$.
