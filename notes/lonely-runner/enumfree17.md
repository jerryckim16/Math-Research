# Lonely runner, LRC(17): toward gates without level one — slices, per-base levels, and the $p=251$ shadow

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/enumfree17.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Partly reviewed by the coordinator (2026-11-28).** The proofs of Lemma M, Corollaries M2 and M3, Lemma J and Proposition T were checked step by step by reading, and the 27 tests were re-run (all pass). The $p = 251$ results of §5 are *computed* with our own tested code; they rest on the production run's level-one completeness, and tier 1 also on the completeness argument of §4. **No gate is closed by this note**: tier 2 (732 orbits at 251) still needs level one.

Track notes of the enumeration-free-gates agent (2026-11-28). The aim was a
theorem of the form "if $p$ has a checkable property, every level-one base
closes by level $L$ except an explicit family $\mathcal F$", so that a gate
costs a covering-number computation plus a short computation on
$\mathcal F$, instead of the enumeration of $10^{8}$–$10^{9}$ bases.
Definitions follow `midprimes17.md` §1 (extended properness (a)–(c),
retained sets, Remark L). Code and data: `computations/lonely-runner/enumfree/`.

Labels follow the README: **proved**, **computed** (exact computation with
tested code), **heuristic**.

**Bottom line.** No gate is closed without enumerating level one. What was
obtained:

- an exact "slice" form of retention at any level (Lemma M), with the level-2 and
  level-3 cases spelled out (Corollaries M2, M3);
- the per-base reduction (Lemma J): only the bases with a retained lift at
  *every* level of a chosen set matter;
- a computed fact about $p=251$: **every base of $I(17,251,1)$ other than the
  tight orbit closes at level 2, 3 or 6**, i.e. the tight orbit is the only base
  with a retained 6-lift (computed from the production run of `gate251.md`,
  re-checked by two programs);
- a split of the remaining set into a part that can be computed without level
  one (bases containing a cover of size $\tau_{17}(p)=15$, "tier 1") and a
  small rest (732 orbits at 251, "tier 2") for which no level-one-free method
  was found. At 251, tier 1 (59,439 orbits) was recomputed from the 15-covers
  alone in about 1.6 CPU-h and matches the production run exactly;
- the main computational idea, a direct search for the bases with retained
  lifts, **fails**: its tree is about 600 ($L=2$) to $2.4\cdot10^{6}$ ($L=6$)
  times larger than level one with the same code, for a reason that is
  explained (§6.1).

## Summary

