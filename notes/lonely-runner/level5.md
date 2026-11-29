# Lonely runner, LRC(17): level 5 — which bases keep a retained 5-lift

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/level5.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** Not reviewed. **No theorem that characterises $\mathcal F_5(p)$ without level one was found, and no gate is closed by this note.** What is here: four short proved statements (§2, §3), exact censuses at 10 and 12 runners (§4), a full computation at $p = 251$, an exact search around the tight orbit at every prime from 251 to 1021, and samples (§5), a conjecture (§6), and the failed routes (§7). One computed fact contradicts the lead as it was stated: $\mathcal F_5(263)$ is not the tight orbit alone.

Track notes of the level-5 agent (2026-11-29). They continue `enumfree17.md`
(Lemma M, Lemma J) and `enumfree17b.md` (Corollary $\mathrm M_q$, the level-5
lead). Definitions follow `midprimes17.md` §1. Code and data:
`computations/lonely-runner/level5/`.

Labels follow the README: **proved**, **computed** (exact computation with
tested code), **heuristic**.

**The question.** Is there a theorem "for every prime $p$ in a range, every
base with a retained 5-lift is of an explicit form $X$", so that a gate closes
by Lemma J plus a check of $X$, with no enumeration of level one?

**The answer so far: no.** The lead is real, but it is a statement about
near-tight integer tuples, and proving it looks as hard as the problem itself.

- At $p = 251$ the lead is now exact inside $\mathcal F_{\{2,3\}}$: **of the 60,760 bases with a retained 2-lift and a retained 3-lift, only the tight orbit has a retained 5-lift** (computed).
- For $\mathcal F_5$ alone the lead is **false at two primes of the gate range**: the near-tight tuple $v^* = (1,\dots,15,17,32)$, with $\mathrm{ML} = 2/35$, is a base with a retained 5-lift at $p = 263$ and $p = 317$ (computed, §5.6). It has no retained 3-lift there, so $\mathcal F_{\{2,3,5\}}$ is not affected.
- Around the tight orbit the answer is known at every prime $251 \le p \le 1021$, without level one: among the bases sharing at least 15 of the 17 classes, $\mathcal F_{\{2,3,5\}}(p)$ is the tight orbit alone, and $\mathcal F_5(p)$ adds only $v^*$ at 263 and 317 (computed, §5.5).
- At 10 runners ($k = 9$) every level-one base was tested at all 22 primes $23 \le p \le 113$. From $p = 79$ on, $\mathcal F_5(p)$ is the tight orbit alone at seven primes, and the tight orbit plus one more orbit at $p = 97$ and $p = 107$ (and again at 137 and 163).
- Every exception found at 18 runners, at 12 runners, and at 10 runners from $p = 73$ on, is the reduction of a fixed integer tuple that is *near-tight*: its lonely times form a few intervals too short to contain a grid time. Such a tuple can be handled exactly and without level one (Proposition A, `nearlonely.py`). What is missing is a proof that nothing else occurs.
- A proved statement of the wanted kind exists (Theorem H), but only for $5p \ge 18H^2$, where $H$ is the height of the lift. In the gate range $251 \le p \le 1021$ that is $H \le 16$, which no tuple with 17 distinct speeds satisfies.

## Summary

| # | Statement | Label |
| --- | --- | --- |
| 1 | Lemma Q: at a prime level $q$ a lift is retained iff it blocks every grid time and has at least $f_q = \max(2, \lceil q/c\rceil)$ nonzero residues, $c = \lceil 2q/(k+1)\rceil$. Label form of the blocking condition for $q < (k+1)/2$ | **proved** |
| 2 | Lemma D: the zero set $Z$ of a retained $q$-lift misses at least $\tau_k(p) - \lvert Z\rvert$ folded times. So at $k = 17$ no Lemma T family exists at level 5 when $\tau_{17}(p) \ge 13$, nor at level 7 when $\tau_{17}(p) \ge 11$ | **proved** |
| 3 | Proposition A: an integer tuple with no lonely time on the grid $\frac{1}{qp}\mathbb Z$ gives a base with a witness-free $q$-lift. The tight orbit is in $\mathcal F_q(p)$ for every prime $q \le 17$, $q \ne p$ (at $k = 17$) | **proved** |
| 4 | Theorem H: a tuple of height at most $H$ at a modulus $N \ge (k+1)H^2$ is witness-free only if it is the reduction of an integer tuple with $\mathrm{ML} = 1/(k+1)$ exactly. Vacuous for $k = 17$ below $p = 1041$ | **proved** |
| 5 | `qlift.c`: an exact test for a retained lift at a prime level, about 400 times faster at level 5 than `xcasc` on the tier-2 bases of 251. Equal to the Lemma M reference on 9 small cases; two negative controls caught | **computed** (tests) |
| 6 | $\mathcal F_{\{2,3,5\}}(251)$ is the tight orbit alone: all 60,760 bases of $\mathcal F_{\{2,3\}}(251)$ tested | **computed**; rests on the production run's level-one completeness |
| 7 | Census at $k = 9$, $q = 5$, all primes $23 \le p \le 113$, and at $k = 11$, $q = 5$, at selected primes: sizes of $\mathcal F_5$ and the integer tuples behind them | **computed** (level one enumerated with `covergen`) |
| 8 | Samples at $k = 17$: no sampled orbit has a retained 5-lift at 251, 263, 269, 277 (5,000 each); at 12 primes with $\tau_{17} \ge 13$ all 421 sampled bases with retained 2- and 3-lifts close at level 5 | **computed** per base; **heuristic** as statements about the gates |
| 8a | Neighbourhood of the tight orbit (bases sharing at least 15 classes with it; at least 14 at 50 of the primes) at all 119 primes $251 \le p \le 1021$: $\mathcal F_{\{2,3,5\}}$ is the tight orbit; $\mathcal F_5$ adds $v^* = (1,\dots,15,17,32)$ at 263 and 317 | **computed** (exact, no level one) |
| 8b | $\mathcal F_5(263)$ and $\mathcal F_5(317)$ contain the orbit of $v^*$, $\mathrm{ML}(v^*) = 2/35$ | **computed** |
| 9 | Conjecture N (near-tight origin) and the count that makes "random" retained 5-lifts unlikely | conjecture; **heuristic** |
| 10 | Averaging over the shifts, a transference bound, a real-time shift lemma, a low-height search: none gives a level-one-free method | failed routes |

---

## 1. Setting

