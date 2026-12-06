# Lonely runner: forced powers of odd primes in an 18-runner counterexample

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/forced-divisor17-odd.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Reviewed (2026-12-05).** Written by a research agent. An independent referee agent checked the reduction to the three searches (rebuilding all three level-27 lists from the definition), the proofs of Lemmas C, D, N and R and that N and R never remove a whole orbit together, and read `digits.c` against them. It compared `digits.c` with its own brute force on 34 small analogues (all set-equal), recomputed 660 random subtrees against the logs (0 mismatches), and ran its own plain CSP end to end at $k = 17$ on 533 random level-27 subtrees, about $4.3$ million level-81 lifts, none feasible at 729. It also checked the sharpness vectors mod 243 and 486 in exact arithmetic. No error. The label stays **computed**: outside those samples the steps $81 \to 243 \to 729$ rest on one implementation. In the table of §3.2, the level-2 count $28$ is already after the `DIG_MINVAL` drop ($64 = 28 + 36$); only the level-1 count includes nodes dropped later.

Scope: `forced-divisor17.md` proves $2^6 \mid \prod v$ for every counterexample $v$ to $\mathrm{LRC}(17)$ and fails at $3^3$ (its §4: the 3-adic lifting tree explodes at $81 \to 243$). This note treats the odd primes with a different search, and gives a plan for $2^8$. Silver's unrefereed preprint (Zenodo 10.5281/zenodo.24641893) claims $3^4$ through a lifting tree that is not published (`silver-audit-divisor.md` §1.1).

Labels follow `README.md`. Code: `computations/lonely-runner/forced17odd/`. All code is ours.

> **Second round (2026-12-06), after the review above; coordinator-checked, not refereed.** The coordinator re-ran the tests (15 passed, 2 slow skipped) and re-checked the committed logs `pass2_{A,B,C}.done.txt.gz` with separate code: every level-27 subtree occurs exactly once, the level-81 totals equal `count81.c` (and, in case C, the orbit sums do too), and no node is feasible. A full second pass with an independent program (`pass2.c`) covers all three cases completely and finds nothing feasible at 729 (§4 item 9), so the steps $81 \to 243 \to 729$ no longer rest on one implementation. The $3^5$ estimate is refined to about 90 CPU-h and was not run (§5.3). The forced divisor is unchanged.

## Summary

| statement | result | label | cost |
| --- | --- | --- | --- |
| $3^3 \mid \prod v$ | every $v \in \mathbb Z^{17}$ with no lonely time on $(1/729)\mathbb Z$ has $27 \mid \prod v$ (Theorem 1). Sharp: there are survivors on $(1/243)\mathbb Z$ and on $(1/486)\mathbb Z$ | **computed**, no hypotheses, by two independent programs in full (`digits.c`; `pass2.c`, §4 item 9); also an independent count at level 81 and two further code paths on samples (§4) | 3.9 CPU-h; second pass about 25 CPU-h |
| $3^4 \mid \prod v$ | every $v \in \mathbb Z^{17}$ with no lonely time on $(1/729)\mathbb Z$ has $81 \mid \prod v$ (Theorem 2). Sharp: survivors on $(1/243)\mathbb Z$ and $(1/486)\mathbb Z$ | **computed**, no hypotheses, by two independent programs in full (§4 item 9); same further checks as for $3^3$ | about 15 CPU-h more; second pass about 70 CPU-h |
| $3^5$ | not attempted: about 90 CPU-h by the same method, from samples (§5.3; first estimate 400) | heuristic estimate | minutes of samples |
| $3^7$, $5^4$, $7^3$, $11^2$, $13^2$, $17^2$, $19$, $23$ | **cannot** be forced on any grid $(1/M)\mathbb Z$ with $18 \nmid M$: the tight vector $(1, \dots, 17)$ survives (Proposition T) | **proved** | — |
| $5^2$, $7^2$ | not proved. Survivors on $(1/M)\mathbb Z$ for $M = 25, 125, 450$ and $M = 49, 343$. A proof of $5^2$ by this search is estimated at more than $10^4$ CPU-h (§5.2) | negative controls **computed** (brute-force checked); estimate heuristic | — |
| $11^2$, $13^2$, $17^2$, $19$, $23$ on grids with other primes | survivors at $M = 242, 338, 578$ ($p^2$ with the prime 2) and at $M = 342, 684, 414$ ($19$ and $23$ with $18 \mid M$) | negative controls **computed** | seconds |
| $2^8$ | plan and cost estimate only (§6) | heuristic | — |

**New forced divisor.** With `forced-divisor17.md` (Theorem 2 there, $2^6$) and Theorem 2 here, every counterexample to $\mathrm{LRC}(17)$ has
$$2^6 \cdot 3^4 \cdot 5 \cdot 7 \cdot 11 \cdot 13 \cdot 17 = 441{,}080{,}640 = 36 \operatorname{lcm}(2, \dots, 18) \;\Big|\; \prod_i v_i .$$
That is a factor $9$ more than the divisor $4\operatorname{lcm}(2,\dots,18)$ used in the problem file, i.e. $2\ln 3 \approx 2.1972$ off the gate target. (With Theorem 1 alone: $147{,}026{,}880$, a factor 3.) The gate-target row of the problem file is not edited here.

As in `forced-divisor17.md`, the positive results use **no hypothesis**: not $\mathrm{LRC}(m)$ for $m \le 16$, not primitivity.

## 1. Setting

We keep the definitions of `forced-divisor17.md` §1. $K = 17$; a real $t$ is a *lonely time* of $v \in \mathbb Z^{17}$ if $\|t v_i\| \ge 1/18$ for all $i$. An integer $y$ *kills* the time $s/D$ if $\|sy/D\| < 1/18$, i.e. $18\,|sy \bmod D|_{\mathrm{sym}} < D$.