| # | Statement | Label |
| --- | --- | --- |
| 1 | Lemma M: a level-$l$ lift is retained iff its coordinates block every grid time $(a,s)$ with $s\ne0$ and neither the gcd clause nor Lemma S settles its residues. Corollary M2 (level 2: evens $N$-cover and odds $H$-cover, at least 2 odds, 1 even) and Corollary M3 (level 3: each time missed by the zero set is blocked three times by distinct free coordinates) | **proved** |
| 2 | Lemma J: a base outside $\mathcal F_\Lambda$ (bases with a retained lift at every level of $\Lambda$) closes at a level of $\Lambda$; with Remark L only $\mathcal F_\Lambda$ needs further work. $\mathcal F_6\subseteq\mathcal F_{\{2,3\}}$ | **proved** |
| 3 | `jointcov.c`: an exact search for $\mathcal F_L$ and $\mathcal F_{\{2,3\}}$ that never enumerates level one. Equal to brute force at 9 small $(k,p,L)$; two negative controls caught | **proved** (completeness argument) and **computed** (tests) |
| 4 | At $p=251$: the 60,760 distinct bases of the production level $\ge9$ file are exactly $\mathcal F_{\{2,3\}}(251)$ (60,171 unit orbits); re-run to level 6, **all but the tight orbit close at 6**. So $\mathcal F_6(251)=\{(1,\dots,17)\}$ | **computed** (two programs; rests on the production's level-one completeness) |
| 5 | Of the 60,760, 60,021 (98.8%) contain a cover by 15 classes (tier 1); 739 (732 orbits, the tight orbit among them) do not (tier 2) | **computed** |
| 6 | Proposition T: when $\tau_{17}(p)\le15$, every base containing a cover of size $\le15$ has a retained 2-lift. So at a $\tau=15$ prime tier 1 is decided by level 3 alone, and tier 1 can be computed from the 15-covers, without level one | **proved**; at 251 (§5.1) the 897 cover orbits, expanded to 7,063,875 bases and tested at level 3, give 59,439 orbits, **equal to the tier-1 part of the production file**: **computed**, about 1.6 CPU-h, no level one; none of them has a retained 6-lift |
| 7 | The direct search costs $1.3\cdot10^{15}$ ($L=2$) to $5.2\cdot10^{18}$ ($L=6$) nodes at 251, against $2.2\cdot10^{12}$ for level one with the same code (Knuth estimates). Explained by the scale invariance of the covering density | failed route; the estimates are **heuristic** (Knuth sampling) |
| 8 | Tier 2 by a near-cover search, and by a counting contradiction: neither beats level one | failed routes |

---

## 1. Setting

Fix $k=17$, a prime $p>18$, $h=(p-1)/2$. For a folded class $v$ put
$$N(v)=\{a\in[1,h]:\ 18\,d_p(av)<p\},\qquad H(v)=\{a\in[1,h]:\ \lVert av/p-\tfrac12\rVert<\tfrac1{18}\}.$$
$N(v)$ is the set of times $v$ covers. $H(v)$ is the set of times at which a
coordinate of class $v$ that is odd at level 2 is near $0$ (see M2). Both are
symmetric under $a\mapsto-a$, and $N(v)\cap H(v)=\varnothing$, since no real is
within $1/18$ of both $0$ and $1/2$.

A base $b$ is a sorted 17-multiset of folded classes whose classes cover
$[1,h]$. For a level $l\ge2$ with $p\nmid l$, a lift of $b$ is fixed by its
residue vector $e=w\bmod l\in\mathbb Z_l^{17}$ (CRT). It is *retained* if it is
extended-improper (`midprimes17.md` §1). For a set $\Lambda$ of such levels,
$$\mathcal F_\Lambda(p)=\{b:\ b\text{ has a retained lift at every }l\in\Lambda\},$$
and $\mathcal F_l=\mathcal F_{\{l\}}$.

## 2. Retention in slice form

**Lemma M (proved).** Let $b$ be a base, $l\ge2$ with $p\nmid l$, and
$e\in\mathbb Z_l^{17}$. Say that coordinate $i$ *blocks* the pair
$(a,s)\in\mathbb Z_p\times\mathbb Z_l$ if
$$\Big\lVert\frac{ab_i}{p}+\frac{se_i}{l}\Big\rVert<\frac1{18}.$$
Then the lift $e$ is retained iff

- (i) every $(a,s)$ with $s\ne0$ is blocked by some coordinate, and
- (ii) neither the gcd clause $\gcd(l,e_j:j\ne i)>1$ (some $i$) nor Lemma S at a
  divisor $d\ge2$ of $l$ settles $e$.

The pairs $(a,s)$ and $(-a,-s)$ are blocked by the same coordinates.

*Proof.*

1. **Grid times.** By step 1 of the proof of Lemma TD (`midprimes17.md` §4.3),
   the grid time $n/(lp)$ puts coordinate $i$ at
   $ab_i/p+se_i/l$ modulo 1, where $n\mapsto(a,s)=(\alpha n\bmod p,\ \beta n\bmod l)$
   is a bijection $\mathbb Z_{lp}\to\mathbb Z_p\times\mathbb Z_l$. So
   "no witness at level $l$" is "every $(a,s)$ is blocked".
2. **The slice $s=0$.** The pair $(0,0)$ is the time $0$, blocked by every
   coordinate. For $a\ne0$ the positions are $ab_i/p$, and they are blocked
   because $b$ covers.
3. **The rest** is the definition of extended properness: (a) is step 1, and
   (b), (c) are (ii). Negating $(a,s)$ negates every position. ∎

**Corollary M2 (proved; level 2).** Put $O=\{i:e_i\text{ odd}\}$ and
$Z=[17]\setminus O$. The lift is retained iff
$$\lvert O\rvert\ge2,\qquad Z\ne\varnothing,\qquad \bigcup_{i\in Z}N(b_i)\ \cup\ \bigcup_{i\in O}H(b_i)=[1,h].$$
In particular, with $U=[1,h]\setminus\bigcup_{i\in Z}N(b_i)$,
$$U\subseteq D(O):=\bigcup_{x\ne y\in O}\big(N(b_x)\cap H(b_y)\big).$$

*Proof.*

- At $s=1$ the position of $i$ is $ab_i/p+e_i/2$. For $a\ne0$ it is blocked
  iff $a\in N(b_i)$ ($e_i$ even) or $a\in H(b_i)$ ($e_i$ odd). At $a=0$ it is
  $e_i/2$, blocked iff $e_i$ is even. This gives the cover condition and
  $Z\ne\varnothing$.
- The gcd clause holds iff all coordinates but one are even, i.e.
  $\lvert O\rvert\le1$. Lemma S at $d=2$ needs $\lvert E\rvert\ge2$ and
  $\lvert E\rvert\cdot\lceil4/18\rceil<2$, which is impossible.
- For the inclusion: let $a\in U$. Since $b$ covers, some $x\in O$ has
  $a\in N(b_x)$. By the cover condition some $y$ has $a\in H(b_y)$ with $y\in O$,
  since no class of $Z$ has $a$ in its $N$-set. Then $y\ne x$, because
  $N(b_x)\cap H(b_x)=\varnothing$. ∎

**Corollary M3 (proved; level 3).** Put $F=\{i:3\nmid e_i\}$, $Z=[17]\setminus F$,
and let $U_3\subseteq\mathbb Z_p^*$ be the set of times not in
$\bigcup_{i\in Z}\pm N(b_i)$. The lift is retained iff $\lvert F\rvert\ge3$,
$Z\ne\varnothing$, and for every $a\in U_3$ there are three *distinct*
$j_0,j_1,j_2\in F$ with
$$\Big\lVert\frac{ab_{j_s}}{p}+\frac{se_{j_s}}{3}\Big\rVert<\frac1{18}\qquad(s=0,1,2).$$
In particular every $a\in U_3$ has $\lVert3ab_j/p\rVert<1/6$ for at least
three $j\in F$.

*Proof.*

- A coordinate with $e_i=0$ blocks $(a,0),(a,1),(a,2)$ together or not at all.
- For $j\in F$ the three positions $ab_j/p+se_j/3$ are spaced by $1/3>2/18$,
  so $j$ blocks at most one $s$ at each $a$. Hence a time $a\in U_3$ needs three
  distinct coordinates of $F$, one per $s$. A time outside $U_3$ is blocked at
  every $s$ by $Z$. The time $a=0$ is blocked at $s=1$ iff some $e_i=0$.
- The gcd clause holds iff $\lvert F\rvert\le1$. Lemma S at $d=3$
  ($c(1)=\lceil6/18\rceil=1$) settles iff $\lvert F\rvert=2$.
- If $j$ blocks some $s$ at $a$, then $ab_j/p$ is within $1/18$ of
  $\frac13\mathbb Z$, i.e. $\lVert3ab_j/p\rVert<1/6$. ∎

**Remarks.**

- Lemma TD of `midprimes17.md` is the "only if" half of Lemma M at one
  uncovered time. Corollary M3 ties the three shifts at one time to three
  different coordinates; this is the tied-phase refinement asked for at the end
  of `midprimes17.md` §4.3, at level 3.
- If $\tau_{17}(p)\ge15$, then $\lvert Z\rvert\le14$ in M3, so $U_3\ne\varnothing$:
  **every retained 3-lift at such a prime is a defect family** (none is of
  Lemma T type). If $\tau_{17}(p)\ge16$ the same holds at level 2.
- `slices.py` implements Lemma M in Python and `lift1.c` in C (a plain DFS over
  $e$); both agree with one lift step of `midp17/xcasc.c` in the tests.

## 3. Per-base levels

**Lemma J (proved).** Let $\Lambda$ be a finite set of levels coprime to $p$.

1. Every base $b\notin\mathcal F_\Lambda$ closes at some level of $\Lambda$.
2. If every $b\in\mathcal F_\Lambda$ closes at some level coprime to $p$, then
   $p$ divides $u_1\cdots u_{17}$ for every counterexample $u$ to LRC(17)
   (given Lemma S, i.e. Allikvere's unrefereed 16-runner claim, as everywhere in
   the extended cascade).
3. If $l'\mid l$ then $\mathcal F_l\subseteq\mathcal F_{l'}$. In particular
   $\mathcal F_6\subseteq\mathcal F_{\{2,3\}}=\mathcal F_2\cap\mathcal F_3$.

