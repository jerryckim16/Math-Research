# Lonely runner, LRC(17): defect searches at the expensive gates ($\tau_{17}\ge16$)

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/enumfree17b.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Partly reviewed by the coordinator (2026-11-29).** Lemma Z and Corollary $\mathrm M_q$ were read: they restate Corollary M2 and Lemma S at $d = q$, where $c(1) = \lceil 2q/18\rceil = 1$ for $q \le 7$. The 35 tests were re-run and all pass. The cost comparisons are **heuristic** Knuth estimates. The level-5 observations at $251$ are computed on samples and on tier 2 only; for tier 1 they are heuristic. This note is mainly a record of **failed routes**: no defect search found is cheaper than level one by a factor of 10.

Continuation of `enumfree17.md` (Lemma M, Corollaries M2 and M3, Lemma J,
Proposition T; notation as there). Code: `computations/lonely-runner/enumfree/`
(`defcov.c`, tests in `test_enumfree.py`). Labels follow the README:
**proved**, **computed**, **heuristic**. Knuth estimates are heuristic
(sampling); their standard errors are given.

**Question.** At a gate with $\tau_{17}(p)\ge16$ (the J-empty candidates
$313\le p\le1021$) tier 1 is empty, so every retained 2- and 3-lift is a
defect family: its zero set $Z$ does not cover, and the gap must be filled by
the free coordinates (Corollaries M2, M3). Can that structure be searched
directly, more cheaply than level one?

**Answer: no, not by a factor 10.** The defect searches are exact (tested),
but their trees are about as large as level one: from 0.7 to 1.4 times
level one for the cheapest part (two odd coordinates at level 2), and more
once all the parts are added. §3 explains why. Level 5 and level 7 (§4)
have much stronger side conditions, and at 251 no sampled base other than the
tight orbit has a retained 5-lift (all 739 tier-2 bases were tested). But this makes the defect search harder,
not easier, because the zero set gets smaller.

## Summary

| # | Statement | Label |
| --- | --- | --- |
| 1 | Lemma Z: $\mathcal F_2$ is exactly the set of $Z\sqcup O$ with $\lvert O\rvert\ge2$, $Z\ne\varnothing$ and $\bigcup_ZN\supseteq[1,h]\setminus D(O)$; the analogue at level 3 uses the triple-blocked set $T(F,e)$ | **proved** |
| 2 | Corollary $\mathrm M_q$: for a prime level $q\in\{3,5,7\}$, a retained $q$-lift has at least $q$ coordinates $\not\equiv0\pmod q$, and every time missed by the zero set is blocked at its $q$ shifts by $q$ distinct free coordinates | **proved** |
| 3 | `defcov.c`: exact search for near-covers (at most $S$ classes, at most $D$ missed times), with the cut "the missed set lies in some $D(x,y)$". Equal to brute force at 6 small cases; negative control caught | **computed** (tests) |
| 4 | The worst defect sizes $\Delta_2(2)=\max\lvert D(x,y)\rvert$, $\Delta_2(3)$, $\Delta_3(3)=\max\lvert T(F,e)\rvert$: 9, 18, 12 at 313 and 11, 23, 15 at 401, attained by ratio-2 and ratio-3 configurations such as $(1,2,4)$ | **computed** (exhaustive over the unit-normalised sets) |
| 5 | Knuth estimates at 313 and 401: no defect search beats level one by more than a factor 1.5 | **heuristic** |
| 6 | Why the cut is weak: 88% (313) and 91% (401) of all pairs of times lie in some $D(x,y)$, on average in 6 and 10.5 of them. So a missed set of size $\le2$ is rarely cut, and each allowed miss multiplies the tree | **computed** |
| 7 | $\Lambda=\{5\}$: at 251, none of 100 sampled level-one bases and none of 200 bases of $\mathcal F_{\{2,3\}}(251)$, and of the 739 tier-2 bases only the tight orbit, has a retained 5-lift | **computed** on samples; heuristic as a statement about the gate |

---

## 1. Exact defect characterisations

**Lemma Z (proved).** Let $b$ be a base, written as a multiset $Z\sqcup O$ of
classes.

