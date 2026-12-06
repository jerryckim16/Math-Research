# Lonely runner: the small gates 31, 53, 71 for 18 runners, by our own lifting tree

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/small-gates17.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Reviewed (2026-12-06).** Written by a research agent. An independent referee agent checked the reduction, the parent rule and Lemmas 1–3, Lemma NG and the tight closure, and the code, and found no error. It wrote its own tree with no parent rule (`gtree.cpp`, not in the repository) that reproduces the open-node files of `mclift` **at every level for $q = 31$**, and the last two steps for $q = 53$ and $71$ from the full open lists (earlier levels on samples). It also brute-forced the final step over all $2^{17}$ lifts, re-checked $H(17,Q)$ at $Q = 496, 424, 568$ (and $992, 848, 1136$) by its own SAT encoding, and found agreement with direct enumeration on 15 small analogues ($k = 3..6$). It proved that a cover is shift-closed whenever a minimal subcover of its reduction is, so the open sets, and hence the match with Silver's counts, do not depend on the parent rule. Two clarifications from the review: (i) Lemma T is used at every level with $N_j \ge 336$; a tight orbit in $v$ at such a level reduces to a tight orbit at the first level $\ge 336$, so $H(17,Q)$ at that one level suffices. (ii) Reading Silver's nodes as the open ones is an inference from the counts (his code was not read), and the shift test was adjusted after a mismatch at $N = 124$ (§7), so that level is not a blind prediction. Label: **computed**; for $q = 31$ two full implementations agree, for 53 and 71 the middle levels rest on `mclift`, Silver's counts and samples.

Scope: $\mathrm{LRC}(17)$ (17 speeds, 18 runners). A gate $q$ is *closed* if $q \mid v_1\cdots v_{17}$ for every counterexample $v$. D. H. Silver's unrefereed preprint (Zenodo 10.5281/zenodo.24641893, v1.0.1) closes the small primes $31, 53, 71$ by a lifting tree of minimal witness-free sets. Our audit reproduced only its level 0 (`silver-audit-divisor.md` §3). Here we close the three gates with our own code and our own proof of the tree invariant.

Labels follow `README.md`. Code: `computations/lonely-runner/smallgates17/`. All code is ours. Silver's paper and replay logs were read as data only; none of his code was run. His canonical-parent rule is not used: it is specified only in his C++, which we did not read. Ours is defined and proved in §3.

## Summary

| gate | chain | result | hypotheses | label | CPU |
| --- | --- | --- | --- | --- | --- |
| $31$ | $31\cdot2^j$, $j \le 6$ | the tree is empty at $N = 1984$; 306 open nodes at $N = 992$ | $\mathrm{LRC}(m)$ for $m \le 16$; $H(17, 496)$ | **computed** | 8 min |
| $53$ | $53\cdot2^j$, $j \le 6$ | the tree is empty at $N = 3392$; one open node at $N = 1696$ | $\mathrm{LRC}(m)$ for $m \le 16$; $H(17, 424)$ | **computed** | 31 min |
| $71$ | $71\cdot2^j$, $j \le 5$ | the tree is empty at $N = 2272$; 991 open nodes at $N = 1136$ | $\mathrm{LRC}(m)$ for $m \le 16$; $H(17, 568)$ | **computed** | 20 min |

**Theorem (computed).** Assume $\mathrm{LRC}(m)$ for all $m \le 16$. Then $31\cdot53\cdot71 \mid v_1\cdots v_{17}$ for every counterexample $v$ to $\mathrm{LRC}(17)$.

- $H(17, Q)$ is the tight statement of `silver-audit-divisor.md` §2.1. It is not an open hypothesis: the audit computed it for all $336 \le Q \le 1620$ by exact SAT (§2.3 there), and the three values used here are re-checked in our tests.
- Primitivity is not a hypothesis of the theorem. It is used inside the proof and removed at the end (§3, proof of Theorem 1).
- Our per-level node counts **equal Silver's at every level of all three trees** (§5). The two programs are independent, so this is strong evidence for both. It also tells us what his nodes are: unit orbits of minimal covers that are open in the sense of §2.
- What would lift the label to "certificate-checked": a second full implementation of the tree at the peak levels. We have independent checks at the small levels and at the tail (§6), and the agreement with Silver's counts in between.

The three gates are worth $\ln(31\cdot53\cdot71) \approx 11.667$ nats of gate target. This note does not edit the target; that is the coordinator's call.

## 1. Definitions