*Proof.* (1) is the definition: "no retained lift at $l$" is "closes at $l$".
(2) is Remark L of `midprimes17.md` §1 with $L_b\in\Lambda$ for
$b\notin\mathcal F_\Lambda$. (3): extended properness persists to lifts, so the
projection of a retained lift is retained. ∎

So a gate needs only $\mathcal F_\Lambda$ and a cascade on it. The question
is whether $\mathcal F_\Lambda$ can be found without level one.

## 4. A search for $\mathcal F_L$ without level one (`jointcov.c`)

**The model.** An *item* is a pair $(v,r)$, $v\in[1,h]$, $r\in\mathbb Z_L$. By
Lemma M a lift is witness-free iff its items block every element of the
folded universe $\{(a,s)\ne(0,0)\}/\pm$, with $s$ in $\mathbb Z_L$ (mode F, the
retained $L$-lifts) or in $\{0,2,3,4\}\subset\mathbb Z_6$ (mode J: $r\bmod2$ and
$r\bmod3$ are independent 2- and 3-lifts, so this is $\mathcal F_{\{2,3\}}$).

**The search.** Depth-first: take the uncovered element with the fewest
allowed items, branch over those items, and forbid the first $i-1$ of them in
the $i$-th branch. A leaf is a covering item set $T$; it is kept if some
residues for the $17-\lvert T\rvert$ remaining coordinates pass (ii) of Lemma M.
The root is an item of class 1 with $r$ minimal under $\mathbb Z_L^*$.

