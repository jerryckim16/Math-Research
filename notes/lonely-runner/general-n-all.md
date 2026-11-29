# Every $n$: $v_n \le 1.9435\,n$ implies lonely, by pairing with one prime

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/general-n-all.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Reviewed by the coordinator (2026-11-28).** The proofs of Lemma P, Lemma P⁺ and Theorem P were re-derived step by step. The forced interval from Lemma A is disjoint from the $\lfloor M/2\rfloor$ pairs $\{s, P-s\}$ because $P - s \ge n+2$. In Lemma P⁺, $u = P - M$ is forced by Lemma B with the coprime non-speed pair $(u, P)$, whose sum $2P - M$ lies in $(M, 2n+2]$. An independent sieve reproduces the exception lists: 57, 78 and 79 values, largest $679$. All 12 tests pass. The small-$n$ exceptions rest on the earlier *computed* results, and the large-$n$ tail on Dusart's published theorem.

Track notes (general-$n$ "all $n$" agent, 2026-11-28). Continues
[general-n.md](general-n.md) (Theorem 1: $v_n \le 1.47n$ for every $n$) and
[general-n-explicit.md](general-n-explicit.md) (Lemma C, Theorem L: $v_n \le 1.93n$ for
$n < 2^{157}$). Companion code: `computations/lonely-runner/generaln/all/`
(`primepair.py`, `test_all.py`, `results/`).

Notation as before: $V$ is a set of $n$ distinct positive integers, $M = v_n = \max V$,
and $V$ is *lonely* if some real $t$ (a *witness*) has $\lVert vt\rVert \ge 1/(n+1)$ for
all $v \in V$. Integers not in $V$ are *non-speeds*.

## 0. Summary

| result | label |
| --- | --- |
| **Lemma P.** If a prime $P$ satisfies $n + 2 + \lfloor M/2\rfloor \le P \le 2n+2$, then $V$ is lonely | proved (§2) |
| **Lemma P⁺.** If a prime $P \le 2n+1$ satisfies $\lfloor M/2 \rfloor = P - n - 1$ and $n + 2 \le M \le 2n$, then $V$ is lonely | proved (§2) |
| **Theorem P.** Let $P$ be the largest prime $\le 2n+1$. Every $n$-set with $v_n \le B_P(n)$ is lonely, where $B_P(n) = \min(2n,\ 2P - 2n - 1)$ if $2P \ge 3n+4$ and $B_P(n) = 2P - 2n - 3$ otherwise. For $2n+1$ prime this is Bonfioli's Theorem D | proved (§2) |
| **Theorem A.** For every $n \ge 1$, every set of $n$ positive integers with $v_n \le 1.93\,n$ is lonely; the same holds with $1.9435\,n$, and even for every $v_n < \tfrac{241}{124}\,n \approx 1.94355\,n$ | proved for all $n$ except 57 values $n \le 679$ (resp. 78, 79 values $n \le 679$), which are computed (§4) |
| In Theorem A the "proved" part uses Theorem P, an exact sieve check for $n \le 5 \cdot 10^6$, and Dusart's explicit prime-gap theorem (arXiv:1002.0442, Prop. 6.8) for $n > 5 \cdot 10^6$; Schoenfeld's 1976 theorem would do as well | proved, given that published theorem and the exact finite check |
| **Corollary P2.** For every $n \ge 4 \cdot 10^6$: $v_n \le 2n - \dfrac{n+1}{6\ln^2(n+1)}$ implies lonely | proved, given Dusart's theorem (§5) |
| Theorem P alone ($n_P(\alpha)$ = least $n$ beyond which Theorem P covers $v_n \le \alpha n$): $n_P = 5, 5, 14, 63, 270, 680, 680, 1649, 2811, 7863$ for $\alpha = 1.47, 1.5, 1.6, 1.7, 1.9, 1.93, 1.95, 1.97, 1.98, 1.99$ | proved (Theorem P with the finite check and the tail of §4) |
| $\alpha = 1.95$ for every $n$ | **not reached**: $n = 94$ and $n = 124$ stay open, exactly as in general-n-explicit.md |
| The Bohman–Peng zooming step made explicit | **not attempted**: Theorem P makes it unnecessary for every linear range $\alpha < 2$ (§6) |