1. $b$ has a retained 2-lift whose odd coordinates are $O$ iff
   $\lvert O\rvert\ge2$, $Z\ne\varnothing$, and
   $$\bigcup_{v\in Z}N(v)\ \supseteq\ [1,h]\setminus D(O),\qquad D(O)=\Big(\bigcup_{x\in O}N(x)\Big)\cap\Big(\bigcup_{y\in O}H(y)\Big).$$
2. $b$ has a retained 3-lift whose nonzero coordinates are $F$ (with residues
   $e\in\{1,2\}^F$) iff $\lvert F\rvert\ge3$, $Z\ne\varnothing$, and $\bigcup_ZN\supseteq[1,h]\setminus T(F,e)$,
   where $T(F,e)$ is the set of folded times $a$ such that three distinct
   $j_0,j_1,j_2\in F$ satisfy $\lVert ab_{j_s}/p+se_{j_s}/3\rVert<1/18$ for $s=0,1,2$.

*Proof.*

1. By Corollary M2 the lift is retained iff $\lvert O\rvert\ge2$,
   $Z\ne\varnothing$ and every time $a$ lies in $N(Z)\cup H(O)$; also $a$
   lies in $N(Z)\cup N(O)$, since $b$ covers. A time outside $N(Z)$ therefore
   lies in $N(O)\cap H(O)=D(O)$. Conversely, if $[1,h]\setminus N(Z)\subseteq D(O)$,
   then every time is in $N(Z)\cup H(O)$, and $b$ covers. (Since
   $N(x)\cap H(x)=\varnothing$, $D(O)$ is the set of the earlier note.)
2. The same argument with Corollary M3: a time outside $N(Z)$ must be blocked
   at $s=0,1,2$ by three distinct free coordinates, which is the definition
   of $T(F,e)$, and $s=0$ for such a time is then covered too. ∎

So $\mathcal F_2$ (and likewise $\mathcal F_3$) can be listed by listing *near-covers*:
sets $Z$ of $17-f$ classes that miss a set $E$ of times with
$E\subseteq D(O)$ for some $f$-set $O$. The size of $E$ is at most
$\Delta_2(f)=\max_{\lvert O\rvert=f}\lvert D(O)\rvert$. When $\tau_{17}(p)\ge16$,
$E\ne\varnothing$ for every $f\ge2$.

**Corollary $\mathrm M_q$ (proved).** Let $q\in\{3,5,7\}$ be prime, $p\ne q$,
and let $e$ be a retained $q$-lift of $b$. Put $F=\{i:e_i\ne0\}$ and $Z$ for
the rest. Then $\lvert F\rvert\ge q$, $Z\ne\varnothing$, and every time $a$
not in $\bigcup_Z\pm N(b_i)$ is blocked at each of its $q$ shifts by a
different coordinate of $F$. In particular such an $a$ has
$\lVert qab_j/p\rVert<q/18$ for at least $q$ indices $j\in F$.

*Proof.*

- Lemma S at $d=q$ has $c(1)=\lceil2q/18\rceil=1$ for $q\le9$, so it settles
  $e$ when $2\le\lvert F\rvert\le q-1$. The gcd clause settles it when
  $\lvert F\rvert\le1$. So $\lvert F\rvert\ge q$.
- The time $a=0$ at shift $s\ne0$ puts every coordinate of $F$ at a nonzero
  multiple of $1/q$, at distance $\ge1/q>1/18$ from $\mathbb Z$. So some
  coordinate has $e_i=0$.
- For $j\in F$ the $q$ positions $ab_j/p+se_j/q$ are spaced $1/q>1/9$ apart,
  so $j$ blocks at most one shift. A coordinate of $Z$ blocks all shifts or
  none. The rest is Lemma M; the last claim holds because a blocking $j$ puts
  $ab_j/p$ within $1/18$ of $\frac1q\mathbb Z$. ∎

At $q=3$ this is Corollary M3. At $q=5$ the zero set has at most 12 classes,
and at $q=7$ at most 10.

## 2. The searches

**`defcov k p S D`** lists every set $Z\ni1$ of at most $S$ classes that misses
at most $D$ folded times (the unit action puts class 1 in $Z$).

