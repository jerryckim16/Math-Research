# Lonely runner: the second gate cap at ranks 5 and 6 by near-Hadamard windows (bound track)

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/bound-rank5-deep.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Reviewed by the coordinator (2026-11-29).** The proof of Lemma W was checked step by step: Fischer and Hadamard, greedy minimality, the counting lemma, and the summation by parts in the tail bound. The 18 tests were re-run and all pass; the full production re-run is opt-in and was not repeated. The target $634.881845$ and the 99-gate count were recomputed. The result rests on LRC($m$) for $m \le 16$ and the inputs of `bound-rank5.md` and `bound-rank4-exclusion.md`; the margin below the gate line is $0.53$.

Scope: the relation-rank bound for LRC(17) (18 runners) after `bound-rank4-exclusion.md`, where the target is $641.293533$ with 100 gates. The goal here is the second gate: a target below $635.412$, which means $J\ge60.48$ at every rank. The binding cells are rank 5 at supports $a=10,11$ (coarse) and rank 6 at $a=8,10$ (coarse). A full section census there is too large (§3). Instead, a short lemma (Lemma W, §2) reduces the question to an enumeration of nearly orthogonal ternary greedy bases inside a Hadamard window. With two exact pruning rules (partial sections and a tail Riesz bound) that enumeration is small, except for one cell, which the existing census handles.

Code: `computations/lonely-runner/bound/rank5x/` (`windowc.c`, `window.py`, `run_window.py`, `assemble5.py`, `test_rank5x.py`, `make_log.py`, log `data/cells_n17.txt`). Labels follow `README.md`.

## 0. Summary

| item | value | label |
| --- | --- | --- |
| cells below $J=64.37$ before this note | rank 5: $a=10$ ($J=30.28$), $a=11$ ($46.77$); rank 6: $a=8$ ($56.84$), $a=10$ ($50.93$); all coarse | proved (arithmetic on the inputs of `bound.md` §5) |
| Lemma W (window reduction) | a greedy basis of a section with $g>g^*$ has $\det(HH^T)>g^*$, nonzero columns, a short-free and greedy-consistent partial section after every row, a Riesz-admissible final section, and a Riesz-admissible *tail bound* after every row | **proved** (§2) |
| full census at these cells | rank 5, $a\le10$, the 10 profiles needed: about $3.6\cdot10^4$ CPU-s; $a\le11$, the 4 profiles needed: about $1.3\cdot10^5$ CPU-s; rank 6 needs a new $R=6$ enumerator | heuristic estimates from sampled shards (§3) |
| production runs | 16 (profile, support) cells: 15 by the window enumerator (each under 2.5 min), and $(7,7,7,7,7)$ at $a=10$ by the complete census (`sectj.c`, 7,453 s); two further cells were run both ways | **machine-checked (exact)**: nothing admitted above $g^*$ in any cell (§4) |
| validation | window $=$ census on rank 4 at $n=17$, on Allikvere's 16 high-Gram classes at $n=15$, and on three rank-5 profiles; window $=$ census on the two cells run both ways | machine-checked (§5) |
| new per-cell bounds | $g(5,10)\le10125$, $g(5,11)\le15435$, $g(6,8)\le84035$, $g(6,10)\le413343$ | proved, given the census inputs |
| **new $n=17$ target** | rank 6 at $a=11$ binds ($J=64.373$, coarse): $670.281725-\tfrac{17}2\ln J=\mathbf{634.881845}$ ($-6.4117$ against $641.293533$) | **proved**, given LRC($m$) for $m\le16$ and the inputs of `bound-rank5.md` and `bound-rank4-exclusion.md` |
| gate set (`k17/gate_set.py`) | **99 gates** (was 100): $937$ drops, $\sum\ln p=635.412$; level-one cost about $6.01\cdot10^7$ CPU-h (was $6.37\cdot10^7$) | heuristic cost model |
| deep points (Lemma P/U) at ranks 5–6 | not needed, and not applicable as things stand: no admitted kernel exists at any binding cell; the binding bounds are Hadamard products of unclassified profiles (§6) | — |

