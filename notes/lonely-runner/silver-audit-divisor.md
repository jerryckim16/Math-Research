# Lonely runner: audit of Silver's 18-runner claim — forced divisor, tight threshold, small primes

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/silver-audit-divisor.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.
>
> **Coordinator spot check (2026-12-03).** §2.2 was re-checked with a separate 30-line exact script written from the checker definition in `CertCheckers.lean` (`checkTightCertTreeAux`, lines 375–409). At $Q_0 = 336$ there are exactly 36 breakpoint-free intervals longer than $1/336$, each of length $1/306$. The non-diagonal vector $m = e_{16}$ is refuted by none of them for either value of $s$, while the diagonal $j = 1$ is correctly not refuted. A `diag` leaf requires a diagonal $m$, so no tree can pass `checkTightCertTree 17 2 336`.

Scope: three ingredients of D. H. Silver's claimed proof of $\mathrm{LRC}(17)$ (18 runners). The source is Zenodo 10.5281/zenodo.24641893, v1.0.1, record 24662550, 2026-11-29, unrefereed (`literature.md` §1.1). The closing margin there is $0.0094$ nats, so each ingredient is load-bearing.

1. The forced divisor $D_2 = 2^8\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17 = 1{,}764{,}322{,}560$.
2. The tight-orbit threshold $Q_0(17) = 336$.
3. The small-prime gates $31, 53, 71$.

**Method.**
- Silver's material was read as data only. None of his code was run.
- All code is ours, in `computations/lonely-runner/silver/divisor/`.
- Labels follow `README.md`.
- Throughout, $K = 17$ and $N = K+1 = 18$. A *primitive counterexample* $v$ has $\gcd(v) = 1$ and no $t$ with $\|tv_i\| \ge 1/18$ for all $i$. As in Silver, we assume $\mathrm{LRC}(m)$ for $m < 17$ (HypH); it is used only through the weighted shift lemma.

## Summary

