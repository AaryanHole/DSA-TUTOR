---
doc_id: exp-string-matching
domain: Arrays and Strings
title: String Matching Algorithms (KMP, Rabin-Karp, Z-Algorithm)
source_type: expanded
tags: kmp, knuth morris pratt, lps array, rabin karp, rolling hash, z algorithm, pattern matching, string matching
---

# String Matching Algorithms (KMP, Rabin-Karp, Z-Algorithm)

## Knuth-Morris-Pratt (KMP) Algorithm
**Definition:** KMP searches for all occurrences of a pattern $P$ (length $m$) in a text $T$ (length $n$) in guaranteed linear time by never moving the text pointer backward.

**Intuition:** When a mismatch occurs after matching $j$ characters, the prefix of $P$ already matched tells us the longest proper prefix that is also a suffix (`lps[j-1]`), so we resume comparing there.

**Pseudocode:**
```
build_lps(P):
    lps[0] = 0, len = 0, i = 1
    while i < m:
        if P[i] == P[len]: len++; lps[i] = len; i++
        elif len != 0: len = lps[len - 1]
        else: lps[i] = 0; i++

kmp_search(T, P):
    i = 0, j = 0
    while i < n:
        if T[i] == P[j]: i++; j++
        if j == m: report match at i - j; j = lps[j - 1]
        elif i < n and T[i] != P[j]:
            if j != 0: j = lps[j - 1]
            else: i++
```

**Complexity:** Time $O(n + m)$ worst-case, Space $O(m)$.

## Rabin-Karp Algorithm
**Definition:** Uses a rolling hash to compare the hash of pattern $P$ with each length-$m$ substring of text $T$ in $O(1)$ per shift.

**Working Principle:** On hash match, verify character-by-character to avoid false positives (spurious hits) from hash collisions.

**Complexity:** Average $O(n + m)$, Worst $O(n \cdot m)$ (with many collisions), Space $O(1)$. Ideal for multi-pattern search of equal length.

## Z-Algorithm
**Definition:** Computes an array $Z$ for string $S = P + \text{'\$'} + T$ where $Z[i]$ is the length of the longest substring starting at $i$ that matches a prefix of $S$.

**Working Principle:** Maintains the rightmost matching interval `[L, R]` (Z-box) to reuse previously computed matches and avoid redundant comparisons.

**Complexity:** Time $O(n + m)$, Space $O(n + m)$. A match occurs wherever $Z[i] = m$.