**Completeness (proved).**

- Every base orbit has a member containing class 1 (unit action of
  $\mathbb Z_p$), and the global unit action of $\mathbb Z_L$ on residues
  (Lemma B of `midprimes17.md`) maps retained lifts to retained lifts.
- Let $S$ be the item multiset of a retained lift. At each node, $S$ contains a
  candidate for the chosen element; follow the first one in branch order. The
  path stays consistent with the forbidden sets, so it ends at a leaf
  $T\subseteq\operatorname{supp}S$.
- The extras $S-T$ have residues passing (ii), so the leaf is kept, and the
  base of $S$ is $T$'s classes plus $17-\lvert T\rvert$ classes.
- Conversely every such completion has a retained lift: $T$ already blocks the
  whole universe, and the extras may take the residues that pass (ii).

So $\mathcal F_L$ is exactly the set of "classes of $T$ plus any
$17-\lvert T\rvert$ classes" over the kept leaves (`expand_leaves.py`).

**Tests** (`test_enumfree.py`; computed). At
$(k,p,L)=(7,29,6)$, $(7,37,2)$, $(7,37,3)$, $(7,37,6)$, $(7,31,4)$, $(6,23,6)$,
$(7,43,2)$ (mode F) and $(7,37,6)$, $(5,23,6)$ (mode J), the orbit set equals
brute force: every covering multiset, reduced to orbits, run through
`midp17/xcasc.c`. Example: at $(7,37)$ there are 177 base orbits; 170 have a
retained 2-lift, 49 a retained 3-lift, 48 both, and 8 a retained 6-lift.
Further runs, not in the test suite: $(7,41,6,\mathrm J)$ and $(8,41,6,\mathrm J)$, also
equal. Negative controls: with (ii) switched off the search reports all 177
orbits; with the items of residue $L-1$ never branched on it misses orbits at
levels 2, 3 and in mode J. (At $L=6$, mode F, that control is *not* caught,
because the class-1 root and the $\mathbb Z_6^*$ action make it redundant;
so it is tested at the other levels.)