For a prime $p$, an exponent $E$ and a modulus $M$, $\mathcal S(M)$ is the set of $v \in \mathbb Z^{17}$ with

- (W) no lonely time on $(1/M)\mathbb Z$: every $T/M$, $0 < T < M$, is killed by some $v_i$;
- (V) $\sum_i \min(v_p(v_i), E) < E$.

If $\mathcal S(M) = \emptyset$, then $p^E \mid \prod_i v_i$ for every $v$ with no lonely time on $(1/M)\mathbb Z$, in particular for every counterexample (`forced-divisor17.md` §1).

Three elementary facts are used throughout.

- **(F1) Residues.** Whether $v \in \mathcal S(M)$ depends only on the multiset of classes $\pm v_i \bmod M$, if in (V) the valuation of a class is read as $\min(v_p(v_i \bmod M), v_p(M), E)$. This can only lower the sum, so a search over residues that finds nothing proves $\mathcal S(M) = \emptyset$.
- **(F2) Units.** If $u$ is an integer coprime to $M$, then $v \in \mathcal S(M)$ implies $uv \in \mathcal S(M)$: multiplication by $u$ permutes the times of each denominator, and it does not change $p$-adic valuations when $p \mid M$.
- **(F3) Levels.** For $M = p^A$ the times are $s/p^b$ with $1 \le b \le A$ and $p \nmid s$ (*level* $b$). Whether $y$ kills $s/p^b$ depends only on $y \bmod p^b$.

## 2. The digit search

The lifting tree of `forced-divisor17.md` stores, level by level, all minimal partial covers. For $p = 3$ the list at $M = 243$ is too long to store. The search here is depth first and stores nothing; it works with complete residue vectors and gets its pruning from a look-ahead to the next level.

Fix $p$, $E$ and $A$, and put $M = p^A$. A *node of level* $b$ is a multiset $y$ of 17 residues mod $p^b$.

**Conditions on a node of level $b$.**

- cover($b$): every time $s/p^b$ with $p \nmid s$ is killed by some $y_i$;
- budget($b$): $\sum_i \min(v_p(y_i \bmod p^b), b, E) < E$, where $v_p(0 \bmod p^b)$ is read as $b$;
- look($b$): for every unit $s$ mod $p^b$: $\sum_i \mathrm{cap}_i(s) \ge p$. Here $\mathrm{cap}_i(s)$ is the largest number of the $p$ lifts $\tilde s \equiv s \pmod{p^b}$, $\tilde s$ mod $p^{b+1}$, that a lift $\tilde y \equiv y_i \pmod{p^b}$ can kill at level $b + 1$.

**Lemma C (capacity; proved).** Let $r$ be the symmetric residue of $y_i s$ mod $p^b$ and $c = \#\{m \in \mathbb Z : 18\,|r + p^b m| < p^{b+1}\}$.

- If $p \nmid y_i$, every lift $\tilde y$ kills exactly $c$ of the lifts of $s$. So $\mathrm{cap}_i(s) = c$.
- If $p \mid y_i$, a lift $\tilde y$ kills either all $p$ lifts of $s$ or none, and some lift kills them iff $c \ge 1$. So $\mathrm{cap}_i(s) = p$ if $c \ge 1$, and $0$ otherwise.

For $p = 3$: $c = 1$ if $6|r| < 3^b$ and $c = 0$ otherwise, so each unit coordinate is a *candidate* for a third of the times, and look($b$) says that every time has three candidates (or one non-unit candidate).

*Proof.* Write $\tilde y = y_i + p^b e$ and $\tilde s = s + p^b m$. Then $\tilde y \tilde s \equiv y_i s + p^b (e s + m y_i) \pmod{p^{b+1}}$.

1. If $p \nmid y_i$: for fixed $e$, as $m$ runs over $\mathbb Z/p$ the product runs over all $p$ lifts of $y_i s \bmod p^b$ to a residue mod $p^{b+1}$, each once. The lifts with symmetric residue below $p^{b+1}/18$ are the $r + p^b m$ counted by $c$ (they are distinct mod $p^{b+1}$, since $c \le p/9 + 1 < p$).
2. If $p \mid y_i$: the term $m y_i p^b$ vanishes mod $p^{b+1}$, so the product does not depend on $m$. As $e$ runs over $\mathbb Z/p$, $es$ runs over all residues, so the product runs over all lifts of $y_i s \bmod p^b$; one of them is killed iff $c \ge 1$. $\square$

**Lemma D (necessity; proved).** Let $v \in \mathcal S(p^A)$ and $b \le A$. Then $y = v \bmod p^b$ satisfies cover($b$) and budget($b$), and look($b$) if $b < A$.

*Proof.* cover($b$) is (W) restricted to the times of level $b$, by (F3). The sum in budget($b$) is at most the sum in (V). For look($b$) with $b < A$: fix a unit $s$ mod $p^b$. Each of its $p$ lifts is a time of level $b + 1 \le A$, so it is killed by some $v_i \bmod p^{b+1}$, and coordinate $i$ kills at most $\mathrm{cap}_i(s)$ of them. $\square$

**The search (program `digits.c`).** Starting from the single node of level $0$, the children of a node $y$ of level $a$ are the nodes $y + p^a d$, $d \in (\mathbb Z/p)^{17}$, of level $b = a + 1$ that satisfy cover($b$), budget($b$) and, if $b < A$, look($b$). They are enumerated up to the following identifications, each of which preserves membership in $\mathcal S(p^A)$:

- *order*: coordinates that agree mod $p^a$ take their digits in non-decreasing order;
- *sign*: the first non-zero digit of a coordinate is at most $(p-1)/2$ (replace $v_i$ by $-v_i$);
- *fixed coordinates* (Lemma N below);
- *residual symmetry* (Lemma R below).

The digit vectors of a node are found by a small exact search (`cspsolve`): branch on a time with few coordinates able to kill it, "coordinate $i_1$ kills it; or $i_1$ does not and $i_2$ does; …". The propagation rules are all necessary conditions:

- a time that only one coordinate can still kill forces that coordinate's digit;
- a time whose capacity sum is exactly $p$ forces every coordinate to a digit of maximal capacity;
- a time that no coordinate can kill, or whose capacity sum is below $p$, ends the branch.

By Lemma D and induction on $b$, every $v \in \mathcal S(p^A)$ has, after the identifications, its reduction mod $p^b$ among the nodes of level $b$ for every $b \le A$. Hence:

**Corollary.** If the search has no node at some level $b \le A$, then $\mathcal S(p^A) = \emptyset$. Conversely every node of level $A$ is an element of $\mathcal S(p^A)$ (look($A$) is not applied).

**Lemma N (normalisation; proved).** Let $p = 3$, $E \ge 3$, $A \ge E$ and $v \in \mathcal S(3^A)$. Then for some $k$ with $2 \le k \le E - 1$ and some integer $u$ coprime to $3$, the vector $uv \in \mathcal S(3^A)$ has a coordinate $\equiv 3^k \pmod{3^A}$. If some coordinate of $v$ has valuation exactly $2$, one can take $k = 2$.

*Proof.* The time $1/9$ is killed by $y$ iff $18\,|y \bmod 9|_{\mathrm{sym}} < 9$, i.e. iff $9 \mid y$. So some coordinate $w$ has $v_3(w) = k \ge 2$, and (V) gives $k \le E - 1$. Write $w = 3^k w'$ and choose $u$ coprime to 3 with $u w' \equiv 1 \pmod{3^{A-k}}$. By (F2), $uv \in \mathcal S(3^A)$, and $uw \equiv 3^k \pmod{3^A}$. $\square$

For $E = 3$ this gives one root case, a coordinate $\equiv 9$; the other 16 coordinates are then units, by (V). For $E = 4$ there are two root cases: a coordinate $\equiv 9$ (when some coordinate has valuation 2), or a coordinate $\equiv 27$ and no coordinate of valuation 2 (then all others are units).

**Lemma R (residual symmetry; proved).** Let the fixed coordinates be $f_1, \dots, f_n$ mod $p^A$, and let $a \ge 1$ be such that $p^A \mid f_j p^a$ for all $j$. Let $y$ be a node of level $a$ and $i_0$ the first free coordinate of $y$ (in the sorted order used by the search) that is a unit. Then every $v \in \mathcal S(p^A)$ that has the fixed coordinates and reduces to $y$ mod $p^a$ can be replaced by some $uv \in \mathcal S(p^A)$, with the same fixed coordinates and the same reduction mod $p^a$, in which a coordinate congruent to $y_{i_0}$ mod $p^a$ has digit $0$ at position $a$.

*Proof.* Take $u = 1 + p^a k$. Then $u f_j \equiv f_j \pmod{p^A}$ and $u v_i \equiv v_i \pmod{p^a}$ for all $i$, and for a unit coordinate the digit at position $a$ changes by $k\,(v_i \bmod p)$. Choose $k$ so that the digit of the coordinate $i_0$ becomes $0$; (F2) applies. Signs are not disturbed, because $u \equiv 1 \pmod p$. $\square$

In the search this is the rule "the first coordinate of the first group of free unit coordinates takes digit $0$" at every position $a$ that qualifies; within its group, $0$ is the smallest digit, so the rule is compatible with the order rule. It is applied successively at $a, a+1, \dots$; each step preserves what the earlier ones arranged, because $u \equiv 1 \pmod{p^{a}}$. With the coordinate $9$ and $A = 6$ it applies at positions $4$ and $5$; with $27$ at positions $3, 4, 5$.

## 3. Results for $p = 3$

### 3.1 $3^3$

`digits 3 3 6 9`: $p = 3$, $E = 3$, $A = 6$ ($M = 729$), one fixed coordinate $9$, split into the 6435 subtrees below the nodes of level 3.

| level $b$ | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| modulus $3^b$ | 3 | 9 | 27 | 81 | 243 | 729 |
| nodes | 2 | 36 | 6435 | 34,834,905 | 14,397,105 | **0** |

The nodes of levels 1 to 5 satisfy look($b$); those of level 5 are counted up to the residual symmetry of Lemma R (without it there are about three times as many). The run took $9.50\cdot10^9$ search nodes, 58 min on 4 cores (about 3.9 CPU-h, partly under contention). Every one of the 6435 subtrees reports no node at level 6 (`results/e3_fix9_A6.done.txt.gz`).

**Theorem 1 (computed; no hypotheses).** Every $v \in \mathbb Z^{17}$ with no lonely time on $(1/729)\mathbb Z$ has $27 \mid \prod_i v_i$. In particular $3^3 \mid \prod v$ for every counterexample to $\mathrm{LRC}(17)$, primitive or not, without assuming $\mathrm{LRC}(m)$ for any $m \le 16$.

*Proof.* Suppose $v \in \mathcal S(729)$ for $p = 3$, $E = 3$. By Lemma N we may assume a coordinate $\equiv 9 \pmod{729}$. By the Corollary of §2 (with Lemma R) the search `digits 3 3 6 9` would have a node at level 6. It has none. $\square$

