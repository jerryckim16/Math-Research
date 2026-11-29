# Fractional hitting certificates: $v_n \le 1.98\,n$ for every $n$, and the window $[1, 2n]$ for $n \le 128$

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/general-n-window.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** Not yet reviewed by the coordinator. Lemma F and Lemma F′ (§1) are proved and short. Everything that uses them for a particular $(n, M)$ is *computed*: a finite certificate found with an LP solver and re-checked exactly by our own independent checker. Labels follow the README: *proved* (complete written proof here), *computed* (exact integer arithmetic, our own tested code, not formally verified), *heuristic*.

Track notes (general-$n$ "window" agent, 2026-11-28). Continues
[general-n-all.md](general-n-all.md) (Theorem P, Theorem A: $v_n \le 1.9435\,n$ for every $n$),
[general-n-explicit.md](general-n-explicit.md) (Lemma C) and [general-n.md](general-n.md)
(Lemmas A, B; the dense window $\mathrm{DW}(m)$ for $m \le 51$). Code:
`computations/lonely-runner/generaln/all/` (`fraccert.py`, `check_frac.py`, `windowA.py`,
`fracscan.py`, `obstruct.py`, `strict_small.py`, `test_window.py`, `certs/`, `certs_top/`, `results/`).

Notation: $V$ is a set of $n$ distinct positive integers with $M = v_n = \max V$. For a
time $t$ the *bad set* is $B(t) = \{x \in [1, M] : \lVert xt\rVert < 1/(n+1)\}$. $V$ is
lonely iff some $t$ has $V \cap B(t) = \emptyset$.

## 0. Summary

| result | label |
| --- | --- |
| **Lemma F** (fractional hitting). Weights $y_t \ge 0$ on times $t$ with $M \notin B(t)$, with $\beta = \sum_t y_t - \sum_{x<M}\max(0, c_x - 1) > n - 1$ where $c_x = \sum_{t : x \in B(t)} y_t$, prove that every $n$-set with maximum $M$ is lonely. **Lemma F′**: the same with branching on "$x \in V$ / $x \notin V$" | proved (§1) |
| $n = 94$ ($v_n = 183$) and $n = 124$ ($v_n = 241$) closed. The $n = 124$ certificate is 124 pairwise disjoint bad sets, listed in §2, so that case has a short human-checkable proof | computed (§2); the $n = 124$ case is also checkable by hand |
| **Theorem B.** For every $n \ge 1$, every set of $n$ positive integers with $v_n \le 1.95\,n$ is lonely; the same with $v_n \le 1.98\,n$ | proved for every $n$ outside a finite list ($n \le 679$, resp. $n \le 2810$); computed on the list, which now uses 2, resp. 114, Lemma F certificates (§3) |
| $v_n \le 1.99\,n$ | **not reached**: certified for every $n \le 182$ that needs it; the run was stopped (time box) with about 250 pairs $(n, M)$ left, $183 \le n \le 697$ (§3) |
| **Dense window** $\mathrm{DW}(n)$: every $n$-subset of $[1, 2n]$ is lonely, for every $n \le 128$, prime or composite $2n+1$ | computed: $n \le 51$ earlier (`dwsolve`), $52 \le n \le 128$ here by certificates (§4) |
| **Obstruction** for several moduli at once: for every $n \le 40$ with $2n+1$ composite there is an $n$-set with maximum $2n - 1$ (once $2n - 2$, twice $2n - 3$) that meets the bad set of **every** time with denominator $\le 2n+2$. For $2n+1$ prime there is none with maximum in $[n+2, 2n]$ | computed, each set re-verified exactly (§5) |
| So any argument that uses only times $a/q$ with $q \le 2n+2$ (Lemma A, Lemma B with any moduli $N \in (M, 2n+2]$, Lemmas P, C, and Lemma F restricted to those times) cannot prove even $v_n \le 2n - 1$ for those $n$. With $q \le 4n$, Lemma F′ closes $[1, 2n]$ for every $n \le 128$ | computed (§5) |
| Every $n$-set with $v_n \le 2n + 2$ is lonely, for $3 \le n \le 40$; tight sets ($\mathrm{ML} = 1/(n+1)$ exactly) with $n < v_n \le 2n+2$ exist (e.g. $2 \cdot [1,n]$), so the strict ("loose") form fails at $v_n = 2n$ | computed (§6) |
| $v_n \le 2n - c$ for every $n$ with an explicit constant $c$ | **not reached**; §5 shows it needs times with denominators above $2n+2$, and we have no argument for those valid for every $n$ |

