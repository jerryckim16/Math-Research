# Lonely runner: is there a $p$-independent ("asymptotic") gate theorem? Regimes of level one, general $k$

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/asymptotic17.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Statements and labels may change. **No gate is closed by this note.**

Track notes of the asymptotic-gates agent (2026-12-03). The question: is there
a theorem "every prime $p \ge P_0$ is a gate", or "for $p \ge P_0$ the hard
bases form an explicit $p$-independent family", so that the large gates of the
18-runner sieve need no level-one enumeration? The note is written for general
$k$ ($k+1$ runners) wherever the argument allows; $k = 17$ is the main test
bed, and $k = 18$ (19 runners, where no claim exists) gets the cheap data
points. Definitions follow `midprimes17.md` §1 (extended cascade, Remark L)
and `enumfree17.md` §1–3 (Lemma M, Lemma J, $\mathcal F_q$). Code and data:
`computations/lonely-runner/asym17/`.

Labels follow the README: **proved**, **computed** (exact computation with
tested code), **heuristic**, **failed**.

**Bottom line.** The theorem route does not remove the large gates.

- What makes a large gate expensive is not the hard bases. It is the proof
  that level one contains nothing else. For $4 \le k \le 9$ (5 to 10 runners;
  all primes up to 647–997, exact) the hard part is the tight
  instances alone from $p \approx 100$ on, and every prime above 23 is a gate.
  The level-one search still grows like a power of $p$ while its output
  shrinks to a handful of tuples.
- Level one has three regimes in $p$: *generic* (many bases of height about
  $p^{(k-1)/k}/2$), *structured* (the tight instances plus a few reductions of
  fixed integer tuples of small height, each present at a computable set of
  primes), and *rigid* (tight instances only). The structured tail is a
  $p$-independent family. It is long: at $k = 17$ the near-tight tuple
  $(1,\dots,15,17,32)$ is a level-one base at 136 primes, the largest being
  $1693$. So **no statement "for $p \ge P_0$, $I(17,p,1)$ is the tight orbit"
  can hold with $P_0 \le 1693$**, which is beyond the whole gate range.
- In the gate range of 18 runners the hard bases are *not* a $p$-independent
  family: at 251 and 269 they have generic height, and the only integer
  pattern the two primes share is the tight orbit.
- The one proved $p$-uniform statement of the wanted shape is an assembly of
  earlier lemmas (Proposition G): for $k = 17$ and every prime $p \ge 353$,
  $p$ is a gate as soon as every base other than the tight orbit closes. The
  Fourier/inclusion–exclusion route is proved vacuous below $p = 59{,}049$.

## Summary

| # | Statement | Label | Evidence |
| --- | --- | --- | --- |
| 1 | Proposition A (general $k$): an integer tuple $v$ is a level-one base at $p$ iff no point of $\frac1p\mathbb Z$ is a lonely time of $v$; never for $p \ge 1/\ell(v)$, $\ell$ the longest lonely interval | **proved** (restates Proposition A of `level5.md` at level one) | §2 |
| 2 | Proposition G: for $k = 17$ and every prime $p \ge 353$, $p$ is a gate iff every base other than the tight orbit closes at a level prime to $p$. General $k$: the same with the thresholds $L_{j-1}p \ge 1/\Lambda(k,c_j)$ | **proved** (Theorem K, Lemma R′, Lemma T1, Remark L) | §2 |
| 3 | Ladders at $k = 4,\dots,9$, every prime up to 997 ($k \le 6$), 797 ($k=7$), 647 ($k = 8, 9$): full level one, $\mathcal F_2$, $\mathcal F_3$, hard part $\mathcal F_{\{2,3,5\}}$, cascade. The last non-gate is $7, 7, 23, 17, -, 13$; no hard orbit other than a tight instance occurs above $11, 23, 73, 97, 73, 107$; level one is the tight instances alone above $131, 181, 757, 617, 577, 617$ | **computed** (exact; 857 runs) | §3, `results/ladder_*.jsonl`, `results/summary.json` |
| 4 | In those ladders, every base in the tail is the reduction of an integer tuple of small height (e.g. $(1,2,3,4,5,7,18)$ at $k = 7$ up to $p = 617$), and none of these is hard: all close at level 2 or 3 | **computed** | §3 |
| 5 | $k = 17$: among the one-entry modifications $([17]\setminus\{r\})\cup\{x\}$, $x \le 200$, the last prime at which one is a base is $1693$, for $(1,\dots,15,17,32)$. At 96 of the 119 primes $251 \le p \le 1021$ at least one of them is a base. $k = 18$: the last prime is $647$, for $(1,\dots,17,36)$ | **computed** (exact, complete for all primes, no level one) | §4, `results/nearbase_*.json` |
| 6 | $k = 17$, $p = 251$ and $269$: the hard bases (retained 2- and 3-lifts) have generic height (median 92 and 101; only 5 and 1 of them below 60). The only minimal integer pattern common to both primes is the tight orbit. 98.8% and 98.9% contain a cover by 15 classes, and those covers also have generic height | **computed** (from the production runs) | §5 |
| 7 | Expected regimes at $k = 17$: non-trivial hard part up to roughly 400–500, generic level one up to roughly 600–800, structured tail to at least 1693. From the 251/269 ratios (level one $\times 0.715$, hard part $\times 0.683$, covers of size 15 $\times 0.566$) and the sampled counts of `midprimes17.md` | **heuristic** (few primes, wide scatter) | §5 |
| 8 | Lemma B (Bonferroni): a tuple whose $j$-fold cover intersections, $j \le 5$, are within 2.3% of independence is not a base. Vacuous for $p \le 9^5 = 59{,}049$ at $k = 17$ | **proved**; as a route to gates: **failed** | §6 |
| 9 | "The hard bases are reductions of a fixed finite list of integer tuples" | **failed** in the gate range (item 6); true in the structured tail at $k \le 9$ (item 4) | §5, §3 |
| 10 | A $p$-uniform proof of the structured regime by a search over real rotations ("continuous level one") | open lead, not attempted; costs at least one level one at the largest generic prime (**heuristic**) | §7 |
| 11 | Conjectures S and H (structured tail; hard part is tight above a threshold) | conjecture | §8 |