*Follow-up (draft, 2026-11-28):* [general-n-window.md](general-n-window.md) closes $n = 94$ and $n = 124$ with fractional hitting certificates (Lemma F), so $v_n \le 1.95n$, and in fact $v_n \le 1.98n$, is lonely for every $n$ (proved outside a finite list of $n$, computed on it), and extends the dense window $[1, 2n]$ to every $n \le 128$ (computed).

So the goal of this track, an explicit $\alpha > 1.47$ valid for every $n$, is met
with $\alpha = 1.93$ and in fact with $\alpha = 1.9435$. The argument for large $n$ is
much simpler than the Hall-type route of general-n-explicit.md: one prime close to
$2n$ does everything. The weak point is not large $n$ but a finite list of small $n$,
where the result rests on the earlier computations.

## 1. The two basic lemmas (recalled)

**Lemma A** (Tao, arXiv:1701.02048v4, Lemma 5.1(i); general-n.md §1). If some
$q \in [2, n+1]$ divides no element of $V$, then $t = 1/q$ is a witness.

**Lemma B** (general-n.md §1, after Bohman–Peng §3). Let $s, t$ be positive non-speeds
with $\gcd(s,t) = 1$ and $M < s + t \le 2n+2$. Put $N = s+t$ and let $c$ be the inverse
of $s$ modulo $N$. Then $c/N$ is a witness.

Both are proved in general-n.md and were checked there by the coordinator.

## 2. Pairing with one prime

### 2.1 Lemma P

**Lemma P.** Let $n \ge 1$ and let $V$ be a set of $n$ distinct positive integers with
maximum $M$. If there is a prime $P$ with

$$n + 2 + \Bigl\lfloor \frac M2 \Bigr\rfloor \le P \le 2n + 2,$$

then $V$ is lonely.

*Proof.* If $M \le n$ then $V = [1,n]$ and $t = 1/(n+1)$ is a witness. So let
$M \ge n+1$, put $A = \lfloor M/2 \rfloor$, so $A \ge 1$, and suppose $V$ has no witness.

1. *Facts about $P$.* From $n + 2 + A \le P \le 2n+2$ we get $A \le n$. Since
   $M \le 2A + 1 < n + 2 + A \le P$, we have $P > M$.
2. *Top part.* Let $A + 1 \le j \le n+1$. Then $j \ge 2$, and $2j \ge 2A + 2 > M$, so the
   only multiple of $j$ that can lie in $V$ is $j$ itself. If $j \notin V$, Lemma A
   gives the witness $1/j$. So $[A+1, n+1] \subseteq V$.
3. *Pairs.* Let $1 \le s \le A$ and $t = P - s$. Then $n + 2 \le P - A \le t \le P - 1$, so
   $t > s$. Since $0 < s < P$ and $P$ is prime, $\gcd(s, t) = \gcd(s, P) = 1$, and
   $s + t = P$ with $M < P \le 2n+2$. If neither $s$ nor $t$ were in $V$, Lemma B would
   give a witness. So each pair $\{s, P - s\}$, $1 \le s \le A$, contains a speed.
4. *Counting.* The $A$ pairs are pairwise disjoint (their small elements are distinct
   in $[1, A]$, their large elements distinct in $[n+2, P-1]$), and disjoint from
   $[A+1, n+1]$. So $\lvert V\rvert \ge A + (n + 1 - A) = n + 1$, a contradiction. $\blacksquare$

The condition is equivalent to $M \le 2P - 2n - 3$, since $\lfloor M/2\rfloor \le P - n - 2$
iff $M \le 2(P - n - 2) + 1$.

*Remarks.*

- Step 3 is the pigeonhole on classes $\{s, P - s\}$ from Bonfioli's prime case
  (general-n.md §2, step P4), with the modulus $P$ allowed below $2n+1$. Step 2 removes
  the top of $[1, n+1]$ from the count, which is what makes a smaller prime usable.
- The map $s \mapsto P - s$ is a matching of the graph $G(n, M)$ of Lemma C
  (general-n-explicit.md §2) by edges of type (a). So Lemma P is the special case of
  Lemma C with every block summing to the same prime; in particular $2P - 2n - 3 \le M^*(n)$
  for every $n \le 12000$ (checked against the scan file, `test_lemma_P_matching_is_a_lemma_C_matching`).
  Its point is that it needs no Hall-type estimate at all.

### 2.2 Lemma P⁺: one more step

