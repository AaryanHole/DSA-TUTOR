---
doc_id: exp-foundations-amortized
domain: Foundations
title: Amortized Analysis and Mathematical Foundations
source_type: expanded
tags: amortized analysis, aggregate method, accounting method, potential method, recurrence, master theorem
---

# Amortized Analysis and Mathematical Foundations

## Amortized Analysis
**Definition:** Amortized analysis computes the average time per operation over a worst-case sequence of $m$ operations, guaranteeing a bound on total cost without relying on probability.

**Intuition:** Occasional expensive operations (such as resizing a dynamic array from capacity $n$ to $2n$) are paid for by many preceding cheap operations, making the average cost per operation small.

**Working Principles (Three Methods):**
1. **Aggregate Method:** Bound the total cost $T(m)$ of $m$ operations, then divide: amortized cost $= T(m) / m$.
2. **Accounting (Banker's) Method:** Assign an amortized charge to each operation; overcharges are stored as credit to pay for future expensive operations. Credit must never become negative.
3. **Potential Method:** Define a potential function $\Phi(D_i) \ge \Phi(D_0)$. Amortized cost $\hat{c}_i = c_i + \Phi(D_i) - \Phi(D_{i-1})$.

**Example:** Dynamic array append doubles capacity when full. Inserting $n$ items performs at most $n + (1 + 2 + 4 + \dots + n) < 3n$ element writes, so each append is $O(1)$ amortized while worst-case single append is $O(n)$.

**Complexity:** Dynamic array `append`: $O(1)$ amortized, $O(n)$ worst-case; space $O(n)$.

**Common Mistakes:** Confusing amortized complexity (worst-case over a sequence) with average-case complexity (probabilistic over inputs).

## Mathematical Foundations & Master Theorem
**Definition:** Core math tools—summations, logarithms, and recurrence relations—used to derive exact asymptotic bounds for iterative and divide-and-conquer algorithms.

**Master Theorem:** For $T(n) = aT(n/b) + f(n)$ with $a \ge 1, b > 1$:
- If $f(n) = O(n^{\log_b a - \epsilon})$, then $T(n) = \Theta(n^{\log_b a})$.
- If $f(n) = \Theta(n^{\log_b a})$, then $T(n) = \Theta(n^{\log_b a} \log n)$.
- If $f(n) = \Omega(n^{\log_b a + \epsilon})$ and regularity holds, then $T(n) = \Theta(f(n))$.

**Examples:** Binary search ($a=1, b=2, f(n)=1 \implies \Theta(\log n)$); Merge sort ($a=2, b=2, f(n)=n \implies \Theta(n \log n)$).