## 1. Lemma F and Lemma F′

**Lemma F.** Let $n \ge 1$ and $M \ge 2$. Let $t_1, \dots, t_r$ be times with $M \notin B(t_i)$
and let $y_1, \dots, y_r \ge 0$. For $1 \le x < M$ put $c_x = \sum_{i : x \in B(t_i)} y_i$, and

$$\beta = \sum_{i} y_i - \sum_{1 \le x < M} \max(0, c_x - 1).$$

If $\beta > n - 1$, then every set $V$ of $n$ distinct positive integers with $\max V = M$ is lonely.

*Proof.* Suppose $V$ has no witness. Then $V$ meets every $B(t_i)$. Since $M \notin B(t_i)$,
the set $W = V \setminus \{M\} \subseteq [1, M-1]$ meets every $B(t_i)$, so
$\lvert W \cap B(t_i)\rvert \ge 1$. As $\min(c_x, 1) = c_x - \max(0, c_x - 1) \le 1$,

$$\lvert W\rvert \ge \sum_{x \in W} \min(c_x, 1) \ge \sum_{x \in W} c_x - \sum_{x < M} \max(0, c_x - 1) = \sum_i y_i \lvert W \cap B(t_i)\rvert - \sum_{x<M}\max(0,c_x - 1) \ge \beta > n - 1.$$

So $\lvert W\rvert \ge n$ and $\lvert V\rvert = \lvert W\rvert + 1 \ge n + 1$, a contradiction. $\blacksquare$

An empty $B(t)$ is allowed: then $t$ itself is a witness for every $V$.

**Lemma F′** (branching). A *tree* is a finite binary tree whose internal nodes are labelled
by integers $x \in [1, M-1]$, the two children of a node being "$x \in V$" and "$x \notin V$".
A leaf thus carries disjoint sets $I$ (forced in) and $O$ (forced out). Suppose that at every
leaf there are times $t_i$ with $M \notin B(t_i)$ and $B(t_i) \cap I = \emptyset$, and weights
$y_i \ge 0$, such that $\beta$, computed as in Lemma F but with each $B(t_i)$ replaced by
$B(t_i) \setminus O$ (and $c_x$ only for $x \notin I \cup O \cup \{M\}$), satisfies
$\beta > n - 1 - \lvert I\rvert$. Then every $n$-set with maximum $M$ is lonely.

*Proof.* A set $V$ with no witness follows one root-to-leaf path: at a node $x$ it goes to
"$x \in V$" or "$x \notin V$". At its leaf, $I \subseteq V$ and $V \cap O = \emptyset$. Each
$B(t_i)$ is met by $V$, not at $M$, not in $I$ (disjoint) and not in $O$, so
$W = V \setminus (I \cup \{M\})$ meets every $B(t_i) \setminus O$. The computation of
Lemma F gives $\lvert W\rvert > n - 1 - \lvert I\rvert$, so $\lvert V\rvert \ge n+1$. $\blacksquare$

*Relation to the earlier lemmas.* A Lemma C matching (general-n-explicit.md) is a 0/1
certificate: the forced interval $[A+1, n+1]$ consists of singletons $B(1/j) = \{j\}$, and each
matching edge $\{s, t\}$ is $B(c/(s+t))$ (Lemma B) or $\{s, 2s\} = B(1/s)$ (Lemma A). These sets
are pairwise disjoint, so $c_x \le 1$ and $\beta$ counts them. Lemma P is the special case with
all pair sums equal to one prime, and Lemma P⁺ is a 0/1 certificate plus one extra pair. Lemma F
lets the weights be fractional and the times be arbitrary; the best $\beta$ for a fixed family
of times is a linear program.