Throughout, $K = 17$. For $v \in \mathbb Z^{17}$, a real $t$ is a *lonely time* if $\lVert t v_i \rVert \ge 1/18$ for all $i$. A *counterexample* is a $v \in \mathbb Z_{>0}^{17}$ with no lonely time. It is *primitive* if $\gcd(v) = 1$.

Fix an odd prime $q$ and put $N_j = q\cdot2^j$. Let $N$ be one of the $N_j$.

- **Classes.** A *class* mod $N$ is an integer $y \in [1, N/2]$, standing for $\{y, -y\}$ mod $N$. We only use classes with $q \nmid y$. The class of an integer $x$ with $q \nmid x$ is the $y$ with $x \equiv \pm y \pmod N$.
- **Times.** The *times* of $N$ are $T = 1, \dots, \lfloor N/2 \rfloor$, standing for $t = \pm T/N$. Up to sign these are all of $(1/N)\mathbb Z$ mod $1$ except $0$.
- **Kills.** A class $y$ *kills* $T$ if $\lVert yT/N \rVert < 1/18$, i.e. $18\,\lvert yT \bmod N\rvert_{\mathrm{sym}} < N$. This does not depend on the signs of $y$ and $T$.
- **Covers.** A *cover* at $N$ is a set of at most $17$ classes that kills every time of $N$. It is *minimal* if no proper subset is a cover. $\mathcal C(N)$ is the set of minimal covers at $N$.
- **Units.** The units of $\mathbb Z/N$ act on classes, on times and on covers: $y$ kills $T$ iff $uy$ kills $u^{-1}T$. So $u\,\mathcal C(N) = \mathcal C(N)$.
- **Canonical form.** $\mathrm{canon}(A)$ is the lexicographically smallest sorted tuple among the $uA$, $u$ a unit. Two covers of the same size are in the same unit orbit iff they have the same canonical form.
- **Reduction.** For $A' \in \mathcal C(2N)$, the set $A' \bmod N$ of the classes mod $N$ of its elements is a cover at $N$: the time $T$ of $N$ is the time $2T$ of $2N$, and $y$ kills $2T$ at $2N$ iff $y \bmod N$ kills $T$ at $N$. The class $a$ mod $N$ has exactly two *lifts* mod $2N$, the classes $a$ and $N - a$.

**Lemma 0.** Let $v \in \mathbb Z^{17}$ have no lonely time in $(1/N)\mathbb Z$ and $q \nmid v_i$ for all $i$. Then the set $Y_N(v)$ of the classes of the $v_i$ mod $N$ is a cover at $N$, so it contains a minimal cover.

*Proof.* A time $T$ is killed by the class of $v_i$ iff $\lVert v_i T/N \rVert < 1/18$. If no class of $v$ killed $T$, then $T/N$ would be lonely. $\square$