**Cost.** See §6.1: correct, but far too slow at $k=17$.

## 5. The gate $p=251$ seen through Lemma J (computed)

The production run (`gate251.md`) lifted every base by 2, and the bases still
open along $3,3,2,2$ from level one. A base reached level $\ge9$ iff it had a
retained 2-lift *and* a retained 3-lift. So the 62,176 records of
`level_ge9_bases.jsonl.gz` list exactly $\mathcal F_{\{2,3\}}(251)$, given the
production's level-one completeness:

- 62,176 records, 60,760 distinct sorted bases, **60,171 unit orbits**.

**Level 6** (`results/p251_ge9_level6.jsonl.gz`). All 60,760 were re-run with
`xcasc` along $2,3$ (levels 2 and 6), and independently with `lift1 17 251 6`
(a direct test for a retained 6-lift, different code).

- **Every base except $(1,2,\dots,17)$ has an empty retained set at level 6.**
- The retained set at level 2 has 1–7 orbits (55,027 bases have one).
- The tight orbit keeps one orbit at levels 2 and 6, and closes at 18
  (`gate251.md`).

Hence, by Lemma J with $\Lambda=\{2,3,6\}$, **$\mathcal F_6(251)$ is the tight
orbit alone**, and the closing levels at 251 can be taken in $\{2,3,6,18\}$
(computed; it rests on the production's level-one completeness and on
`xcasc`/`lift1`).

**Tier split.** A base *contains a 15-cover* if 15 of its classes cover
$[1,h]$ (since $\tau_{17}(251)=15$ such a cover is minimal).

| part of $\mathcal F_{\{2,3\}}(251)$ | distinct bases | orbits |
| --- | --- | --- |
| tier 1: contains a 15-cover | 60,021 | 59,439 |
| tier 2: no 15-cover | 739 | 732 |

The tier-2 orbits all have support of size 16 or 17. The tight orbit is in
tier 2.

**Shape of the retained lifts** (`xcasc` dumps of the retained sets at level 2 and at level 3, for 3,000 random bases of the file and for the 739 tier-2 bases;
$f$ = number of odd coordinates, resp. of coordinates $\not\equiv0\pmod3$;
$\lvert U\rvert$ = folded times missed by the zero set).

| level, bases | retained tuples, by $(f,\lvert U\rvert)$ |
| --- | --- |
| 2, all 3,000 | $(2,0)$: 2,931 · $(2,\ge1)$: 264 · $(3,\cdot)$: 59 · $(4,\cdot)$: 7 |
| 3, all 3,000 | $f=3$: 5,238 · $f=4$: 8; $\lvert U\rvert=1$: 3,268 · 2: 804 · 3–7: 1,174 |
| 2, the 739 tier 2 | $(2,1..5)$: 686 · $(3,2..6)$: 98 · $(4,6..12)$: 7 · $(5,14)$: 1 · tight $(9,54)$: 1 |
| 3, the 739 tier 2 | $(3,2..6)$: 730 · $(4,5..8)$: 9 · tight $(12,78)$: 1 |