Fix $k$ ($k = 17$ for the gates), a prime $p > k+1$, and $h = (p-1)/2$. A
*base* $b$ is a sorted $k$-multiset of folded classes that covers every folded
time. For a prime $q \ne p$, a *$q$-lift* of $b$ is a residue vector
$e \in \mathbb Z_q^k$. Coordinate $i$ *blocks* the grid time $(a,s) \in \mathbb Z_p \times \mathbb Z_q$ if
$$\Big\lVert \frac{a b_i}{p} + \frac{s e_i}{q} \Big\rVert < \frac{1}{k+1}.$$
By Lemma M of `enumfree17.md`, $e$ is *retained* iff every $(a,s)$ with
$s \ne 0$ is blocked and $e$ is not settled by the gcd clause or by Lemma S.
$\mathcal F_q(p)$ is the set of bases with a retained $q$-lift, and
$\mathcal F_\Lambda = \bigcap_{l \in \Lambda} \mathcal F_l$.

For a lift $e$ put $F = \{i : e_i \ne 0\}$ (the *free* coordinates) and
$Z = [k] \setminus F$ (the *zero set*). $U$ is the set of times
$a \in \mathbb Z_p^*$ that no class of $Z$ covers.

The *tight orbit* is the base $(1, 2, \dots, k)$.

Lemma S needs $\mathrm{LRC}(m)$ for $m \le k-2$. At $k = 17$ that is
Allikvere's unrefereed 16-runner claim, as everywhere in these notes.

## 2. Prime levels

**Lemma Q (proved).** Let $q \ne p$ be prime, $c = \lceil 2q/(k+1) \rceil$ and
$f_q = \max(2, \lceil q/c \rceil)$.

1. A $q$-lift $e$ is settled iff $\lvert F \rvert < f_q$. So $e$ is retained iff every $(a,s)$ with $s \ne 0$ is blocked and $\lvert F \rvert \ge f_q$.
2. If $q \le k$, a retained $q$-lift has $Z \ne \varnothing$.
3. Let $q < (k+1)/2$, so that $c = 1$ and $f_q = q$. For $j \in [k]$ and $a \in \mathbb Z_p$ there is at most one $c_j(a) \in \mathbb Z_q$ with
   $$\Big\lVert \frac{a b_j}{p} - \frac{c_j(a)}{q} \Big\rVert < \frac{1}{k+1}.$$
   A free coordinate $j$ blocks $(a,s)$ iff $c_j(a)$ exists and $s = -c_j(a)\,e_j^{-1}$. Hence $e$ is retained iff $Z \ne \varnothing$, $\lvert F \rvert \ge q$, and for every $a \in U$
   $$\{\, c_j(a)\,e_j^{-1} : j \in F,\ c_j(a) \text{ exists} \,\} = \mathbb Z_q .$$

*Proof.*

1. The only divisor $d \ge 2$ of $q$ is $q$.
   - The gcd clause asks for $\gcd(q, e_j : j \ne i) > 1$ for some $i$, i.e. $e_j = 0$ for all $j \ne i$. That is $\lvert F \rvert \le 1$.
   - Lemma S at $d = q$ has $E = F$ and $g_i = 1$, so it settles $e$ iff $\lvert F \rvert \ge 2$ and $\lvert F \rvert\, c < q$.
   - Together: settled iff $\lvert F \rvert \le 1$ or $2 \le \lvert F \rvert < q/c$, i.e. iff $\lvert F \rvert < f_q$.
2. Here $q \le k$ is assumed. The time $(0,s)$ with $s \ne 0$ puts coordinate $i$ at $s e_i/q$. For $e_i \ne 0$ this is a nonzero multiple of $1/q$, at distance at least $1/q > 1/(k+1)$ from $\mathbb Z$. So the time is blocked only by a coordinate with $e_i = 0$.
3. The points $c/q$ are $1/q > 2/(k+1)$ apart, so at most one lies within $1/(k+1)$ of $a b_j/p$. Coordinate $j$ blocks $(a,s)$ iff $a b_j/p$ is within $1/(k+1)$ of $-s e_j/q$, i.e. iff $c_j(a) = -s e_j$. A coordinate of $Z$ blocks $(a,s)$ for every $s$ iff its class covers $a$. So a time outside $U$ is blocked at every shift, and a time $a \in U$ is blocked at $s$ iff some free $j$ has $s = -c_j(a) e_j^{-1}$. As $s$ runs over $\mathbb Z_q$, so does $-s$; this gives the displayed condition (the shift $s = 0$ is included: it holds because $b$ covers, and it is the case $c_j(a) = 0$). ∎

At $k = 17$: $f_2 = 2$, $f_3 = 3$, $f_5 = 5$, $f_7 = 7$, $f_{11} = 6$ and
$f_{13} = 7$. Statement 3 covers $q \in \{2, 3, 5, 7\}$. For $q \in \{3,5,7\}$ this
is Corollary $\mathrm M_q$ of `enumfree17b.md`, stated as an equivalence. The test
`test_lemma_q_settled_criterion` compares statement 1 with the general
settled test on random residue vectors for $k \le 17$ and $q \le 13$.

**Lemma D (proved).** Let $e$ be a $q$-lift of a base at $p$. Then the zero set misses at least $\tau_k(p) - \lvert Z \rvert$ folded
times: $\lvert U \rvert / 2 \ge \tau_k(p) - \lvert Z \rvert$.

*Proof.* The class $a^{-1} \bmod p$ covers the time $a$, because
$(k+1)\cdot 1 < p$. Adding one such class for each folded time that $Z$ misses
gives a cover with at most $\lvert Z \rvert + \lvert U \rvert/2$ classes. ∎

**Corollary (proved).** Let $q < (k+1)/2$ be prime. If $\tau_k(p) > k - q$,
then every retained $q$-lift at $p$ has $U \ne \varnothing$: its zero set does
not cover, so it is not a Lemma T family, and each of at least
$\tau_k(p) - k + q$ folded times is blocked at its $q$ shifts by $q$ distinct
free coordinates. At $k = 17$ this holds at level 5 when
$\tau_{17}(p) \ge 13$, and at level 7 when $\tau_{17}(p) \ge 11$.

Conversely, at a prime with $\tau_{17}(p) = 12$ every base that contains a
12-cover is in $\mathcal F_5(p)$: by Lemma TF (`midprimes17.md` §4) the lift
with zeros on the cover and five nonzero residues is retained. So level 5 can
replace the deep levels only where $\tau_{17}(p) \ge 13$.

## 3. Where retained lifts come from