**The plain tree never ends.** If $A$ is a minimal cover at $N$, then $2A$ is a minimal cover at $2N$: the class $2a$ kills $T$ at $2N$ iff $a$ kills $T$ at $N$. Also $\{1, \dots, 17\}$ is a cover at every $N > 34$ with $18 \nmid N$. Indeed, let $t$ be lonely for $(1, \dots, 17)$. For $0 \le i < i' \le 17$ the points $it$ and $i't$ differ by $(i' - i)t$ with $1 \le i' - i \le 17$, so they are at distance at least $1/18$ on the circle. Eighteen points at pairwise distance at least $1/18$ are equally spaced, so $t = k/18$ with $\gcd(k, 18) = 1$, and this is not in $(1/N)\mathbb Z$. So $\mathcal C(N_j) \ne \emptyset$ for all $j$, and a gate cannot be closed by the grid alone. Two further conditions are needed.

## 2. Closed nodes

Let $A \in \mathcal C(N_j)$ with $n = \lvert A\rvert$. We say that $v \in \mathbb Z^{17}$ *contains* $A$ if $A \subseteq Y_{N_j}(v)$. Then $v$ has $n$ distinct coordinates whose classes are the elements of $A$, and $17 - n$ *free* coordinates.

**Shift closure.** For $d \ge 2$ and an integer $x$ put $g = \gcd(x, d)$ and

$$\mathrm{cost}_d(x) = g\left\lceil \frac{2d}{18g} \right\rceil \text{ if } d \nmid x, \qquad \mathrm{cost}_d(x) = 0 \text{ if } d \mid x .$$

Lemma NG (`structure.md` §4, proved there; it is Allikvere's weighted shift lemma and Silver's Lemma A.2) says, for $k = 17$: assume $\mathrm{LRC}(m)$ for all $m < 17$, let $u \in \mathbb Z_{>0}^{17}$, $d \ge 2$, $E = \{i : d \nmid u_i\}$ with $1 \le \lvert E\rvert < 17$. If $\sum_i \mathrm{cost}_d(u_i) < d$, then $u$ has a lonely time.

For $d = 2^e$ with $1 \le e \le j$, $\mathrm{cost}_d(x)$ depends only on the *type* $\min(v_2(x), j)$ of $x$. The types of the elements of $A$ are determined by their classes, since $d \mid N_j$. The node $A$ is **shift-closed** if for every choice of types $\tau_1, \dots, \tau_{17-n} \in \{0, \dots, j\}$ for the free coordinates there is an $e \in \{1, \dots, j\}$ with

$$\sum_{a \in A} \mathrm{cost}_{2^e}(a) + \sum_{i} \mathrm{cost}_{2^e}(2^{\tau_i}) < 2^e .$$

**Lemma S.** Assume $\mathrm{LRC}(m)$ for all $m \le 16$. No primitive counterexample contains a shift-closed node.

*Proof.* Let $v$ contain $A$, and let $\tau_i$ be the types of its free coordinates. Take $e$ as above and $d = 2^e$. Then $\sum_{i=1}^{17} \mathrm{cost}_d(v_i) < d$. Let $E = \{i : d \nmid v_i\}$.
- If $E = \emptyset$, then $d$ divides every $v_i$, so $v$ is not primitive.
- Otherwise each $i \in E$ costs at least $2d/18$, so $\lvert E\rvert < 9$. Lemma NG applies, and $v$ has a lonely time. $\square$

Divisors $d$ of $N_j$ with $q \mid d$ are not used: no coordinate is divisible by $q$, so the cost sum is at least $17\cdot 2d/18 > d$.

**Tight closure.** The node $A$ is **tight-closed** if $n = 17$, $N_j \ge 336$ and $\mathrm{canon}(A) = (1, 2, \dots, 17)$, i.e. $A = b\cdot\{1, \dots, 17\}$ for a unit $b$ mod $N_j$.

**Lemma T.** Assume $H(17, N_j)$. No primitive counterexample contains a tight-closed node.

*Proof.* If $v$ contains $A$, then $v_i \equiv b\,\varepsilon_i\,\sigma(i) \pmod{N_j}$ for signs $\varepsilon_i$ and a permutation $\sigma$. This is the hypothesis of Corollary 4 of `silver-audit-divisor.md` §2.1 with $Q = N_j$. Its conclusion is that $v$ has a lonely time or is not primitive. $\square$

$H(17, Q)$ is the statement: for $d = 2$ and $d = 9$, every $m \in (\mathbb Z/d)^{17}$ for which $(i + Qm_i)_i$ has no lonely time on $(1/(dQ))\mathbb Z$ is diagonal. The audit computed it for all $Q \ge 336$ (exact SAT up to 1620, interval model beyond). Our trees use it at one modulus each: $Q = 496$, $424$, $568$.

A node is **closed** if it is shift-closed or tight-closed, and **open** otherwise. Both conditions are invariant under units: a unit of $\mathbb Z/N_j$ is odd, so it preserves types, and it preserves canonical forms.

## 3. The tree

**Parents.** For $A' \in \mathcal C(2N)$ let $B = A' \bmod N$, a cover at $N$. Let $\Pi(A')$ be the set of minimal subcovers $C \subseteq B$ that have the largest size among the minimal subcovers of $B$ and, among those, the smallest canonical form. $\Pi(A')$ is non-empty, and all its members lie in one unit orbit.

**Lemma 1 (equivariance).** For a unit $u$ mod $2N$: $\Pi(uA') = u\,\Pi(A')$.

*Proof.* $(uA') \bmod N = uB$, the minimal subcovers of $uB$ are the $uC$, and $uC$ has the size and the canonical form of $C$. $\square$

**Hereditarily open nodes.** $\mathcal H_0$ is $\mathcal C(q)$. For $j \ge 1$, $\mathcal H_j$ is the set of open $A' \in \mathcal C(N_j)$ with $\Pi(A') \subseteq \mathcal H_{j-1}$. By Lemma 1 and the invariance of openness, each $\mathcal H_j$ is a union of unit orbits. Since $\Pi(A')$ lies in one orbit, "$\Pi(A') \subseteq \mathcal H_{j-1}$" is the same as "$\Pi(A')$ meets $\mathcal H_{j-1}$".

**The visited sets.** $V_0$ has one element of each unit orbit of $\mathcal C(q)$. Given $V_{j-1}$, each $A \in V_{j-1}$ that is open is *expanded*: the program lists all $A' \in \mathcal C(N_j)$ with $A \in \Pi(A')$ (the *children* of $A$) and keeps one of them from each unit orbit. $V_j$ is the set of all children kept. Closed nodes are counted but not expanded.

**Lemma 2 (invariant).** $V_j$ contains exactly one element of each unit orbit of the set $\mathcal H_j^+$ of all $A' \in \mathcal C(N_j)$ with $\Pi(A') \subseteq \mathcal H_{j-1}$ (for $j = 0$: of $\mathcal C(q)$). In particular the open elements of $V_j$ represent every orbit of $\mathcal H_j$.