---

## 1. Setting (general $k$)

Fix $k \ge 2$, a prime $p > k+1$, $h = (p-1)/2$. A *base* is a sorted
$k$-multiset of folded classes $1,\dots,h$ whose classes cover every folded
time; $I(k,p,1)$ is the set of bases, up to the unit action. For a prime
$q \ne p$, $\mathcal F_q(p)$ is the set of bases with a retained
(extended-improper) lift to level $q$, and
$\mathcal F_\Lambda = \bigcap_{q\in\Lambda}\mathcal F_q$. By Lemma J
(`enumfree17.md`), a base outside $\mathcal F_q$ closes at level $q$. So for
any finite set $\Lambda$ of primes other than $p$,

$$p \text{ is a gate} \iff \text{every base of } \mathcal F_\Lambda(p) \text{ closes at some level prime to } p .$$

Here "gate" means: every base closes under the extended cascade, so that
$p \mid v_1\cdots v_k$ for every counterexample (Remark L). The extended
cascade uses Lemma S, which needs $\mathrm{LRC}(m)$ for $m < k-1$; at
$k = 17$ that is the unrefereed 16-runner claim, as in all the gate notes.

- The **height** of a base $b$ is $\min_u \max_i \lvert u b_i\rvert$ over units
  $u$ (centred residues). A base of height $H$ is the reduction of an integer
  tuple with entries in $[1,H]$.
- $\mathrm{ML}(v)$ is the maximum loneliness of an integer tuple, and
  $L(v) = \{t \in \mathbb R/\mathbb Z : \lVert v_i t\rVert \ge \frac1{k+1}\ \forall i\}$
  its lonely set, a finite union of closed intervals with rational ends.
  $\ell(v)$ is the length of the longest one. $v$ is **tight** if
  $\mathrm{ML}(v) = \frac1{k+1}$.
- For a finite list $T$ of tight integer tuples, $p$ is **$T$-rigid** if
  $I(k,p,1)$ is exactly the set of orbits of $T \bmod p$. For $k = 17, 18$ we
  take $T = \{\iota\}$, $\iota = (1,\dots,k)$.

## 2. What a $p$-uniform gate theorem needs

**Proposition A (proved; general $k$).** Let $v \in \mathbb Z^k$ and let $p$
be a prime dividing no $v_i$. Then $v \bmod p$ is a level-one base iff
$L(v) \cap \frac1p\mathbb Z = \varnothing$. If $\ell(v) > 0$, this fails for
every $p \ge 1/\ell(v)$.

*Proof.* At the time $a/p$ runner $i$ is at $a v_i/p$, which depends only on
$v_i \bmod p$. So $a/p$ is a witness for $v \bmod p$ iff $a/p \in L(v)$. A
closed interval of length at least $1/p$ contains a point of
$\frac1p\mathbb Z$. ∎

This is Proposition A of `level5.md` at level one. It makes every fixed
integer tuple a $p$-independent object: the set of primes at which it is a
base is finite when $\ell(v) > 0$, and it is computed exactly from $L(v)$
(`nearbase.py`, on top of `level5/nearlonely.py`).

**Proposition G (proved; assembly).** Let $k = 17$ and let $p \ge 353$ be
prime. Then $p$ is a gate iff every base of $I(17,p,1)$ other than the orbit
of $\iota$ closes at a level prime to $p$. In particular every $\{\iota\}$-rigid
prime $p \ge 353$ is a gate.