For $v \in (\mathbb Z \setminus \{0\})^k$ put
$$L(v) = \{\, t \in \mathbb R/\mathbb Z : \lVert t v_i \rVert \ge \tfrac{1}{k+1} \text{ for all } i \,\}, \qquad \mathrm{ML}(v) = \max_t \min_i \lVert t v_i \rVert .$$
$L(v)$ is the set of *lonely times*. It is a finite union of closed intervals,
some of which may be single points. $L(v) \ne \varnothing$ iff
$\mathrm{ML}(v) \ge 1/(k+1)$, and $L(v)$ contains an interval of positive length
iff $\mathrm{ML}(v) > 1/(k+1)$.

**Proposition A (proved; integer origin).** Let $v \in \mathbb Z^k$ with
$p \nmid v_i$ for all $i$, and let $q \ne p$ be prime.

1. The classes of $v \bmod p$ form a base iff $L(v) \cap \frac1p\mathbb Z = \varnothing$.
2. If so, the lift $e = v \bmod q$ blocks every grid time iff $L(v) \cap \frac{1}{qp}\mathbb Z = \varnothing$. It is then retained iff at least $f_q$ of the $v_i$ are not divisible by $q$.
3. The tight orbit is in $\mathcal F_q(p)$ for every prime $q \notin \{p, k+1\}$ with $k - \lfloor k/q \rfloor \ge f_q$. At $k = 17$ that is every prime $q \le 17$, $q \ne p$.

*Proof.*

1. The time $a/p$ puts runner $i$ at $a v_i/p$, so it is a witness iff $a/p \in L(v)$.
2. The grid time $n/(qp)$ puts coordinate $i$ at $n v_i/(qp)$, and $v$ lies in the class of the lift $(v \bmod p, v \bmod q)$. The second claim is Lemma Q.
3. For $v = (1, \dots, k)$, $L(v) = \{\, j/(k+1) : \gcd(j,k+1) = 1 \,\}$. Indeed, if $t$ is lonely, the $k+1$ points $0, t, \dots, kt$ of the circle are pairwise at distance at least $1/(k+1)$, since their differences are the $\lVert it \rVert$ with $1 \le i \le k$. So they are equally spaced, and $t = j/(k+1)$ with $\gcd(j,k+1) = 1$; the converse is clear. Such a point lies in $\frac{1}{qp}\mathbb Z$ iff $k+1$ divides $qp$. Since $p > k+1$ and $p, q$ are prime, that happens only for $q = k+1$. The number of $i \le k$ not divisible by $q$ is $k - \lfloor k/q \rfloor$. At $k = 17$: $9 \ge 2$, $12 \ge 3$, $14 \ge 5$, $15 \ge 7$, $16 \ge 6$, $16 \ge 7$, $16 \ge 9$ for $q = 2, 3, 5, 7, 11, 13, 17$. ∎

**Height.** For $w \in \mathbb Z_N^k$ let $\operatorname{ht}_N(w)$ be the least
$\max_i \lvert u w_i \rvert$ over the units $u$ of $\mathbb Z_N$, with residues
taken in $(-N/2, N/2]$. If $\operatorname{ht}_N(w) = H$, then $w = u^{-1} v$ for an integer tuple $v$ with $\lvert v_i \rvert \le H$, and $w$ has a grid witness at modulus $N$ iff $v$ has a lonely time in $\frac1N\mathbb Z$.

**Theorem H (proved; low height forces tightness).** Let
$v \in \mathbb Z^k$ with $1 \le \lvert v_i \rvert \le H$, and let $N \ge (k+1)H^2$ be an integer.

1. If $\mathrm{ML}(v) > 1/(k+1)$, then $v$ has a lonely time in $\frac1N\mathbb Z$.
2. If $\mathrm{ML}(v) = 1/(k+1)$ and $\gcd(N, (k+1) v_i) = 1$ for all $i$, then $v$ has no lonely time in $\frac1N\mathbb Z$.

*Proof.*

1. The set $\{t : \lVert t v_i \rVert \ge 1/(k+1)\}$ is a union of closed intervals with endpoints in $\frac{1}{(k+1)\lvert v_i \rvert}\mathbb Z$. So every maximal interval $[\alpha, \beta]$ of $L(v)$ has $\alpha \in \frac{1}{(k+1)\lvert v_i \rvert}\mathbb Z$ and $\beta \in \frac{1}{(k+1)\lvert v_j \rvert}\mathbb Z$ for some $i, j$. Since $\mathrm{ML}(v) > 1/(k+1)$, one of these intervals has $\alpha < \beta$. Then $\beta - \alpha$ is a positive multiple of $\frac{1}{(k+1)\operatorname{lcm}(\lvert v_i \rvert, \lvert v_j \rvert)}$, so $\beta - \alpha \ge \frac{1}{(k+1)H^2} \ge \frac1N$. A closed interval of length at least $1/N$ contains a point of $\frac1N\mathbb Z$.
2. Let $t \in L(v)$. Some $i$ has $\lVert t v_i \rVert = 1/(k+1)$ exactly, since otherwise $\mathrm{ML}(v) > 1/(k+1)$. So $t = \frac{m(k+1) \pm 1}{(k+1) v_i}$ for an integer $m$, and the reduced denominator of $t$ divides $(k+1)\lvert v_i \rvert$. If also $t \in \frac1N\mathbb Z$, that denominator divides $\gcd(N, (k+1) v_i) = 1$, so $t \in \mathbb Z$ and $\lVert t v_i \rVert = 0$, a contradiction. ∎

**Corollary (proved).** Let $w$ be a level-$q$ tuple at $p$ with
$\operatorname{ht}_{qp}(w) \le H$ and $qp \ge (k+1)H^2$. If $w$ blocks every grid
time, then $w$ is a unit multiple of the reduction of an integer tuple $v$ with
$\lvert v_i \rvert \le H$ and $\mathrm{ML}(v) \le 1/(k+1)$. So $v$ is a *tight instance* ($\mathrm{ML}(v) = 1/(k+1)$), or a counterexample to $\mathrm{LRC}(k)$.

**How far this reaches.** For $k = 17$ and $q = 5$ the condition is
$H \le \sqrt{5p/18}$: $H \le 8$ at $p = 251$ and $H \le 16$ at $p = 1021$. A tuple with 17 distinct absolute values has $H \ge 17$. So **the corollary is vacuous in the whole gate range**; it starts at $p \ge 1041$, where it only says that the height-17 lifts are the tight orbit. Below the threshold, near-tight tuples with short lonely intervals survive, and §4 shows that they do occur.

## 4. Small cases: exact censuses (computed)