At level 3, in 5,131 of the 5,238 tuples with $f=3$ the zero set plus one free
class is a 15-cover: the free coordinates are one class $c$ of a 15-cover $C$
and the two extra classes, and $U$ is the set of times that only $c$ covers in
$C$.

**Proposition T (proved).** If a base contains a cover $C$ of size
$s\le15$, it has a retained 2-lift. Hence if $\tau_{17}(p)=15$, a base
containing a 15-cover is in $\mathcal F_{\{2,3\}}$ iff it has a retained 3-lift.

*Proof.* Make the coordinates of $C$ even and the other $f=17-s\ge2$ odd. By
Lemma TF (`midprimes17.md` §4) the lift is witness-free and retained iff the
residues $e_j=1$ satisfy (R) and (N) at level 2: (R) holds since
$\gcd(2,1)=1$ and $f\ge2$, and (N) at $d=2$ reads $f\cdot1\ge2$. ∎

**Tier 1 without level one** (computed; `results/p251_tier1.txt`). The 15-covers
are found by `jointcov 17 251 1 F` with `TMAX=15` (covers by at most 15 items
containing class 1). Expanding each by two classes and testing level 3 with
`lift1` gives the tier-1 part of $\mathcal F_{\{2,3\}}(251)$. See §5.1.

### 5.1 The tier-1 run

Steps (`tier1.py`; computed):

1. **The 15-covers.** `TMAX=15 jointcov 17 251 1 F` lists every set of at most
   15 classes that contains class 1 and covers $[1,h]$: $4.21\cdot10^{9}$
   nodes (the Knuth estimate was $3.9\cdot10^{9}$), 38 min on one core,
   13,455 covers, all of size 15. They form **897 unit orbits**, each met
   exactly 15 times (once per class of the cover, as the stabilisers are
   trivial). This agrees with the 897 covers of size 15 of the production run
   (`gate251.md` §0), found there by a different program (`covergen.c`, orderly
   rule). Completeness rests on the argument of §4 and on
   `test_tmax_cover_enumeration`.
2. **Expansion.** Each orbit representative $C$ gives the bases $C+\{x,y\}$,
   $1\le x\le y\le125$: $897\cdot7{,}875=7{,}063{,}875$ bases (with
   repeats). Up to units, every base that contains a 15-cover is one of them.
3. **Level 3.** Each is tested with `lift1 17 251 3` (Lemma M).
   It took 2,590 s on one core (0.37 ms per base).
   **59,439 orbits have a retained 3-lift. This set equals, orbit for orbit,
   the set of orbits of the production level $\ge9$ file that contain a
   15-cover** (`results/p251_tier1.txt`: none missing on either side).
4. **Level 6.** The 59,439 orbit representatives found in step 3 were tested
   with `lift1 17 251 6`: **none has a retained 6-lift** (8 min on two
   cores). So every tier-1 base closes at level 3 or 6 (never at 2, by
   Proposition T), by a computation that never touches level one.

So tier 1 of the gate 251 is recomputed **without enumerating level one**, at
about 1.6 CPU-h in all (38, 43 and 16 CPU-min for the three steps),
against 63 CPU-h for the production run. What
the production run adds is tier 2.

## 6. Failed routes (kept)

### 6.1 The direct search for $\mathcal F_L$

`jointcov` is exact (§4), and it was meant to replace level one: at 251 the
answer for $L=6$ is a single orbit. Its tree is far too large. Knuth
estimates of the node count (`KNUTH=` mode, 2,000–20,000 probes per root
branch, standard errors a few percent; heuristic):

