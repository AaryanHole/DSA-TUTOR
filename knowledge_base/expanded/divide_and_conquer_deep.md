---
doc_id: exp-divide-and-conquer
domain: Algorithmic Paradigms
title: Divide and Conquer — Fundamentals and Advanced Applications
source_type: expanded
tags: divide and conquer, d&c, recurrence, binary search, merge sort, quick sort, closest pair of points, strassen, matrix multiplication, cooley tukey, fft, fast fourier transform, karatsuba
---

# Divide and Conquer — Fundamentals and Advanced Applications

## Divide and Conquer Fundamentals
**Definition:** Divide and Conquer (D&C) is an algorithmic paradigm that breaks a problem of size $n$ into smaller **independent** subproblems of the same type, solves each recursively, and combines their answers to solve the original problem.

**Intuition:** Solving a huge problem directly is expensive; splitting it repeatedly until reaching trivial base cases makes each step simple and often reduces quadratic work ($O(n^2)$) to linearithmic ($O(n \log n)$) or sub-quadratic time.

**Three Phases & Characteristics:**
1. **Divide:** Partition the input into $a$ smaller subproblems (typically of size $n/b$).
2. **Conquer:** Solve each subproblem recursively (base case solved directly when $n \le c$).
3. **Combine / Merge:** Merge subproblem answers in $f(n)$ time into the final answer.
- **Independence:** Subproblems do **not** overlap (unlike Dynamic Programming, which caches repeated subproblems).

```mermaid
flowchart TD
    P["Problem (size n)"] --> S1["Subproblem 1 (n/b)"]
    P --> S2["Subproblem 2 (n/b)"]
    S1 --> C["Combine f(n)"]
    S2 --> C
    C --> R["Final Solution"]
```

**Recurrence Relationship:** $T(n) = aT(n/b) + f(n)$. Solve using the Master Theorem (see `exp-foundations-amortized`) or recursion trees.

**Classical Examples (already in Phase 1 curriculum):**
- **Binary Search** (`sec1-mod2-t09-binary-search`): $T(n) = T(n/2) + O(1) \implies O(\log n)$ time, $O(1)$ iterative / $O(\log n)$ recursive space. Qualifies as D&C because it halves the sorted search space (trivial combine step).
- **Merge Sort** (`sec1-mod2-t13-merge-sort`): $T(n) = 2T(n/2) + O(n) \implies O(n \log n)$ all cases, $O(n)$ space. Heavy combine (sorted merge), trivial divide.
- **Quick Sort** (`sec1-mod2-t14-quick-sort`): Average $T(n) = 2T(n/2) + O(n) \implies O(n \log n)$, worst $O(n^2)$, $O(\log n)$ average stack space. Heavy divide (partition), trivial combine.

**Limitations:** Recursion stack overhead; poor choice when subproblems heavily overlap (use Dynamic Programming instead).

## Closest Pair of Points
**Problem Definition:** Given $n$ points in the 2D plane, find the two distinct points with the smallest Euclidean distance.

**Intuition:** Brute force checks all $\binom{n}{2} = O(n^2)$ pairs. Splitting points by a vertical line into left and right halves finds the best pair inside each half; only points within a narrow strip of width $2\delta$ around the dividing line need cross-checks.

**Step-by-Step Working:**
1. Sort points by $x$-coordinate ($P_x$) and by $y$-coordinate ($P_y$).
2. Base case: if $n \le 3$, compute brute-force minimum distance.
3. Divide $P_x$ at median $x_m$ into left half $Q$ and right half $R$.
4. Recursively compute $\delta_L = \text{closest}(Q)$ and $\delta_R = \text{closest}(R)$; set $\delta = \min(\delta_L, \delta_R)$.
5. Combine: collect points within $|x - x_m| < \delta$ sorted by $y$ into `strip`. For each point in `strip`, compare only with the next at most **7** points (geometric packing bound: no more than 7 other points can fit inside a $\delta \times 2\delta$ rectangle while remaining $\ge \delta$ apart).
6. Return the minimum distance found.