*Proof.* Induction on $j$; $j = 0$ holds by definition. Let $j \ge 1$.

*Every orbit is met.* Let $A' \in \mathcal H_j^+$ and $C \in \Pi(A')$. Then $C \in \mathcal H_{j-1}$, so by induction $gC \in V_{j-1}$ for a unit $g$ mod $N_{j-1}$, and $gC$ is open. The reduction $(\mathbb Z/2N)^\times \to (\mathbb Z/N)^\times$ is onto (if $N = q$ and $g$ is even, use $g + q$), so $g$ lifts to a unit mod $N_j$. By Lemma 1, $gC \in \Pi(gA')$. So $gA'$ is a child of $gC$, and a member of its orbit is kept.

*Only these.* A child $A'$ of an open $A \in V_{j-1}$ has $A \in \Pi(A')$ with $A \in \mathcal H_{j-1}$, so $A' \in \mathcal H_j^+$.

*Exactly once.* Let $A', A'' = uA'$ both be in $V_j$, children of $A_1, A_2 \in V_{j-1}$. Then $A_1 \in \Pi(A')$ and $A_2 \in \Pi(uA') = u\Pi(A')$, so $A_1$ and $A_2$ lie in one orbit. By induction $A_1 = A_2$. Then $A'$ and $A''$ are children of the same node in the same orbit, and only one was kept. $\square$

"Exactly once" is not needed for Theorem 1. It makes the per-level counts canonical: the number of visited nodes at level $j$ is the number of unit orbits of $\mathcal H_j^+$, whatever the search order. This is what allows the comparison with Silver's counts in §5.

**Theorem 1.** Assume $\mathrm{LRC}(m)$ for $m \le 16$ and $H(17, N_i)$ for every level $i$ at which a tight-closed node occurs. If $V_J = \emptyset$ for some $J$, then $q \mid v_1 \cdots v_{17}$ for every counterexample $v$.

*Proof.* Suppose first that $v$ is a primitive counterexample with $q \nmid \prod v$. We show by induction on $j$ that every minimal cover $A \subseteq Y_{N_j}(v)$ lies in $\mathcal H_j$.
- $A$ is open, by Lemmas S and T, since $v$ contains $A$.
- For $j \ge 1$, every $C \in \Pi(A)$ is a minimal cover inside $A \bmod N_{j-1} \subseteq Y_{N_{j-1}}(v)$. So $C \in \mathcal H_{j-1}$ by induction.

By Lemma 0, $Y_{N_J}(v)$ contains a minimal cover, so $\mathcal H_J \ne \emptyset$. By Lemma 2, $V_J \ne \emptyset$, a contradiction.

Now let $v$ be any counterexample and $g = \gcd(v)$. Then $v/g$ is a primitive counterexample, so $q \mid \prod (v/g)$, which divides $\prod v$. $\square$

## 4. The children of a node

Let $A \in \mathcal C(N)$, $n = \lvert A \rvert$, $f = 17 - n$. A child $A'$ consists of

- *first lifts*: for each $a \in A$ at least one of its two lifts;
- *slot users*: second lifts, and *extras* (classes mod $2N$ whose reduction is not in $A$).

Since $\lvert A' \rvert \le 17$, there are at most $f$ slot users. The times of $2N$ are the *even* ones $2T$, which are the times of $N$, and the *odd* ones.

**Search (`mclift.c`).** The state is a set $S \subseteq A'$ of *items* and a set $R$ of *available* classes; the invariant is $A' \setminus S \subseteq R$ for every child $A'$ in the current subtree.

1. *Forced lifts.* If $a$ has no lift in $S$ and only one lift in $R$, that lift is added. If it has none in $R$, the branch is dead.
2. *Privacy.* Every item must have a private time (one that no other element kills) in the final cover. An item with no private odd time within $S$ must be the only lift of some $a$, and $a$ must have a private time within $A$ that no extra's reduction kills. Otherwise the branch is dead.
3. *Branching.* Take an uncovered odd time, the one with the fewest available first lifts, then the fewest available classes. Its candidates are the available classes killing it: first lifts first, then slot users, the latter only if fewer than $f$ slot users are in $S$. Candidate $y_k$ is added to $S$, and $y_1, \dots, y_k$ are removed from $R$ for that branch.
4. *Slots.* When $S$ has $f$ slot users, $R$ is restricted to lifts of elements without a lift. A *hole* is an uncovered odd time with no available first lift. If there is a hole and no slot is left, the branch is dead. If one slot is left, a slot user is tried only if it kills every hole.
5. *Parent test.* When an extra with a new reduction $x$ is added, every minimal subcover of $A \cup X$ containing $x$ is listed ($X$ = the reductions of the extras so far). If one is larger than $A$, or of the same size with a smaller canonical form, the branch is dead.
6. *Completion.* When all odd times are covered, every $a$ without a lift receives one of its two lifts, in all $2^r$ ways. Each such $a$ must have a private time within $A$ that no extra's reduction kills. The privacy of the items is re-checked for each of the $2^r$ sets, since the new lifts kill odd times too.

**Lemma 3 (completeness).** Every child $A'$ of $A$ is output.

*Proof.* Follow the branch that, at each step 3, takes the first candidate lying in $A'$. We check that no rule cuts it and that it ends at $A'$.

- *Invariant.* A candidate skipped at step 3 is not in $A'$. At step 4, the elements of $A' \setminus S$ are not slot users once $S$ has $f$ of them.
- *Step 1.* $A'$ contains a lift of every $a$, and $A' \setminus S \subseteq R$.
- *Step 2.* Let $y \in S$ have the private time $T$ in $A'$. If $T$ is odd, it is private within $S \subseteq A'$. If $T = 2T'$ is even, then the reduction $x$ of $y$ is the only element of $A' \bmod N$ killing $T'$. Since $A \subseteq A' \bmod N$ is a cover, $x \in A$, the other lift of $x$ is not in $A'$, and $T'$ is private to $x$ within $A$ and is killed by no extra's reduction.
- *Step 3.* Some element of $A' \setminus S \subseteq R$ kills the chosen time.
- *Step 4.* After the last slot user, the rest of $A'$ consists of available first lifts, which kill no hole.
- *Step 5.* A minimal subcover $C$ of $A \cup X$ is a minimal subcover of $A' \bmod N$. If it beats $A$, then $A \notin \Pi(A')$.
- *Step 6.* When $S$ covers the odd times, an element $y \in A' \setminus S$ has no private odd time, so it has a private even time. By the argument of step 2, it is the only lift of some $a \in A$. Conversely each $a$ without a lift in $S$ has exactly one in $A'$. So $A' \setminus S$ is one of the $2^r$ completions, and it passes the checks because $A'$ is minimal.

