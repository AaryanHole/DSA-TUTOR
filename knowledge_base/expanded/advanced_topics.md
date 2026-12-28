---
doc_id: exp-advanced-topics
domain: Advanced Topics
title: Bit Manipulation, Number Theory, Combinatorics, Computational Complexity and Randomized Algorithms
source_type: expanded
tags: bit manipulation, bitwise, xor, number theory, gcd, sieve, combinatorics, np-complete, np-hard, randomized algorithms, sparse table
---

# Bit Manipulation, Number Theory, Combinatorics, Computational Complexity and Randomized Algorithms

## Bit Manipulation
**Definition:** Uses bitwise operators (`&`, `|`, `^`, `~`, `<<`, `>>`) for constant-time integer operations and compact state flags.

**Key Tricks:** `x & 1` (parity), `x & (x - 1)` (clears lowest set bit), `x & -x` (isolates lowest set bit), `x ^ x == 0` (find unique element when pairs cancel), `(x & (x - 1)) == 0` (power of 2 check for $x > 0$).

## Number Theory & Combinatorics
**Key Algorithms:**
- **Euclidean GCD:** `gcd(a, b) = gcd(b, a % b)` in $O(\log \min(a, b))$.
- **Sieve of Eratosthenes:** Finds all primes $\le n$ in $O(n \log \log n)$ time, $O(n)$ space.
- **Modular Exponentiation:** Computes $a^b \bmod m$ via binary exponentiation in $O(\log b)$.
- **Combinatorics:** $\binom{n}{r} = \frac{n!}{r!(n-r)!}$ (using modular inverses under prime modulus); Catalan numbers count valid parentheses and distinct BSTs.

## Computational Complexity (P, NP, NP-Complete)
**Definitions:**
- **P:** Decision problems solvable in polynomial time by a deterministic Turing machine.
- **NP:** Decision problems whose candidate solutions can be verified in polynomial time.
- **NP-Hard:** At least as hard as every problem in NP (via polynomial-time reduction).
- **NP-Complete:** Problems in both NP and NP-Hard (e.g., 3-SAT, TSP decision version, Clique, 0/1 Knapsack decision version).

## Randomized Algorithms & Range Queries
**Definitions:** **Las Vegas** algorithms always produce a correct answer with randomized runtime (e.g., Randomized Quick Sort); **Monte Carlo** algorithms have bounded runtime with small error probability (e.g., Miller-Rabin primality test). For static idempotent range queries (RMQ), a **Sparse Table** answers queries in $O(1)$ after $O(n \log n)$ build.