| $p$ | $L=1$ | $L=2$ | $L=3$ | $L=4$ | $L=6$ |
| --- | --- | --- | --- | --- | --- |
| 251 | $2.2\cdot10^{12}$ | $1.3\cdot10^{15}$ | $1.8\cdot10^{16}$ | $3.0\cdot10^{17}$ | $5.2\cdot10^{18}$ |
| 313 | $3.4\cdot10^{13}$ | $1.3\cdot10^{16}$ | $1.7\cdot10^{17}$ | — | — |
| 401 | $2.8\cdot10^{14}$ | $9.8\cdot10^{16}$ | $1.1\cdot10^{18}$ | — | — |

$L=1$ is level one with the same naive code (no orderly rule; `covergen`
needed $1.05\cdot10^{11}$ nodes at 251). At 251, about 4 µs per node at $L=6$.

**Why it fails (heuristic, but the mechanism is exact).**

- Every item covers the fraction $1/9$ of every slice: at fixed $s$, $(v,r)$
  blocks $a$ iff $av/p$ lies in an arc of length $1/9$. So the counting cut
  ("the $17-\lvert T\rvert$ best gains reach the number uncovered") has the same
  strength at every $L$: $17/9$ times the universe, as at level one.
- Every element has $L$ times as many candidate items: for $s$ a unit mod $L$,
  about $14L$ items (at most one residue per class; 78–83 at $L=6$, $p=251$)
  instead of 13.
- So the branching grows by about a factor $L$ at every node while the cuts
  do not get stronger. The measured growth over level one is a factor of
  about 600 ($L=2$) to $2.4\cdot10^{6}$ ($L=6$) at 251. Far fewer solutions do
  not make a smaller tree.

### 6.2 Tier 2 by a near-cover search

By Corollary M2 a tier-2 base with $f=2$ odd coordinates $x,y$ has a 15-subset
$Z$ with $\varnothing\ne U(Z)\subseteq D(\{x,y\})$. Fixing $x=1$ by the unit
action, $\lvert D\rvert=\lvert(N(1)\cap H(y))\cup(N(y)\cap H(1))\rvert$ takes
the values $0,1,2,3,4,5,7$ over $y\in[2,125]$ (72 of the 124 values are 3; the
maximum 7 is at $y=2$). The search is then "15 classes covering
$[1,h]\setminus D$".

- Knuth estimates: $4.5\cdot10^{9}$ nodes for a median $D$ and $7.9\cdot10^{9}$
  for $y=2$, with class 1 forced at the root. That forcing is no longer free
  (the unit was used to fix $x=1$), which costs up to a factor $h/15\approx8$.
- Over about 63 orbits of $y$ this is about $2\cdot10^{12}$ nodes, the same as
  level one with the same code, for the $f=2$ part alone. The parts $f\ge3$, and
  the tight orbit ($f=9$, $\lvert U\rvert=54$), need weaker searches.

Not cheaper than level one.

### 6.3 A counting contradiction

The hope was that the free coordinates cannot block all the times the zero set
misses. It fails at 251:

- 14 classes can miss a single time: 3,268 of the 5,246 sampled level-3
  retained tuples have $\lvert U_3\rvert=1$ (folded);
- triple-blocked times are common: for three random classes with random
  nonzero residues, a folded time is triple-blocked with probability about
  $3!\cdot(1/9)^3\approx0.008$, i.e. about one time per triple. Sampled
  (4,000 random triples at 251): 0.98 triple-blocked folded times on average,
  and 64% of the triples block at least one.

Counting alone gives nothing; the tied phases of M3 decide case by case.

### 6.4 The J-empty gates

At a prime with $\tau_{17}(p)\ge16$, which includes every J-empty gate
(`small-primes.md` Lemma N), no base contains a cover of size $\le15$. So tier
1 is empty, and Proposition T saves nothing: all of $\mathcal F_{\{2,3\}}$ is
made of defect families, i.e. tier 2.

## 7. What this covers

- **No gate is closed** by these results without enumerating level one.
- The tier split, with tier 1 computable from the $\tau$-covers alone, applies
  at the primes with $\tau_{17}(p)=15$: 251, 263, 269 and 277 (computed in
  `midprimes17.md` §4), and possibly 283, 293, 307 and 311 (there only
  $\tau_{17}\le15$ is known).