| item | Silver's claim | our check | label |
| --- | --- | --- | --- |
| lcm part of $D_2$ | $\operatorname{lcm}(2,\dots,18) = 12{,}252{,}240 = 2^4 3^2\cdot5\cdot7\cdot11\cdot13\cdot17$ divides $\prod v$ (Lean `forced_lcm_dvd_prod_17`, unconditional) | re-derived; our checker closes each prime power $16, 9, 5, 7, 11, 13, 17$ at modulus $M = p^E$; negative controls $2^5, 3^3, 5^2, 19$ survive | **proved** (elementary) and **computed** (checker) |
| $2^8 \mid \prod v$ and $3^4 \mid \prod v$ | follow from two `LiftTree` certificates $t_2, t_3$ (`D17_dvd_of_trees`); the paper calls them "hypothesis-free leafless 2-adic and 3-adic lifting trees" | the trees are **not published**: absent from the source archive and from the full 3.75 GB certificate tar (SHA-256 verified, every member listed). Our exact checker, which subsumes any such tree whose leaf moduli divide $M$, finds survivors at every modulus it could decide: $2^8$ up to $M = 256$, $3^4$ up to $M = 486$. $M = 512, 768$ and $729$ ran out of time. | **unverifiable** from published material; neither confirmed nor refuted |
| $Q_0(17) = 336$: $H(17,Q)$ for all $Q \ge 336$ | proved by interval-model certificates `checkTightCertTree 17 2 336`, `checkTightCertTree 17 9 336`, hypotheses of `lrc17_master` | **such certificates cannot exist.** The only breakpoint-free intervals longer than $1/336$ are 36 intervals of length $1/306$. They leave 21,868 non-diagonal $m \bmod 2$ unrefuted, e.g. $e_{16}$; at $d = 9$ there are some too. The interval model first works at $Q_0 = 1621$. **But the statement is true:** exact per-$Q$ SAT for $336 \le Q \le 1620$, plus the interval model for $Q \ge 1621$. It fails at $Q = 335$ (and 331, 327, 316, 308, 304, 300), so 336 is sharp. | statement **computed (verified)**; Silver's stated proof route has a **gap** |
| use of the tight threshold | Theorem A.4: tight lifts need $\gcd(l'q, 18) = 1$, "restricts $l' = 1$ at $K = 17$" | the Lean $K = 17$ route uses `AltTightH`, which has no coprimality condition. It is sound given $H(17, l'q)$ (Theorem 3 and Corollary 4 re-derived below). Census primes $q < 336$ close at $l'q = 2q \ge 346$, and the small primes at $496, 424, 568$. All these $Q$ are covered by our scan. The paper's sentence contradicts what the code does. | **verified** (math); documentation inconsistency |
| small primes $31, 53, 71$ | `small/` replay logs: minimal-witness-free-set lifting along $31\cdot2^6$, $53\cdot2^7$, $71\cdot2^6$, closed by witnesses and $H(17,Q)$ at $496, 424, 568$; status COMPLETE | level 0 reproduced exactly with our `covergen.c`: 1, 60 and 12,801 orbits, with identical size distributions. $H(17,Q)$ holds at his tight-closure moduli. Our own single-modulus SAT gate check for $q = 31$ is sound and blocks the tight orbit at 496, but it did not decide $M = 992$ or $1984$ in time. | level 0 **computed (agrees)**; full gates **not reproduced** (failed route, cost-bounded) |

## 0. What was read

- **Paper.** `paper.pdf`, extracted to text: §2, §4.4 ("restricts $l'=1$"), Appendix A (Lemma A.2, Theorem A.4, $\mathrm{Tight}_K(Q_0)$), and §5 limitations. §5 says the $K = 8$–$17$ master theorems "take as inputs the externally checked finite certificates (LiftTree, TightCertTree, Level1Tree, DyadicGateTree)".
- **Source archive.** From the Zenodo source archive:
  - `proofs/THEOREMS.md` §2;
  - Lean `ForcedDivisors.lean` (`forced_lcm_dvd_prod_17`, `D17_dvd_of_two_three`);
  - `CertCheckers.lean` (`LiftTree`, `checkLiftTree`, `D17_dvd_of_trees`, `TightCertTree`, `checkTightCertTree`, `AltTightH`, `checkDyadicGate`);
  - `Tight.lean` (Theorem 2 `interval_model`, Theorem 3, Corollary 4, `HypTightH`);
  - `Criterion.lean` (`IsTightLift`, `Alt`);
  - `Master.lean` (`lrc17_master`, hypotheses `hTight2`, `hTight9`).
- **Certificate tar.** `certificates-k17-v1.0.0.tar` (record 24662550):
  - It was streamed in full: 3,750,727,680 bytes, **SHA-256 `45cb8b6a…1a42` as expected**.
  - It has 105,507 members, under `census/`, `clean/`, `cert17/`, `audit/`, `bpar100k/`, `small/`, plus `freeze.*` and `SHA256SUMS`.
  - No member is a lift tree or a tight-certificate tree.
  - Only `small/` (the replay logs and `.out.ok` manifests for 31, 53, 71), the census meta files and the checksum lists were extracted, into a scratch directory outside the repository. The three replay logs match the tar's checksums (e.g. `replay_31.log` `e213bdad…`).

## 1. Forced divisor

### 1.1 Silver's exact argument

`D17_dvd_of_two_three` reduces $D_2 \mid \prod v$ to three facts:
- $85085 = 5\cdot7\cdot11\cdot13\cdot17 \mid \prod v$;
- $2^8 \mid \prod v$;
- $3^4 \mid \prod v$.

The first comes from `forced_lcm_dvd_prod_17`: for each $2 \le d \le 18$ some $v_i$ is divisible by $d$, otherwise $t = 1/d$ is lonely. This is elementary and correct; we re-derived it.

The other two are the conclusions of `D17_dvd_of_trees`, whose **hypotheses** are `checkLiftTree 17 2 8 1 0 t2 = true` and `checkLiftTree 17 3 4 1 0 t3 = true`, together with HypH, a counterexample, and primitivity.

A `LiftTree` starts at modulus $1$. Each `step p` node refines **every** coordinate by $p$. It lists the non-witness children explicitly and checks that every other lift of $(\mathbb Z/p)^{17}$ has a grid witness. The leaves are:
- `dvdLeaf`: $\sum_i \min(v_p(\gcd(r_i, M)), E) \ge E$;
- `witnessLeaf T`: $t = T/M$ is a grid witness;
- `allDivLeaf d`: $d \mid r_i$ for all $i$;
- `shiftLeaf d`: the weighted shift lemma at $d$.

The weighted shift lemma is Silver's Lemma A.2, our Lemma NG (`structure.md` §4) with $\mathrm{cost}_d(a) = g\lceil 2d/(18g)\rceil$, $g = \gcd(a, d)$.

The statement proved, **if** the trees exist, is: every primitive counterexample has $v_2(\prod v) \ge 8$ and $v_3(\prod v) \ge 4$. Unconditionally the lcm gives only $v_2 \ge 4$ and $v_3 \ge 2$. The trees $t_2, t_3$ are not in either Zenodo record (§0), so **this part cannot be checked from the published material.**

### 1.2 Our checker: survivors

**Definition.** For a modulus $M$, a prime $p$ and $E \ge 1$, a *survivor* is a multiset $X$ of 17 residues mod $M$ such that:
- (W) $X$ is witness-free on $(1/M)\mathbb Z$;
- (V) $\sum_x \min(v_p(\gcd(x, M)), E) < E$;
- (P) no prime of $M$ divides every $x$;
- (S) for every $d \mid M$ with $d \ge 2$, the set $X_d = \{x : d \nmid x\}$ is non-empty and $\sum_{x\in X_d}\mathrm{cost}_d(x) \ge d$.

**Lemma (proved; `forced_cover.py` docstring).** If there is no survivor mod $M$, then $p^E \mid \prod v$ for every primitive counterexample $v$ (given HypH).

*Proof.* Take $X = v \bmod M$.
- If (W) fails at $T$, then $T/M$ is lonely.
- If (P) fails, $v$ is imprimitive.
- If (S) fails at $d$, then either $d$ divides every $v_i$ or Lemma NG fires. Lemma NG applies because $\gcd(v_i, d) = \gcd(x_i, d)$ for $d \mid M$.

So (V) fails, and $\sum_i \min(v_p(v_i), E) \ge E$. $\square$

**Relation to Silver's trees.** Suppose a LiftTree closes and all its branch moduli divide $M$. Then there is no survivor mod $M$: every $X$ mod $M$ follows one branch, and that branch's leaf condition transfers to $M$.
- A grid witness $T/M_b$ is the grid point $(TM/M_b)/M$.
- A capped valuation of $\gcd(x, M_b)$ is at most that of $\gcd(x, M)$.
- `allDivLeaf` and `shiftLeaf` are (S) at $d \mid M_b$.

So survivors mod $M$ rule out every tree that stays inside $M$. A tree needs at least one branch whose modulus does not divide $M$.

**Implementations.**
- `forced_cover.py`: an exact DFS over minimal covers with gcd-profile completion.
- `forced_sat.py`: one CaDiCaL instance over $\pm$ classes, with a selector for each surviving gcd profile.
- Every SAT answer comes with an explicit survivor, which is re-checked by the independent direct test `survivor_check`.

**Results (computed).**

| prime power | $M$ | result | method |
| --- | --- | --- | --- |
| $2^4$ | 16 | no survivor (closed) | DFS |
| $3^2, 5, 7, 11, 13, 17$ | $9, 5, 7, 11, 13, 17$ | no survivor (closed) | DFS |
| $2^5$, $3^3$, $5^2$, $19$ (negative controls) | $16, 9, 25, 19$ | survivor | DFS + direct check |
| $2^8$ | $32, 48, 64, 96, 128, 144$ | survivor (e.g. one coordinate $\equiv 0$, 16 units) | DFS |
| $2^8$ | 256 | survivor, e.g. $\{1,2,3,4,5,7,9,11,13,15,17,19,31,73,149,227,240\}$ (2-adic sum 7) | SAT + direct check |
| $2^8$ | 512 | undecided (24 CPU-min, stopped) | SAT |
| $2^8$ | 768 | undecided (5 CPU-min) | SAT |
| $3^4$ | $18, 27, 54, 81, 162, 243$ | survivor | DFS / SAT |
| $3^4$ | 324 | survivor $\{1,14,16,20,23,92,112,116,124,128,136,140,144,148,152,159,160\}$ | SAT + direct check |
| $3^4$ | 486 | survivor $\{8,10,14,26,44,54,62,98,113,122,148,160,170,202,208,218,233\}$ | SAT + direct check |
| $3^4$ | 729 | undecided (9 CPU-min) | SAT |

**Reading.**
- Any tree proving $2^8$ must leave the moduli dividing $256$ (or $48, 96, 144$).
- Any tree proving $3^4$ must leave the moduli dividing $486$ or $324$.
- Survivors are **not** counterexamples to the claim; they only show where the method has to go. We could neither find a closing modulus nor a proof that none exists.

**Failed routes (kept).**
- `forced.py`: breadth-first lifting of full 17-vectors mod $p^a$, up to the unit action. It explodes at once: 25 orbits mod 3, then 8,571 mod 9 for $3^4$. The free coordinates are the problem.
- DFS at $M = 486, 729$ for $3^4$: aborted at $3\cdot10^6$ nodes.
- A MILP formulation (`forced_ilp.py`, HiGHS): written, but never run to completion.
- Generic SAT at $M \ge 512$: did not finish within the budget. Silver's §4 makes the same remark about generic solvers.

## 2. Tight threshold $Q_0(17) = 336$

### 2.1 Statements

Write $x(m)_i = i + Qm_i$ ($i = 1..17$). The vector $m$ is *witness-free at level $d$* if $x(m)$ has no witness on the grid $(1/(dQ))\mathbb Z$; this depends only on $m \bmod d$.

**$H(17, Q)$** (`HypTightH`): for $d = 2$ and $d = 9$, every $m$ that is witness-free at level $d$ is diagonal, i.e. $m_i \equiv ji \pmod d$ for some $j$.

**Theorem 2 (interval model; re-derived, correct).** Let $(\alpha, \beta)$ be an interval free of the points $k/(18i)$ with $\beta - \alpha > 1/Q_0$. Put $A_i = \lfloor 18\alpha i\rfloor$, and let $s \in \mathbb Z/d$. If no $i$ has $(A_i + s(18/d)m_i) \bmod 18 \in \{0, 17\}$, then $m$ is not witness-free at level $d$, for every $Q \ge Q_0$.

*Proof.* Some grid point $T/(dQ)$ with $T \equiv s \pmod d$ lies in the interval, because the spacing $1/Q$ is smaller than its length. Each $18Tx_i/(dQ)$ lies in an open unit interval $(B_i, B_i + 1)$ with $B_i \equiv A_i + s(18/d)m_i \pmod{18}$. That interval avoids $18\mathbb Z$ and its neighbours. $\square$

**Theorem 3 and Corollary 4 (re-derived, correct; no coprimality needed).** Assume $H(17, Q)$ and let $x_i \equiv i \pmod Q$.

- If $x$ has no witness on $(1/(18Q))\mathbb Z$, then for $d = 2, 9$ the vector $m$ is witness-free at level $d$. Here witness-free at level 18 implies witness-free at levels 2 and 9, because $1/(dQ)$-grids sit inside the $1/(18Q)$ grid.
- Then $H$ gives $m_i \equiv j_d i \pmod d$. By CRT, $m_i \equiv ji \pmod{18}$, so $x_i \equiv ic \pmod{18Q}$ with $c = 1 + Qj$.
- If $\gcd(c, 18) = 1$, choose $u \equiv c^{-1} \pmod{18}$. Then $t = u/18$ gives $tx_i \equiv i/18 \pmod 1$, which is a lonely time.
- Otherwise a prime $l \in \{2, 3\}$ divides $c$. Then $l \nmid Q$ (else $c \equiv 1 \bmod l$), and $l \mid x_i$ for all $i$.

For Corollary 4, let $v$ be primitive with $v_i \equiv b\varepsilon_i\sigma(i) \pmod Q$, $b$ a unit. Choose $c' \equiv b^{-1} \pmod Q$ coprime to 18; this is possible by CRT for the primes of 18 not dividing $Q$, and automatic for those dividing $Q$. Apply the above to $x = c'\cdot(\pm v)$ reordered. A common prime $l \nmid c'$ would divide all $v_i$, which is impossible. $\square$

### 2.2 Silver's certificate at 336 cannot exist

`checkTightCertTree K d Q0 t` has leaves:
- `diag j`: every coordinate fixed and diagonal;
- `witness α β s`: an interval with $\beta - \alpha > 1/Q_0$, $18i\beta \le A_i + 1$, refuting every $m$ in the branch.

So a passing tree exists only if every non-diagonal $m \bmod d$ is refuted by a single $(J, s)$.

**Computed** (`tight_interval.py`):
- At $Q_0 = 336$ the breakpoint-free intervals longer than $1/336$ are exactly 36, each of length $1/306$, adjacent to the points $a/18$.
- For $d = 2$ they leave 21,870 vectors unrefuted (SAT enumeration and clause-branching DFS agree), and 21,868 of them are non-diagonal, e.g. $m = e_{16}$. A third, direct re-check of $e_{16}$ against all 36 intervals and both $s$ confirms this.
- For $d = 9$, non-diagonal unrefuted vectors also exist.
- Hence `hTight2 : checkTightCertTree 17 2 336 tightTree2 = true`, a hypothesis of `lrc17_master`, **is unsatisfiable**, and likewise `hTight9`.
- The interval model first certifies $H$ at $Q_0 = 1621$. At 1585 it still fails, for both $d$.

### 2.3 But $H(17, Q)$ holds for every $Q \ge 336$

**Computed** (`tight_scan.py`). For each $336 \le Q \le 1620$ and $d \in \{2, 9\}$, the full witness-free set is enumerated exactly by SAT over the $dQ$ grid clauses: 2,570 instances, 656 s in total. Every witness-free $m$ is diagonal. For $Q \ge 1621$ the interval model applies. So $H(17, Q)$ holds for all $Q \ge 336$.

Two cross-checks:
- At $Q = 335, 336$ ($d = 2$) a numpy brute force over all $2^{17}$ vectors agrees with SAT.
- **Negative control:** $H(17, Q)$ fails at $Q = 335$ ($m = e_8$, i.e. $x = (1,\dots,7,343,9,\dots,17)$), and also at $331, 327, 316, 308, 304, 300$. So 336 is sharp.

### 2.4 Use in the gates

- The paper's $\mathrm{Tight}_K(Q_0)$ allows only $Q$ coprime to 18.
- §4.4 says tight lifts need $\gcd(l'q, 18) = 1$, which "restricts $l' = 1$ at $K = 17$".
- But the production $K = 17$ checks use `checkDyadicGate` with `requireCoprime = false`, i.e. `AltTightH`. This allows a tight lift at any $2^{e'}q \ge 336$ and relies on `HypTightH` plus Corollary 4. Corollary 4 needs no coprimality (re-derived above).

This is how the gates close:
- the census primes $173 \le q \le 331$ close at $2q \ge 346$;
- the small primes close at $496 = 16\cdot31$, $424 = 8\cdot53$ and $568 = 8\cdot71$.

All of these moduli lie in our verified range. **Verdict:** the mathematics used is correct, but its justification in Silver's files is the impossible interval certificate. Our scan supplies a correct justification. The sentence in §4.4 is inconsistent with the code.

## 3. Small primes 31, 53, 71

**Silver's route (read from `small/replay_*.log`, data only).** He lifts *minimal witness-free sets* (sets of at most 17 $\pm$ classes, not full 17-vectors) mod $q\cdot2^j$, with a canonical parent rule and the unit-kernel symmetry. A node closes by a grid witness, by the weighted shift, or by the tight orbit with $H(17, Q)$. His node counts per level:

| $q$ | chain | nodes per level | tight closure | CPU |
| --- | --- | --- | --- | --- |
| 31 | $2^6$ | 1, 902, 4,159,326, 27,876,765, 1,011,719, 306, 0 | $N = 496$ | 158.6 s |
| 53 | $2^7$ | 60, 1,260,092, 61,505,518, 6,800,134, 716,380, 1, 0, 0 | $N = 424$ | 426.9 s |
| 71 | $2^6$ | 12,801, 30,701,574, 58,630,546, 1,107,242, 991, 0, 0 | $N = 568$ | 543.8 s |

The shift lemma never fired (`dead 0` at every level).

**What differs from our route.** Our earlier cascade at 31 (`k17-structure.md`) tracked whole 17-vectors up to the unit action, and it exploded: 8, then 75,530, then 18,145,635. Silver keeps only a minimal witness-free subset. This is sound because the reduction mod $N$ of a set that is witness-free mod $2N$ is again witness-free mod $N$. The other coordinates are left free, so the state space is that of covers, not of vectors.

**Level 0 (computed, agrees).** Our `covergen.c` with the orderly-root rule (`LRC_ORDERLY=1`) gives:
- 1 orbit for $q = 31$ (size 15; 15 search nodes, as in his log);
- 60 orbits for $q = 53$ (sizes 13:1, 14:6, 15:30, 16:22, 17:1);
- 12,801 orbits for $q = 71$ (sizes 14:10, 15:432, 16:3,834, 17:8,525).

All three are identical to his level-0 lines. Each took under 0.3 s.

**Full gate, our own method (`gate_sat.py`).** A survivor for the gate $q$ is as in §1.2, with (V) replaced by "$q$ divides no coordinate". It has one extra condition:
- (T) $X$ is not a tight lift mod any $Q \mid M$ with $Q \ge 336$.

No survivor mod $M$ implies $q \mid \prod v$, by §2.3 and Corollary 4. The encoding works on $\pm$ classes, and tight covers are blocked one at a time (CEGAR).

Results for $q = 31$ (computed):

| $M$ | result |
| --- | --- |
| $124$, $248$ | survivor; the tight orbit $(1,\dots,17)$ itself is one, since no $Q \ge 336$ divides $M$. This is the negative control, as in Lemma T1. |
| $496$ | the tight cover $(1,\dots,17)$ is blocked by (T); another survivor is found in 17 s: $\{4,16,20,28,36,44,52,60,68,76,81,92,101,148,164,174,236\}$, checked directly. This agrees with Silver's 1,011,719 open nodes at $N = 496$. |
| $992$ | undecided after 23 CPU-min (stopped) |
| $1984$ | undecided after 40 CPU-min (timeout); this is Silver's closing level |

So the generic SAT route does not reach the closing level within the budget. This is a **failed route (kept)**. The gate $31 \mid \prod v$ is **not independently verified** here beyond level 0 and the tight-closure modulus $496$, where $H(17, 496)$ holds.

$53$ and $71$ were not attempted, since their closing levels need larger moduli ($53\cdot2^7 = 6784$, $71\cdot2^6 = 4544$).

**Update (2026-12-06).** The three gates are now closed by our own lifting tree, with our own parent rule; its node counts equal Silver's at every level. See `small-gates17.md`. The paragraphs of this section are kept as written.

**Cost estimate.** Reproducing Silver's node counts exactly needs his canonical-parent rule, which is specified only in his C++. A Python re-implementation would handle about $3\cdot10^7$ nodes at 31 at a few $\mu\mathrm{s}$ each, i.e. hours rather than minutes, so it was not attempted under the 2-hour cap.

## 4. Reproduction

```
cd computations/lonely-runner/silver/divisor
python3 -m pytest -q test_silver_divisor.py          # all tests, negative controls included
python3 forced_cover.py --M 16 --p 2 --E 4           # closed;  --E 5: survivor
python3 forced_sat.py --p 2 --E 8 --M 256            # survivor
python3 tight_interval.py --Q0 336                   # 36 intervals, unrefuted non-diagonal m
python3 tight_scan.py 336 1620 out.tsv               # H(17,Q) exact, ~11 CPU-min
LRC_ORDERLY=1 ./covergen 17 71 | wc -l               # 12801 (build ../../covergen.c)
python3 gate_sat.py --q 31 --J 2 3 4                 # survivors; J = 5, 6 undecided in 40 min
```

Requirements: Python 3, `pysat` (CaDiCaL 1.5.3), `numpy`.

## Sources

- D. H. Silver, *Unconditional computer-assisted proofs and Lean 4 verification of the lonely runner conjecture up to 18 runners*, Zenodo 10.5281/zenodo.24641893, v1.0.1 (record 24662550), 2026-11-29. Read: the paper, the source archive (`proofs/THEOREMS.md`; Lean `ForcedDivisors`, `CertCheckers`, `Tight`, `Criterion`, `Master`) and the certificate tar (`small/`, listing, checksums).
- Our Lemma NG: `notes/lonely-runner/structure.md` §4. Lemma S and cost tables: `small-primes.md`. Earlier cascade at 31: `k17-structure.md`. Minimal-cover generator: `computations/lonely-runner/covergen.c`.