`census.py k q p`: `covergen` (orderly rule, one minimal cover per unit orbit)
$\to$ `expand` (all $k$-multisets containing the cover) $\to$ `qlift k p q` $\to$
unit orbits. All of level one is enumerated. For every orbit found, `height.py`
computes the height of the lift found and, when it is at most $4k$, the exact
$\mathrm{ML}$ of the integer tuple (`lonely.max_loneliness`).

The level $q = 5$ at $k = 9$ and $k = 11$ satisfies $q < (k+1)/2$, as
$q = 5$ does at $k = 17$. One difference: at $k = 9$ the level 5 divides
$k + 1 = 10$, while $5 \nmid 12$ and $5 \nmid 18$. So $k = 11$ is the closer
analogue, and at $k = 9$ the level 3 was run as well (§4.3).

### 4.1 Ten runners: $k = 9$, $q = 5$, all primes $23 \le p \le 113$

| $p$ | 23 | 29 | 31 | 37 | 41 | 43 | 47 | 53 | 59 | 61 | 67 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bases processed (with repeats) | 352 | 148 | 2,420 | 1,417 | 7,440 | 6,466 | 2,208 | 5,604 | 861 | 27,929 | 7,098 |
| orbits in $\mathcal F_5(p)$ | 256 | 46 | 1,072 | 95 | 163 | 71 | 13 | 10 | 2 | 7 | 2 |

| $p$ | 71 | 73 | 79 | 83 | 89 | 97 | 101 | 103 | 107 | 109 | 113 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bases processed (with repeats) | 18,493 | 10,272 | 1,299 | 14,866 | 1,415 | 1,910 | 22,983 | 11,319 | 2,820 | 1,310 | 5,280 |
| orbits in $\mathcal F_5(p)$ | 5 | 3 | **1** | **1** | **1** | 2 | **1** | **1** | 2 | **1** | **1** |

The tight orbit is in every $\mathcal F_5(p)$ (Proposition A). The other orbits
from $p = 59$ on, with the height of the lift found and the integer tuple:

| $p$ | height | integer tuple $v$ | $\mathrm{ML}(v)$ | intervals of $L(v)$ | total length of $L(v)$ |
| --- | --- | --- | --- | --- | --- |
| 59, 71 | 16 | $(1,2,3,4,5,6,7,9,16)$ | $2/19$ | 2 | 0.0042 |
| 61, 71 | 24 | $(1,3,4,5,7,9,17,19,24)$ | $5/41$ | 4 | 0.0061 |
| 61 | 28 | $(1,4,5,7,9,19,23,24,28)$ | $6/47$ | 10 | 0.0141 |
| 61 | 30 | $(1,2,3,5,6,7,8,9,30)$ | $4/37$ | 6 | 0.0062 |
| 73 | 23 | $(1,5,6,7,9,11,16,17,23)$ | $4/33$ | 8 | 0.0093 |
| 73 | 23 | $(1,5,6,9,11,14,16,17,23)$ | $4/33$ | 12 | 0.0140 |
| 67, 71, 97, 107 | 54 | $(1,5,6,7,8,11,13,19,54)$ | $8/73$ | 6 | 0.0038 |
| 71 | 57 | $(3,15,18,21,24,31,33,39,57)$ | not computed | 32 | 0.0234 |
| 61 | 57 | $(3,18,24,27,30,33,37,42,57)$ | not computed | 44 | 0.0348 |
| 61 | 75 | $(9,10,14,19,24,33,45,55,75)$ | not computed | 54 | 0.0613 |
| 61 | 83 | $(7,15,42,55,62,69,76,80,83)$ | not computed | 96 | 0.0730 |

(The last two columns are from `nearlonely.py`: the number of lonely intervals of positive length, and their total length as a fraction of the circle. Isolated lonely points are not counted.)

Reading:

- For each orbit of the table, and for the tight orbit at every prime $59 \le p \le 113$, all retained 5-lifts were listed (`qlift … all`). They form a single orbit under the units of $\mathbb Z_5$ (4 lifts; 8 or 16 for the three bases with a repeated class at $p = 61$). So the height in the table is the height of every retained lift of that base.
- Every one of these has lonely intervals of positive length, so $\mathrm{ML}(v) > 1/10$: none is a tight instance. They are in $\mathcal F_5(p)$ because their lonely intervals are short and miss the grid $\frac{1}{5p}\mathbb Z$ (Proposition A).
- The first seven rows are *near-tight*: at most 12 lonely intervals, of total length at most 1.4% of the circle. The last four, at $p = 61$ and $71$ only, are not: 32 to 96 intervals, 2.3% to 7.3% of the circle. From $p = 73$ on, only near-tight tuples occur.
- The tuple $(1,5,6,7,8,11,13,19,54)$ has $\mathrm{ML} = 8/73$, which exceeds $1/10$ by $7/730$. It gives an orbit of $\mathcal F_5(p)$ at four primes of the census, the last one $p = 107$, and again at $p = 137$ and $163$ (§5.6).
- For a random tuple at $N = 5p \approx 400$ the height is about $N/2 \cdot \varphi(N)^{-1/9} \approx 100$ (heuristic). The heights 16–57 are well below that, 75 and 83 (at $p = 61 \equiv 1 \pmod{10}$) are not.
- Theorem H would need $5p \ge 10H^2$, i.e. $H \le 7$ at $p = 113$. The data become clean far below the proved threshold.

### 4.2 Twelve runners: $k = 11$, $q = 5$

| $p$ | 71 | 83 | 107 | 127 | 131 | 137 | 139 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bases processed (with repeats) | 14,263 | 104,012 | 52,075 | 117,070 | 40,715 | 110,134 | 53,913 |
| orbits in $\mathcal F_5(p)$ | 16 | 15 | **1** | **1** | 3 | **1** | **1** |

- The two extra orbits at $p = 131$ are $(1,4,6,7,9,10,11,13,16,17,19)$, of height 19 with $\mathrm{ML} = 2/23$, and $(1,6,7,10,11,13,16,17,19,27,37)$, of height 37 with $\mathrm{ML} = 3/32$. Again near-tight integer tuples ($1/12 = 0.0833$, $2/23 = 0.0870$, $3/32 = 0.0938$).
- The primes were chosen for a small level one (at most 120,000 bases). The run was stopped at its 30-minute limit before $p = 67, 113, 151$; those three are **not done**.

### 4.3 Ten runners at level 3

`results/census_k9_q3.jsonl` ($k = 9$, $q = 3$, the 14 primes $59 \le p \le 113$).

| $p$ | 59 | 61 | 67 | 71 | 73 | 79 | 83 | 89 | 97 | 101 | 103 | 107 | 109 | 113 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orbits in $\mathcal F_3(p)$ | 88 | 3,863 | 326 | 501 | 57 | 2 | 25 | 4 | 8 | 16 | 5 | 5 | **1** | **1** |