**The modulus is sharp.** $\mathcal S(243) \ne \emptyset$: for example
$$(9, 1, 10, 19, 46, 58, 70, 73, 88, 94, 100, 130, 154, 187, 208, 235, 235)$$
has no lonely time on $(1/243)\mathbb Z$ and 3-adic valuation sum $2$ (brute force, `check_witness.py`). There is also a survivor on $(1/486)\mathbb Z$ (`results/witnesses.txt`), so adding the prime 2 at level 243 does not help. The search has 14,397,105 nodes at level 5; each is an element of $\mathcal S(243)$ containing the coordinate 9 (cover and budget hold at every level up to 5).

The earlier attempts (`forced-divisor17.md` §4) left $729$ undecided; the population model there predicted that $729$ closes.

### 3.2 $3^4$

By Lemma N there are two root cases, and by (V) they look as follows.

- **Case 27**: a coordinate $\equiv 27 \pmod{729}$ and no coordinate of valuation 2; then the other 16 coordinates are units. Run: `digits 3 4 6 27`, split into the 144,486 subtrees below level 3.
- **Case 9**: a coordinate $\equiv 9 \pmod{729}$; the others have valuation sum at most 1.
  - If the sum is 0, this is the search of §3.1.
  - If it is 1, there is exactly one further non-unit coordinate, of valuation 1. Run: `digits 3 4 6 9` with `DIG_MINVAL=3 DIG_MINVALLEVEL=2`, which keeps the level-9 nodes of valuation sum 3; 9009 subtrees below level 3. The dropped level-9 nodes have valuation sum 2, i.e. the 16 other coordinates are units mod 9, and their subtrees are those of `digits 3 3 6 9`.

| level $b$ | 1 | 2 | 3 | 4 | 5 | 6 | search nodes | CPU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| modulus | 3 | 9 | 27 | 81 | 243 | 729 | | |
| case 27 | 3 | 289 | 144,486 | 110,583,413 | 13,402,045 | **0** | $1.89\cdot10^{10}$ | about 7 CPU-h |
| case 9, valuation sum 3 | 3 | 28 | 9009 | 87,289,044 | 56,959,080 | **0** | $2.45\cdot10^{10}$ | about 8 CPU-h |
| case 9, valuation sum 2 (§3.1) | 2 | 36 | 6435 | 34,834,905 | 14,397,105 | **0** | $9.5\cdot10^{9}$ | 3.9 CPU-h |

Notes on the table: in case 27 the coordinate 27 kills every time of level at most 3, so the levels 1 to 3 are restricted by the look-ahead only, and Lemma R applies from position 3 on (the level-81 and level-243 counts are up to that symmetry; without it level 81 has 183,026,898 nodes). In case 9 Lemma R applies at positions 4 and 5. The level-1 and level-2 counts of the second row include nodes that are dropped later.

**Theorem 2 (computed; no hypotheses).** Every $v \in \mathbb Z^{17}$ with no lonely time on $(1/729)\mathbb Z$ has $81 \mid \prod_i v_i$. In particular $3^4 \mid \prod v$ for every counterexample to $\mathrm{LRC}(17)$, without assuming $\mathrm{LRC}(m)$ for any $m \le 16$ and without primitivity.

*Proof.* Suppose $v \in \mathcal S(729)$ for $p = 3$, $E = 4$. By Lemma N, after scaling by a unit, $v$ has a coordinate $\equiv 9$ or $\equiv 27 \pmod{729}$, as in the two cases above. By the Corollary of §2, one of the three searches of the table would have a node at level 6. None has. $\square$

This is the exponent of 3 in Silver's claimed divisor $D_2$, here with modulus $729$, without the shift lemma and without HypH. It is consistent with the audit's survivors for $3^4$ at $M \le 486$ (`silver-audit-divisor.md`), and $\mathcal S(243) \ne \emptyset$ in both cases (`results/witnesses.txt`), so 729 is again the first power of 3 that works.

## 4. Checks

The full runs of §3 use one implementation, `digits.c`. Its results are checked as follows; item 9 is a complete second pass with another program.

1. **Independent count at level 81** (`count81.c`). In discrete-log coordinates ($(\mathbb Z/81)^*/\pm1$ is cyclic of order 27, generated by 2) a level-81 node of the $3^3$ search is a multiset of 16 classes $x \in \mathbb Z/27$ such that the residues $x \bmod 9$ cover $\mathbb Z/9$, the sets $x + \{0,1,2\}$ cover $\mathbb Z/27$, and every $j \not\equiv 0 \pmod 9$ lies in at least three of the sets $x + \{0,1,2,3,8,13,16,23,24\}$. A 40-line enumeration of these multisets, sharing no code with `digits.c`, finds 109,218,510 with the cover conditions and **34,834,905** with the look-ahead as well. `digits` gives the same two numbers (with `DIG_LOOK` off and on at $A = 4$), and the 6435 subtree logs of the full run sum to 34,834,905.
2. **Second implementation on sample subtrees** (`ref_digits.c`, via `crosscheck.sh ref`). It is a plain recursion over the coordinates with every digit, no bitsets, no propagation; look($b$) is evaluated from its definition (the maximum over the next digit of the number of killed lifts), not from Lemma C. On the levels 1 to 3 it gives the same node sets (2, 36, 6435). On six subtrees (indices 0, 126, 351, 629, 1035, 1485) it gives the same numbers of nodes at level 81 and at level 243 as `digits` without Lemma R, and no node at level 729 (`results/crosscheck_e3.txt`). The tests compare the node sets themselves on four subtrees. It is about a thousand times slower, so only small subtrees were used.
3. **Third code path on a sample of the last step** (`csp.c` of `forced17/`, via `crosscheck.sh csp`). For 60 subtrees (every 107th) all 117,655 nodes of level 243 found by `digits` were given to the direct CSP with target $729$ (the coordinate 9 to precision 729, the others to precision 243). **None is feasible.** That is 0.8% of the level-243 nodes. A test also checks, on one subtree, that the level-81 nodes with a child at 243 are exactly those the CSP calls feasible at 243.
4. **Two full passes over part of the tree.** The stopped $A = 7$ run (§7), made with an earlier version of the program (no residual symmetry, generic capacity counter), covered 1636 subtrees. On all of them the level-81 counts agree with the final run, and it found no node at level 729 either, searching that level with cover and budget only.
5. **Lemma R on full orbits.** For one subtree the level-243 nodes with and without the residual-symmetry rule were compared: the first set is contained in the second, and it meets every orbit of the nine units $u \equiv 1 \pmod{27}$ that fix the coordinate 9 mod 243 (a test; the same comparison was run once for the root cases $9$ and $27$ of $3^4$, with no orbit missed).
6. **Options.** Switching off the fast capacity counter, the tight-capacity rule or the capacity branching does not change any count (a test).
7. **Negative controls.** Every survivor quoted in this note is checked by brute force over all $T \in \mathbb Z/M$ (`check_witness.py`), and the lcm powers $2^4, 3^2, 5, 7, 11, 13, 17$ close at $M = p^E$ while one step less does not (a test).