**Lemma P⁺.** Let $n \ge 1$, let $P \le 2n+1$ be a prime, and let $V$ be a set of $n$
distinct positive integers with maximum $M$, where $n + 2 \le M \le 2n$ and
$\lfloor M/2 \rfloor = P - n - 1$. Then $V$ is lonely.

*Proof.* Put $A = \lfloor M/2\rfloor = P - n - 1$ and suppose $V$ has no witness. Since
$M \ge n + 2 \ge 3$ we have $A \ge 1$, and $A \le n$ because $P \le 2n+1$.

1. $P > M$: if $P = 2n + 1$ this is $M \le 2n$; otherwise $P \le 2n - 1$ and
   $M \le 2A + 1 = 2P - 2n - 1 < P$.
2. As in Lemma P, step 2: $[A+1, n+1] \subseteq V$.
3. As in Lemma P, step 3, for $1 \le s \le A$ the pair $\{s, P - s\}$ contains a speed.
   Now $P - s$ runs over $[n+1, P-1]$, and the pair for $s = A$ is $\{A, n+1\}$.
4. *A pair with two speeds.* Put $u = P - M$. By step 1, $u \ge 1$, and $u \le A - 1$
   because $M \ge n + 2 = P - A + 1$. So $\{u, M\}$ is one of the pairs of step 3, and
   $M \in V$. We claim $u \in V$. Otherwise $u$ and $P$ are coprime non-speeds ($P > M$,
   and $0 < u < P$), and $u + P = 2P - M$ satisfies $2P - M > M$ (as $P > M$) and
   $2P - M \le 2n + 2$ (as $M \ge 2A = 2P - 2n - 2$). Lemma B gives a witness. So both
   $u$ and $M$ are speeds, and $u \ne M$ since $u \le A - 1 < M$.
5. *Counting.* $[1, P-1]$ is the disjoint union of $[A+1, n]$, which lies in $V$ by
   step 2, and the $A$ pairs $\{s, P - s\}$, $1 \le s \le A$, which cover
   $[1, A] \cup [n+1, P-1]$. Each pair contains a speed and the pair $\{u, M\}$ contains
   two. So $\lvert V\rvert \ge (n - A) + A + 1 = n + 1$, a contradiction. $\blacksquare$

### 2.3 Theorem P

**Theorem P.** Let $n \ge 1$, let $P$ be the largest prime with $P \le 2n+1$, and put

$$B_P(n) = \begin{cases} \min(2n,\ 2P - 2n - 1) & \text{if } 2P \ge 3n + 4, \\ 2P - 2n - 3 & \text{otherwise.} \end{cases}$$

Every set of $n$ distinct positive integers with $v_n \le B_P(n)$ is lonely.

*Proof.* Let $M = v_n \le B_P(n)$. If $\lfloor M/2 \rfloor \le P - n - 2$, Lemma P applies
($P \le 2n+1 \le 2n+2$). Otherwise $M \le B_P(n) \le 2P - 2n - 1$ forces
$\lfloor M/2\rfloor = P - n - 1$, and we are in the first case of the definition, so
$M \le 2n$ and $M \ge 2(P - n - 1) \ge n + 2$ (from $2P \ge 3n+4$). Lemma P⁺ applies. $\blacksquare$

*Theorem D recovered.* If $2n + 1$ is prime and $n \ge 2$, then $P = 2n+1$,
$2P = 4n + 2 \ge 3n + 4$, and $B_P(n) = 2n$: every $n$-subset of $[1, 2n]$ is lonely.
This is Bonfioli's Theorem D (general-n.md §2), and Lemma P⁺, step 4 is his forced
pair (his step P3) in a general form.

*Size of $B_P(n)$.* If $g$ is the distance from $2n+1$ down to the largest prime, then
$B_P(n) = 2n - 1 - 2g$ (capped at $2n$) whenever $2P \ge 3n+4$. So Theorem P gives
$v_n \le 2n - O(\text{prime gap near } 2n)$. First values: $B_P(n) = 1, 4, 6, 3, 10, 12, 11, 16, 18, 17$ for
$n = 1, \dots, 10$.

**Machine check of the case split** (computed, `test_all.py`).

- `primepair.proof_witness` follows the proofs step by step and returns the witness
  each case produces. For every $n \le 8$, every prime $P \le 2n+1$ and every $M$ in the
  range of Lemma P or Lemma P⁺, it produces a witness for every $n$-set with maximum
  $M$, and each witness is re-verified by the independent exact routine
  `lonely.check_witness`. All three steps (top, pair, and step 4 of P⁺) occur.