The coarser grid $\frac{1}{3p}\mathbb Z$ lets more tuples through than $\frac{1}{5p}\mathbb Z$, as Proposition A predicts: $\mathcal F_3(p)$ has 2 to 25 orbits for $79 \le p \le 107$, against 1 or 2 in $\mathcal F_5(p)$.

### 4.4 What the small cases say

- "$\mathcal F_5(p)$ is the tight orbit" fails at $k = 9$ at $p = 107$ inside the census, and at $p = 163$ by §5.6. These are $1.07\,(k+1)^2$ and $1.63\,(k+1)^2$. The gate $p = 251$ is $0.77 \cdot 18^2$, and $p = 1021$ is $3.15 \cdot 18^2$.
- What the data support is weaker: *every member of $\mathcal F_5(p)$ beyond the smallest primes is the reduction of an integer tuple of small height with $\mathrm{ML}$ just above $1/(k+1)$* (Conjecture N, §6).

## 5. Seventeen runners (computed)

### 5.1 `qlift`: a fast exact test at a prime level

`qlift k p q` decides whether a base has a retained $q$-lift.

- It is a covering search over the residues: take the unblocked grid time with the fewest options (a coordinate not yet assigned, with a residue still allowed that blocks the time), branch on the options, and forbid the earlier options in the later branches. A retained lift follows its own first option at every node, so the search is exact.
- At a leaf every time is blocked. The unassigned coordinates are free, so the leaf is accepted iff at least $f_q$ coordinates can be nonzero (Lemma Q).
- Tests (`test_level5.py`): equal to `enumfree/slices.py` (Lemma M) on 250 bases at each of 9 cases $(k,p,q)$; every lift printed is re-verified from the definition; in `all` mode the leaves give exactly the set of retained lifts found by brute force over $\mathbb Z_q^k$ (4 cases, 25 bases each). Negative controls: without the side condition every base is reported (the zero vector blocks everything); a build that never branches on the residue $q-1$ misses lifts.
- Speed at $(17, 251, 5)$: 11.6 ms per base on the 60,760 bases of §5.2 and 14 ms per base on the 739 tier-2 bases. `xcasc 17 251 5` needed 5.5 s per tier-2 base (4,086 s in all, `enumfree17b.md` §4). So `qlift` is about 400 times faster there.

### 5.2 The gate $p = 251$: $\mathcal F_{\{2,3,5\}}$ is the tight orbit

The 60,760 distinct bases of the production file
`gate251/results/level_ge9_bases.jsonl.gz` are exactly
$\mathcal F_{\{2,3\}}(251)$, given the production run's level-one completeness
(`enumfree17.md` §5). All of them were tested with `qlift 17 251 5`
(`results/p251_F23_level5.txt.gz`).

- **Exactly one has a retained 5-lift: $(1, 2, \dots, 17)$**, with the lift $e = 2\cdot(1, \dots, 17) \bmod 5$ of Proposition A.
- So $\mathcal F_{\{2,3,5\}}(251)$ is the tight orbit alone (computed). By Lemma J the closing levels at 251 can be taken in $\{2, 3, 5\}$ for every base but the tight orbit, which closes at 18.
- Cost: 11.7 CPU-min on one core ($5.9\cdot10^{8}$ search nodes).
- Cross-checks: the 739 tier-2 bases agree with the `xcasc` record of `enumfree17b.md` §4 (different code); the first 32,751 bases were also run with an earlier build of `qlift` (a full option count at every node), with identical answers; the tests re-run a random sample of 25 bases and the tight orbit.

This upgrades item 7 of `enumfree17b.md` from a sample to the full set. It is
the same kind of statement as $\mathcal F_6(251) = \{\text{tight}\}$ of
`enumfree17.md` §5, with level 5 in place of level 6.

It does **not** determine $\mathcal F_5(251)$: a base that closes at level 2 or
3 may still have a retained 5-lift. §5.3 tests a sample.

### 5.3 Samples at other primes

`samples.py` runs `qlift` at level 5 on the ladder samples of `midprimes17.md`
(`midp17/results/`). Results: `results/samples_level5.jsonl`. These are
samples: they say nothing about structured families.

**All sampled orbits** (`big2_p*`, 5,000 uniform level-one orbits per prime):

| $p$ | 251 | 263 | 269 | 277 |
| --- | --- | --- | --- | --- |
| sampled orbits with a retained 5-lift | 0 of 5,000 | 0 of 5,000 | 0 of 5,000 | 0 of 5,000 |
| `qlift` time, s | 70 | 88 | 54 | 52 |

At 263 the set $\mathcal F_5$ is known to contain a second orbit (§5.6). A sample of 5,000 orbits cannot be expected to see a single orbit.

**Sampled orbits with a retained 2-lift and a retained 3-lift** (`ad3322_p*`: the orbits still open after level 2, with their closing level along $3,3,2,2$; the ones closing at 3 are skipped), at primes with $\tau_{17}(p) \ge 13$:

| $p$ | 157 | 163 | 167 | 173 | 181 | 191 | 193 | 197 | 199 | 223 | 241 | 257 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tested (all close at level 9) | 126 | 82 | 56 | 28 | 51 | 27 | 17 | 3 | 24 | 3 | 3 | 1 |
| with a retained 5-lift | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `qlift` time, s | 4.1 | 3.0 | 1.6 | 0.7 | 1.1 | 0.5 | 0.3 | 0.1 | 0.5 | 0.0 | 0.0 | 0.0 |
| recorded cascade time, s | 4.6 | 2.0 | 0.8 | 0.8 | 1.2 | 0.3 | 0.2 | 0.0 | 0.3 | 0.0 | 0.0 | 0.0 |

So all 421 of these bases close at level 5. This agrees with the Corollary of §2: at these primes a retained 5-lift cannot be a Lemma T family. The times are about equal to those of the recorded chain (measured in another session, so the comparison is **heuristic**): level 5 is an alternative to level 9 there, not a saving.

The files for 313, 331 and 379 hold 1, 4 and 2 such orbits (all closing at 3); none has a retained 5-lift. The file for 401 holds none.

**The same at the primes with $\tau_{17}(p) = 12$:**