**How certificates are found and checked.** `fraccert.py` generates the bad sets of all
$a/q$ with $q \le Q$ from residues (for $q \le 2n+2$ the bad residues are $0, \pm 1$; above,
also $\pm 2, \dots$), drops those containing $M$, and solves the LP relaxation with scipy's
HiGHS. HiGHS is a third-party library and is used only as an oracle: its dual values are
rounded to rationals and $\beta$ is recomputed exactly. Branch and bound (Lemma F′) branches on
the most fractional primal variable. `check_frac.py` shares no code with it: it recomputes each
bad set from the definition ($K \min(r, q-r) < q$ with $r = xa \bmod q$, for every $x \le M$),
rejects entries whose bad set contains $M$ (or meets $I$), and recomputes $\beta$ in exact
fractions. Only `check_frac.py` and the two lemmas above have to be trusted.

Tests (`test_window.py`): the residue generator agrees with the definition on 3000 random
$(n, M, q, a, K)$; every stored certificate is accepted; negative controls below.

- *Threshold $1/n$ instead of $1/(n+1)$.* There the analogue of the conjecture is false
  ($[1, n]$ has $\mathrm{ML} = 1/(n+1) < 1/n$). For $2 \le n \le 6$ and every $M \in [n+1, 2n]$
  at which some $n$-set with maximum $M$ has no witness at $1/n$ (exact search), the pipeline
  produces no certificate, flat or tree.
- *Corrupted certificates.* A certificate cut in half, one with an entry whose bad set contains
  $M$, one with a zero weight, and a tree with a missing leaf are rejected.
- *Soundness on small cases.* For $n \le 7$, whenever a certificate is produced, every $n$-set
  with that maximum is confirmed lonely by `lonely.find_witness`.

## 2. Closing $n = 94$ and $n = 124$

These were the two values left open for $1.95n$ in general-n-explicit.md and general-n-all.md:
Lemma C stops at $M^* = 182$ and $240$, one below $\lfloor 1.95n\rfloor = 183$ and $241$.

- With only Lemma A and Lemma B times (the families behind Lemma C) the LP optimum is exactly
  $n - 1$ in both cases, so they cannot close them (computed). Adding the times $a/q$ with
  $n+1 < q \le M$ does it.
- $(n, M) = (94, 183)$: the LP over all $q \le 190$ has value $93.5 > 93$. The certificate
  (`certs/F_94_183.txt`) has 101 times with weights $1$ and $1/2$: 91 Lemma B pairs, 8 Lemma A
  sets and two times $49/156$, $25/182$ with denominator in $(n+1, M]$.
- $(n, M) = (124, 241)$: the certificate (`certs/F_124_241.txt`) is integral. It consists of
  124 **pairwise disjoint** bad sets in $[1, 240]$, so it is a short proof: $V \setminus \{241\}$
  needs one element from each, hence $\lvert V\rvert \ge 125$. The sets are:
  - Lemma A (times $1/q$): $\{81, 162\}$, $\{83, 166\}$, $\{84, 168\}$, $\{91, 182\}$, $\{120, 240\}$,
    and $\{q\}$ for $q = 121, \dots, 125$ (the only multiple of $q \ge 121$ in $[1, 241]$; for
    $q = 125$ the set $\{125\}$).
  - one time with $q \in (n+1, M]$: $B(94/195) = \{56, 139, 195\}$ (indeed $56 \cdot 94 \equiv -1$
    and $139 \cdot 94 \equiv 1 \pmod{195}$);
  - 113 Lemma B pairs $\{s, N - s\}$, $\gcd(s, N) = 1$, for the moduli and $s$ below:

    | $N$ | number | $s$ |
    | --- | --- | --- |
    | 243 | 12 | 1, 8, 14, 50, 65, 73, 74, 79, 80, 85, 110, 116 |
    | 245 | 31 | 2, 3, 6, 11, 12, 17, 26, 29, 32, 36, 39, 47, 51, 54, 57, 62, 66, 69, 71, 78, 86, 89, 92, 93, 96, 104, 107, 108, 113, 114, 117 |
    | 247 | 46 | 4, 5, 9, 10, 15, 16, 20, 21, 22, 23, 24, 25, 27, 30, 33, 35, 37, 40, 42, 43, 44, 45, 46, 48, 55, 58, 60, 61, 63, 67, 70, 72, 75, 82, 87, 90, 97, 99, 100, 101, 102, 103, 105, 111, 112, 118 |
    | 248 | 1 | 77 |
    | 249 | 23 | 7, 13, 19, 28, 31, 34, 38, 41, 49, 52, 53, 59, 64, 68, 76, 88, 94, 95, 98, 106, 109, 115, 119 |

  These 124 sets cover 238 distinct elements of $[1, 240]$ (all but 18 and 126). Here five moduli
  in $(M, 2n+2] = (241, 250]$ are used together, and one middle time; this is the
  "several moduli at once" generalisation of Lemma P, in its integral form.