**Pseudocode:**
```
closest_pair(Px, Py):
    if len(Px) <= 3: return brute_force(Px)
    mid = len(Px) // 2
    xm = Px[mid].x
    split Py into Qy (left) and Ry (right) using xm
    d = min(closest_pair(Px[:mid], Qy), closest_pair(Px[mid:], Ry))
    strip = [p for p in Py if abs(p.x - xm) < d]
    for i from 0 to len(strip) - 1:
        for j from i + 1 to min(i + 7, len(strip) - 1):
            d = min(d, dist(strip[i], strip[j]))
    return d
```

**Worked Example:** Points `[(0,0), (1,1), (2,2), (5,5)]`. Median $x_m = 2$. Left `[(0,0),(1,1)]` gives $\delta_L = \sqrt{2}$; right `[(2,2),(5,5)]` gives $\delta_R = 3\sqrt{2}$. So $\delta = \sqrt{2} \approx 1.414$. Strip contains points with $|x - 2| < 1.414$: `[(1,1), (2,2)]`, distance $\sqrt{2}$. Final closest distance: $\sqrt{2}$.

**Complexity:** $T(n) = 2T(n/2) + O(n) \implies O(n \log n)$ time, $O(n)$ space.

**Why D&C:** Halves point set independently and merges cross-boundary candidates in linear time.

**Applications & Limitations:** Collision detection, air-traffic control, VLSI layout, clustering. Careful handling of duplicate $x$-coordinates is required; randomized $O(n)$ expected algorithms exist.

## Strassen's Matrix Multiplication
**Problem Definition:** Multiply two $n \times n$ matrices $A$ and $B$ (assume $n = 2^k$, padding with zeros otherwise).

**Intuition:** Standard block multiplication divides $A, B$ into four $n/2 \times n/2$ submatrices and needs **8** recursive multiplications ($O(n^3)$). Strassen cleverly computes **7** products ($M_1 \dots M_7$) using extra additions/subtractions, lowering the exponent from $3$ to $\log_2 7 \approx 2.807$.

**Step-by-Step Working (Block Formulas):**
Partition $A = \begin{pmatrix} A_{11} & A_{12} \\ A_{21} & A_{22} \end{pmatrix}$, $B = \begin{pmatrix} B_{11} & B_{12} \\ B_{21} & B_{22} \end{pmatrix}$:
- $M_1 = (A_{11} + A_{22})(B_{11} + B_{22})$
- $M_2 = (A_{21} + A_{22})B_{11}$
- $M_3 = A_{11}(B_{12} - B_{22})$
- $M_4 = A_{22}(B_{21} - B_{11})$
- $M_5 = (A_{11} + A_{12})B_{22}$
- $M_6 = (A_{21} - A_{11})(B_{11} + B_{12})$
- $M_7 = (A_{12} - A_{22})(B_{21} + B_{22})$

Combine:
- $C_{11} = M_1 + M_4 - M_5 + M_7$, $C_{12} = M_3 + M_5$
- $C_{21} = M_2 + M_4$, $C_{22} = M_1 - M_2 + M_3 + M_6$

**Pseudocode:**
```
strassen(A, B):
    if n == 1: return [[A[0][0] * B[0][0]]]
    split A, B into n/2 quadrants
    compute M1..M7 recursively (7 calls)
    combine into C11, C12, C21, C22
    return merge(C11, C12, C21, C22)
```

**Worked Example:** $A = \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}, B = \begin{pmatrix} 5 & 6 \\ 7 & 8 \end{pmatrix}$.
$M_1=(1+4)(5+8)=65$, $M_2=(3+4)\cdot 5=35$, $M_3=1(6-8)=-2$, $M_4=4(7-5)=8$, $M_5=(1+2)\cdot 8=24$, $M_6=(3-1)(5+6)=22$, $M_7=(2-4)(7+8)=-30$.
$C_{11}=65+8-24-30=19$, $C_{12}=-2+24=22$, $C_{21}=35+8=43$, $C_{22}=65-35-2+22=50$. Result: $\begin{pmatrix} 19 & 22 \\ 43 & 50 \end{pmatrix}$.

**Complexity:** $T(n) = 7T(n/2) + O(n^2) \implies O(n^{\log_2 7}) \approx O(n^{2.807})$ time, $O(n^2)$ space (plus recursion temporaries).

**Why D&C:** Recursively decomposes matrix blocks into 7 independent sub-multiplications and combines linearly.

**Limitations & Applications:** High constant factors and numerical stability concerns for small $n$ (hybrid implementations switch to naive loop below a threshold); used in large-scale linear algebra and scientific computing.