For general $k$: let $c_1,\dots,c_m$ be primes with product $k+1$,
$L_j = c_1\cdots c_j$, and suppose $L_{j-1}\,p \ge 1/\Lambda(k,c_j)$ for every
$j$ and $p \nmid k+1$. Then the orbit of $\iota$ closes at level $k+1$, and the
same equivalence holds.

*Proof.* By Lemma R′ and Lemma T1 (`k17-structure.md` §1), under the stated
inequalities the improper lifts of $\iota$ along the chain are the unit orbit
of $\iota$ at each level $L_j$ with $(k+1)\nmid L_j$, and there are none at
level $k+1$. For $k = 17$ and the chain $3,2,3$ the inequalities hold for
$p \ge 353$ (Theorem K). Extended-improper lifts are improper, so the orbit of
$\iota$ closes at level $k+1$, which is prime to $p$. The rest is Remark L. ∎

The exact constants known are $\Lambda(7,2) = 1/84$, $\Lambda(15,2) = 1/288$,
$\Lambda(17,2) = 4/1683$, $\Lambda(17,3) = 1/352$ (`k17-structure.md` §1.4). So
at $k = 7$ the tight orbit closes at level 8 for every prime $p \ge 89$. For
$k = 18$ the level is $19$, and $\Lambda(18,19)$ is a search over $19^{17}$
vectors, which was not attempted.

**Remark (other tight instances).** Proposition G treats $\iota$ only. At
$k = 4, 5, 7$ there are further tight instances ($(1,3,4,7)$, $(1,3,4,5,9)$,
$(1,2,3,4,5,7,12)$, $(1,4,5,6,7,11,13)$; they are the stable lists of §3).
Each needs its own constant from Lemma $\mathrm R_b$ (`midprimes17.md` §4.2).
For $k = 17$ and $k = 18$ we checked with exact rationals that no one-entry
modification $([k]\setminus\{r\})\cup\{mr\}$, $r > k/2$, $2 \le m \le 5$, is
tight. The check agrees, on every case tried, with the formula
$\mathrm{ML} = \max\{\frac1{k+1}, \frac{m}{mr+b_0(r)}\}$ quoted in
D. H. Silver's preprint (Zenodo 10.5281/zenodo.24641893, Theorem C,
unrefereed; it contains the Goddyn–Wong criterion). We do not know a complete
list of tight instances at $k = 17$ or $18$.

**Where uniformity in $p$ is needed.** A non-tight integer tuple is a base at
finitely many primes (Proposition A), so each one is a finite computation:
list its primes and run the cascade there (§4 does this for the one-entry
modifications). A statement for all large $p$ is needed in two places only:
for the tight instances, where Proposition G supplies it, and for the claim
that nothing else is a base.

**What is missing.** By Proposition G a $p$-uniform gate theorem for
$p \ge 353$ is a statement about the *other* bases only. Theorem H of
`level5.md` settles those of height at most $\sqrt{p/(k+1)}$ (they do not
exist unless tight), and that is fewer than 8 for $p \le 1021$. So everything
turns on the bases of larger height. §3–§5 measure them.

## 3. Ladders at $k \le 9$: three regimes (computed)

`ladder.py` runs, for one $(k,p)$:
`covergen` (orderly) $\to$ `expand` $\to$ `hardpart k p 2,3,5`. The last
program decides for every base whether it lies in $\mathcal F_2$ and in
$\mathcal F_3$, and for the bases in both whether it lies in $\mathcal F_5$. It
reuses the exact search of `level5/qlift.c`; its $\mathcal F_q$ equals the set
of bases left open by one lift of `xcascq` at 12 parameter sets (test). The
bases of $\mathcal F_{\{2,3,5\}}$ (the **hard part**) are reduced to unit
orbits and passed to the extended cascade along a chain through $k+1$ and
$2(k+1)$. The prime is reported as a gate iff they all close.

All primes $p > k+1$ in the stated range were run: 857 pairs $(k,p)$.

| $k$ | primes up to | stable list $T_k$ (level one at every large prime) | last non-gate | last prime with a hard orbit outside $T_k$ | last prime with a base outside $T_k$ in $\mathcal F_{\{2,3\}}$ (with repeats) | last prime with level one $\ne T_k$ | peak of level one (bases with repeats, at $p$) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 997 | $(1,2,3,4)$, $(1,3,4,7)$ | 7 | 11 | 31 | 131 | 11 at 41 |
| 5 | 997 | $(1,\dots,5)$, $(1,3,4,5,9)$ | 7 | 23 | 37 | 181 | 45 at 37 |
| 6 | 997 | $(1,\dots,6)$ | 23 | 73 | 281 | 757 | 210 at 43 |
| 7 | 797 | $(1,\dots,7)$, $(1,2,3,4,5,7,12)$, $(1,4,5,6,7,11,13)$ | 17 | 97 | 179 | 617 | 638 at 89 |
| 8 | 647 | $(1,\dots,8)$ | none | 73 | 181 | 577 | 4,261 at 73 |
| 9 | 647 | $(1,\dots,9)$ | 13 | 107 | 197 | 617 | 27,929 at 61 |