| $p$ | 97 | 127 | 131 | 139 | 149 | 151 |
| --- | --- | --- | --- | --- | --- | --- |
| tested, by closing level 9 / 18 / 36 | 273 / 21 / 0 | 188 / 39 / 8 | 169 / 21 / 2 | 138 / 2 / 0 | 229 / 7 / 0 | 233 / 18 / 0 |
| with a retained 5-lift, by closing level | 2 / 3 / 0 | 3 / 8 / 8 | 1 / 3 / 2 | 0 / 2 / 0 | 0 / 1 / 0 | 1 / 6 / 0 |
| of those, containing a 12-cover | 1 of 5 | 10 of 19 | 4 of 6 | 2 of 2 | 1 of 1 | 6 of 7 |
| `qlift` time, s | 23 | 10.5 | 8.8 | 4.2 | 7.0 | 6.2 |
| recorded cascade time, s | 97 | 52 | 21 | 7.2 | 12 | 22 |

- Level 5 closes 92–99% of the bases that survive level 3, in a quarter to a half of the recorded cascade time (heuristic comparison, as above).
- It does not close the bases that matter most: all 10 sampled bases that need level 36 keep a retained 5-lift, and so do 23 of the 108 that need level 18.
- 16 of the 40 bases with a retained 5-lift contain no 12-cover, so they carry genuine level-5 defect families (zero set of at most 12 classes that does not cover). Such families exist at $\tau_{17} = 12$; none was seen at $\tau_{17} \ge 13$.

### 5.4 A low-height search (no level one)

`lowheight k p H` lists the bases whose classes all lie in $[1, H]$, by the
same covering search as level one restricted to those classes;
`lowheight.py` then tests each for a retained 5-lift. A base of
$\mathcal F_5(p)$ whose lift has height at most $H$ has a unit multiple of this
kind.

| $p$ | $H$ | search nodes | bases with classes in $[1,50]$ | orbits with a retained 5-lift | time |
| --- | --- | --- | --- | --- | --- |
| 251 | 50 | $5.7\cdot10^{6}$ | 20,188 | 1: the tight orbit | 349 s |
| 263 | 50 | $5.4\cdot10^{6}$ | 48,552 | 2: the tight orbit and $v^*$ (§5.6) | 967 s |
| 313 | 50 | $4.2\cdot10^{6}$ | 7,959 | 1: the tight orbit | 113 s |

(`results/lowheight.jsonl`; computed.) The search finds $v^*$ at 263, which is a check that it sees a non-tight member when there is one.

- The tree grows fast with $H$: at 251, $9.6\cdot10^{4}$ nodes for $H = 40$, $5.7\cdot10^{6}$ for $H = 50$, $9.6\cdot10^{7}$ for $H = 60$ (343,000 covering sets), and $H = 70$ did not finish in two minutes.
- So this reaches $H \approx 50$–$60$, against $h = 125$ at 251 and $h = 510$ at 1021. It is a small corner of level one, and the $k = 9$ exceptions do not live in such a corner: the base of $(1,5,6,7,8,11,13,19,54)$ has level-one height (the least largest class over its unit multiples) 31 of $h = 48$ at $p = 97$ and 37 of $h = 53$ at $p = 107$, i.e. 65–70% of $h$.

### 5.5 The neighbourhood of the tight orbit, at every prime $251 \le p \le 1021$ (no level one)

`neighbours.py k r p` lists every base that shares at least $k - r$ classes
with $(1, \dots, k)$: drop $r$ of the classes $1, \dots, 17$, and add $r$
arbitrary classes of $[1, h]$ so that the result covers. This is a direct
cover test, with no level-one search. Each such base is tested with `qlift`
at level 5, and the ones with a retained 5-lift also at levels 2 and 3.
(Tested against brute force at six small cases, `test_level5.py`.)

| $r$ | primes | bases tested | with a retained 5-lift | with retained 2-, 3- and 5-lifts | time |
| --- | --- | --- | --- | --- | --- |
| 1 | all 119 primes $251 \le p \le 1021$ | 1,149 (at most 171 per prime, at 331) | the tight orbit at every prime; $v^*$ at 263 and 317 | the tight orbit only | 98 s |
| 2 | all 119 primes $251 \le p \le 1021$ | 10,368 (at most 1,340 per prime, at 257) | the same | the tight orbit only | 8 min |
| 3 | 50 primes: 263, 269, 277, 281, 283, 313, 317 and all of $337 \le p \le 601$ | 29,913 (at most 5,907 per prime, at 263) | the same | the tight orbit only | 23 min |

(`results/neighbours_r1.jsonl`, `_r2`, `_r3`; computed. The sets for $r$ include those for $r - 1$. For $r = 3$ the primes 251, 257, 271, 293, 307, 311, 331 and those above 601 were **not run**.)

So within this neighbourhood ($r \le 2$ at every prime of the gate range, $r \le 3$ at 50 of them),
**$\mathcal F_{\{2,3,5\}}(p)$ is the tight orbit, and $\mathcal F_5(p)$ is the
tight orbit plus, at $p = 263$ and $p = 317$ only, the orbit of**
$$v^* = (1, 2, \dots, 15, 17, 32).$$
This is exact for the bases listed, and it says nothing about bases that share
fewer classes with the tight orbit.

### 5.6 The tuple $v^* = (1,\dots,15,17,32)$: $\mathcal F_5(p)$ is not always the tight orbit

`nearlonely.py` computes the lonely set $L(v)$ of an integer tuple exactly, as
a list of intervals with rational endpoints, and from it the primes at which
$v$ is a base and at which its own $q$-lift blocks every grid time
(Proposition A).

- $\mathrm{ML}(v^*) = 2/35$, which exceeds $1/18$ by $1/630$. $L(v^*)$ has 8 components: the six points $j/18$ with $\gcd(j,18) = 1$, and the interval $[181/576,\ 17/54]$ of length $1/1728$ with its mirror image.
- $v^* \bmod p$ is a level-one base at 76 of the 119 primes $251 \le p \le 1021$ (not at 251; at 257, 263, 269, 271, 277, …, 1019), and still at $p = 1693$.
- Because $L(v^*)$ contains the points $j/18$, every lift of $v^*$ has a witness once $18$ divides the level, as for the tight orbit.
- Its 5-lift $v^* \bmod 5$ is retained exactly at $p = 263$ and $p = 317$ in that range. `qlift 17 263 5` and `qlift 17 317 5` confirm that the base has a retained 5-lift, and that at 269 it has none.
- At 263 and 317 the base has a retained 2-lift and **no** retained 3-lift. So it closes at level 3 and is not in $\mathcal F_{\{2,3,5\}}$.

So **$\mathcal F_5(263)$ and $\mathcal F_5(317)$ contain an orbit other than the tight one** (computed). The lead "only the tight orbit has a retained 5-lift" holds at 251 inside $\mathcal F_{\{2,3\}}$, and fails for $\mathcal F_5$ alone at 263 and 317.