8. **The same checks for $3^4$.**
   - Level 81: `count81.c` (modes 3 and 21) counts 183,026,898 nodes for case 27 and 87,289,044 for case 9 with valuation sum 3; `digits` without Lemma R gives the same numbers (`results/count81_e4.txt`), and the 9009 subtree logs of the case-9 run sum to 87,289,044.
   - `ref_digits` agrees with `digits` on five subtrees of each case (level-81 and level-243 counts, and no node at 729): `results/crosscheck_e4_fix27.txt`, `results/crosscheck_e4_fix9.txt`.
   - The direct CSP finds **none** of 133,071 sampled level-243 nodes of case 27 (1549 subtrees, 1.0%) and none of 755,462 of case 9 (120 subtrees, 1.3%) feasible at 729.
   - The split of case 9 by valuation is tested: at the levels 2 and 3 the nodes of `digits 3 4 . 9` are those with valuation sum 3 plus those of `digits 3 3 . 9`.
   - Three subtrees of each merged log are recomputed in the tests.

9. **A full independent second pass** (`pass2.c`; second round, after the review). The program is written from the definitions and shares no code with `digits.c`: it uses neither the look-ahead (Lemmas C, D) nor Lemma R nor the digit CSP. By Lemma N and condition (V), a vector of $\mathcal S(729)$ with $E \le 4$ is, up to signs, order and one unit factor, of one of three shapes: (A) a coordinate $9$ and 16 units; (B) a coordinate $9$, a coordinate $3z$ with $z$ a unit, and 15 units; (C) a coordinate $27w$ with $w$ a unit, and 16 units. Shape A covers $3^3$ and the part of $3^4$ with valuation sum 2. For each shape the program enumerates every cover-only node of level 27 (the "subtrees"), every cover-only lift to level 81, and decides each level-81 node by an exact search for lifts mod $729$ killing all 324 times of denominator $243$ and $729$. In case C the unit factor is not spent on the coordinate of valuation 3: $w$ stays free, and only the level-81 nodes whose 16 units are lexicographically least in their orbit under the 27 units of $(\mathbb Z/81)^*/\pm1$ are searched; each such node logs its orbit size.

   | case | subtrees | level-81 nodes | searched | feasible at 729 | search nodes |
   | --- | --- | --- | --- | --- | --- |
   | A | 6435 | 109,218,510 | 109,218,510 | **0** | $1.84\cdot10^{11}$ |
   | B | 9009 | 259,506,531 | 259,506,531 | **0** | $3.60\cdot10^{11}$ |
   | C | 735,471 | 515,266,974 | 19,083,962 | **0** | $2.67\cdot10^{11}$ |

   The level-81 totals are those of `count81.c` (item 1 and item 8; a third enumeration). In case C the orbit sizes of the searched nodes sum to 515,266,974 and $27 \cdot 19{,}083{,}962 = 515{,}266{,}974$, so every orbit is free and none was dropped. So $\mathcal S(729) = \emptyset$ for $E = 3$ and $E = 4$ by a second program: this confirms Theorems 1 and 2 in full, not on samples. Cost: about 95 CPU-h. Positive control for the exact search: asked for the times of denominator $243$ only, it finds the same 276 feasible nodes among the 1407 of one subtree as `csp.c` (a test); any feasible answer at $729$ would have been re-checked by brute force before being reported. Tests recompute two subtrees of each case and re-check the merged logs.

What is **not** checked: both passes are programs run once on one machine; there is no certificate that a small checker could verify, and the proofs of Lemma N and of the reduction to the three shapes are shared by both passes (they were re-derived by the referee). The label of Theorems 1 and 2 stays **computed**, now by two independent programs over the whole search.

## 5. What cannot be forced, and negative controls

### 5.1 The tight vector

**Proposition T (proved).** The lonely times of $(1, 2, \dots, 17)$ are exactly $t \equiv k/18 \pmod 1$ with $\gcd(k, 18) = 1$. Hence for every $M$ with $18 \nmid M$ the vector $(1, \dots, 17)$ has no lonely time on $(1/M)\mathbb Z$.