Notes on the table.

- Every tuple of every stable list has $\mathrm{ML} = \frac1{k+1}$ exactly
  (`lonely.max_loneliness`, exact rationals; test). The lists are the known
  tight instances.
- "Last" means within the range run. Nothing is claimed beyond it. The
  non-gates are $7$ ($k=4,5$), $11, 23$ ($k = 6$), $11, 17$ ($k = 7$),
  $11, 13$ ($k = 9$): only primes $p \le 2k+11$. "Not a gate" means that
  some hard base did not close along the chain used.
- At $k = 4$ the hard part is empty at large $p$: the tight orbit closes at
  level $5 = k+1$, so it is not in $\mathcal F_5$.

**The tail of level one is a small family of integer tuples.** Above the
generic regime the bases outside $T_k$ are, at each prime, a few reductions of
fixed integer tuples of small height:

| $k$ | bases outside $T_k$ at the last non-rigid primes | height |
| --- | --- | --- |
| 4 | $(1,7,8,9)$, $(1,8,9,10)$ at 101, 103; $(1,8,9,17)$ at 131 | 9–15 |
| 5 | $(1,3,4,5,18)$ at 139, 157, 181; $(1,3,4,5,7)$, $(1,3,4,5,11)$ at 157 | 7–18 |
| 6 | $(1,5,6,11,16,17)$ at 599, 619, 757 | 17 |
| 7 | $(1,2,3,4,5,7,18)$ at 571, 577, 617; $(1,3,4,5,7,13,18)$ at 577, 617 | 18 |
| 8 | $(1,2,5,6,7,8,11,13)$ at 509, 523, 577; $(1,2,3,4,5,7,8,12)$ at 523; one orbit of height 21 at 509 and 577 | 12–21 |
| 9 | $(1,5,6,7,8,11,13,19,54)$ at 541, 569, 617; $(1,2,3,5,6,7,8,9,30)$ at 541 | 30–54 |

- None of these is in $\mathcal F_{\{2,3\}}$: each closes at level 2 or 3.
- For the one-entry modifications of $\iota$ the tail is predicted exactly by
  Proposition A, with no level one. At $k = 7$, `nearbase.py` finds that the
  last prime at which some $([7]\setminus\{r\})\cup\{x\}$, $x \le 200$, is a
  base outside the orbit of $\iota$ is $617$, for $(1,2,3,4,5,7,18)$
  ($\ell = 1/720$). This is the last non-rigid prime of the ladder.
- At $k = 6, 8, 9$ the last non-rigid prime comes from tuples that are not
  one-entry modifications of $\iota$ (the one-entry scan gives 239, 523, 541).

**Regimes.** In every ladder the order of events as $p$ grows is the same.

1. *Generic regime.* Level one grows, peaks (at $p \approx 40$–$90$), and
   decays. Bases have heights up to $h$. The hard part is non-trivial, and
   small covers ($\tau_k(p) \le k-2$) exist; they stop at $p = 13, 17, 19, 43, 61$
   for $k = 5,\dots,9$.
2. *Hard part trivial.* From $p \approx 100$ on, $\mathcal F_{\{2,3,5\}}$ is
   $T_k$. Bases outside $T_k$ with retained 2- and 3-lifts stop a little
   later ($p \le 281$). Level one is still not small here (e.g. 8,330 bases at
   $k = 9$, $p = 131$).
3. *Structured regime.* Level one is $T_k$ plus a few reductions of fixed
   integer tuples of small height.
4. *Rigid regime.* Level one is $T_k$.

**Cost.** The search does not get cheaper as its output shrinks. At $k = 9$
the `covergen` tree has $1.3\cdot10^{5}$ nodes at $p = 101$, where level one
has 22,983 bases, and $4.5\cdot10^{7}$ nodes at $p = 647$, where it has one
base. In the rigid regime the whole cost of a gate is the proof that nothing
but $T_k$ covers.

## 4. $k = 17$ and $k = 18$: the structured tail outlasts the gate range (computed)

`nearbase.py K XMAX PMAX` scans the one-entry modifications
$v(r,x) = ([k]\setminus\{r\})\cup\{x\}$, $k < x \le$ `XMAX`, and lists the
primes at which $v(r,x)$ is a base (Proposition A), leaving out the pairs
where $v \bmod p$ is in the orbit of $\iota$. With `PMAX` $= 20000 \ge 1/\ell(v)$
for every tuple of the scan, the lists are complete for all primes.