So **$v_n \le 1.95\,n$ is lonely for every $n$** (Theorem B below).

## 3. Theorem B: $1.95\,n$ and $1.98\,n$ for every $n$

**Theorem B.** For every $n \ge 1$, every set of $n$ distinct positive integers with
$v_n \le 1.98\,n$ is lonely. In particular this holds with $1.95\,n$.

*Proof and labels.* As Theorem A of general-n-all.md, with one more source of certificates.

1. *Theorem P region (proved).* Theorem P with the exact sieve to $5 \cdot 10^6$ and Dusart's
   theorem beyond covers every $n$ except 341 values $n \le 2810$ for $1.98$ (95 values $n \le 679$
   for $1.95$); `results/nP_table.txt`, `primepair.tail_check`.
2. *Earlier computed data.* Of the 341: 25 are $n \le 51$ (dense window, `dwsolve`) and 253 are
   fully covered by Lemma C ($M^*(n) \ge \lfloor 1.98n\rfloor$); `test_lemma_C_certificates_alpha_198`
   regenerates these matchings and re-checks them with the independent `check_matching.py`.
3. *Lemma F / F′ certificates (computed).* The remaining 63 values of $n$ ($58 \le n \le 349$) need
   114 pairs $(n, M)$ with $M$ above $\max(B_P(n), M^*(n))$ and $M \le \lfloor 1.98n\rfloor$. Every
   one has a certificate in `certs/` (flat, or a tree with at most 17 nodes), found with
   denominators $q \le 2n+2$ or $q \le 4n$, and accepted by `check_frac.py`
   (`results/windowA_198.log`, `test_theorem_A_198_all_certified`). For $1.95$ only the two pairs
   of §2 are needed. $\blacksquare$

*Where it stops.* With the certificates in hand, the largest $\alpha$ for which every $n$ is
covered is $402/203 \approx 1.98030$ (binding at $n = 203$, $M = 402$, which was not attempted).
For $1.99$ the `windowA` run certified all needed pairs with $n \le 182$, including
$(97, 193)$, which needed a tree of 89 nodes, and was stopped at the time box with about 250 pairs
left, the largest $n = 697$ (`results/windowA_199_partial.log`). The cost grows with $n$:
the LP for $q \le 4n$ has of order $n^2$ rows. Nothing suggests that $1.99$ fails; it was not finished.

## 4. The dense window $[1, 2n]$ for $n \le 128$

**Computed.** For every $52 \le n \le 128$ and every $M$ with $M^*(n) < M \le 2n$ there is a
Lemma F or Lemma F′ certificate with denominators $q \le 4n$ (`results/dw_frac_52_100.txt`,
`results/dw_frac_101_128.txt`, `certs/`). With Lemma C for $M \le M^*(n)$ this gives: **every
$n$-subset of $[1, 2n]$ is lonely for every $52 \le n \le 128$**, hence (with general-n.md §3.3)
for every $n \le 128$, prime or composite $2n+1$. A set of fewer than $n$ elements of $[1,2n]$ extends to an $n$-set, so this is
$\mathrm{DW}(n)$ as defined there.

- 77 values of $n$; 265 certificate files in `certs/` (3.9 MB, together with those of §3). For
  $n \le 100$ the largest trees are $(94, 188)$ with 113 nodes, $(97, 193)$ with 89, $(97, 194)$
  with 85 and $(100, 200)$ with 75; above, $(127, 254)$ with 209, $(118, 236)$ with 193 and
  $(127, 253)$ with 171. Most $M$ close with a flat LP or a tree of 3–9 nodes.
- Earlier, `dwsolve` decided $\mathrm{DW}(m)$ up to $m = 51$ in 609 s for the last value, and
  $m = 52$ did not finish in 2400 s. The certificate route took about 11 minutes for all of
  $52 \le n \le 100$ on one core, and its output is checkable.
- $101 \le n \le 128$ took about 50 minutes, about 2 minutes per $n$ at the end; the run was
  stopped by its time limit during $n = 129$, whose partial certificates were discarded.