## 1. What binds after the rank-4 deep points

Write $J(r,a)=(2r_{17})^2G(17,r,a)/(C_r\tau_rg(r,a))$ for the factor of a rank-$r$ counterexample whose odd relation space has support $a$ (`bound/relrank_n.py`; constrained $C_4,C_5,C_6$ from `constrained-shape.md`). The target is $670.281725-\tfrac{17}2\ln\min J$. `gate_set.py` gives the gate lines:

| gates | needs target below | needs $J\ge$ at every cell |
| --- | --- | --- |
| 100 (current) | $642.255$ | $27.2$ |
| **99** | $635.412$ | $60.48$ |
| 98 | $628.483$ | $136.7$ |

Before this note the cells below $64.37$ were (coarse $g\le\min(\max\prod s,\ \text{full row index})$):

| cell | coarse $g$ | $J$ | the Hadamard window needed for $J\ge64.37$ |
| --- | --- | --- | --- |
| rank 5, $a=10$ | $21609$ | $30.28$ | $g^*=10164$; 10 surviving profiles have $\prod s>g^*$ |
| rank 5, $a=11$ | $21609$ | $46.77$ | $g^*=15701$; 4 profiles |
| rank 6, $a=8$ | $117649$ | $56.84$ | $g^*=103892$; profile $(7,7,7,7,7,7)$ only |
| rank 6, $a=10$ | $531441$ | $50.93$ | $g^*=420488$; profile $(9,9,9,9,9,9)$ only |

Every other cell already has $J\ge64.37$; the smallest is rank 6 at $a=11$ ($J=64.373$, coarse), which then binds. The profile lists are `assemble5.window_profiles` (surviving greedy profiles with $s_r\le a$ and $\prod s>g^*$).

## 2. Lemma W: the window reduction (proved)

**Setting.** $v$ is a counterexample to LRC(17), so its speeds are distinct (LRC(16)). Its odd relation space $O$ has rank $r$ and support $a$; restrict to the $a$ support coordinates. A *greedy basis* $h_1,\dots,h_r$ is chosen from the odd ternary lines of $\mathcal T(O)$ by increasing support, each independent of the previous ones; its supports $s_1\le\dots\le s_r$ are the greedy profile (well defined: greedy on a matroid). Let $H$ be the $r\times a$ matrix with rows $h_i$, $V_k=\operatorname{span}(h_1,\dots,h_k)$, and $g=\det(HH^T)/\iota^2$ the saturated Gram determinant ($\iota$ the index of $\mathbb ZH$ in $O\cap\mathbb Z^a$).

**Lemma W.** If $g>g^*$, then $H$ satisfies all of:

1. every column of $H$ is nonzero, and row $i$ has support exactly $s_i$;
2. $\det(HH^T)>g^*$, and more precisely $\det(M_k)\prod_{i>k}s_i>g^*$ for every $k$, where $M_k$ is the leading $k\times k$ block of $HH^T$;
3. for every $k$, no ternary vector of $V_k$ has support $1$ or $2$;
4. for every $k$, an odd ternary vector $x=\sum_i\mu_ih_i\in V_k$ whose top index $j=\max\{i:\mu_i\ne0\}$ has support at least $s_j$;
5. signed Riesz is not excluded: $S_O(\delta)\ge\delta$ at an endpoint of the enclosure of $\delta_{17}$;
6. (tail bound) for every $k<r$, with $S(V_k)$ the signed sum over the lines of $V_k$ and $o_k$ the number of its odd lines,
$$S(V_k)+(3^k-o_k)\,w(s_{k+1})+\sum_{j=k+2}^{r}2\cdot3^{j-2}\,w(s_j)\ \ge\ \delta\quad\text{at an endpoint of the enclosure of }\delta_{17},$$
where $w(s)=(\delta+s)/2^{s-1}$.