| $k$ | tuples that are a base at some prime ($x \le 200$) | last prime | attained by | $\ell$ | primes $251 \le p \le 1021$ with at least one such base |
| --- | --- | --- | --- | --- | --- |
| 7 | 1,235 | 617 | $(1,2,3,4,5,7,18)$ | $1/720$ | |
| 17 | 3,007 | **1693** | $(1,\dots,15,17,32)$ | $1/1728$ | 96 of 119 |
| 18 | 3,086 | 647 | $(1,\dots,17,36)$ | $1/684$ | 46 of 119 |

- At $k = 17$ the tuple $v^* = (1,\dots,15,17,32)$ is a level-one base at 136
  primes. It is the near-tight tuple of `level5.md` ($\mathrm{ML} = 2/35$),
  which has a retained 5-lift at 263 and 317. Beyond 1021 it is a base at
  1051, 1063, 1117, 1153, 1181, 1213, 1229, 1283, 1289, 1321, 1423, 1429,
  1483, 1499, 1531, 1553 and 1693.
- So $I(17,p,1)$ is not the tight orbit alone at any of these primes, and a
  rigidity theorem for 18 runners cannot start below $1693$. In the range
  $719 < p \le 1021$ the scan gives a base at 27 of the 44 primes.
- Two-entry modifications by multiples,
  $([k]\setminus\{r,s\})\cup\{mr,ns\}$ with $m,n \le 4$, stop earlier: 857 at
  $k = 17$, 571 at $k = 18$ (`results/nearbase2_*.json`).
- **These bases close early (computed, `tailclose.py`, no level one).** For
  every prime in the stated range and every one-entry modification
  ($x \le 200$) that is a base there, `hardpart` decides the retained lifts:

  | $k$ | primes | (tuple, prime) pairs | with a retained 2-lift | with a retained 3-lift | with both | with retained 2-, 3- and 5-lifts |
  | --- | --- | --- | --- | --- | --- | --- |
  | 17 | 113 primes in $[251, 1700]$ | 1,285 | 91 | 23 | 17 | **0** |
  | 18 | 46 primes in $[251, 700]$ | 866 | 178 | 0 | 0 | **0** |
  | 7 | 51 primes in $[100, 700]$ | 384 | 108 | 59 | 59 | 41, all of them reductions of the tight $(1,2,3,4,5,7,12)$ |

  So at $k = 17$ every one of them closes at level 2, 3 or 5, and at
  $k = 18$ at level 2 or 3. For $p \le 1021$ this is contained in item 8a of
  `level5.md` (bases sharing at least 15 classes with the tight orbit); the
  range 1021–1700 and $k = 18$ are new.
- For 19 runners the one-entry tail ends at 647. That is a lower bound for
  the rigidity threshold, not the threshold: other families may last longer,
  as they do at $k = 6, 8, 9$.

**Small primes at $k = 17, 18$ (not done).** A ladder at $p = 79, 83$ was
started for both $k$ and stopped. Level one there has $3.0\cdot10^{8}$ and
$1.1\cdot10^{8}$ bases with repeats at $k = 17$, and $3.0\cdot10^{9}$ and
$1.4\cdot10^{9}$ at $k = 18$ (computed from the cover sizes). `hardpart`
ran at fewer than $2\cdot10^{3}$ bases per second there: covers of size 11 to
14 exist at 79, and of size 13 and 14 at 83, so many bases have retained 2-
and 3-lifts (all of the first 20,000 at 83 do) and need the level-5 search.
That is days of CPU. These primes lie deep in the generic regime and say
little about the range where the question lives, so the time went to §5.

## 5. The hard part in the gate range is generic (computed), and its decay (heuristic)

The production runs at 251 and 269 kept every base closing at level $\ge 9$
along $3,3,2,2$. These are the bases with a retained 2-lift and a retained
3-lift (`enumfree17.md` §5). `hardheight.py` and `tiers.py` give:

| | $p = 251$ | $p = 269$ | ratio |
| --- | --- | --- | --- |
| level-one bases (with repeats) | 647,472,221 | 462,993,946 | 0.715 |
| minimal covers of size 15 / 16 (orbits) | 897 / 1,272,419 | 508 / 734,021 | 0.566 / 0.577 |
| hard bases (distinct sorted bases) | 60,760 | 41,526 | 0.683 |
| tier 1: contain a cover by 15 classes | 60,021 (98.8%) | 41,088 (98.9%) | 0.685 |
| tier 2: the rest | 739 | 438 | 0.593 |
| height of the hard bases: 1% / median / max | 73 / 92 / 108 | 87 / 101 / 114 | |
| hard bases of height $\le 60$ | 5 | 1 (the tight orbit) | |
| height of the size-15 covers inside tier 1: min / median / max | 53 / 88 / 102 | 64 / 96 / 108 | |
| minimal integer patterns | 60,193 | 40,925 | |
| patterns common to both primes | 1: the tight orbit | | |