*Proof.* Let $t$ be lonely. The 18 points $0, t, 2t, \dots, 17t$ of $\mathbb R/\mathbb Z$ have pairwise distances $\|(i - j)t\|$ with $1 \le |i - j| \le 17$, all at least $1/18$. Eighteen points on a circle of length 1 with pairwise distances at least $1/18$ are equally spaced, so $\{0, t, \dots, 17t\} = \tfrac{1}{18}\mathbb Z/\mathbb Z$ and $t = k/18$ with $\gcd(k, 18) = 1$. Conversely such $t$ are lonely. If $k/18 \in (1/M)\mathbb Z$ with $\gcd(k, 18) = 1$, then $18 \mid M$. $\square$

**Consequence.** On a grid with $18 \nmid M$, condition (W) alone can never force $p^E$ with $E > v_p(17!)$: the tight vector satisfies (V) for such $E$. Since $v_3(17!) = 6$, $v_5(17!) = 3$, $v_7(17!) = 2$, $v_{11} = v_{13} = v_{17} = 1$ and $v_{19} = v_{23} = 0$:

- $3^7$, $5^4$, $7^3$, $11^2$, $13^2$, $17^2$, $19$ and $23$ are not forced on any grid $(1/M)\mathbb Z$ with $18 \nmid M$, in particular on no prime-power grid;
- the 3-adic method of this note can reach at most $3^6$, and the 2-adic one at most $2^{15}$.

On grids with $18 \mid M$ the tight vector does have lonely times. There we only have examples:

| target | grid $M$ | survivor found by | 
| --- | --- | --- |
| $19$ | $342 = 18\cdot19$, $684$ | `cover` |
| $23$ | $414 = 18\cdot23$ | `cover` |
| $11^2$, $13^2$, $17^2$ | $242$, $338$, $578$ ($2p^2$) | `cover` |
| $5^2$ | $450 = 18 \cdot 25$ | `cover` |

All are checked by brute force (`results/witnesses.txt`, `check_witness.py`). For $19$ and $23$ this is expected: by Lemma N of `small-primes.md`, a prime $p$ whose covering number is at most $15$ has vectors without a grid witness on $(1/lp)\mathbb Z$ for every $l$, and $\tau_{17}(19) = 9$, $\tau_{17}(23) = 11$ (each class covers one time). So $19$ and $23$ cannot be forced by (W) on any grid $(1/(19l))\mathbb Z$, $(1/(23l))\mathbb Z$ with $19 \nmid l$, resp. $23 \nmid l$. Forcing them needs the gate machinery (shift lemma, gcd clause, Remark L of `midprimes17.md`), which assumes the lower cases of the conjecture; that is the subject of `small-primes.md` and the gate notes, and is not attempted here.

### 5.2 $5^2$ and $7^2$

Not proved. Survivors (brute-force checked):

- $5^2$: $M = 25$, $125$ and $450$;
- $7^2$: $M = 49$ and $343$.

The digit search does not scale to $p = 5$. With the coordinate $5$ fixed, the level-25 list has 5005 nodes. Three of them were expanded: they have 285,788, 660,435 and 435,676 children at level 125 (with look-ahead), which suggests about $2\cdot10^9$ nodes at level 125. One small subtree (1794 nodes at level 125) took 125 s to refute at level 625, about 70 ms per level-125 node, because each node has $5^{16}$ digit vectors. That extrapolates to more than $10^4$ CPU-h, and the heuristic of `forced-divisor17.md` §5 puts the closing modulus at $3125$, not $625$. For $p = 7$ it is worse. **Failed route**; the survivors above are the negative controls.

### 5.3 $3^5$ and beyond

The root cases for $3^5$ are a coordinate $\equiv 9$, $27$ or $81$. **Not run.**

*First estimate.* One subtree in 20,000 was run for each ($A = 6$): 7.8 s, 9.1 s and 55 s, with no node at level 6. That scales to about 43, 50 and 305 CPU-h.

*Refined estimate (second round).* Two savings. (i) The valuations of all coordinates are known at level 2, and the nodes with valuation sum at most 3 are exactly the nodes of the $3^4$ searches, already empty at 729; only valuation sum 4 is new (`DIG_MINVAL=4` for the root 9, `DIG_MINVAL=3` for the root 27). (ii) For the root 81 all other coordinates are units, and $81w$ kills every time of denominator at most $81$ and no time of denominator $243$ or $729$, whatever the unit $w$; so the whole unit group acts, and the nodes of level 3 can be taken up to it (`DIG_UNITSONLY=1 DIG_CANON=4`: 81,719 orbit representatives instead of 735,471 nodes, exactly one per orbit, checked on the full level). Samples of one part in 2000, with no node at level 6 in any: about 14, 23 and 55 CPU-h, **about 90 CPU-h in all**. This is a **heuristic** estimate; the job list is `jobs_e5.txt`. Whether $729$ closes $3^5$ is not known. By Proposition T, $3^6$ is the last exponent this method could reach.

## 6. Plan and cost estimate for $2^8$

Not run, as instructed; the $2^7$ step is being run by another session and is not touched here. What follows is a **heuristic** estimate from small samples made with the unchanged `lift3` of `forced17/`, in a scratch directory.

**Measured for $E = 8$.**

- The chain to $M = 64$ is immediate: $1, 1, 1, 1, 2, 197$ orbits at $M = 2, \dots, 64$ (for $E = 5, 6, 7$ the list at 64 has $7, 36, 104$).
- Step $64 \to 128$ on every 10th parent (20 of 197): $6.0\cdot10^7$ DFS nodes, 282 CPU-s, 1,876,943 distinct children. So the full step costs about 50 CPU-min, and the list at 128 has between $1.9\cdot10^6$ and $1.9\cdot10^7$ orbits, depending on how much the children of different parents coincide. At $E = 7$ the list at 128 has 758,746 orbits.
- Step $128 \to 256$: a first sample of 470 parents (every 4000th of the sample list) did not finish in 90 min on a shared core and was stopped. Twelve single parents spread over the list, each capped at $3\cdot10^7$ DFS nodes: eleven took between $6$ and $3\cdot10^5$ DFS nodes (under 0.5 s), and one, a node with only 12 elements, hit the cap after 40 s. The cost is heavy-tailed and dominated by the nodes with few elements, which leave several coordinates free. In the sample list 0.9% of the nodes have at most 13 elements, 4.3% have 14, 18% have 15, 40% have 16 and 37% have 17.