**An integer scan (computed; `neartight_scan.py`, `results/neartight_k17_r1.json`).** For the 8,381 integer tuples "$(1,\dots,17)$ with one speed replaced by a speed in $[18, 510]$", the lonely set was computed exactly, and for each prime $251 \le p \le 1021$ at which the tuple is a base, its own lift $v \bmod l$ was tested at the levels $l = 2, 3, 5, 6, 9, 18, 30, 36$ (grid test plus the settled test). There are 4,732 pairs (tuple, prime). The own lift is retained at level 5 only for $v^*$ at 263 and 317, and never at the levels 6, 9, 18, 30, 36. This is a lower bound on the retained sets, since only one lift per tuple is tested; §5.5 tests all lifts at level 5.

**The family behind $v^*$ (computed).** Put $v_k = (1, \dots, k-2, k, 2(k-1))$: the tight tuple with $k-1$ doubled. Exact values of $\mathrm{ML}(v_k)$ (`lonely.max_loneliness`):

| $k$ | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 15 | 17 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $\mathrm{ML}(v_k)$ | $1/8$ | $1/8$ | $2/19$ | $1/10$ | $2/23$ | $1/12$ | $1/14$ | $2/31$ | $2/35$ |
| $1/(k+1)$ | $1/8$ | $1/9$ | $1/10$ | $1/11$ | $1/12$ | $1/13$ | $1/14$ | $1/16$ | $1/18$ |

- $v_7 = (1,2,3,4,5,7,12)$ and $v_{13} = (1,\dots,11,13,24)$ are tight instances ($\mathrm{ML} = 1/(k+1)$). $v_7$ is a known tight instance for 8 runners (Goddyn and Wong, *Tight instances of the lonely runner*, Integers 6 (2006); cited from memory, not re-checked here).
- For $k = 9, 11, 15, 17$ the value is $2/(2k+1)$, above $1/(k+1)$ by $1/((k+1)(2k+1))$. These are near-tight, and $v_9 = (1,\dots,7,9,16)$ is the second orbit of $\mathcal F_5$ at $k = 9$, $p = 59$ and $71$ (§4.1).
- At 14 runners the tuple $v_{13}$ is tight. By Proposition A it gives a second orbit of $\mathcal F_q(p)$ whenever its lonely times, which are finitely many points, miss the grid $\frac{1}{qp}\mathbb Z$. This was not computed. If it happens for all large $p$, the explicit family $X$ has at least two members there for good.

**A prediction test of Proposition A** (`test_near_tight_tuple_predicts_the_census`). For $v = (1,5,6,7,8,11,13,19,54)$ at $k = 9$, `nearlonely.py` gives the primes $p \ge 59$ with a witness-free 5-lift as $67, 71, 97, 107, 137, 163$ (up to 170). The census of §4.1 has this orbit exactly at $67, 71, 97, 107$ and not at the other primes up to 113; `qlift` confirms $137$ and $163$, which are outside the census range. So at 10 runners $\mathcal F_5(p)$ is not the tight orbit alone as late as $p = 163$.

## 6. A conjecture, and a count (heuristic)

**Conjecture N (near-tight origin).** There is a bound $H_0$ such that, for
$k = 17$ and every prime $p \ge 251$, every base in $\mathcal F_5(p)$ has a
retained 5-lift of height at most $H_0$ at modulus $5p$.

- By Proposition A such a lift is the reduction of an integer tuple $v$ with $\lvert v_i \rvert \le H_0$, every lonely interval of which is shorter than $1/(5p)$: a *near-tight* tuple.
- At $k = 9$ the analogue holds with $H_0 = 57$ at every prime $67 \le p \le 113$ (§4.1; computed, the heights are those of all retained lifts). At $p = 61$ it needs $H_0 \ge 83$, close to the height of a random tuple.
- At $k = 17$ the known members of $\mathcal F_5$ are the tight orbit (height 17) and $v^*$ at 263 and 317 (height at most 32). Inside $\mathcal F_{\{2,3\}}(251)$ the tight orbit is the only member (§5.2).
- It does not say that $\mathcal F_5(p)$ is the tight orbit, which is false at 263 and 317 (§5.6).
- It is not a usable description of $\mathcal F_5(p)$ as it stands: no list of the near-tight integer tuples at $k = 17$ is known, and listing them is a covering search of the same kind as level one (§7, route 6).

**Why "random" retained 5-lifts should not exist (heuristic).** Let
$P$ be the fraction of all $17$-multisets of classes that cover. At 251,
$P \approx 6.2\cdot10^{8} / 2.8\cdot10^{19} = 2.2\cdot10^{-11}$ (the orbit count
of `midprimes17.md` §3.2 over $\binom{141}{17}/125$).

- Level one asks 17 arcs to cover $h$ folded times. The slice $s = 1$ of a 5-lift asks 17 shifted arcs to cover all $p = 2h+1$ times, because a shifted arc is not symmetric under $a \mapsto -a$. If the times behaved independently, that would cost about $P^2$; the slice $s = 2$ costs another $P^2$.
- The expected number of orbits with a retained 5-lift made of unrelated coordinates is then about $6.2\cdot10^{8} \cdot 5^{17}/4 \cdot P^4 \approx 3\cdot10^{-23}$.
- The same count gives $2\cdot10^{-5}$ at level 3 and $1.8\cdot10^{3}$ at level 2. But $\mathcal F_3(251)$ has more than $6\cdot10^{4}$ orbits. They are all structured: coordinates with residue 0 block every slice at once, and 14 or 15 of them nearly cover (`enumfree17.md` §5).
- At level 5 that structure is cut off: at most 12 zeros (Lemma Q), which miss at least $\tau_{17}(p) - 12$ times (Lemma D), each to be blocked five times. What is left is the other structured source, integer tuples (Proposition A).

This count is a heuristic. It explains why sampling finds nothing, and it is
not evidence about structured families, which sampling cannot see
(`midprimes17.md` §4, "the lesson").

## 7. Failed routes (kept)