- **The hard bases are not reductions of a fixed list of integer tuples**
  (item 9 of the summary: failed). A random 17-tuple mod $p$ has height about
  $p^{16/17}/2$, which is 90 at 251 and 97 at 269. The hard bases sit there.
  Their one $p$-independent description is the one already in `enumfree17.md`:
  a cover by 15 classes plus two free classes. But those covers are
  themselves generic tuples of $p$, so finding them is a search of the same
  kind as level one.
- **Decay (heuristic).** Between the two primes level one falls by 0.715,
  the hard part by 0.683, the covers of size 15 by 0.566 and tier 2 by
  0.593. **Two primes are a weak basis**, and these two are not typical: the
  sampled orbit counts of `midprimes17.md` §3.2–3.3 (ladder estimates, about
  $\pm5\%$) jump by factors up to 40 between neighbouring primes
  ($6.2\cdot10^{8}$ at 251, $8.9\cdot10^{9}$ at 257, $3.6\cdot10^{8}$ at 269,
  $1.3\cdot10^{10}$ at 271), and 251 and 269 are local minima. The trend in
  those estimates is about $10^{9}$–$10^{10}$ orbits over 257–311,
  $4.3\cdot10^{8}$ at 313 and $2.0\cdot10^{7}$ at 401. A fall by a factor of
  about 50 per 100 in $p$, continued from 401, reaches one orbit near
  $p \approx 800$; the count model
  $\ln N = 17\ln(p/2) - \ln 17! - cp$ fitted to the same points gives
  600–700, because the decay accelerates.
- **Small covers.** Tier 1 needs a cover by at most 15 classes. One is known
  at every prime up to 311 and at 331 and 379; at every other prime
  $313 \le p \le 1103$ a 60 s search found none, which decides nothing
  (`gates.md` §6.1). Continuing the two-point rate, covers of size 15 and
  tier 2 would drop below one orbit near $p \approx 470$–$480$.
- So the expected picture for 18 runners is: generic regime with a
  non-trivial hard part up to roughly 400–500; generic level one with a
  trivial hard part up to roughly 600–800; then the structured regime, up to
  at least 1693. **This is an extrapolation from a handful of sampled counts
  and from $k \le 9$, not a result**, and the individual primes scatter
  widely around it.
- Silver's preprint reports a gate cost growing like $q^{7.8}$ at $K = 17$
  with gates up to 719 (unrefereed, not checked here); our own estimate is
  $p^{6.6}$ (`gates.md`). Either way the cost keeps rising through the range
  where, on this picture, level one has become tiny.

## 6. The Fourier / inclusion–exclusion route (proved, and vacuous)

For a base $b$ and $S \subseteq [k]$ put
$n_S = \#\{a \in [1,h] : a \in N(b_i)\ \forall i \in S\}$, so $n_\varnothing = h$,
and $\delta = \frac2{k+1}$.

**Lemma B (proved; general $k$).** Let $r$ be odd. For every base $b$,
$$\sum_{j=0}^{r} (-1)^j \sum_{\lvert S\rvert = j} n_S \ \le\ 0 .$$
Consequently, if $\lvert n_S - h\delta^{\lvert S\rvert}\rvert \le \varepsilon\, h\delta^{\lvert S\rvert}$
for all $1 \le \lvert S\rvert \le r$, and
$$\varepsilon < \varepsilon_{\max}(k,r) = \frac{\sum_{j=0}^{r}(-1)^j\binom kj\delta^j}{\sum_{j=1}^{r}\binom kj\delta^j}$$
with a positive numerator, then $b$ is not a base.

*Proof.* Let $a$ be uniform on $[1,h]$ and $A_i = \{a \in N(b_i)\}$. Bonferroni's
inequality at an odd order says
$\Pr(\text{no } A_i) \ge \sum_{j \le r} (-1)^j \sum_{\lvert S\rvert=j}\Pr(\bigcap_{i\in S}A_i)$.
A base has $\Pr(\text{no } A_i) = 0$. For the second part, the sum is at least
$h\sum_{j\le r}(-1)^j\binom kj\delta^j - \varepsilon h\sum_{1\le j\le r}\binom kj\delta^j > 0$. ∎

The constants are exact rationals (`bonferroni.py`):