**Estimate.** Even counting the capped parent at its cap, the mean is at least 3.4 CPU-s per parent, against 0.3 s at $E = 7$. With $2\cdot10^6$ to $2\cdot10^7$ parents, the step $128 \to 256$ at $E = 8$ costs **at least $2\cdot10^3$ to $2\cdot10^4$ CPU-h**, and probably several times more, since the capped parent is only a lower bound and twelve parents are a very small sample. That is one to two orders of magnitude above the 65 CPU-h estimated for $E = 7$, and too much for one machine.

**Plan.**

1. *Wait for $2^7$.* Its actual cost and the size of its list at 256 calibrate everything below; the $E = 7$ estimate itself has a factor-3 uncertainty (`forced-divisor17.md` §5).
2. *Do not lift the few-element nodes directly.* The expensive parents are the nodes with few elements. Two remedies, both sound:
   - split such a node into its completions by one further class mod 128 (a case split on a free coordinate, in the spirit of the root cases of Lemma N), so that every parent has at least 16 elements;
   - or filter first with the direct CSP: a node of 128 without an extension to $\mathcal S(512)$ can be dropped (as in `forced-divisor17.md` §3.3 for $256 \to 512$). Measured there: 0.16 s per 17-element node and about 7 s per 15-element node for the double step, so this only pays if most nodes are infeasible.
3. *Add a look-ahead to the tree.* The capacity condition of §2 (Lemma C) is a necessary condition on a partial cover: for $p = 2$ every time of level $b$ needs two candidate coordinates for its two lifts, and coordinates not yet in the node count as candidates for everything. At $p = 3$ this look-ahead cut the level-81 list from $1.09\cdot10^8$ to $3.5\cdot10^7$ and the level-243 list by about two orders of magnitude; for $p = 2$ it is weaker (two lifts instead of three), and its effect on the tree is not measured.
4. *Use the symmetry that is left.* Lemma N has a 2-adic form: the times $1/2, \dots, 1/16$ force a coordinate divisible by 16, so one may fix a coordinate $\equiv 2^k$, $4 \le k \le E - 1$, and then Lemma R applies. The lifting tree instead canonicalises under all units, which is at least as strong; nothing to gain there.
5. *Resumable parts.* With `run_parts.sh` (parts of at most 2 h) the step parallelises trivially; at $10^4$ CPU-h it needs about 100 machines of this size for a day.

The digit search of this note is **not** a route to $2^8$: complete residue vectors are far too many for $p = 2$ (§7).

**Closing modulus.** For $E = 5$ and $6$ the tree closes at 1024, with 2 and 27 nodes left at 512. If the pattern persists, $E = 8$ also closes at 1024, and the steps after 256 cost minutes with the CSP filter. This is a guess. The survivors of `silver-audit-divisor.md` show only that $M = 256$ is not enough.

## 7. Failed routes (kept)

- **Domain-splitting search over full classes (`cover.c`).** A direct search for 17 classes mod $M_t$, branching on "the domain of coordinate $i$ lies in the kill set of time $t$", with a counting bound per denominator. It answers small and satisfiable instances at once (all the mixed-grid survivors of §5.1 come from it) and re-proves the lcm powers, but from the root at $M_t = 729$ ($p = 3$, $E = 3$) it was not decided in $3\cdot10^6$ nodes (70 s), with or without the coordinate 9 fixed. It has no look-ahead between levels. Kept as the tool for mixed grids.
- **Digit search without the exact capacity of the fixed coordinate.** The first version let the fixed coordinate 9 take any lift in look($b$). It was sound but weaker: 45,607,932 nodes at level 81 instead of 34,834,905.
- **Target $2187$ without Lemma R.** The first full run aimed at $A = 7$ (levels up to 5 without residual symmetry, level 6 searched without look-ahead to count the elements of $\mathcal S(729)$). It was stopped after 1636 of 6435 subtrees (45 min on 4 cores, $5.7\cdot10^9$ search nodes), with no node at level 6, when Lemma R made the $A = 6$ run three times cheaper. Its partial log is kept as a cross-check (§4).
- **Digit search for $p = 2$.** For $E = 5$ with the coordinate 16 fixed, the levels have 4, 4, 33, 165, 6435, 1,155,585 and 283,707,648 nodes at $M = 2, \dots, 128$, and level 256 was not finished in $2\cdot10^8$ search nodes. Complete residue vectors are far more numerous than the reduced partial covers of the lifting tree (15,126 orbits at 128), and with $p = 2$ the look-ahead is weak. The lifting tree of `forced-divisor17.md` is the better method for $p = 2$.
- **Digit search for $p = 5$** (§5.2).
- **First orbit rule of the second pass, case C (a bug, found by the merge check).** The first version of `pass2.c` compared the sorted images of a node with the node in its mod-27 order, not sorted. It searched only 10,252,887 nodes, fewer than $515{,}266{,}974/27$, so whole orbits were dropped and its "nothing feasible" proved nothing for them. The check in the merge script that at least one node in 27 is searched caught it; the node is now sorted first, every searched node logs its orbit size, and the merge demands that the sizes sum to the level-81 count. Case C was rerun in full; cases A and B do not use the rule.
- **A plain second implementation for whole runs.** `ref_digits.c` needs minutes for one small subtree; it is used on samples only (§4).