- For every $n \le 11$, every $n$-subset of $[1, B_P(n)]$ gets a verified witness
  from the proof (more than $10^5$ sets).
- *Negative controls.* For $n = 7, 10, 13$, where $n < B_P(n) + 1 \le 2n$, the case split
  fails on some set with maximum $B_P(n) + 1$, and that set is still lonely by
  `lonely.find_witness`: the proof stops where it should. With the composite modulus
  15 and Bonfioli's example $V = \{1,2,4,5,6,7,8\}$ the procedure finds no witness,
  although $V$ is lonely. A corrupted witness is rejected.

## 3. The prime-gap input

We need, for large $n$, a prime in an interval $(x, 2n+2]$ with $x$ a little below
$2n$. Two published explicit results give it.

- **Dusart**, P. Dusart, *Estimates of some functions over primes without R.H.*,
  arXiv:1002.0442 (only version v1, 2 Feb 2010; read in the LaTeX source).
  Proposition 6.8 (number from the LaTeX counters: in §6 a remark and seven results
  precede it): "For all $x \ge 396\,738$, there exists a prime $p$ such that
  $x < p \le x\bigl(1 + \frac{1}{25\ln^2 x}\bigr)$." His proof is analytic for $\ln x \ge 28$
  and uses Schoenfeld's table of maximal prime gaps ($p_{n+1} - p_n \le 652$ for
  $p_n \le 2.686 \cdot 10^{12}$) for $x \ge 3.8 \cdot 10^6$. The range
  $396\,738 \le x < 3.8 \cdot 10^6$ is not argued in the source; **we do not use it**:
  our own sieve covers $x \le 10^7$.
- **Schoenfeld**, L. Schoenfeld, *Sharper bounds for the Chebyshev functions
  $\theta(x)$ and $\psi(x)$. II*, Math. Comp. 30 (1976), 337–360. As quoted by Dusart
  (loc. cit., §6.1): "for $x \ge 2010759.9$, the interval $]x, x + x/16597[$ contains at
  least one prime." **We did not read Schoenfeld's paper** (the AMS site is not reachable
  from this session); a web search confirms the statement and its source. We use it
  only as an independent second route for Theorem A; Corollary P2 needs Dusart.

Either result is unconditional. Dusart's published version (*Explicit estimates of
some functions over primes*, Ramanujan J. 45 (2018)) was not read.

## 4. Theorem A: $1.93\,n$ and $1.9435\,n$ for every $n$

**Theorem A.** For every $n \ge 1$, every set of $n$ distinct positive integers with
$v_n \le 1.93\,n$ is lonely. The same holds with $1.9435\,n$, and for every
$v_n < \tfrac{241}{124}\, n$.

*Proof.* Write $\alpha = a/b$ ($193/100$ or $3887/2000$) and let $M = v_n \le \lfloor \alpha n\rfloor$.
Put $L = 5 \cdot 10^6$.

1. **Large $n$, $n > L$ (proved).** Let $x = n + 1 + \bigl\lfloor \lfloor \alpha n\rfloor/2 \bigr\rfloor$, an integer with
   $n + 1 \le x \le n + 1 + cn$, $c = \alpha/2 < 1$. Since $x \ge L + 2 > e^{15}$
   (exactly: $2.71829^{15} < 5 \cdot 10^6$, and $e < 2.71829$), $\ln x > 15$ and
   $\frac{1}{25 \ln^2 x} < \frac{1}{5625}$. With $d = 1/5625$ we have $d(1+c) \le 1 - c$
   (for any $\alpha \le 1.99$), hence

   $$x(1 + d) \le n(1+c)(1+d) + (1 + d) \le 2n + 2.$$

   As $x \ge 3.8 \cdot 10^6$, Dusart's Proposition 6.8 gives a prime $P$ with
   $x < P \le x(1 + \frac{1}{25\ln^2 x}) \le 2n+2$. Then $P \ge x + 1 = n + 2 + \lfloor\lfloor \alpha n \rfloor/2\rfloor \ge n + 2 + \lfloor M/2 \rfloor$,
   and Lemma P applies. (Schoenfeld's theorem gives the same with $d = 1/16597$, since
   $x > 2010760$.) The inequalities are checked exactly by `primepair.tail_check`.