For step 5 we also need that every minimal subcover $C \ne A$ of $A' \bmod N$ is tested. $C$ contains an extra's reduction, since a subset of $A$ that covers is $A$. Let $x$ be the one added last. When $x$ was added, $C \subseteq A \cup X$ and $C \ni x$, so $C$ was listed. $\square$

Soundness is not needed for Theorem 1: visiting extra nodes cannot make $V_J$ empty wrongly. It matters only for the counts. With `MCLIFT_CHECK=1` every output is checked by brute force to be a minimal cover.

**Remark (kernel symmetry).** The unit $1 + N$ mod $2N$ fixes every class mod $N$ and swaps the two lifts of each odd class. So the children of a node come in pairs, and without the deduplication of children the tree would double at every level. In the logs, "raw" counts children before deduplication and "nodes" after.

## 5. Results

Each row is one run of `run_gate.sh` (§8). "nodes" is $\lvert V_j \rvert$; "open" is the number of nodes that are expanded; "Silver" is the node count in his replay log, as recorded in `silver-audit-divisor.md` §3.

### 5.1 $q = 31$

| $j$ | $N_j$ | nodes | shift-closed | tight-closed | open | Silver |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 31 | 1 | 0 | 0 | 1 | 1 |
| 1 | 62 | 902 | 0 | 0 | 902 | 902 |
| 2 | 124 | 4,160,042 | 716 | 0 | 4,159,326 | 4,159,326 |
| 3 | 248 | 30,120,787 | 2,244,022 | 0 | 27,876,765 | 27,876,765 |
| 4 | 496 | 2,943,117 | 1,931,398 | 1 | 1,011,718 | 1,011,719 |
| 5 | 992 | 306 | 0 | 0 | 306 | 306 |
| 6 | 1984 | **0** | | | | 0 |