## 8. Files

All under `computations/lonely-runner/forced17odd/`.

| file | role |
| --- | --- |
| `digits.c` | the digit search of §2; options in its header comment |
| `run_part.sh`, `merge_done.py` | one resumable part of a split run; merge and completeness check of the per-subtree logs |
| `ref_digits.c` | second implementation of one level (plain recursion, look-ahead from its definition), for samples |
| `count81.c` | independent count of the level-81 nodes in discrete-log coordinates |
| `pass2.c`, `merge_pass2.py` | the independent second pass of §4 item 9; merge and checks of its logs (`results/pass2_A`, `_B`, `_C` `.done.txt.gz`: subtree, level-81 nodes, searched, feasible, search nodes, and in case C the orbit sizes) |
| `queue_worker.sh`, `run_batch.sh`, `jobs_pass2.txt`, `jobs_e5.txt` | resumable job queue; the jobs of the second pass; the jobs for $3^5$ (not run) |
| `cover.c` | direct search over classes mod any $M_t$ (mixed grids, witnesses) |
| `check_witness.py` | brute-force test of (W) and (V) |
| `test_forced17odd.py` | tests; `python3 -m pytest computations/lonely-runner/forced17odd/test_forced17odd.py` |
| `results/*.done.txt.gz` | merged per-subtree logs of the full runs: subtree index, search nodes, nodes per level |
| `results/witnesses.txt` | the negative controls |
| `results/crosscheck_e3.txt`, `results/e3_fix9_A7_partial.done.txt.gz` | output of `crosscheck.sh` for §4 items 2 and 3; log of the stopped $A = 7$ run (§4 item 4) |

**Provenance of the merged logs.** Each run was started as 4 or 8 parts with `run_part.sh TAG PART NPARTS 3 <digits arguments>` (split below level 3) and merged with `merge_done.py TAG NSUB`. The binary was built with `gcc -O2 -march=native` from `digits.c` as first committed in `3863d58` on branch `claude/forced-odd` (merged to `main` through PR #132), except that the `DIG_MAXLEVEL` option was added to the source after the binary was built; it changes nothing unless set. The tests recompute sample subtrees of every log with the committed source.

| log (`results/…done.txt.gz`) | command of part $i$ | subtrees | SHA-256 of the uncompressed merged log |
| --- | --- | --- | --- |
| `e3_fix9_A6` | `DIG_PRINT=20 ./run_part.sh e3_fix9_A6 i 4 3 3 3 6 9` | 6435 | `b7c3324eec9739dc5dbd2565f9fe6f848945e2422fb452698b4481e1d8cc0247` |
| `e4_fix27_A6` | `DIG_PRINT=20 ./run_part.sh e4_fix27_A6 i 8 3 3 4 6 27` | 144,486 | `e697ff235ba47c9a38e529b4080e17e5bd6aba35589fb9ea01520bddde0a29d6` |
| `e4_fix9v3_A6` | `DIG_MINVAL=3 DIG_MINVALLEVEL=2 DIG_PRINT=20 ./run_part.sh e4_fix9v3_A6 i 8 3 3 4 6 9` | 9009 | `04e660ef78d5c0dd555ca8e5ac03a3ef617a8558669f57577c4d7e81aabf95c4` |
| `e3_fix9_A7_partial` | `DIG_NOLOOKLEVEL=6 DIG_PRINT=20 ./run_part.sh e3_fix9_A7 i 4 3 3 3 7 9`, stopped; earlier build of `digits.c` (before Lemma R and the fast capacity counter; not committed) | 1636 of 6435 | — |



**Provenance of the second pass.** Built with `gcc -O2 -march=native` from `pass2.c`; run through `queue_worker.sh jobs_pass2.txt` on branch `claude/forced-odd-pass2`; merged with `merge_pass2.py CASE`. Cases A and B ran the source of commit `88d9224`, case C the source of commit `a35ff9b` (the orbit fix of §7, which changes case C only). The test options `PASS2_ONLY243` and `PASS2_PRINT` were added afterwards and change nothing unless set.

| log (`results/…done.txt.gz`) | command of part $i$ | subtrees | SHA-256 of the uncompressed merged log |
| --- | --- | --- | --- |
| `pass2_A` | `./pass2 A i 48 results/pass2_A.parti.done` | 6435 | `593cdc754082a429f6caca97ffef0176d2384e24e4d594c66bec1dfdc535cc94` |
| `pass2_B` | `./pass2 B i 96 results/pass2_B.parti.done` | 9009 | `3095a408e6c7e839466e1bc7c2404b3fc76e5e68a81071f40cafa09c0e21301a` |
| `pass2_C` | `./pass2 C i 16 results/pass2_C.parti.done` | 735,471 | `afbf950353aecb1e4b2bdbe7bb58d874eeb75cfabc15457237804adbdc60ee52` |

## 9. Sources

- `notes/lonely-runner/forced-divisor17.md`: definitions, the $2^6$ result, the failed 3-adic tree.
- `notes/lonely-runner/silver-audit-divisor.md`: Silver's claim $2^8 \cdot 3^4$ and its unpublished trees; survivors for $3^4$ up to $M = 486$ under the extra conditions (P), (S).
- `notes/lonely-runner/small-primes.md` (Lemma N, covering numbers) and `midprimes17.md` (Remark L), for §5.1 only.
- D. H. Silver, Zenodo 10.5281/zenodo.24641893, v1.0.1, 2026-11-29, unrefereed. Read as data only, through the audit note.
- No external theorem is used. Nothing about $\mathrm{LRC}(m)$, $m \le 16$, enters any statement proved here.