| $k$ | first odd $r$ with a positive main term | main term at $r$ | limit $(1-\delta)^k$ | $\varepsilon_{\max}$ | $2\delta^{-r}$ |
| --- | --- | --- | --- | --- | --- |
| 7 | 3 | 0.0156 | 0.1335 | 0.0043 | 128 |
| 9 | 5 | 0.1293 | 0.1342 | 0.0311 | 6,250 |
| 17 | 5 | 0.1153 | 0.1350 | 0.0232 | 118,098 |
| 18 | 5 | 0.1138 | 0.1351 | 0.0226 | 154,756 |

**Why it fails.** At $k = 17$ the orders 1 and 3 have negative main terms, so
order 5 is needed. A 5-fold intersection has expected size $h\delta^5 = h/9^5$,
which is below $1/2$ for $p \le 9^5 = 59{,}049$ and below 1 for
$p < 118{,}098$. For $p \le 59{,}049$ an integer $n_S$ is never within 2.3% of
$h\delta^5$: it is $0$ (relative error 1) or at least $1$ (relative error
above 1). So the hypothesis of Lemma B holds for no tuple at all for
$p \le 59{,}049$, and it cannot be expected to hold before $p \gg 10^{5}$,
when the intersections are large enough to concentrate. Any version with
smoothed arcs (Selberg majorants, large sieve) has the same obstruction: it
needs the orbit $\{a b/p\}$ to be equidistributed in 5-dimensional boxes of
volume $9^{-5}$ to a few percent, and a $p$-point orbit cannot be for
$p \ll 9^5$. **Failed route**, with the threshold proved.

## 7. Other routes, and where each stops

- **Low height (Theorem H of `level5.md`).** It proves that a base of height
  $H \le \sqrt{p/(k+1)}$ is tight. In the gate range that is $H \le 7$, and the
  bases that occur have height 17 to 114. Failed for the range (already
  recorded there); it is the right tool only far beyond the rigid threshold.
- **A fixed list of integer patterns for the hard part.** Refuted by §5 in the
  gate range. It is true in the structured tail at $k \le 9$ (§3), where it
  is not needed because that tail closes at level 2 or 3.
- **Tier 1 from the small covers** (`enumfree17.md`). Exact, but the covers of
  size 15 have generic height, and finding them costs a covering-number
  search. Not $p$-uniform.
- **Continuous level one (open lead, not attempted).** With
  $\theta_i = b_i/p$, a base is a point $\theta \in (\mathbb R/\mathbb Z)^k$
  such that every integer time $1 \le a \le h$ has some
  $\lVert a\theta_i\rVert < \frac1{k+1}$. A search over real $\theta$ using
  only the times $a \le A$ is $p$-independent: its leaves are boxes of
  $\theta$, and they contain $b/p$ for every base at every prime $p > 2A$.
  If the leaves were tubes around the lines $\mathbb R v$ of the tight and
  near-tight integer tuples, a local argument on each tube (Proposition A,
  Lemma $\mathrm R_b$) would settle every prime $p > 2A$ at once. Two
  obstacles are visible. First, the search has to resolve everything level
  one resolves at the last generic prime, so $A \gtrsim 300$–$350$ at
  $k = 17$ on the heuristic of §5, and it has no unit symmetry (a unit
  multiple of $\theta$ covers different integer times); its cost is at least
  that of one level one near $p \approx 2A$ and probably much more. Second,
  the tubes are not thin: a tube of radius $\rho$ around $\mathbb R\iota$
  contains $b/p$ for every base $b \equiv \lambda\iota + \eta$ with
  $\lvert\eta_i\rvert \le \rho p$, so the local argument is a perturbative
  version of level one, not a finite check. We did not find a way around
  either obstacle.
  A first-order look at the tube around $\mathbb R\iota$ (**heuristic sketch,
  not a proof**): write $\theta = t\iota + \varepsilon$. Near a lonely time
  $j/(k+1)$ of $\iota$ only the two runners $i$ with $ij \equiv \pm1 \pmod{k+1}$
  are at distance exactly $\frac1{k+1}$, and for every direction of
  $\varepsilon$ one of the two signs of $a$ moves them apart to first order. So
  a witness $a$ exists as soon as $at \bmod 1$ falls in a window of width
  proportional to $\lvert a\varepsilon\rvert$ around $j/(k+1)$ for some
  $a \lesssim 1/\lvert\varepsilon\rvert$. That is automatic when $t$ is far
  from rationals of small denominator, and it is exactly what can fail when
  $t \approx r/s$ with $s$ small. Those are the points
  $\theta \approx \frac rs\iota$, i.e. the lifts of $\iota \bmod s$: the cascade
  structure returns inside the tube.