- At $j = 4$ Silver's count includes the tight orbit, which he closes at $N = 496$; ours lists it under "tight-closed". So the counts agree at every level.
- The tight orbit is the only tight-closed node, and $496$ is the first $N_j \ge 336$.
- The 716 shift-closed nodes at $N = 124$ are: the 715 nodes with at most one odd coordinate possible ($d = 2$), and one node of 15 classes divisible by 4 ($d = 4$: its two free coordinates either are both even, or cost at most 3).
- CPU: 95 s for levels 0–2, then 16 parts of 19–30 s (383 s in all); about 8 CPU-min. The search visited $5.1\cdot10^8$ search nodes.
- Sizes: at $N = 248$, 29,910,723 of the 30,120,787 nodes have 17 classes, 207,863 have 16 and 2,201 have 15. All 306 nodes at $N = 992$ have 17.

**Negative control.** The 306 open nodes at $N = 992$ are stored in `results/gate31_L5.txt`. Each has 17 classes. Each is a minimal cover at 992 (brute force, `audit.py`), has an admissible completion for the shift test, and is not tight. So the method does not close the gate at modulus 992.

### 5.2 $q = 53$

| $j$ | $N_j$ | nodes | shift-closed | tight-closed | open | Silver |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 53 | 60 | 0 | 0 | 60 | 60 |
| 1 | 106 | 1,260,115 | 23 | 0 | 1,260,092 | 1,260,092 |
| 2 | 212 | 62,581,751 | 1,076,233 | 0 | 61,505,518 | 61,505,518 |
| 3 | 424 | 23,789,735 | 16,989,601 | 1 | 6,800,133 | 6,800,134 |
| 4 | 848 | 4,211,771 | 3,495,391 | 0 | 716,380 | 716,380 |
| 5 | 1696 | 1,021 | 1,020 | 0 | 1 | 1 |
| 6 | 3392 | **0** | | | | 0 |

- Again the counts agree at every level, with the tight orbit ($N = 424$, the first $N_j \ge 336$) counted as in §5.1. Silver's chain goes one level further ($2^7$), with a second 0.
- CPU: 16 parts from level 1, 32–579 s each, 1,833 s in all; about 31 CPU-min. $1.36\cdot10^9$ search nodes.
- The one open node at $N = 1696$ is in `results/gate53_L5.txt`.

### 5.3 $q = 71$

| $j$ | $N_j$ | nodes | shift-closed | tight-closed | open | Silver |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 71 | 12,801 | 0 | 0 | 12,801 | 12,801 |
| 1 | 142 | 30,713,933 | 12,359 | 0 | 30,701,574 | 30,701,574 |
| 2 | 284 | 70,286,084 | 11,655,538 | 0 | 58,630,546 | 58,630,546 |
| 3 | 568 | 7,062,068 | 5,954,826 | 1 | 1,107,241 | 1,107,242 |
| 4 | 1136 | 991 | 0 | 0 | 991 | 991 |
| 5 | 2272 | **0** | | | | 0 |

- The counts agree at every level; the tight orbit is closed at $N = 568$. Silver's chain goes one level further ($2^6$).
- CPU: 64 parts from level 0, 1,170 s in all; about 20 CPU-min. $1.63\cdot10^9$ search nodes.
- The 991 open nodes at $N = 1136$ are in `results/gate71_L4.txt`.

## 6. Checks

The tree itself is one implementation (`mclift.c`). The checks below use other code paths: a direct enumerator, the CSP of `forced17`, plain Python and numpy, and Silver's published counts.

1. **Silver's node counts.** Our "open + tight-closed" equals his node count at all 19 levels of the three trees (§5). By Lemma 2 our counts do not depend on the search order, so the agreement says that both programs count the same sets. His program is independent of ours; we did not run or read it.
2. **Direct enumeration, no lifting (`mcdirect.c`).** A separate program lists all minimal covers at one modulus by a plain cover search and takes canonical forms over the full unit group. It gives the same lists of orbits as the tree, file for file:
   - $N = 31, 53, 71$: 1, 60 and 12,801 orbits (also the counts of our older `covergen.c`);
   - $N = 62$: 13,472 minimal covers, 902 orbits;
   - $N = 124$: 124,748,564 minimal covers, 4,160,042 orbits (12 CPU-min). This checks two full tree levels, closed nodes included.