- It branches on the uncovered time $x$ with the fewest allowed classes: one
  branch per class covering $x$, the $i$-th forbidding the first $i-1$, and
  one *exception* branch, in which $x$ stays uncovered and all its classes are
  forbidden.
- Every such $Z$ reaches a leaf $(T,E)$ with $T\subseteq Z$ and $E$ exactly
  the set of times $Z$ misses, along its own first-choice path.
- Cut: the $S-\lvert T\rvert$ best gains must reach the number uncovered minus
  the remaining budget.
- **`PAIRS=1`** adds the cut of Lemma Z for $f=2$: the exception set must lie
  in $D(x,y)$ for some pair $x<y$ (a bitset over the $\binom h2$ pairs,
  intersected at every exception).
- Tests (`test_enumfree.py`): at $(k,p,S,D)=(7,37,5,2)$, $(7,37,6,4)$,
  $(8,47,6,3)$ and $(5,31,3,5)$, and with `PAIRS` at $(7,37,6,4)$ and
  $(8,47,6,3)$, every set found by brute force over all $Z\ni1$ is contained
  in a leaf with the right missed set, and every leaf is correct. A build that
  never takes the exception branch fails the test.

With Lemma Z, the part of $\mathcal F_2$ with $f$ odd coordinates is found by
`defcov 17 p (17-f) Δ₂(f)` with the $D(O)$ cut (implemented for $f=2$
only), followed by a small search for $O$ at each leaf (not implemented,
since the first step is already too slow). The part of $\mathcal F_3$ with $f$ nonzero coordinates
is found by `defcov 17 p (17-f) Δ₃(f)`.

**Worst defect sizes** (`delta.py`, `delta3.py`; exhaustive over the sets
normalised by $x=1$; folded times).

| $p$ | $h$ | $\Delta_2(2)$ | $\Delta_2(3)$ | $\Delta_3(3)$ |
| --- | --- | --- | --- | --- |
| 251 | 125 | 7 | 14 | 9 |
| 313 | 156 | 9 | 18 | 12 |
| 401 | 200 | 11 | 23 | 15 |

- $\Delta_2(2)$ is attained at $y=2x$, $\Delta_2(3)$ at $(1,2,4)$, and
  $\Delta_3(3)$ at classes $(1,1,3)$ with residues $(1,2,1)$.
- Typical values are much smaller. At 313, $\lvert D(1,y)\rvert$ is 3 or 4
  for 112 of the 155 values $y\ge2$. For random triples, $T$ has about one
  element.

## 3. Costs, and why the cut is weak (heuristic)

Knuth estimates, 2,000–3,000 probes. Level one is `jointcov 17 p 1 F`, the
same naive code as the searches (class-1 root, no orderly rule), so the
ratios compare like with like. `covergen` needs about 20 times fewer nodes
than this code at 251 ($1.05\cdot10^{11}$ against $2.2\cdot10^{12}$).

| search | $p=313$ | $p=401$ |
| --- | --- | --- |
| level one (all covers by $\le17$ classes) | $3.4\cdot10^{13}$ | $2.8\cdot10^{14}$ |
| $\tau$ proof: no cover by 15 classes ($S=15$, $D=0$) | $4.0\cdot10^{10}$ ($\pm12\%$) | $2.5\cdot10^{11}$ ($\pm10\%$) |
| level 2, $f=2$: $S=15$, $D=\Delta_2(2)$, no cut | $2.1\cdot10^{15}$ ($\pm56\%$) | — |
| level 2, $f=2$: $S=15$, $D=\Delta_2(2)$, $D(O)$ cut | $4.8\cdot10^{13}$ ($\pm10\%$) | $1.9\cdot10^{14}$ ($\pm11\%$) |
| level 2, $f=3$: $S=14$, $D=\Delta_2(3)$, no cut | $8.6\cdot10^{15}$ ($\pm50\%$) | — |
| level 3, $f=3$: $S=14$, $D=\Delta_3(3)$, no cut | $3.6\cdot10^{13}$ ($\pm33\%$) | $3.9\cdot10^{14}$ ($\pm43\%$) |