2. **$n \le L$, Theorem P (proved, exact finite check).** `primepair.py` sieves to
   $2L + 2$ and, for each $n \le L$, compares $\lfloor \alpha n\rfloor$ with $B_P(n)$. Theorem P
   covers every $n \le L$ except the following.
   - $\alpha = 1.93$: 57 values, the largest $679$:
     $4, 7, 10, 12, 13, 16, 17, 19, 22, 24, 25, 27, 28, 32, 38, 43, 46, 47$ (18 values $\le 51$),
     $58, 59, 60$, and
     $61, 62, 67, 71, 72, 73, 77, 80, 85, 93, 94, 102, 103, 104, 108, 109, 110, 123, 124, 145, 150, 151, 152, 162, 163, 164, 172, 238, 267, 268, 269, 452, 676, 677, 678, 679$.
   - $\alpha = 1.9435$: 78 values, the largest again $679$ (the prime gap $1327 \to 1361$).
   - $v_n < \tfrac{241}{124}n$: 79 values, the largest $679$.
3. **The exceptions (computed).** Each exception is covered by an earlier computation:
   - $n \le 51$: the full dense window $\mathrm{DW}(n)$, i.e. every $n$-subset of $[1, 2n]$
     is lonely (general-n.md §3.3, `dwsolve`, exhaustive; second implementation for $n \le 13$).
     For $\alpha = 1.93$, all of these except $n = 7, 10, 12, 13, 17, 25, 28, 32, 38$ are also
     covered by Lemma C; for $\alpha = 1.9435$ the list adds $16, 43, 46, 47$.
   - $n = 58, 59, 60$: the window $[1, \lfloor 1.95n\rfloor]$ by `dwsolve`
     (general-n-explicit.md §6); for $\alpha = 1.9435$ Lemma C also covers them.
   - all other exceptions ($61 \le n \le 679$; 36 values for $1.93$, 55 for $1.9435$,
     56 for $241/124$): the matching criterion, $M^*(n) \ge \lfloor \alpha n \rfloor$
     (general-n-explicit.md §3, Lemma C and Lemma C′). `test_all.py` regenerates these 55
     matchings at $M = \lfloor 1.9435n\rfloor$ with `matchcrit.c` and re-checks each with the
     independent `check_matching.py`.

   For $v_n < \tfrac{241}{124} n$ the binding case is $n = 124$, where the largest such $v_n$
   is $240 = M^*(124)$. $\blacksquare$

**Labels.** Theorem A is *proved* for every $n$ outside the exception lists (a written
proof, one cited theorem, and an exact sieve check), and *computed* for the
exceptions. The exceptions with $n \ge 61$ rest on Lemma C, which is proved, together
with a finite matching that an independent checker accepts; the 9 (resp. 13)
values $n \le 47$ that Lemma C does not reach rest on the exhaustive `dwsolve` search alone.

**Where $\alpha$ stops** (computed). Over all $n$, the largest $v_n$ we can certify is
$\max(B_P(n), \text{computed bound})$. The smallest ratio $(\text{that}+1)/n$ is
$241/124 = 1.94355$ at $n = 124$, then $183/94 = 1.94681$ at $n = 94$, then $119/61 = 1.95082$.
For $n \ge 680$ Theorem P alone gives every $\alpha \le 1.95$. So the statement fails to
extend past $241/124$ only because of $n = 124$ (and past $183/94$ because of $n = 94$),
where Lemma C is already optimal and `dwsolve` cannot reach the window (its limit is
$H \le 128$, and the cost at $n = 58$ was already about 100 s).

**Theorem P alone** (`results/nP_table.txt`, proved with the finite check and the tail):

| $\alpha$ | 1.47 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 1.93 | 1.9435 | 1.95 | 1.97 | 1.98 | 1.99 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exceptions $n \le L$ | 1 | 1 | 2 | 4 | 11 | 34 | 57 | 78 | 95 | 196 | 341 | 843 |
| $n_P(\alpha)$ | 5 | 5 | 14 | 63 | 63 | 270 | 680 | 680 | 680 | 1649 | 2811 | 7863 |

Here $n_P(\alpha)$ is one more than the largest exception: for every $n \ge n_P(\alpha)$,
$v_n \le \alpha n$ implies lonely by Theorem P. For $\alpha = 1.47$ and $1.5$ the only
exception is $n = 4$ (where the conjecture is classical), so Theorem P alone already
reproves Corollary 1 of general-n.md and improves it to $1.5n$ for all $n \ne 4$,
without Jacobsthal's function.