*Counting lemma* (Allikvere, Lemma `greedy-support`, `proof_relations.tex`; re-derived here). A rational subspace $U\subseteq\mathbb R^a$ of dimension $j$ contains at most $3^{j-1}$ projective odd ternary lines. *Proof.* $M=U\cap\mathbb Z^a$ is saturated, so $M/2M\to\mathbb F_2^a$ is injective (if $x\in M$ is even, $x/2\in M$). Choose $j$ coordinates on which this image projects isomorphically onto $\mathbb F_2^j$. The corresponding $j\times j$ minor of a basis of $M$ is odd, hence nonzero, so restriction to these coordinates is injective on $U$, in particular on its ternary vectors (which lie in $M$). The parity of the support of a ternary vector equals the parity of its coordinate sum, a linear functional on $M/2M$; on the chosen coordinates it is $y\mapsto\sum_{i\in B}y_i$ for some set $B$, nonempty if $U$ has any odd vector. The vectors of $\{-1,0,1\}^j$ with an odd number of nonzero entries in $B$ number $(3^j-(-1)^{b}3^{j-b})/2\le2\cdot3^{j-1}$, $b=\lvert B\rvert$. Dividing by the sign gives the claim. ∎

*Proof of Lemma W.*
1. The support of $O$ is the union of the row supports, and we restricted to it.
2. $g\le\det(HH^T)$ since $\iota\ge1$. For a positive semidefinite matrix, Fischer's inequality gives $\det(HH^T)\le\det(M_k)\det(M'_k)$ with $M'_k$ the complementary block, and Hadamard's inequality gives $\det(M'_k)\le\prod_{i>k}(HH^T)_{ii}=\prod_{i>k}s_i$.
3. $V_k\subseteq O$, and a ternary vector of $V_k$ is a ternary vector of $O$ with the same support, i.e. a line of $\mathcal T(O)$. A line of support 1 forces a zero speed and one of support 2 forces two equal speeds.
4. $x$ is an odd line of $\mathcal T(O)$ outside $V_{j-1}=\operatorname{span}(h_1,\dots,h_{j-1})$. At step $j$ the greedy choice $h_j$ has the least support among such lines, so $s_j\le\operatorname{supp}x$.
5. Lemma `signed-relations` (`bound.md` §5) for the full odd space $O$; even lines outside $O$ only lower the signed sum.
6. $S_O=S(V_k)+\sum$ over the lines of $O$ outside $V_k$. Drop the even ones (they count negatively). Let $c_j$ be the number of odd lines in $V_j$, so $c_k=o_k$ and $c_j\le3^{j-1}$ by the counting lemma. An odd line in $V_j\setminus V_{j-1}$ has support at least $s_j$ (step 4), so weight at most $w(s_j)$, and $w$ decreases in $s$. With $w_j=w(s_j)$ and $w_{r+1}=0$, summation by parts gives
$$\sum_{j>k}(c_j-c_{j-1})w_j=\sum_{j>k}c_j(w_j-w_{j+1})-o_kw_{k+1}\le\sum_{j>k}3^{j-1}(w_j-w_{j+1})-o_kw_{k+1},$$
which is the stated tail. Then 5 gives 6. ∎

So, for a profile $s$ with $\prod s>g^*$: if no $r\times a$ ternary matrix satisfies 1–5 *and* the exact census tests of `bound-rank4.md` §1 (rank, short lines, Riesz, greedy sequence, with $g>g^*$), then every counterexample of this profile and support has $g\le g^*$. Profiles with $\prod s\le g^*$ have $g\le\prod s\le g^*$ by Hadamard. Hence
$$g(r,a)\le\max\Bigl(\max\{\textstyle\prod s:\ s\ \text{surviving},\ s_r\le a,\ \prod s\le g^*\},\ \max\{g\ \text{admitted by the window}\}\Bigr).$$

**The enumerator** (`windowc.c`). It builds $H$ row by row. Columns with equal prefixes form a class; the next row chooses how many columns of each class get $-1,0,+1$. A class whose prefix is zero has a free column sign, so its nonzero entries are $+1$. This lists every $H$ up to column permutations and column signs. A row-sign quotient keeps one of each pair related by negating a row (the map, followed by re-signing the zero-prefix columns, is a bijection of subtrees, and conditions 1–5 are invariant). After each row: the Fischer cut (condition 2), and the section of $V_k$ (all $3^k$ ternary candidates $\mu=\operatorname{adj}(P)x/\det P$ from $k$ independent class prefixes $P$) for conditions 3, 4 and 6. Two exact speed-ups: the determinant of the new leading block is computed incrementally as $s_k\det M_k-b^T\operatorname{adj}(M_k)b$ ($b$ the dot products of the new row with the previous ones; `CHECKDET=1` re-checks every value by Bareiss), and while a row is being split, a partial assignment is cut once some coordinate $b_j$ cannot end inside $b_j^2<s_j(s_k-g^*/(\det M_k\prod_{i>k}s_i))$, which is necessary for the Fischer test since $b^TM_k^{-1}b\ge b_j^2/s_j$. At a full leaf: condition 5 by the integer test $A\,\delta_{\rm end}+B\ge2^{16}\delta_{\rm end}$. Every surviving leaf is passed to the exact Python tests (`window.leaf_test`: Fraction sections by Cramer solves, the greedy sequence, the gcd of all maximal minors).

## 3. Feasibility: why not the census

The rank-5 census of `bound-rank5.md` (`sectj.c`) is complete for $a\le9$ (16,674 CPU-s, domain $8.3\cdot10^{10}$). For the binding cells (domains by `count_domain.c`, capped at the support):

| cell | domain (multiplicity vectors) | census estimate |
| --- | --- | --- |
| rank 5, $a\le10$, the 10 window profiles | $6.57\cdot10^{11}$ | $3.6\cdot10^4$ CPU-s: 6 random shards of 400 per profile (heuristic; shards are unbalanced, maxima up to $3\times$ the mean); $(5,7,7,7,7)$ alone about $2.2\cdot10^4$ s. The full runs of $(5,7,7,7,9)$ and $(7,7,7,7,9)$ took $4373$ s and $2278$ s against estimates $1903$ and $988$ s |
| rank 5, $a\le11$, the 4 window profiles | $3.89\cdot10^{12}$ | $1.3\cdot10^5$ CPU-s: 4 random shards of 400 per profile (heuristic) |
| rank 6, $a\le8$, $(7^6)$ | $1.30\cdot10^{11}$ | needs $R=6$ in `sectj.c` (364 types); not attempted |
| rank 6, $a\le10$, $(9^6)$ | $6.93\cdot10^{12}$ | not attempted |

So the census alone would take about 10 CPU-h for $a=10$ and about 37 CPU-h for $a=11$ (the profiles $(7,7,7,7,7)$ and $(7,7,7,7,9)$ dominate: $9.5\cdot10^4$ and $3.3\cdot10^4$ s estimated). The census also does more than needed: it finds *every* admitted section, while we only need to exclude $g>g^*$. Lemma W uses that. No admitted section was found in any sampled census shard (0 of 76).

## 4. Results at $n=17$ (machine-checked, exact)

Thresholds $g^*$ are set so that each cell gets $J\ge64.37$ (§1). "nodes" counts partial bases that passed every prune; "tail" and "Riesz" count cuts by conditions 6 and 5. Times are one core of this container (`windowc.c` as committed, Python re-tests included).

| rank, $a$, $g^*$ | profile | method | nodes | tail cuts | Riesz cuts | admitted | time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6, 8, 103892 | $(7,7,7,7,7,7)$ | window | 548 | 0 | 0 | 0 | 0.0 s |
| 6, 10, 420488 | $(9,9,9,9,9,9)$ | window | 1,673,709 | 0 | 637,776 | 0 | 98 s |
| 5, 10, 10164 | $(3,5,9,9,9)$ | window | 498 | 0 | 204 | 0 | 0.0 s |
| | $(3,7,7,9,9)$ | window | 84,814 | 0 | 71,062 | 0 | 1.8 s |
| | $(3,7,9,9,9)$ | window | 1,411,113 | 9 | 1,094,795 | 0 | 22 s |
| | $(3,9,9,9,9)$ | window | 1,759,043 | 388 | 1,166,486 | 0 | 25 s |
| | $(5,5,7,7,9)$ | window | 151 | 8,669 | 0 | 0 | 0.1 s |
| | $(5,5,7,9,9)$ | window | 8 | 498 | 0 | 0 | 0.0 s |
| | $(5,7,7,7,7)$ | window | 7,973,930 | 0 | 7,302,702 | 0 | 146 s |
| | $(5,7,7,7,9)$ | window, and census | 911 | 505,395 | 0 | 0 | 2.4 s (census 4,373 s) |
| | $(7,7,7,7,7)$ | **census** (`sectj`, $a\le10$) | — | — | 2,087,968 (leaf tests) | 0 | 7,453 s |
| | $(7,7,7,7,9)$ | window, and census | 1,723 | 2,023,277 | 0 | 0 | 9.6 s (census 2,278 s) |
| 5, 11, 15701 | $(3,9,9,9,9)$ | window | 4,071,386 | 0 | 3,787,398 | 0 | 69 s |
| | $(5,7,7,7,11)$ | window | 598 | 301,867 | 0 | 0 | 1.5 s |
| | $(7,7,7,7,7)$ | window | 5,040,824 | 0 | 4,653,123 | 0 | 121 s |
| | $(7,7,7,7,9)$ | window | 1,892 | 2,100,664 | 0 | 0 | 10 s |

The one cell not done by a window is $(7,7,7,7,7)$ at $a=10$: all $s_j$ are equal there, so the tail bound never cuts, and the window is loose ($g^*/\prod s=0.60$); a shard of it took 508 s for $1/50$ of the depth-3 nodes, so roughly 7 h in all. The complete census of `bound-rank5.md` (`sectj.c`, validated there) was run instead for this profile at $a\le10$; it admits no section at all. For $(5,7,7,7,9)$ and $(7,7,7,7,9)$ both methods were run; both find nothing.

**Result.** No counterexample with odd rank 5 and support $10$ has $g>10164$, none with support $11$ has $g>15701$, none with odd rank 6 and support $8$ has $g>103892$, and none with odd rank 6 and support $10$ has $g>420488$. With Hadamard for the other profiles,
$$g(5,10)\le10125,\qquad g(5,11)\le15435,\qquad g(6,8)\le84035,\qquad g(6,10)\le413343,$$
the largest $\prod s$ at or below each $g^*$ (for example $10125=5\cdot5\cdot5\cdot9\cdot9$). **Machine-checked (exact)**, given Lemma W and the census inputs.

**Assembly** (`assemble5.py`, exact). Per-support factors after this note:

| $a$ | rank 5: $g$ | rank 5: $J$ | rank 6: $g$ | rank 6: $J$ |
| --- | --- | --- | --- | --- |
| 6 | 905 (census) | 105.83 | — | — |
| 7 | 963 (census) | 99.46 | 21875 | 305.7 |
| 8 | 960 (census) | 268.2 | **84035** (window) | 79.58 |
| 9 | 1021 (census) | 405.3 | 151263 | 115.5 |
| 10 | **10125** (windows + census) | 64.62 | **413343** (window) | 65.48 |
| 11 | **15435** (windows) | 65.48 | 649539 | **64.37** (coarse, binds) |
| 12 | 21609 | 70.95 | 649539 | 97.65 |
| $\ge13$ | | $\ge106.98$ | | $\ge147.2$ |

With $J(4)=88.737$ (`bound-rank4-exclusion.md`) and $J(r)\ge215.9$ for $r\ge7$:
$$\min_rJ(r)=J(6)=64.3728\ (a=11,\ \text{coarse}),\qquad\text{target}=670.281725-\tfrac{17}2\ln64.3728=\mathbf{634.881845}.$$
The regression with no windows reproduces $641.293533$; with also $\gamma=1$ at rank 4 it reproduces $646.040584$.

**Gates.** `gate_set.py 17 634.881845` returns 99 gates ($313$–$1021$, $\sum\ln p=635.412$): the prime $937$ drops. The level-one cost estimate falls from about $6.37\cdot10^7$ to $6.01\cdot10^7$ CPU-h (heuristic cost model, `gates.md` §6). The margin to the gate line is $635.412-634.882=0.53$.

## 5. Validation (machine-checked)

`test_rank5x.py`, with the census binaries compiled from `bound/rank4/sect.c` and `bound/rank5/sectj.c`:

- *Rank 4, $n=17$.* For $(3,3,3,3)$, $(3,3,5,5)$, $(3,3,3,5)$, $(3,5,5,5)$, the window at $g^*=0$ over all supports gives exactly the census set of (support, $g$) pairs: $\{(6,48),(6,55)\}$, $\{(6,133)\}$, and nothing for the other two.
- *Rank 4, $n=15$.* The windows at $g^*=167$ for $(3,3,3,7)$ and $(3,3,5,5)$ give 16 distinct (support, $g$) pairs, equal to the supports and Grams of Allikvere's 16 high-Gram classes (`rank4/data/allikvere_n15_rank4_high_gram_classes.json`).
- *Rank 5, $n=17$.* For $(3,3,3,3,3)$ at $a=6$, $(3,3,3,3,5)$ at $a=7$ and $(3,3,3,5,5)$ at $a=7$, the window at $g^*=0$ gives the same (support, $g$) set as `sectj` restricted to that support (nonempty in each case).
- *Python against C.* Without the section prunes and the row-sign quotient, `windowc` and the pure-Python `window.enumerate_window` list the same 4,664 leaves for $(3,3,5,5)$ at $a=6$, $g^*=100$. Every C leaf in every run is re-tested in Python; none was rejected there except in the deliberate no-prune control.

**Negative controls** (same file):
1. $(3,3,5,5)$, $a=6$: $g^*=132$ admits exactly $g=133$, and $g^*=133$ admits nothing (strict threshold).
2. An invalid Fischer factor $\prod(s_i-1)$ (`BREAK_FISCHER=1`) loses the $g=133$ sections.
3. Without the section prunes (`NOSECT=1`) the C leaves are a strict superset, the Python tests reject the extras, and the admitted set is unchanged.
4. Without the row-sign quotient there are more leaves and the same admitted set.
5. The Python enumerator and the C one list the same 4,664 determinant-window leaves (no section prunes, no quotient).
6. The two speed-up prunes (Schur coordinate cut, tail bound) change no leaf on three admitting cases, and dropping the tail sum altogether (`BREAK_TAIL=1`, an invalid bound) loses every admitted section there.
7. `CHECKDET=1` recomputes every incremental determinant by Bareiss.
8. A fake admitted $g=531441$ in the rank-6, $a=10$ window puts the target back above $635.412$.
9. Removing the census line of $(7,7,7,7,7)$, or the window line of $(9,9,9,9,9,9)$, from the log makes the coverage check report exactly that cell as missing.

## 6. Deep points at ranks 5 and 6: not needed here, and why they do not apply

The task suggested Lemma P/U deep points for the binding kernels. After the windows there are no binding kernels: no admitted section exists above $g^*$ at any binding cell, and the new bounds $g(r,a)$ are Hadamard products $\prod s$ of profiles that were never classified. Lemma P needs the kernel of an explicit relation space (the centre $\theta$ lives on its torus), so it has nothing to act on.

Where it would apply next (recorded, not done):
- *Lemma U in more variables.* With a core kernel $K\in\mathbb Z^{a\times k}$, $k=a-r$, the proof of Lemma U gives $n_{ij}^TCn_{ij}\le2\lVert\Pi_K(u_je_i-u_ie_j)\rVert^2$ with $\Pi_K$ the projection onto the column space of $K$, in any $k$. The core–core term then depends on a direction $p$ in the $(k-1)$-sphere instead of a circle, so the certificate is a $(k-1)$-dimensional subdivision. The mixed and free terms are unchanged.
- *$k=1$ (rank 5 at $a=6$).* Here the core speeds are proportional to one integer vector $b$, every core–core functional vanishes, and only the mixed term $\min_w(h_i+\eta w)^2/(2b_i^2/\lvert b\rvert^2+2w^2)$ remains, with $h_i=\lVert b_i\theta'\rVert-\tfrac1{18}$. This is a cheap lever for the census cells $a=6,7$ ($J=105.8$, $99.5$), which matter only for the third gate.

## 7. Routes that failed or were not taken (kept)

- **Full census at $a=10,11$.** Estimated (§3) and not run, except where a window was slow or as a cross-check.
- **The window in pure Python** (`window.enumerate_window`). Fine for tight windows, but for loose ones ($g^*/\prod s$ near $1/2$, e.g. $(5,5,7,7,9)$ and $(3,7,7,9,9)$ at $a=10$) it had not finished after about 10 min and was stopped. It is kept as a cross-check of the C enumerator.
- **The window with the Fischer cut only.** In C without the section prunes, $(3,9,9,9,9)$ at $a=10$ has $2.6\cdot10^6$ determinant-window leaves, and $(7,7,7,7,9)$ had not finished after 10 min.
- **The window without the tail bound (condition 6).** With conditions 1–5 only, $(7,7,7,7,9)$ at $a=11$ ran for 88 CPU-min unfinished, and one depth-3 shard of $1/40$ ran over 10 min; with the tail bound the whole cell takes 10 s. The tail bound cuts only when the profile has a jump ($s_{k+1}>s_k$ makes $w(s_{k+1})$ small) or the partial section is poor in odd lines. For constant profiles such as $(7,7,7,7,7)$ it never cuts, and that cell at $a=10$ had to go to the census.
- **A Riesz prune with the crude count** $(3^r-1)/2$ minus the lines of $V_k$ (all lines, not odd lines, and no summation by parts). Too weak to cut anything. The counting lemma's $3^{j-1}$ odd lines per level is what makes condition 6 useful.

## 8. The next cap

The 98-gate line needs $J\ge136.7$ at every cell. After this note the cells below that are:
- rank 4 ($88.7$);
- rank 5 at $a=6,7$ ($105.8$, $99.5$, census kernels known), $a=10,11,12$ ($64.6$, $65.5$, $70.9$) and $a=13$ ($107.0$);
- rank 6 at $a=8$–$12$ ($79.6$, $115.5$, $65.5$, $64.4$, $97.6$).

Windows at those thresholds are roughly half as tight as the ones here ($g^*\approx0.47\,g$), and many more profiles would enter. That is a substantially larger computation, together with deep points (§6) for the census and rank-4 cells. Not attempted.

## 9. Reproduction

From `computations/lonely-runner/bound/rank5x/`:

- `gcc -O2 -o windowc windowc.c`
- for each WINDOW line of `data/cells_n17.txt`: `python3 run_window.py ./windowc a GSTAR s_1 .. s_r` (the slowest, $(5,7,7,7,7)$ at $a=10$, takes about 2.5 min)
- for $(7,7,7,7,7)$ at $a\le10$ (and, as a cross-check, $(5,7,7,7,9)$ and $(7,7,7,7,9)$): `gcc -O2 -DR=5 -o sectj5 ../rank5/sectj.c` and `./sectj5 17 7581718 7581719 1000000 2 10 7 7 7 7 7` (7,453 s); `python3 make_log.py data/cells_n17.txt` followed by the window log, `--`, and the three `sectj` outputs rebuilds the log
- `python3 assemble5.py` (prints the windows, the per-support factors, the regression $641.293533$ and the new target)
- `python3 -m pytest test_rank5x.py` (about 8 min; `RANK5X_FULL=1` also re-runs every production window)