Smaller budgets at 313: $(S,D)=(15,2)$: $1.3\cdot10^{12}$; $(15,4)$ with the cut:
$3.3\cdot10^{12}$; $(14,2)$: $3.3\cdot10^{10}$; $(14,4)$: $5.4\cdot10^{11}$;
$(13,0)$: $2.6\cdot10^{7}$.

**Reading.**

- The cheapest part alone ($f=2$ at level 2, with the cut) is 1.4 times
  level one at 313 and 0.7 times at 401. A complete search for $\mathcal F_2$
  also needs $f=3,4,\dots$, up to the tight orbit ($f=9$ at 251), and those
  parts have larger budgets. So the defect route is **not** cheaper than
  level one, let alone by a factor 10. Question 2 of the task (validate a
  cheaper search exactly) does not arise.
- The searches cost about level one because a near-cover search is level one
  in disguise. $Z$ plus the $f$ free classes is the base. The defect
  condition is a condition on the last $f$ classes, so it can only prune the
  last $f$ levels of what is effectively a level-one tree, and the
  exception branches replace the coverage cut there by a budget.

**Why the $D(O)$ cut is weak (computed).**

- Without a normalised $O$ (the unit action is spent on putting class 1 in
  $Z$), the family $\{D(x,y)\}$ is closed under units and covers almost every
  small set of times:

  | $p$ | pairs $x<y$ | mean $\lvert D(x,y)\rvert$ | pairs of times in some $D(x,y)$ | mean number of such $D$ per pair of times |
  | --- | --- | --- | --- | --- |
  | 313 | 12,090 | 3.73 | 10,686 of 12,090 (88%) | 6.0 |
  | 401 | 19,900 | 4.86 | 18,100 of 19,900 (91%) | 10.5 |

  So an exception set of size $\le2$ is cut only in the 12% (9%) of cases
  not covered, and the cut bites only from three misses on.
- The budget is the worst case $\Delta_2(f)$, which comes from rare ratio-2
  pairs. Splitting off those pairs and searching them $O$-first ($x=1$ fixed,
  $Z$ then has no symmetry left) costs about $h/15$ times a 15-class search
  per pair, i.e. $\gtrsim10^{12}$ nodes per pair at 313. That is no better.
- Each allowed miss multiplies the tree. At 313 with $S=15$:
  $4.0\cdot10^{10}$ ($D=0$), $1.3\cdot10^{12}$ ($D=2$), $2.1\cdot10^{15}$
  ($D=9$).

**A by-product.** Proving $\tau_{17}(p)\ge16$ is the $(S,D)=(15,0)$ search:
about $4\cdot10^{10}$ nodes at 313 (about 6 CPU-h at the 0.54 µs per node of
the 251 run) and $2.5\cdot10^{11}$ at 401. That is roughly $10^{-3}$ of level
one with the same code. It was not run; 313 is still only a $\tau$
*candidate* (`gates.md` §6.1). It is also the smallest one: every prime
$\le311$ has a 15-cover, so there is no $\tau=16$ prime below 313 to test on.

## 4. A different level set: $\Lambda\ni5$

By Corollary $\mathrm M_5$ a retained 5-lift has at least 5 free coordinates,
and each time missed by its zero set ($\le12$ classes) is blocked five times
over. That is far more restrictive than levels 2 and 3, where 2 and 3 free
coordinates suffice.

**Measurements at 251** (`xcasc 17 251 5`, one lift by 5 from level one;
computed per base):

| bases | with a retained 5-lift |
| --- | --- |
| 100 ladder samples (`midp17/results/ad2_p251.jsonl.gz`) | 0 |
| 200 bases of $\mathcal F_{\{2,3\}}(251)$ (the first 200 of the sorted list) | 0 |
| all 739 tier-2 bases of 251 (§5 of `enumfree17.md`; 4,086 s) | 1: the tight orbit |
| the tight orbit $(1,\dots,17)$ | 1 (one retained orbit) |

So tier 2 meets $\mathcal F_5$ only in the tight orbit (computed), and
$\mathcal F_{\{2,3,5\}}(251)$ may well be the tight orbit alone (heuristic for
tier 1: 200 of 59,439 orbits tested). Two things stop this from helping:

- **Per-base cost.** One lift by 5 costs 2.4–4.6 s per base at 251 (about 7 s
  on tier-2 bases), against about 0.4 ms for level 3. On all $6.5\cdot10^{8}$
  bases that would be $10^{9}$ CPU-s, so level 5 is only usable on a set
  that is already small, such as $\mathcal F_{\{2,3\}}$.
- **No level-one-free search.** The defect search for $\mathcal F_5$ would
  need $Z$ of at most 12 classes and a budget of at least $\delta(12)$, the
  least number of times that 12 classes miss. At 313 a local search
  (`delta_ls.py`, 40 restarts of 3,000 moves; upper bounds only, heuristic)
  finds sets with $\delta(15)\le2$, $\delta(14)\le4$, $\delta(13)\le8$,
  $\delta(12)\le12$, $\delta(11)\le17$ and $\delta(10)\le23$ misses. Exact
  values were not obtained: the exhaustive `defcov` runs became too slow
  beyond $(S,D)=(13,1)$. Budgets of that size make the near-cover
  tree far larger than level one (§3: the tree grows by a large factor per
  allowed miss), and large $f_5$ (the tight orbit has $f_5=14$) is not
  bounded at all.

## 5. Failed routes (kept)

1. **$\mathcal F_2$ by near-covers with the $D(O)$ cut** (§3): the $f=2$ part
   alone costs 0.7–1.4 times level one; the cut is weak for the reasons of §3.
2. **$\mathcal F_3$ by near-covers** ($f=3$, $D=\Delta_3(3)$): 1.1–1.4 times
   level one with no cut. A triple cut ($E\subseteq T(F,e)$) was not
   implemented. By the same count as for pairs it would not cut sets of size
   $\le2$: about $2.5\cdot10^{6}$ sets $T(F,e)$ at 313, against $1.2\cdot10^{4}$
   pairs of times.
3. **$O$-first search** (fix the odd classes, then cover the rest): it costs
   the unit symmetry, a factor about $h/15$, times the number of $O$ (§3).
4. **Tier 2 at 251 without level one** (question 4): not attempted. It needs
   all of $f=2,\dots,9$, and by the costs above it would be at least as
   expensive as level one.

## 6. What would be needed

A level-one-free method has to cut *early*, while a partial set of classes is
still far from a cover. Every defect condition found here (Lemma Z,
Corollaries M2, M3, $\mathrm M_q$) is a condition on the complete base, so it
prunes only the last few levels. Two leads remain:

- An *early* invariant: a property of a partial set of classes that already
  forbids every completion from having retained 2- and 3-lifts. None is known.
- A level-5 or level-7 filter applied to the output of a cheaper
  superset search. That helps only if the superset search exists.

Neither is in reach of the tools here.

## 7. Files and reproduction

New files in `computations/lonely-runner/enumfree/`:

| file | what it does |
| --- | --- |
| `defcov.c` | near-cover search (§2); `KNUTH=n` estimates the tree, `PAIRS=1` adds the $D(O)$ cut; `-DNOEXC` is the negative control |
| `delta.py`, `delta3.py` | $\Delta_2(2)$, $\Delta_2(3)$ and $\Delta_3(3)$ (§2) |
| `delta_ls.py` | local-search upper bounds for $\delta(s)$ (§4; heuristic) |
| `results/p251_tier2_level5.jsonl.gz` | the level-5 test of the 739 tier-2 bases (§4) |
| `test_enumfree.py` | now also the `defcov` tests and the tier-2 level-5 record (35 tests) |

From `computations/lonely-runner/enumfree/`:

```
cc -O3 -march=native -o defcov defcov.c -lm
KNUTH=2000 ./defcov 17 313 15 0             # tau proof estimate
PAIRS=1 KNUTH=3000 ./defcov 17 313 15 9     # level 2, f = 2, with the D(O) cut
KNUTH=2000 ./defcov 17 313 14 12            # level 3, f = 3
KNUTH=2000 ./jointcov 17 313 1 F            # level one, same code (enumfree17.md)
python3 delta.py 313; python3 delta3.py 313 # worst defect sizes
../midp17/xcasc 17 251 5 < tier2.txt       # tier2.txt: the 739 bases of enumfree17.md section 5
python3 -m pytest -q test_enumfree.py
```