- **Transference (failed in `level5.md`; quantified here, heuristic).** A base
  must have a short integer relation $m\cdot b \equiv 0 \pmod p$: otherwise the
  orbit $\{ab/p\}$ is dense enough to meet the cube
  $[\frac1{k+1},\frac k{k+1}]^k$. With the best transference constant we know
  of (Banaszczyk's $\mu(L)\,\lambda_1(L^*) \le n/2$ for the Euclidean covering
  radius, quoted from memory and not re-read) "short" means Euclidean length
  about $k(k+1)/(k-1) \approx 19$ at $k = 17$. The ball of that radius in
  $\mathbb Z^{17}$ has about $9\cdot10^{20}$ points, and each relation only
  reduces the dimension by one. Level one at 251 is $10^{11}$ nodes. So
  relation-first searches are worse than level one by many orders.

## 8. Conjectures and verdict

**Conjecture S (structured tail).** For every $k$ there are a height $H_k$
and a prime $P_k$ such that, for every prime $p > P_k$, every base of
$I(k,p,1)$ has height at most $H_k$. Computed: with $H_k = 21$ and the ranges
of §3, this holds for $p > 353$ at $k = 6$, $p > 523$ at $k = 7$ and
$p > 293$ at $k = 8$ (heights were recorded when level one has at most 300
bases).

**Conjecture H (hard part).** For every $k$ there is a prime $Q_k$ such that
for every prime $p > Q_k$ the bases with retained lifts at 2, 3 and 5 are
reductions of tight integer tuples. Computed: $Q_k \le 11, 23, 73, 97, 73, 107$
for $k = 4,\dots,9$ within the ranges of §3. For $k = 17$ the extrapolation
of §5 suggests $Q_{17}$ of the order of 500 (heuristic; a cover by 15 classes
is known at 379).

Both are true for all large $p$ if a compactness argument of the kind used by
Tao (arXiv:1701.02048) applies to level one, with no usable bound; we did not
write that argument out, and we do not claim it.

**Verdict.** This route cannot remove the large gates.

1. A gate theorem "all $p \ge P_0$" would have to prove Conjecture S or H
   with an explicit threshold inside the gate range. No method here does:
   the low-height theorem is proved but says nothing below
   $p = 18\cdot17^2 = 5{,}202$ (a base with 17 distinct classes has height at
   least 17), the inclusion–exclusion lemma nothing below $59{,}049$, and the structured tail itself
   lasts to at least 1693 at $k = 17$.
2. The data suggest that for $p \gtrsim 500$ (heuristic) the cascade stage of an
   18-runner gate should be trivial: the hard part is the tight orbit, which
   Theorem K kills for $p \ge 353$. That confirms where the cost is. It is
   the level-one search, and that search is the proof of exactly the
   statement a gate theorem would assert.
3. What would change the cost by orders of magnitude is a cheaper proof that
   no generic tuple covers, for one prime or for all large primes together
   (the continuous search of §7). We have no evidence that such a proof is
   cheaper than level one.
4. For 19 runners the same picture is expected, with the one-entry tail
   ending at 647. The $k = 18$ numbers here are that scan, the Bonferroni
   constants, and the check that no one-entry modification is tight.

## 9. Reproduction

In `computations/lonely-runner/asym17/`:

- `python3 ladder.py WORK OUT.jsonl 7 9-800` (all primes in a range, 4 jobs);
  `python3 summarize.py results/ladder_*.jsonl > results/summary.json`.
  The ladders took about 0.6 CPU-h in total; the cost is dominated by
  $k = 9$, $p > 500$ (up to 80 s per prime).
- `python3 nearbase.py 17 200 20000`, `python3 nearbase.py two 17 4 20000`
  (40 s and 10 s).
- `python3 hardheight.py 251 ../gate251/results/level_ge9_bases.jsonl.gz 269 ../gate269/results/level_ge9_bases.jsonl.gz`,
  `python3 tiers.py 251 ../gate251/results/level_ge9_bases.jsonl.gz`.
- `python3 tailclose.py WORK 17 200 251 1700` (about 2 min).
- `python3 bonferroni.py`.
- `python3 -m pytest test_asym17.py` (23 tests, about 15 s): `hardpart` against `xcascq` at 12
  parameter sets, with a negative control (a build that reports every base);
  the rigid level one at $(7, 631)$; a non-gate; exact tightness; heights;
  the committed summary against the committed records; the Bonferroni
  constants; the `nearbase` scan at $k = 7$ against the ladder.

Sources: T. Tao, *Some remarks on the lonely runner conjecture*,
arXiv:1701.02048 (cited for context only; no statement of it is used).
D. H. Silver, *Lonely runner conjecture up to 18 runners*, Zenodo
10.5281/zenodo.24641893 (unrefereed; cited for its cost law, its gate range
and the one-entry formula, none of which is used in a proof here).
L. Goddyn and E. B. Wong, *Tight instances of the lonely runner* (the tight
one-entry modifications; cited through Silver's statement).