- At 251, after tier 1, what is left is tier 2: **732 orbits out of about
  $6.2\cdot10^{8}$**. A method that finds tier 2 without level one would close
  the gate at the cost of the 15-cover search plus tier 1 (§5.1), instead of 63
  CPU-h.
- The 15-cover search is cheap at the other $\tau=15$ primes too. Knuth
  estimates for `TMAX=15 jointcov 17 p 1 F` (3,000 probes per root branch;
  heuristic), against the level-one cost model of `midprimes17.md` §3.2:

  | $p$ | 251 | 263 | 269 | 277 |
  | --- | --- | --- | --- | --- |
  | 15-cover search, nodes | $3.9\cdot10^{9}$ | $1.2\cdot10^{10}$ | $5.9\cdot10^{9}$ | $2.9\cdot10^{10}$ |
  | level one, CPU-h (model) | 78 | 270 | 150 | 510 |

  At the speed of the 251 run (0.54 µs per node, §5.1) this is 0.6–4.3
  CPU-h, before any orderly-rule saving.

## 8. Next steps

1. **A class-level search with both deficits.** Search over classes (as
   level one does), but cut a partial set as soon as no split is possible with
   $U_2\subseteq D(O)$ (M2) *and* triple-blocking of $U_3$ (M3). Tier 2 needs
   both, and at 251 only 732 orbits survive both, so the cuts could be strong.
   The difficulty is to apply them before the set is complete.
2. **Explain $\mathcal F_6(251)=\{\text{tight}\}$.** Level 6 kills all
   60,170 other orbits. A proof that, at a prime with $\tau_{17}(p)=15$, a base
   containing a 15-cover has no retained 6-lift would remove tier 1 entirely.
3. **Test at 263, 269, 277** whether tier 1 there also has no retained 6-lift
   (this needs only the 15-covers).

## 9. Files and reproduction

Files in `computations/lonely-runner/enumfree/`:

| file | what it does |
| --- | --- |
| `jointcov.c` | the level-one-free search for $\mathcal F_L$ (mode F) and $\mathcal F_{\{2,3\}}$ (mode J); `KNUTH=n` estimates the tree size; `TMAX=t` limits leaves to $t$ items; `SKIP=a,b,…` drops level-one times (§6.2) |
| `expand_leaves.py` | expands leaves to base orbits; brute-force reference for small $p$ |
| `lift1.c` | Lemma M: does a base have a retained $l$-lift? |
| `slices.py` | the same in Python (used in the tests) |
| `tier1.py` | tier 1 at 251 from the 15-covers (§5.1) |
| `test_enumfree.py` | the tests, with the negative controls |
| `results/` | `p251_ge9_level6.jsonl.gz` (the level-6 re-run of §5), `p251_cover15_orbits.txt` (the 897 orbits), `p251_tier1_orbits.txt.gz` (the 59,439 tier-1 orbits of §5.1), `p251_tier1.txt` (the comparison record) |

Commands, from `computations/lonely-runner/enumfree/` (at most 2 processes):

```
cc -O3 -march=native -o jointcov jointcov.c -lm
cc -O3 -march=native -o lift1 lift1.c
cc -O3 -march=native -o xcasc ../midp17/xcasc.c
./xcasc 17 251 2,3 < ge9.txt            # ge9.txt: the distinct bases of gate251/results/level_ge9_bases.jsonl.gz
./lift1 17 251 6 < ge9.txt
KNUTH=2000 ./jointcov 17 251 6 F        # the estimates of section 6.1
TMAX=15 ./jointcov 17 251 1 F > cov15.txt
LIFT1=./lift1 python3 tier1.py run cov15.txt t1 2
python3 tier1.py compare t1
./lift1 17 251 6 < t1.found
python3 -m pytest -q test_enumfree.py
```