3. **Parent rule switched off (`MCLIFT_NOPI=1`).** Then every parent generates every child whose reduction contains it.
   - $q = 31$, all of $N = 124$, and $q = 53$, all of $N = 106$: the same sets of orbits as with $\Pi$ (4,160,042 and 1,260,115).
   - $q = 31$, $N = 248$, from one sixteenth of the parents (259,958 nodes at 124): 2,139,292 distinct children. Of these, 2,135,123 are nodes of the tree, and 4,169 are not. A plain-Python implementation of $\Pi$ (`check_parent.py`) finds that all 4,169 have a shift-closed parent, which is the one legitimate reason to be absent (Theorem 1 needs only covers with an open parent). The same script finds an open parent for each of 3,000 random nodes of the tree at 248.
4. **Brute-force validity.** With `MCLIFT_CHECK=1`, every one of the 8.5 million children at $N \le 124$ ($q = 31$) was checked inside the program to be a minimal cover, by a direct loop over all times. `audit.py` (Python, written from §1–§2) re-checks: all 716 shift-closed nodes at 124 have no admissible completion, by brute force over residues mod 4 instead of types; a sample of 2,080 open nodes at 124, and all open nodes at the last non-empty levels (306, 1 and 991), are minimal covers with an admissible completion, and are not tight.
5. **The tail, by the CSP of `forced17` (`csp.c`, third code path).** For a node $A$ at $N$ the CSP decides directly whether some 17-vector mod $2N$ with no lonely time on $(1/2N)\mathbb Z$ and no coordinate divisible by $q$ contains $A$. This is equivalent to "$A$ has a child when the parent rule is off".
   - $q = 31$, $496 \to 992$: of the 1,011,718 open nodes, the CSP finds 94 feasible, and `mclift` finds the same 94 fertile nodes. All 94 CSP witnesses are verified by brute force, and every minimal cover inside a witness is a node of the tree (`check_tail.py`).
   - $q = 31$, $992 \to 1984$: none of the 306 nodes is feasible. Independently, a numpy brute force over all $2^{17}$ lifts of each of the 306 nodes finds no lift without a lonely grid time (`audit.py nolift`).
   - $q = 53$, $848 \to 1696$: of the 716,380 open nodes, 9 are CSP-feasible, the same 9 as fertile. Of the 9 minimal covers inside the witnesses, 6 are tree nodes and 3 have a parent that is not an open tree node. $1696 \to 3392$: the one open node has no lift without a lonely grid time (numpy, all $2^{17}$ lifts).
   - $q = 71$, $568 \to 1136$: of the 1,107,241 open nodes, 230 are CSP-feasible, the same 230 as fertile; all 230 minimal covers inside the witnesses are tree nodes. $1136 \to 2272$ (beyond the CSP's modulus limit of 2048): none of the 991 nodes has a lift without a lonely grid time (numpy, all $2^{17}$ lifts of each).
6. **$H(17, Q)$ at $Q = 496, 424, 568$.** The audit's exact SAT enumeration is re-run in the tests: for $d = 2$ and $d = 9$ the witness-free $m$ are exactly the 2 and 3 diagonal ones. (The audit's scan stores the same result for every $336 \le Q \le 1620$, with the failure at $Q = 335$ as negative control.)
7. **Negative controls.**
   - The gates do not close one level earlier: the open nodes at $N = 992$, $1696$, $1136$ are genuine (item 4).
   - Without the tight closure the tight orbit has a child at the next level (test `test_tight_orbit`), and the first version of the program, without closures, was still alive at $N = 3968$.
   - The CSP finds all 306 nodes at 992 feasible at their own modulus, and the numpy brute force finds lifts for a fertile node at 496.

Not done: a second full implementation of the two peak levels of each tree. An attempt at our own solver-free check of $H(17, Q)$ (plain search over the digits $m_i$) did not finish for $d = 9$ in 5 CPU-min and was dropped; the SAT enumeration takes 0.5 s.

## 7. Failed routes (kept)