## 5. Corollary P2: an explicit deficiency for all large $n$

**Corollary P2.** For every $n \ge 4 \cdot 10^6$, every set of $n$ distinct positive
integers with

$$v_n \le 2n + 1 - \frac{4(n+1)}{25 \ln^2(n+1)}, \quad \text{in particular with} \quad v_n \le 2n - \frac{n+1}{6\ln^2(n+1)},$$

is lonely.

*Proof.* Put $y = 2n+2$, $\delta = 1/(25\ln^2(n+1))$ and $x = y/(1+\delta)$. Then
$x \ge n + 1 \ge 3.8 \cdot 10^6$, so $\ln x \ge \ln(n+1)$ and $1/(25\ln^2 x) \le \delta$.
Dusart's Proposition 6.8 gives a prime $P$ with $x < P \le x(1 + \delta) = y$. Then
$P > y/(1 + \delta) > y(1 - \delta)$, and

$$2P - 2n - 3 > 2y(1 - \delta) - 2n - 3 = 2n + 1 - 2y\delta = 2n + 1 - \frac{4(n+1)}{25\ln^2(n+1)}.$$

So every $M = v_n$ in the stated range has $M \le 2P - 2n - 3$, and Lemma P applies.
The second form implies the first because $4/25 < 1/6$. $\blacksquare$

*Comparison* (deficiencies $2n - v_n$ that suffice; the comparison is by floating-point
evaluation, not a claim).

| range | deficiency | source |
| --- | --- | --- |
| every $n$ | $\approx \tfrac12 n$ | Theorem 1 (general-n.md) |
| $n \le 12000$ | $f^*(n) \le 12$ | Lemma C scan (computed) |
| $2^{19} \le n < 2^{157}$ | $n^{0.6}$ | Theorem L (general-n-explicit.md) |
| $n \ge 4 \cdot 10^6$ | $(n+1)/(6\ln^2(n+1))$ | Corollary P2 |
| $n$ sufficiently large | $\exp(C(\log\log n)^2)$, resp. $c(\log n)^2$ | Bohman–Peng, Pomerance (not explicit) |

Corollary P2 beats $n^{0.6}$ up to about $n \approx 3 \cdot 10^8$ and loses to it above,
but it holds for every large $n$, while Theorem L stops at $2^{157}$. Asymptotically
Bohman–Peng and Pomerance are far stronger; their constants are not explicit.
With a prime-gap bound $x^{\theta}$ (Baker–Harman–Pintz, $\theta = 0.525$, not explicit)
the same proof would give deficiency $O(n^{0.525})$ for large $n$; we do not use it.

## 6. What this changes in the earlier plan

1. **The zooming step.** general-n-explicit.md §7 named the explicit form of
   Bohman–Peng's Lemma 2.3 as "the missing piece for a statement valid for every $n$".
   For linear ranges $v_n \le \alpha n$ with $\alpha < 2$ it is not needed: Lemma P uses
   only one prime in $(n + 1 + \alpha n/2,\ 2n+2]$, an interval of length about
   $(1 - \alpha/2)n$, and explicit prime-gap theorems put a prime in every interval
   $(x, x(1 + 1/5625)]$ with $x \ge 3.8 \cdot 10^6$. The zooming step would matter only for
   sub-linear deficiencies such as $c(\log n)^2$, which Theorem P cannot reach (its deficiency is twice a prime gap). We did not
   attempt it.
2. **The block table past $2^{157}$.** Not needed for Theorem A. It would still
   improve the deficiency between $2^{157}$ and wherever Lemma H stops (heuristically near
   $e^{300}$, general-n-explicit.md §7); beyond that only Corollary P2 is available. We did not extend it.
3. **The induction idea** (reduce large $n$ to the covered range): not needed, and not pursued.

## 7. Limits and failed routes

1. **Theorem P cannot give the full window $[1, 2n]$ for composite $2n+1$.** With
   $P \le 2n - 1$ it gives at most $v_n \le 2P - 2n - 1 \le 2n - 3$. Lemma P⁺ squeezes out
   one extra forced pair ($\{u, M\}$); a second double pair would gain 2 more, but we
   found no general reason for one.