## Cooley–Tukey Fast Fourier Transform (FFT)
**Problem Definition:** Evaluate the Discrete Fourier Transform (DFT) of a sequence of length $n$ (typically $n = 2^k$): $X_k = \sum_{j=0}^{n-1} x_j \omega_n^{jk}$, where $\omega_n = e^{-2\pi i / n}$.

**Intuition:** Direct DFT costs $O(n^2)$. Separating input into even-indexed and odd-indexed elements exploits symmetry and periodicity of complex roots of unity ($\omega_n^{k + n/2} = -\omega_n^k$), computing two halves of size $n/2$ and combining in $O(n)$ ("butterfly" operations).

**Step-by-Step Working:**
1. Base case: if $n = 1$, return $[x_0]$.
2. Divide: split into `even = [x_0, x_2, ...]` and `odd = [x_1, x_3, ...]`.
3. Conquer: recursively compute $E = \text{FFT}(\text{even})$ and $O = \text{FFT}(\text{odd})$.
4. Combine (butterfly): for $k = 0 \dots n/2 - 1$, let $t = \omega_n^k \cdot O[k]$; set $X[k] = E[k] + t$ and $X[k + n/2] = E[k] - t$.

**Pseudocode:**
```
fft(x):
    n = len(x)
    if n == 1: return x
    E = fft(x[0::2])
    O = fft(x[1::2])
    X = array of size n
    for k from 0 to n/2 - 1:
        t = exp(-2j * pi * k / n) * O[k]
        X[k] = E[k] + t
        X[k + n/2] = E[k] - t
    return X
```

**Worked Example:** $x = [1, 0, 1, 0]$ ($n=4$). `even=[1,1]`, `odd=[0,0]`. $E=[2, 0]$, $O=[0, 0]$. Combining with $\omega_4^0=1, \omega_4^1=-i$ gives $X = [2, 0, 2, 0]$.

**Complexity:** $T(n) = 2T(n/2) + O(n) \implies O(n \log n)$ time, $O(n)$ space.

**Why D&C:** Splits DFT into two independent half-size DFTs and merges via butterfly step.

**Applications & Limitations:** Signal/audio/image processing, fast polynomial multiplication ($O(n \log n)$), big-integer multiplication. Standard radix-2 requires power-of-2 padding and floating-point complex arithmetic introduces rounding error.

## Karatsuba Fast Multiplication
**Problem Definition:** Multiply two $n$-digit integers (or degree-$n$ polynomials) faster than the grade-school $O(n^2)$ algorithm.

**Intuition:** Writing $x = a \cdot B^m + b$ and $y = c \cdot B^m + d$ normally needs **4** multiplications ($ac, ad, bc, bd$). Karatsuba computes only **3**: $z_2 = ac$, $z_0 = bd$, and $z_1 = (a+b)(c+d) - z_2 - z_0 = ad + bc$.

**Pseudocode:**
```
karatsuba(x, y):
    if x < 10 or y < 10: return x * y
    m = max(digits(x), digits(y)) // 2
    B = 10^m
    a, b = divmod(x, B)
    c, d = divmod(y, B)
    z0 = karatsuba(b, d)
    z2 = karatsuba(a, c)
    z1 = karatsuba(a + b, c + d) - z2 - z0
    return z2 * 10^(2*m) + z1 * B + z0
```

**Worked Example:** $x = 1234, y = 5678$ ($m = 2, B = 100$).
$a=12, b=34, c=56, d=78$.
$z_2 = 12 \times 56 = 672$; $z_0 = 34 \times 78 = 2652$; $(a+b)(c+d) = 46 \times 134 = 6164$.
$z_1 = 6164 - 672 - 2652 = 2840$.
Result: $672 \times 10000 + 2840 \times 100 + 2652 = 7{,}006{,}652$.

**Complexity:** $T(n) = 3T(n/2) + O(n) \implies O(n^{\log_2 3}) \approx O(n^{1.585})$ time, $O(n)$ space.

**Why D&C:** Splits large integers into independent half-size multiplications (3 instead of 4) and recombines via shifts and additions.

**Applications & Limitations:** Big-integer libraries (cryptography, RSA, Python's `int` arithmetic), symbolic algebra. Overhead outweighs benefit for small integers (hybrid cutoff applies).