- **"No hypothesis is needed" (wrong).** The first plan was to run the forced-divisor tree of `forced-divisor17.md` with $p = q$, $E = 1$, which encodes "$q$ divides no coordinate" and uses only the grid. That tree can never end: $2A$ is a cover at $2N$ whenever $A$ is one at $N$, and $\{1, \dots, 17\}$ is a cover at every $N$ prime to 18 (§1). A first version of `mclift.c` without closures confirmed this: it was still alive at $N = 3968$. Both closures of §2 are necessary, so the gates need $\mathrm{LRC}(m)$ for $m \le 16$ and $H(17, Q)$, exactly as in Silver's Theorem A.4.
- **A wrong shortcut for the tight orbit.** We first argued that the tight orbit at $496$ has no child at $992$ because $(1, \dots, 17)$ has the grid witness $T = 56$ there. It does not: $17\cdot56/992$ is within $1/18$ of an integer. $(1, \dots, 17)$ is lonely only at the times $k/18$.
- **`lift3` with $p = 31$, $E = 1$.** It runs: $1$, $513$, $482{,}821$ mixed-precision nodes at $M = 31, 62, 124$. The step $62 \to 124$ took 16 CPU-min ($1.5\cdot10^8$ search nodes), against 1.5 CPU-min for `mclift`. Its nodes cannot be closed by the shift or tight tests as they stand (elements of low precision have no definite type), so it was not continued.
- **A weaker shift test.** Closing a node only if the cost bound with the worst free coordinates is below $d$ for a single $d$ misses one node at $N = 124$ (the node of 15 classes divisible by 4). The count was then 4,159,327 against Silver's 4,159,326. The test of §2 quantifies over the types first and over $d$ second.
- **Completion without a privacy re-check.** The first version of step 6 did not re-check the items after adding the last lifts, and output non-minimal covers. `MCLIFT_CHECK=1` caught it at $N = 62$.
- **Generic SAT** (`silver-audit-divisor.md` §3) did not decide $M = 992$ in 23 CPU-min.

## 8. Files

All under `computations/lonely-runner/smallgates17/`.

| file | role |
| --- | --- |
| `mclift.c` | the tree (§3, §4): roots, children, parent rule, closures; resumable by parts; environment switches for the checks |
| `run_gate.sh`, `summarize.py` | one gate in resumable parts, and the per-level totals |
| `mcdirect.c` | direct enumeration of all minimal covers at one modulus (check 2) |
| `audit.py` | brute-force checks from the definitions: minimal cover, shift test over residues, tight, all lifts of a node (numpy) |
| `check_tail.py`, `check_parent.py` | comparison with the CSP of `../forced17/csp.c` (check 5); brute-force parent rule (check 3) |
| `test_smallgates17.py` | 9 tests with negative controls, 30 s: `python3 -m pytest computations/lonely-runner/smallgates17/test_smallgates17.py` |
| `results/gate{31,53,71}_summary.txt` | per-level totals of the three runs |
| `results/gate{31,53,71}_logs.txt.gz` | the part logs (node, closure, search-node and size counts per part) |
| `results/gate31_L5.txt`, `gate53_L5.txt`, `gate71_L4.txt` | the open nodes at the last non-empty level (306, 1, 991) |
| `results/gate31_L2_closed.txt`, `gate31_L4_fertile.txt` | the 716 shift-closed nodes at 124; the 94 fertile nodes at 496 |

Reproduction (4 cores; each part is resumable):

```
cd computations/lonely-runner/smallgates17
gcc -O2 -o mclift mclift.c
./run_gate.sh 31 2 7 OUT31 16     # q, split level, last level, directory, parts: 8 CPU-min
./run_gate.sh 53 1 8 OUT53 16     # 31 CPU-min
./run_gate.sh 71 0 7 OUT71 64     # 20 CPU-min
```

Each run ends with the table of `results/gate*_summary.txt` and the line `EMPTY at the last level`. The runs for 53 and 71 used the program before the `MCLIFT_FERTILE` switch was added; the search code is unchanged since.

## Sources

- D. H. Silver, *Unconditional computer-assisted proofs and Lean 4 verification of the lonely runner conjecture up to 18 runners*, Zenodo 10.5281/zenodo.24641893, v1.0.1 (record 24662550), 2026-11-29, unrefereed. Read as data: the paper (§4, Appendix A.3–A.4) and the node counts of `small/replay_*.log` as recorded in `silver-audit-divisor.md` §3. The idea of lifting minimal witness-free sets along $q\cdot2^j$ with shift and tight closures is his (his Theorem A.4 credits cover lifting to Trakulthongchai and to Sungkawichai–Trakulthongchai). The parent rule $\Pi$, Lemmas 1–3 and all code are ours.
- Lemma NG: `notes/lonely-runner/structure.md` §4 (proved there; the same as Allikvere's weighted shift lemma).
- $H(17, Q)$, Corollary 4: `notes/lonely-runner/silver-audit-divisor.md` §2.1 and §2.3 (computed there for all $Q \ge 336$).
- $\mathrm{LRC}(m)$ for $m \le 16$ is a hypothesis. $\mathrm{LRC}(m)$ is proved in the refereed literature only for small $m$; the cases up to $m = 16$ are claimed in unrefereed preprints (`literature.md`).