2. **$1.95n$ for every $n$.** Not reached: $n = 94$ ($v_n \le 183$) and $n = 124$
   ($v_n \le 241$) remain open. At both, Theorem P is far off ($B_P = 173$, $233$) and
   Lemma C is optimal ($M^* = 182$, $240$), so a different argument or an exhaustive
   search beyond `dwsolve`'s window limit would be needed.
3. **Small-$n$ dependence.** Below $n = 680$ the 1.93 statement still uses computed results.
   For $n \le 47$ there are 9 values (13 for 1.9435) where only the exhaustive `dwsolve`
   search covers them. Making these proved would need either a checkable certificate
   format for `dwsolve` or another argument; not attempted.
4. **Citation scope.** The large-$n$ part rests on a theorem we read in a preprint
   (Dusart 2010), not in its refereed version, and on Schoenfeld as quoted by Dusart.
   The parts of Dusart's proposition below $3.8 \cdot 10^6$, which his source does not argue,
   are not used.

## 8. Literature checked (2026-11-28)

- Read again in LaTeX source: Bohman–Peng arXiv:2109.09860 (only version; published as
  *Coprime mappings and lonely runners*, Mathematika 68 (2022) 784–804 per the survey's
  bibliography). Their proof of Theorem 1.2 (§3) uses the pair time $q/(s+t)$ with
  $s + t \le 2n$ and block-to-block coprime mappings; it does not use sums equal to one
  prime. Pomerance arXiv:2111.07157 (Integers 22 (2022) A2 per the survey): states
  $2n - c'(\log n)^2$ "by the same argument as in [BP]"; no prime-sum remark.
- Searched in source for "prime" near the bounded-speeds discussions: Tao arXiv:1701.02048,
  the Perarnau–Serra survey arXiv:2409.20160 (§"Linearly bounded speeds", Problem 6), and
  arXiv:2211.08749 (Bhardwaj–Narayanan–Venkataraman, *A few more Lonely Runners*; note:
  this number is not Bohman–Peng, as the task statement suggested). None states Lemma P
  or an explicit linear range above Tao's $1.2n$ valid for every $n$.
- A web search ("lonely runner", speeds at most $2n$, prime pairs, Bertrand) found
  nothing more.
- **Outcome.** We found Lemma P nowhere, but it is elementary (it is Bonfioli's prime
  case plus Lemma A), so it may well be known or folklore. The search is bounded and is
  not a proof of novelty.

## 9. Code, tests, reproduce

`computations/lonely-runner/generaln/all/`:

- `primepair.py`: sieve, $B_P(n)$, the proofs of Lemmas P and P⁺ as a procedure
  (`proof_witness`), the scan of Theorem A (`scan_alpha`, `all_n_report`, with a
  `strict` option for $v_n < \alpha n$), the exact tail inequalities (`tail_check`),
  and the table of $n_P(\alpha)$. It reads the earlier result files in
  `../results/` (dense windows, Lemma C scan, fixed deficiency 14).
- `results/theoremA_alpha.txt` (alpha $= 1.93$, $1.9435$, and $1.95$ as a negative case),
  `results/theoremA_strict_241_124.txt`, `results/nP_table.txt`.
- `test_all.py`, 12 tests (about 1 min, one core): sieve against trial division; Theorem D
  recovered; the exhaustive case-split checks of §2.3; the negative controls of §2.3; the
  Lemma P matchings accepted by `check_matching.py` for $n \le 1500$ and dominated by
  $M^*(n)$ for $n \le 12000$; Theorem A for $1.93$, $1.9435$ and strict $241/124$; negative
  controls: $\alpha = 1.95$ leaves exactly $n = 94, 124$, non-strict $241/124$ leaves exactly
  $n = 124$, and the tail check rejects $L = 10^5$ and $\alpha = 2$; regeneration and
  independent re-check of the 55 Lemma C certificates.

```
cd computations/lonely-runner/generaln/all
python3 -m pytest -q test_all.py              # 12 tests, about 1 min
python3 primepair.py alpha 193 100            # Theorem A, alpha = 1.93 (about 5 s)
python3 primepair.py alpha 3887 2000          # alpha = 1.9435
python3 primepair.py alpha 241 124 strict     # v_n < 241 n / 124
python3 primepair.py alpha 39 20              # negative: n = 94, 124 not covered
python3 primepair.py table                    # n_P(alpha), about 1 min
```

All runs used one core.