This does not touch the conjecture for $v_n \le 2n$ in general: it is a finite computation.

## 5. Several moduli at once, and where that stops

The question was whether Lemma P generalises: use the pairs $\{s, N - s\}$, $\gcd(s, N) = 1$,
for **all** moduli $N \in (M, 2n+2]$ together with Lemma A. All such times have denominator
$\le 2n+2$, and so do the middle times $a/q$, $n+1 < q \le M$. So the strongest version of this
idea is: *use every time $a/q$ with $q \le 2n+2$*. Lemma F with $Q = 2n + 2$ is the fractional form;
the integral form is a hitting-set problem.

**Definition.** A *$Q$-transversal* for $(n, M)$ is an $n$-set $V$ with $\max V = M$ that meets
$B(a/q)$ for every $a/q$ with $q \le Q$. If one exists, no argument that uses only times with
denominator $\le Q$ can prove that every $n$-set with maximum $M$ is lonely.

**Computed** (`obstruct.py scan 5 40`, `results/obstruct_2n2_5_40.txt`). For $5 \le n \le 40$ we
looked for the smallest $M \in [n+2, 2n]$ with a $(2n+2)$-transversal (scipy's MILP as a search
oracle; every set found is re-verified from the definition by `verify_transversal`, which loops
over all $q \le 2n+2$ and all $a$ coprime to $q$):

- for every $n$ in this range with $2n + 1$ prime there is **no** $(2n+2)$-transversal with
  $M \in [n+2, 2n]$ (this matches Theorem P: for prime $2n+1$ the whole window closes);
- for every $n$ with $2n+1$ composite there is one, at $M = 2n - 1$ for
  $n = 7, 10, 12, 13, 16, 19, 22, 24, 25, 27, 28, 31, 34, 37, 40$; at $M = 2n - 2$ for $n = 17$;
  and at $M = 2n - 3$ for $n = 32, 38$. Example, $n = 7$: $V = \{1, 5, 6, 7, 8, 11, 13\}$.

So with denominators $\le 2n+2$ one cannot get $v_n \le 2n - 1$ for any of these $n$ (nor
$v_n \le 2n - 4$ for $n = 32, 38$). In other words, **the several-moduli generalisation of Lemma P
is no stronger than the prime case at the top of the window**: in this range it closes the window
$[1, 2n]$ exactly when $2n+1$ is prime, and otherwise loses at least one step below $2n$.
This sharpens failed route 2 of general-n.md (transversals at $M = 2n$ for composite
$2m+1 \le 75$), and matches its finding that the least sufficient $Q$ is $2n + c$ with $c$ growing.

*What is needed instead.* Times with denominator above $2n+2$, whose bad sets contain the
residues $\pm 2s$ (and more) as well. With $q \le 4n$, Lemma F′ closes $[1, 2n]$ for every
$n \le 128$ (§4). We have no argument that bounds the necessary $Q$, or the number of branching
nodes, for every $n$, so **no "$2n - c$ for every $n$" statement follows**.

*Comparison with the prime-gap route.* Theorem P (general-n-all.md) gives, for every $n$, the
deficiency $2n - B_P(n) = 2g - 1$, where $g = 2n + 1 - P$ is the distance down to the largest prime
$P \le 2n+1$ (when $g \ge 1$ and $2P \ge 3n + 4$). The best explicit input we have read exactly is
Dusart's Proposition 6.8 (arXiv:1002.0442): a prime in $(x, x(1 + 1/(25\ln^2 x))]$ for $x \ge 396738$.
Corollary P2 of general-n-all.md turns it into the deficiency $(n+1)/(6\ln^2(n+1))$ for
$n \ge 4 \cdot 10^6$. Prime gaps are unbounded, so this never gives a constant. Lemma C's deficiency $f^*(n)$ is at most 12 for $n \le 12000$, and Lemma F′
reaches $0$ for $n \le 128$; neither has a proof for all $n$.

## 6. Strict versus non-strict, and $v_n = 2n+1$, $2n+2$

All our statements are non-strict: they give a $t$ with $\lVert vt\rVert \ge 1/(n+1)$. Where
equality can occur:

- Lemma A gives $\lVert v/q \rVert \ge 1/q$, which is strict unless $q = n+1$;
- Lemma B gives $\ge 2/N$, which is strict unless $N = 2n+2$;
- Lemma F uses bad sets defined with "$<$", so its witnesses may also be tight.

The strict ("loose") form fails inside the window: `strict_small.py 7`
(`results/strict_small_n7.txt`) lists, for $n \le 7$ and each $M \in [n+1, 2n+2]$, the $n$-sets
with maximum $M$ and $\mathrm{ML} = 1/(n+1)$ exactly. Every $M = 2n$ has the tight set
$2 \cdot [1, n]$, and there are others: $\{1,3,4,7\}$ ($n = 4$, $M = 7$), $\{1,3,4,5,9\}$
($n = 5$, $M = 9$), $\{1,2,3,4,5,7,12\}$ and $\{1,4,5,6,7,11,13\}$ ($n = 7$, $M = 12, 13$), and
$\{3, 6\}$ ($n = 2$, $M = 6 = 2n+2$). No set is a counterexample (as expected: the conjecture is
known for these $n$). This is why Bohman–Peng's loose statement needs $v_n \le 2n - \varepsilon(n)$.

At the top of the window the pair times disappear. For $M = 2n+1$ the only modulus in
$(M, 2n+2]$ is $N = 2n+2$, and for $M = 2n+2$ there is none; Lemma P and Theorem P stop at
$M \le 2n$. Lemma F does not care. For every $3 \le n \le 40$, $M = 2n+1$ and $M = 2n+2$ have
certificates with $q \le 4n$ (`certs_top/`, `results/top_2n1_2n2.txt`, all accepted by
`check_frac.py`). With $\mathrm{DW}(n)$ this gives (computed): **every $n$-set with
$v_n \le 2n+2$ is lonely, for $3 \le n \le 40$**. Of the 76 cases, 63 needed a tree; the
largest, $(37, 76)$, has 277 nodes.

## 7. Failed routes and limits (kept)

1. **Lemma A and Lemma B times alone** give LP value exactly $n - 1$ at $(94, 183)$ and
   $(124, 241)$: the fractional relaxation of Lemma C's families is no stronger than Lemma C there.
   The middle times $a/q$, $n+1 < q \le M$, are what closes them.
2. **Flat LP at the full window** is weak for composite $2n+1$. For example the LP value with
   $q \le 4n$ is $49.4$ at $(52, 103)$ against the $51$ needed. Branching (Lemma F′) is what closes
   the window there. The flat LP alone stops at $2n - M \in \{0, 2, 3, 4\}$ for
   $52 \le n \le 100$ (`fracscan.py` without branching; first runs, not kept as files).
3. **Denominators $\le 2n+2$** cannot reach $2n - 1$ for composite $2n+1$ ($n \le 40$, §5).
4. **$1.99n$**: not finished (time box), see §3. The LP size grows like $n^2$, so pushing $\alpha$
   to $2 - \varepsilon$ this way needs certificates up to $n$ of order $12/\varepsilon$ (where Lemma C's
   deficiency $\le 12$ takes over) and up to where Theorem P takes over, about $n = 7863$ for $1.99$.
5. **No uniform argument.** Nothing here bounds, for all $n$, the denominators or branching needed.
   The Jacobsthal-type obstruction behind Bohman–Peng and Pomerance is the likely reason a constant
   deficiency is out of reach for any argument of this shape. That is a heuristic remark, not a proof.

## 8. Reproduce

```
cd computations/lonely-runner/generaln/all
python3 -m pytest -q test_window.py                 # tests of this note
python3 fraccert.py cert 124 241 250 /tmp/F.txt     # the n = 124 certificate (1 s)
python3 check_frac.py certs/F_124_241.txt           # independent check
python3 windowA.py 99 50 certs 4 64                 # Theorem B, 1.98 (about 12 min; cached certs skip)
python3 fracscan.py 52 100 4 certs 600              # dense window 52..100 (about 11 min)
python3 fracscan.py 101 128 4 certs 600             # 101..128 (about 50 min)
python3 obstruct.py scan 5 40                       # transversals for q <= 2n+2
python3 strict_small.py 7                           # tight sets near 2n (20 s)
for f in certs/*.txt certs_top/*.txt; do python3 check_frac.py $f; done
```

All runs used one core.