1. **Averaging the blocking condition over the shifts.** Sum the number of blockers of $(a,s)$ over $s$: a zero coordinate contributes $q\cdot 1_{N(b_i)}(a)$ and a free one $1[\lVert q a b_j/p \rVert < q/(k+1)]$. Retention implies that this weighted count is at least $q$ at every $a$. Summed over $a$ it reads $17q(p-1)/9 \ge q(p-1)$, which always holds. The same happens slice by slice: every item blocks the fraction $1/9$ of every slice, so first moments carry no information, at any level (`enumfree17.md` §6.1 found the same for the search cuts). The integrality gap, $\tau_{17}(p) \ge 15$ against a fractional cover number of about 9, is the whole content.
2. **Transference (geometry of numbers).** A witness-free tuple $w$ at modulus $N$ gives a lattice $\mathbb Z^k + \mathbb Z\,w/N$ whose covering radius exceeds $(k-1)/(2(k+1))$, since the centre of the cube is far from every lattice point. Banaszczyk's transference bound $\mu(L)\,\lambda_1(L^*) \le k/2$ (Math. Ann. 296 (1993); quoted from memory, not re-checked here) then gives an integer relation $\sum m_i w_i \equiv 0 \pmod N$ with $\lVert m \rVert_2 < k(k+1)/(k-1) = 19.1$. There are about $10^{21}$ integer vectors of that length in dimension 17, against $N = 1255$. Every tuple satisfies such a relation, so the bound is empty at this scale. It needs $N \gg 10^{21}$; that is the regime of the known finite-checking theorems, not of the gates.
3. **A real-time shift lemma.** Lemma S finds a real time $t_0$ at which the block $Z$ is lonely, then shifts by $s/q$. With $\lvert F \rvert \ge q$ the same proof needs a $t_0$ at which, in addition, fewer than $q$ free coordinates sit within $1/18$ of $\frac1q\mathbb Z$. For $\lvert F \rvert = q = 5$ that is a mixed loneliness statement: 12 runners at distance $1/18$ and one more runner, of speed $5u_j$, at distance $5/18$, for all integer speeds in the residue class. No such statement is known, and the tight orbit shows that it must fail for some classes when $\lvert F \rvert$ is larger.
4. **A search slice by slice.** A retained 5-lift is three simultaneous covers (slices 0, 1, 2) by the same 17 items. Starting from the slice $s = 1$ instead of level one does not help: that slice has $5h$ items and $p$ elements, and by the count of §6 it has more partial solutions than level one, not fewer.
5. **Starting from a missed time.** The unit action can put a missed time at $a = 1$. Then five coordinates are confined to arcs of width $p/9$ around $0$ and around multiples of $p/5$ (Lemma Q). That fixes about $13 \cdot 56^4 \approx 10^{8}$ roots at 251, each followed by a three-slice search for the other 12 coordinates. Larger than level one.
6. **A low-height search** (§5.4). Exact and level-one-free, but it reaches only $H \approx 50$–$60$ of $h = 125$ to $510$, and the $k = 9$ exceptions at $p = 97, 107$ have level-one height 65–70% of $h$. Its tree grows by a factor of about 17 per 10 units of $H$ at 251.
7. **Level 7.** `qlift` at level 7 is too slow at $k = 17$: about 12 s per base at $p = 151$ ($1.3\cdot10^{7}$ nodes per base, three bases tried, none with a retained 7-lift). So the statement "no Lemma T family at level 7 when $\tau_{17} \ge 11$" (Corollary of §2) was not turned into a measurement.

## 8. What remains

- **For an enumeration-free gate** one needs $\mathcal F_\Lambda(p)$ without level one. Level 5 changes what $\mathcal F_\Lambda$ looks like ($\mathcal F_{\{2,3,5\}}(251)$ is one orbit), not how to find it. Every exact method known here is a covering search at least as large as level one. No cost estimate can be given for a method that does not exist.
- **What would do it:** a proof of Conjecture N with an explicit height bound $H_0$, plus a list of the integer tuples of height at most $H_0$ with $\mathrm{ML} < 1/18 + \varepsilon$. That list would be independent of $p$ and would serve every gate. Theorem H is the only proved step in that direction, and it needs $p \ge 1041$ even for $H_0 = 17$.
- **What level 5 does give now:** a cheap last level where $\tau_{17}(p) \ge 13$. On the samples of §5.3 it closes every base that survives levels 2 and 3 at the twelve primes tested with $\tau_{17} \ge 13$, at about the cost of level 9. At the $\tau_{17} = 12$ primes it is a cheap first filter, but the bases needing levels 18 and 36 mostly pass it.
- The cost of the expensive gates (313–1021) is level one itself. Nothing here reduces it.

## 9. Files and reproduction

Files in `computations/lonely-runner/level5/`:

| file | what it does |
| --- | --- |
| `qlift.c` | exact test for a retained lift at a prime level (§5.1); `all` prints every leaf; `-DNOSIDE`, `-DDROPLAST`, `-DNOFORBID` are the test controls |
| `census.py` | exact census of $\mathcal F_q(k,p)$ through level one (§4) |
| `height.py` | height of a lift and $\mathrm{ML}$ of the integer tuple behind it (§3, §4) |
| `lowheight.c`, `lowheight.py` | bases with all classes in $[1,H]$, and their retained lifts (§5.4) |
| `samples.py` | level 5 on the `midp17` ladder samples (§5.3) |
| `test_level5.py` | the tests, with the negative controls |
| `nearlonely.py` | exact lonely set $L(v)$ of an integer tuple, and the primes at which it survives (§5.6) |
| `neartight_scan.py` | the integer tuples "tight with $r$ speeds replaced": which own lifts are retained, at which primes and levels (a lower bound; §5.6) |
| `neighbours.py` | every base sharing at least $k - r$ classes with the tight orbit, tested at levels 5, 2, 3 (§5.5) |
| `results/` | `census_k9_q5.jsonl`, `census_k9_q3.jsonl`, `census_k11_q5.jsonl` (§4), `p251_F23_level5.txt.gz` (§5.2), `samples_level5.jsonl` (§5.3), `lowheight.jsonl` (§5.4), `neighbours_r1.jsonl`, `_r2`, `_r3` (§5.5), `neartight_k17_r1.json` (§5.6) |

Commands, from `computations/lonely-runner/level5/` (at most 2 processes):

```
cc -O3 -march=native -o build/qlift qlift.c
python3 census.py 9 5 23 29 31 37 41 43 47 53 59 61 67 71 73 79 83 89 97 101 103 107 109 113
python3 height.py results/census_k9_q5.jsonl
./build/qlift 17 251 5 < ge9.txt          # ge9.txt: the distinct bases of gate251/results/level_ge9_bases.jsonl.gz
python3 samples.py 251 263 269 277
python3 lowheight.py 17 251 50 5
python3 neighbours.py 17 2 251 257 263        # section 5.5 (all primes 251..1021 for r = 1, 2)
python3 nearlonely.py 5 3000 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 17 32
python3 neartight_scan.py 17 1 510 251 1021
python3 -m pytest -q test_level5.py
```
