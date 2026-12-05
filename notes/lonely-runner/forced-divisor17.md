# Lonely runner: forced powers of 2 and 3 in an 18-runner counterexample

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/forced-divisor17.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.
>
> **Coordinator spot check (2026-12-04).** A separate numpy script checked the two stored nodes at $M = 512$ for $E = 5$. Each has 2-adic sum $4$ and is witness-free on $(1/512)\mathbb Z$, so it is a genuine survivor. All $2^{17}$ lifts of each to $M = 1024$ have a grid witness. This confirms the last step of Theorem 1 independently. The earlier levels rest on the agent's two implementations and audit.

Scope: Silver's claimed proof of $\mathrm{LRC}(17)$ (Zenodo 10.5281/zenodo.24641893, v1.0.1, unrefereed; `literature.md` §1.1) uses $2^8\cdot3^4 \mid \prod v$ for every primitive counterexample $v$, through two lifting trees that are not published (`silver-audit-divisor.md` §1.1). Unconditionally, $\operatorname{lcm}(2,\dots,18)$ gives only $2^4$ and $3^2$. Here we try to prove the higher powers with our own code, climbing one exponent at a time.

Labels follow `README.md`. Code: `computations/lonely-runner/forced17/`. All code is ours; Silver's Lean files were read as data only, and none of his code was run.

## Summary

| exponent | result | label | certificate size | CPU |
| --- | --- | --- | --- | --- |
| $2^4$, $3^2$ | divide $\prod v$ (lcm argument); our tree closes at $M = 16$ and at $M = 9$ | **proved** (elementary); tree re-derivation **computed** | 1 node per level | < 1 s |
| $2^5$ | $2^5 \mid \prod v$ for every counterexample: the tree along $M = 2, 4, \dots, 1024$ is empty at $M = 1024$; survivors exist at $M = 512$ | **computed (certificate-checked)**, no hypotheses: a second, independent implementation recomputes every level from the root with identical results, and a direct CSP (third code path) confirms the steps $256 \to 512 \to 1024$ (§3.2) | node lists 650 KB gzip, committed (largest: 85,018 nodes at $M = 256$) | 1.5 CPU-h (lift3); about 7 CPU-h (second implementation); under 1 min (CSP) |
| $2^6$ | $2^6 \mid \prod v$ for every counterexample: the tree is empty at $M = 1024$; survivors exist at $M = 512$ | **computed**, no hypotheses. Second implementation agrees at $M \le 128$ and on a sample of the step $128 \to 256$; the CSP decides $256 \to 512 \to 1024$ directly, with brute-force-checked witnesses (§3.3) | node lists 6 MB gzip, committed (largest: 871,847 nodes at $M = 256$) | about 14 CPU-h (lift3, mostly $128 \to 256$); 2 min (CSP) |
| $3^3$ | **not proved**: the list at $M = 243$ has $\gg 10^7$ orbits (§4) | failed route | — | about 1 CPU-h spent on probes |
| $2^7$ | $2^7 \mid \prod v$ for every counterexample: the tree is empty at $M = 1024$; survivors exist at $M = 512$ (148 orbits) | **computed**, no hypotheses. The step $128 \to 256$ was run once (`lift3`) and re-checked by `ref_lift` on a sample of 303 parents; the CSP decides $256 \to 512 \to 1024$ directly, with brute-force-checked witnesses (§3.4) | lists to $M = 128$ and at $M = 512$ committed; the list at 256 (5,977,614 orbits, 36 MB gzip) is not committed, only its SHA-256 (§7) | 62.0 CPU-h (lift3, $128 \to 256$); 0.4 CPU-h (to 128); under 0.5 CPU-h (CSP over 5,977,614 nodes); under 1 CPU-h (audit of all nodes at 256) |
| $2^8$, $3^4$ | not attempted; out of reach of this method on one machine (§5) | — | — | — |

The positive results need **no hypothesis**: not $\mathrm{LRC}(m)$ for $m \le 16$ (HypH), not primitivity. They hold for every $v \in \mathbb Z^{17}$ with no lonely time on the grid $(1/M)\mathbb Z$, which is weaker than being a counterexample.

## 1. Definitions

Throughout, $K = 17$ and $N = K + 1 = 18$. For $v \in \mathbb Z^{17}$, a real $t$ is a *lonely time* if $\|t v_i\| \ge 1/18$ for all $i$. A counterexample to $\mathrm{LRC}(17)$ is a $v \in \mathbb Z_{>0}^{17}$ with no lonely time.

Fix a prime $p$, a target exponent $E \ge 1$ and a modulus $M$.

- **Times.** A *time* of $M$ is a reduced fraction $s/D$ with $D \mid M$, $D \ge 2$, $1 \le s \le D/2$, $\gcd(s, D) = 1$. Since $\|t v_i\| = \|{-t} v_i\|$, these represent all of $(1/M)\mathbb Z$ modulo $1$ and sign, except $0$.
- **Kills.** An integer $y$ *kills* $s/D$ if $\|s y/D\| < 1/18$, i.e. $18\,|sy \bmod D|_{\mathrm{sym}} < D$, where $|r \bmod D|_{\mathrm{sym}} = \min(r \bmod D,\ D - r \bmod D)$. This depends only on $y \bmod D$ up to sign. So for $D \mid m$ an *element* $(x \bmod m)$, with $x$ a class in $[0, m/2]$ standing for $\pm x$, kills $s/D$ iff $18\,|xs \bmod D|_{\mathrm{sym}} < D$. It kills no time $s/D$ with $D \nmid m$.
- **Valuation.** $\mathrm{val}(x \bmod m) = \min(v_p(x \bmod m), v_p(m), E)$, with $v_p(0) = \infty$. If $x \equiv \pm y \pmod m$ then $\mathrm{val}(x \bmod m) = \min(v_p(y), v_p(m), E) \le \min(v_p(y), E)$.
- **Node.** A node at $M$ is a multiset $C$ of at most $17$ elements $(x \bmod m)$ with $m \mid M$, such that every time of $M$ is killed by some element (cover) and $\mathrm{val}(C) := \sum_{e \in C} \mathrm{val}(e) < E$.
- **Injection.** $C$ *injects into* $v$ if there is an injective map $\varphi$ from the elements of $C$ to the coordinates with $x \equiv \pm v_{\varphi(e)} \pmod m$ for every $e = (x \bmod m)$.
- **Survivor vectors.** $\mathcal S(M)$ is the set of $v \in \mathbb Z^{17}$ such that (W) $v$ has no lonely time in $(1/M)\mathbb Z$, and (V) $\sum_i \min(v_p(v_i), E) < E$.

If $p^E \nmid \prod v$ then $\sum_i v_p(v_i) < E$, so (V) holds. Hence: **if $\mathcal S(M) = \emptyset$, then $p^E \mid \prod_i v_i$ for every $v$ with no lonely time in $(1/M)\mathbb Z$, in particular for every counterexample.**

This uses only (W) and (V). The audit's survivor notion (`silver-audit-divisor.md` §1.2) also imposes primitivity (P) and the shift condition (S), which needs HypH. We drop both, so the results below are unconditional. Dropping (S) costs little in this regime: for a unit $a$ the shift cost is $\lceil 2d/18 \rceil$, so 17 mostly-unit coordinates pass (S) easily.

## 2. The lifting tree and its invariant

The tree is computed along a chain $1 = M_0 \mid M_1 \mid \dots$, $M_{j+1} = q_j M_j$ (here $q_j = p$ always). A *step* turns the node list $\mathcal L(M)$ into $\mathcal L(qM)$; the root list is $\mathcal L(1) = \{\emptyset\}$.

**Step (program `lift3.c`).** Let $M' = qM$. The *new times* are the times $s/D$ of $M'$ with $D \nmid M$. For each parent $C \in \mathcal L(M)$:

1. Enumerate sets $S$ of *items*, classes $y \in [0, M'/2]$ read as elements $(y \bmod M')$, that kill every new time and satisfy:
   - (privacy) every $y \in S$ kills a new time that no other item of $S$ kills;
   - (budget) with $c$ the maximum size and $w$ the maximum $\mathrm{val}$-weight (weight of a pair = val of its parent element) of a matching between items and parent elements, where item $y$ may be matched to $(x \bmod m)$ iff $y \equiv \pm x \pmod m$ ("$y$ lifts $e$"):
     $|S| + |C| - c \le 17$ and $\mathrm{val}(S) + \mathrm{val}(C) - w < E$.
2. For each such $S$, the child is $S$ together with the parent elements that no item of $S$ lifts.
3. *Reduce* the child: in a fixed order, replace each element $(x \bmod m)$ by $(x \bmod m')$, where $m'$ is the lcm of $p^{\min(v+1, v_p(m))}$ ($v = v_p(x \bmod m)$) and the denominators of the times it kills privately (killed by no other element); drop it if it has valuation $0$ and no private time; repeat until nothing changes.
4. *Canonicalise* under the units of $\mathbb Z/L$, $L$ the lcm of the precisions, and store in $\mathcal L(M')$ without repeats.

**Lemma 1 (invariant; proved).** For every $v \in \mathcal S(M)$ there are $C \in \mathcal L(M)$ and an integer $u$ coprime to $M$ such that $uC$ injects into $v$.

*Proof.* Induction along the chain; $M = 1$ is trivial. Let $v \in \mathcal S(M')$. Then $v \in \mathcal S(M)$, so $uC$ injects into $v$ for some $C \in \mathcal L(M)$, $u$ coprime to $M$. Choose an integer $u'$ with $u'u \equiv 1 \pmod M$, $\gcd(u', M') = 1$ and $p \nmid u'$ (CRT). Put $w = u'v$. Then $C$ injects into $w$ (via the same $\varphi$), $w$ satisfies (V) (valuations are unchanged), and $w$ satisfies (W) for $M'$ (multiplying by a unit permutes the times of each denominator). So it suffices to show that some $C' \in \mathcal L(M')$ injects into $u''w$ for a unit $u''$.

Every new time is killed by some coordinate of $w$. Let $Y$ be the set of classes $\pm w_i \bmod M'$, and let $S^* \subseteq Y$ be inclusion-minimal among subsets killing all new times. By minimality every $y \in S^*$ has a private new time, so (privacy) holds.

*Coordinates.* For each $y \in S^*$ pick a coordinate $i_y$ with class $y$: if some parent coordinate $\varphi(e)$ has class $y$, take $i_y = \varphi(e)$ for one such $e =: \mu(y)$. Then $\mu$ is a matching between items and parent elements ($y$ lifts $\mu(y)$; distinct items have distinct classes, hence distinct coordinates, hence distinct parents). The set $A = \varphi(C) \cup \{i_y\}$ of used coordinates has $|A| = |C| + |S^*| - |\mu| \le 17$, so $|S^*| + |C| - c \le 17$.

*Valuation.* Summing $\min(v_p(w_i), E)$ over $A$: a parent coordinate contributes at least $\mathrm{val}(e)$, and if it is shared with an item $y = \mu^{-1}(e)$ it contributes at least $\mathrm{val}(y \bmod M')$; an unshared item coordinate contributes at least $\mathrm{val}(y \bmod M')$. Hence $\mathrm{val}(S^*) + \mathrm{val}(C) - w(\mu) < E$, and (budget) holds since $w \ge w(\mu)$.

*The child injects.* Map each $y \in S^*$ to $i_y$ and each parent element $e$ that no item lifts to $\varphi(e)$. The class of $w_{\varphi(e)}$ lifts $e$, so it is not in $S^*$; hence $\varphi(e) \ne i_y$ for every $y$. This map is injective.

*Reduction and canonical form.* Lowering the precision of an element gives a reduction of the same coordinate, and dropping elements keeps an injection; so the reduced child still injects into $w$. Canonicalising replaces it by $u''C'$, and $u''$ (a unit mod $L \mid M'$) lifts to a unit mod $M'$. $\square$

**Corollary.** If $\mathcal L(M) = \emptyset$ for some $M$ in the chain, then $\mathcal S(M) = \emptyset$, so $p^E \mid \prod v$ for every counterexample $v$ to $\mathrm{LRC}(17)$, without HypH or primitivity.

**The search is complete for $S^*$ (proved).** `lift3.c` enumerates item sets by a depth-first search: branch on an uncovered new time with the fewest admissible candidates; the $j$-th child adds the $j$-th candidate and forbids candidates $1, \dots, j-1$ in that subtree. Follow the branch whose candidate is the first one in $S^*$. The forbidden candidates are then never in $S^*$, so the path ends exactly at $S^*$ (a proper subset of $S^*$ does not cover, by minimality). No pruning cuts this path:
- privacy and budget are monotone along a path. Private times only shrink as items are added, $|S| - c$ does not decrease, and $\mathrm{val}(S) - w$ does not decrease, since an item $y$ that lifts $e$ has $\mathrm{val}(y \bmod M') \ge \mathrm{val}(e)$. So they hold on every prefix of $S^*$;
- "no admissible candidate" cannot occur, since an item of $S^*$ kills the chosen time;
- when $17 - |S| - |C| + c \le 0$, only items lifting a parent element in $Z$ are admitted, where $Z$ is the set of parent elements reachable from unmatched ones by alternating paths. These are exactly the items that increase $c$. Any other item breaks the count condition for good, by monotonicity.

**Remark (reduction).** The reduction keeps the cover of all times of $M'$ (an element keeps every time it kills privately, and the private counts are updated after each change) and keeps each element's valuation (the precision stays a multiple of $p^{\min(v+1, v_p(m))}$). Neither property is needed for Lemma 1; both are checked on every stored node by `audit.py`.

## 3. Results for $p = 2$

### 3.1 $2^4$ (sanity) and $2^5$

$E = 4$: the list is $1, 1, 1, 0$ at $M = 2, 4, 8, 16$. This re-derives $2^4 \mid \prod v$ (the times $1/16$, $3/16$, … force it, as in the lcm argument).

$E = 5$, chain $M = 2, 4, \dots, 1024$ (`run_chain.sh 2 5 DIR 2 2 2 2 2 2 2 2 2 2`):

| $M$ | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 | 512 | 1024 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nodes (orbits) | 1 | 1 | 1 | 1 | 1 | 7 | 15,126 | 85,018 | 2 | **0** |
| DFS nodes | 2 | 2 | 2 | 2 | 9 | 318 | 3,166,058 | 2,570,416,084 | 41,028,173 | 4 |
| leaves (covers) | 1 | 1 | 1 | 1 | 1 | 90 | 694,892 | 1,114,964 | 6 | 0 |

CPU: the step $128 \to 256$ took 4 parts × about 1,330 s; all other steps together under 3 min. Total about **1.5 CPU-h** (4 cores, 23 min wall for the two large steps).

**Theorem 1 (computed, certificate-checked; no hypotheses).** Every $v \in \mathbb Z^{17}$ with no lonely time in $(1/1024)\mathbb Z$ has $2^5 \mid \prod_i v_i$. In particular $2^5 \mid \prod v$ for every counterexample to $\mathrm{LRC}(17)$, primitive or not, without assuming $\mathrm{LRC}(m)$ for any $m \le 16$.

The two nodes at $M = 512$ are (in the stored canonical form)

`17 1 512 5 512 7 512 11 512 13 512 23 512 63 512 73 512 77 512 91 512 131 512 133 512 177 512 208 512 221 512 227 512 253 512`

`17 1 512 5 512 9 512 11 512 13 512 16 512 19 512 83 512 127 512 153 512 161 512 163 512 185 512 195 512 207 512 229 512 239 512`

Each is a genuine survivor mod 512 (17 classes, valuation sums 4 and 4, no lonely time in $(1/512)\mathbb Z$, checked by brute force). So $M = 512$ does not suffice and $M = 1024$ is the first power of 2 that closes $2^5$ by this argument.

### 3.2 Checks of Theorem 1

1. **Second implementation.** `ref_lift.c` is written separately from `lift3.c`. It has two enumeration modes:
   - *lex*: item sets in increasing order of their classes;
   - *time* (default): branch on a time with the fewest admissible killers, recounted from scratch.

   It shares no code with `lift3.c`, which uses bitsets, an incremental candidate count, an alternating-path filter and a shortcut canonical form. Instead it computes the exact matching count by Kuhn's algorithm, the exact maximum matching weight by a dynamic programme over item subsets, and the cover counts from scratch in the reduction. Its canonical form is the minimum over the full unit orbit.
2. **Agreement.** `ref_lift` was run from the root on its *own* lists, never reading `lift3` output. Compared as sets of unit orbits (`compare_lists.sh`), the two programs agree exactly at every level $M \le 256$:
   - $M = 128$ was checked in lex mode and in time mode, with identical leaf counts (694,892);
   - $M = 256$ was checked in time mode, 85,018 orbits on both sides; it took 8 parts, 23,200 s of wall time in total, partly under contention.
   - $M = 512$: `ref_lift` on its own 85,018 nodes at 256 gives the same 2 orbits as `lift3` (4 parts, 67–86 s each, 40 million DFS nodes in all).
   - $M = 1024$: `ref_lift` on its own 2 nodes at 512 gives no child (empty list).

   So the whole chain $M = 2, \dots, 1024$ has been computed twice, from the root, by two independent programs, with identical results at every level.

   The steps from 256 on used a *tight mode* added to `ref_lift.c` after its $128 \to 256$ run: when the remaining free coordinates are too few to leave a parent element unmatched, only parent lifts that raise the exact Kuhn matching count are admissible. This is the same necessary condition that `lift3` uses as its alternating-path filter, recomputed from scratch. Without it, the $256 \to 512$ step did not finish in 44 min of one part. With it, `ref_lift` reproduces `lift3`'s DFS node counts exactly on the samples compared.
3. **Every stored node is real** (`audit.py`). All 15,126 + 85,018 + 2 nodes at $M = 128, 256, 512$, and all smaller levels, cover every time of $M$ and have val $< 5$. Each extends to a concrete 17-vector mod $M$ that `audit.py` checks by brute force over all $T \in \mathbb Z/M$ for (W) and (V). These are negative controls: $2^5$ is **not** forced on the grids $(1/M)\mathbb Z$, $M \le 512$.
4. **Direct CSP for the last two steps** (`csp.c`, a third code path with no item sets, minimal covers, reduction or canonical forms). For a node $C$ at $M$ and a target $M_t$ it decides exactly whether some $v \in \mathcal S(M_t)$ contains $C$. The unknowns are $v \bmod M_t$: one lift of each element of $C$, plus $17 - |C|$ free classes. The search branches on "$X = y$" versus "$X \ne y$", with domain and valuation propagation.
   - Every "feasible" answer prints a full witness vector, which the tests re-check by brute force.
   - Results: exactly **3** of the 85,018 nodes at $M = 256$ extend to $\mathcal S(512)$ (6 s); `lift3` applied to these 3 gives exactly the 2 nodes at 512; and `lift3` applied to the other 85,015 gives no child at all (41 million DFS nodes).
   - Both nodes at 512 extend to $\mathcal S(512)$, and **neither extends to $\mathcal S(1024)$**.
   - So the steps $256 \to 512 \to 1024$ are confirmed by an exact search that shares nothing with the tree code beyond the definitions.
5. **Completeness spot checks.** Survivors found independently (an earlier SAT search) are captured by the lists at $M = 64$ and $128$ (`audit.captured`, an explicit unit plus a bipartite matching).
6. **Python reference.** An earlier pure-Python implementation (`ref_lift.py`: set-based, with no forbidden lists) agrees at $M \le 64$. It is too slow beyond that.

### 3.3 $2^6$

$E = 6$, same chain. Up to $M = 256$ the steps are `lift3` steps, the last one split into 12 resumable parts. For $256 \to 512$ we use the CSP as a filter:
- only the nodes at 256 that extend to $\mathcal S(512)$ are lifted by `lift3`;
- the others have no descendant at 512, so dropping them keeps Lemma 1. A node $C$ at 256 that contains some $v \in \mathcal S(512)$, up to a unit, is by definition CSP-feasible.

The CSP was validated against `lift3` on the full $E = 5$ step (§3.2 item 4).

| $M$ | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 | 512 | 1024 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nodes (orbits) | 1 | 1 | 1 | 1 | 2 | 36 | 148,737 | 871,847 | 27 | **0** |
| method | lift3 | lift3 | lift3 | lift3 | lift3 | lift3 | lift3 | lift3 (12 parts) | CSP filter: 33 of 871,847 feasible; lift3 on those 33 | CSP: none of 27 feasible; lift3: no child |

Cost:
- the step $128 \to 256$ took $2.56\cdot10^{10}$ DFS nodes and $1.29\cdot10^7$ leaves, in 12 parts of 3,900 s each (46,300 s in all, about **12.9 CPU-h**, partly under contention);
- the CSP over all 871,847 nodes at 256 took 2 min;
- the step $64 \to 128$ took $3.3\cdot10^7$ DFS nodes and 1,061 s of wall time on 4 parts (about 1.2 CPU-h, under contention); everything else together took under 5 min.

**Theorem 2 (computed; no hypotheses).** Every $v \in \mathbb Z^{17}$ with no lonely time in $(1/1024)\mathbb Z$ has $2^6 \mid \prod_i v_i$. In particular $2^6 \mid \prod v$ for every counterexample to $\mathrm{LRC}(17)$.

Checks:
1. **Levels $M \le 128$:** `ref_lift` from the root, on its own lists, agrees exactly with `lift3` (2, 36 and 148,737 orbits at $M = 32, 64, 128$).
2. **Step $128 \to 256$:** one implementation for the whole step (`lift3`). A second implementation would cost about 3 times as much (about 40 CPU-h) and was not run. On a sample of 60 parents (every 2,500th) `ref_lift` gives the same 8,660 child orbits and the same leaf count, 17,428.
3. **Steps $256 \to 512 \to 1024$:** the CSP, a third code path, decides them directly. Every one of its 33 feasible answers at 512 comes with a 17-vector, which was checked by brute force to be in $\mathcal S(512)$.
4. **Negative and completeness controls at 512:**
   - all 27 nodes are valid and extend to brute-force-checked survivors mod 512 (`audit.py`), so $2^6$ is not forced at 512;
   - all 33 CSP witnesses are captured by the 27-node list;
   - the two $E = 5$ survivors at 512 are captured too, as they must be, since $\mathcal S_{E=5}(M) \subseteq \mathcal S_{E=6}(M)$.
5. **Every stored node is real, all levels** (`audit.py`): all 148,737 nodes at 128 and all 871,847 nodes at 256 (and every smaller level) cover every time of $M$, have val $< 6$, and extend to a concrete 17-vector mod $M$ that passes the brute-force checks of (W) and (V). This rules out spurious nodes, though not missing ones; completeness of the step $128 \to 256$ rests on Lemma 1 and on one implementation (item 2).

The label is **computed** rather than certificate-checked. The tail is checked independently, but the step $128 \to 256$ was checked only on a sample.

### 3.4 $2^7$

$E = 7$, same chain. The levels $M \le 128$ are those of §5 (both programs agree; 758,746 orbits at 128). The step $128 \to 256$ is a `lift3` step in 256 resumable parts (`run_parts.sh 2 7 128 2 DIR 256 i i+1`, four at a time). For $256 \to 512$ the CSP is a filter, as in §3.3.

| $M$ | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 | 512 | 1024 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nodes (orbits) | 1 | 1 | 1 | 1 | 2 | 104 | 758,746 | 5,977,614 | 148 | **0** |
| method | lift3 | lift3 | lift3 | lift3 | lift3 | lift3 | lift3 | lift3 (256 parts) | CSP filter: 149 of 5,977,614 feasible; lift3 on those 149 | CSP: none of 148 feasible; lift3: no child |

Cost of the step $128 \to 256$ (read from the part logs):
- $1.394\cdot10^{11}$ DFS nodes, $8.94\cdot10^7$ leaves, 223,199 s of summed wall time over the 256 parts, i.e. **62.0 CPU-h** (4 parts at a time, 15.6 h of wall time);
- per part: 777–1,375 s (median 861 s), $4.8\cdot10^8$–$8.8\cdot10^8$ DFS nodes (median $5.4\cdot10^8$). The parts were nearly uniform, unlike the heavy tail of the single parents;
- the CSP over all 5,977,614 nodes at 256 (64 parts) took $7.4\cdot10^7$ search nodes and about 6 min of wall time on 4 cores; the lift of the 149 feasible nodes and the step $512 \to 1024$ took seconds.

**Theorem 3 (computed; no hypotheses).** Every $v \in \mathbb Z^{17}$ with no lonely time in $(1/1024)\mathbb Z$ has $2^7 \mid \prod_i v_i$. In particular $2^7 \mid \prod v$ for every counterexample to $\mathrm{LRC}(17)$.

Checks:
1. **Levels $M \le 128$:** both implementations agree from the root (§5).
2. **Step $128 \to 256$:** one implementation for the whole step (`lift3`). On a sample of 303 parents (every 2,500th line of the list at 128) `ref_lift` (time mode, tight mode) gives the same 15,311 child orbits (compared as full-orbit canonical forms by `compare_lists.sh`) and the same leaf count, 30,664. A full second run would cost about 3 times as much (about 190 CPU-h) and was not done.
3. **Steps $256 \to 512 \to 1024$:** the CSP, a third code path, decides them directly. All 149 feasible answers at 512 carry a 17-vector, brute-force-checked to be in $\mathcal S(512)$ and to inject the node. `lift3` on the 149 nodes gives 148 orbits (every one of the 149 has a child), and `lift3` on those 148 gives no child; the CSP finds none of the 148 feasible at 1024.
4. **Negative and completeness controls at 512:** all 148 nodes are valid and extend to brute-force-checked survivors mod 512 (`audit.py`), so $2^7$ is not forced at 512. All 149 CSP witnesses, all 27 $E = 6$ survivors and both $E = 5$ survivors at 512 are captured by the 148-node list (as they must be, since $\mathcal S_{E}(M) \subseteq \mathcal S_{E+1}(M)$).
5. **Every stored node is real** (`audit.py`): all 5,977,614 nodes at 256 (and, earlier, all 758,746 at 128 and every smaller level) cover every time of $M$, have val $< 7$, and extend to a concrete 17-vector mod $M$ passing the brute-force checks of (W) and (V); 0 invalid. This rules out spurious nodes, not missing ones; completeness of the step $128 \to 256$ rests on Lemma 1 and on one implementation plus the sample (item 2).

The label is **computed**, as for $2^6$: the tail is checked independently, but the step $128 \to 256$ was checked only on a sample. The list at 256 was not committed (36 MB gzip, over the 30 MB threshold); its SHA-256 is in §7, and it is reproduced by the command there.

## 4. Results for $p = 3$

$E = 2$: the list is $1, 0$ at $M = 3, 9$, which re-derives $3^2 \mid \prod v$.

$E = 3$, chain $3, 9, 27, 81, 243, \dots$: the lists have $1, 1, 1, 335$ orbits at $M = 3, 9, 27, 81$. The step $81 \to 243$ explodes, and **$3^3$ is not proved** (failed route):

- We ran 6 of the 335 parents (every 50th) with a cap of $6\cdot10^7$ DFS nodes each (`LIFT_MAXDFS`). None finished. Each had already produced $1.9\cdot10^5$ to $4.5\cdot10^5$ distinct child orbits, at about one new orbit per 130–310 DFS nodes and with no sign of slowing.
- So the list at $M = 243$ would have far more than $10^7$ orbits, at least two orders of magnitude beyond the $2^5$ run at $M = 256$.
- The direct double step $81 \to 729$ also did not finish.
- The heuristic population model (§5) puts the closing modulus at $729$. Even that is not established: an exact MILP (HiGHS via scipy, the audit's `forced_ilp.py --no-shift`) finds a survivor at $243$ in 0.1 s, but did not decide $729$ in 400 s.
- The class-set CNF (`cube_cnf.py`, 365 class variables, with the symmetry-breaking unit clause "class 1 occurs", which is valid because at least 15 coordinates are units) was not decided by CaDiCaL 1.7.3 in 30 min. Its LRAT proof grew at about 1 GB per minute, so a proof-carrying run of this size is impractical anyway.
- Inserting the factor 2 first ($81 \to 162$, which adds the times with even denominators) also did not finish in 20 min (§6).
- The direct CSP (`csp.c`) from a 17-element node at 81 to $M_t = 729$ was not decided in 2 min. Most nodes at 81 have only 13–15 elements, which leaves 2–4 free coordinates and makes it harder still.

## 5. Where the method stops

**Population.** A node is a set of at most 17 residue classes covering all times of $M$. For the times $s/p^a$ ($p \nmid s$), a unit coordinate kills a set of density about $1/9$ of the classes, namely $x^{-1}$ times the units in $(-p^a/18, p^a/18)$. So 17 coordinates have total "coverage" about $17/9 \approx 1.9$ per level: covers are plentiful at each level. What kills them is the budget $E$. Coordinates with $p$-adic valuation $k$ kill only through their reduction mod $p^{a-k}$, and at most $E - 1$ units of valuation are available. As $a$ grows, a cover by 17 classes with these valuations gets rarer. The observed counts:

| | $M = p$ | $p^2$ | $p^3$ | $p^4$ | $p^5$ | $p^6$ | $p^7$ | $p^8$ | $p^9$ | $p^{10}$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $p=2$, $E=5$ | 1 | 1 | 1 | 1 | 1 | 7 | 15,126 | 85,018 | 2 | 0 |
| $p=2$, $E=6$ | 1 | 1 | 1 | 1 | 2 | 36 | 148,737 | 871,847 | 27 | 0 |
| $p=2$, $E=7$ | 1 | 1 | 1 | 1 | 2 | 104 | 758,746 | 5,977,614 | 148 | 0 |
| $p=3$, $E=3$ | 1 | 1 | 1 | 335 | $\gg 10^7$ | | | | | |

From $E = 5$ to $E = 6$ the list grows about tenfold at $M = 128$ and $M = 256$, but both close at the same modulus, $M = 1024$; the survivors at 512 are a handful in both cases. The cost is in the peak level: for $E = 6$ the step $128 \to 256$ (12.9 CPU-h) is about ten times the $E = 5$ one (1.5 CPU-h).

At $p = 3$ each level triples the number of times instead of doubling it, so the peak is reached at a much smaller modulus and is much higher.

This population, not the DFS, is the wall. The children are genuine survivors: each extends to a concrete residue vector (§3.2, §3.3). Any method that stores a complete level must store the peak level.

**$E = 7$: measured, then extrapolated.** We ran the $E = 7$ chain to $M = 128$: $1, 1, 1, 1, 2, 104, 758{,}746$ orbits (the step $64 \to 128$ took $1.7\cdot10^8$ DFS nodes, 301 s on 4 cores). That is about 5 times the $E = 6$ list at 128, not 10 times. Both implementations, run from the root on their own lists, give the same orbit sets at 64 (104) and at 128 (758,746; `ref_lift` took 3,393 s on 4 parts), and `audit.py` checks that all 758,746 nodes are valid and extend to brute-force-checked survivors mod 128. We then ran the step $128 \to 256$ on every 1000th parent (759 parents): $1.56\cdot10^8$ DFS nodes, 241 CPU-s, 51,994 distinct children, i.e. about $2\cdot10^5$ DFS nodes per parent. That is close to the $E = 6$ average over the full step ($1.7\cdot10^5$). Scaling by 1000 gives about **65 CPU-h** (16 h on 4 cores) for the full step $128 \to 256$ at $E = 7$. If the children deduplicate as at $E = 6$ (the $E = 6$ sample also gave about 69 children per parent, against 5.9 distinct children per parent in the full list), the list at 256 has about $4.5\cdot10^6$ orbits.

**Actual cost (added after the run, §3.4).** The step took 62.0 CPU-h against the estimate of 65 CPU-h, and the list at 256 has 5,977,614 orbits against the estimate of about $4.5\cdot10^6$. The sample-based extrapolation was therefore accurate this time (within 5% in cost, 30% in list size), although it was heuristic and, at $E = 6$, was off by a factor of about 3. The text below is the original forecast, kept.

This estimate is heuristic. The per-parent cost is heavy-tailed: the same 1-in-1000 sampling at $E = 6$ predicted $7.4\cdot10^{10}$ DFS nodes against the true $2.56\cdot10^{10}$, because one sampled parent was expensive. So the true cost could be several times smaller or larger. Either way it exceeds what was left of this session's budget (about 3 h on 4 cores when the sample finished), so **$2^7$ is the first exponent beyond reach here**. Nothing beyond the step $128 \to 256$ looks expensive: at $E = 5$ and $E = 6$ the CSP filter made the last two steps cost minutes. A dedicated run of about 1–3 days on 4 cores would very likely settle $2^7$ along the same lines, using the committed list at 128 and `run_parts.sh`. $2^8$ (Silver's exponent) is one further step of the same kind, with a list at 128 that is again several times larger. For $3^3$ even the first explosive level is out of reach (§4).

**What would be needed.** For $2^8$ and $3^4$ (Silver's exponents), the same extrapolation gives peak lists many orders of magnitude beyond one machine, unless a much stronger pruning rule is found. Observations and candidates:
- **After the peak, the direct CSP is cheap.** For nodes with 17 elements, one level ahead, it costs 0.15 ms per node, against 75 ms for `lift3` at $E = 6$ ($256 \to 512$). But jumping two levels before the peak is not cheaper than generating the level. Measured at $E = 6$, $128 \to 512$: 0.16 s per 17-element node, about 7 s per 15-element node. For $p = 3$, a 17-element node from 81 to 729 was not decided in 2 min.
- A look-ahead test: a node at $p^a$ needs, in each lift fibre, enough coordinates able to kill the times of level $a+1$.
- Symmetry under the full stabiliser at every depth. Root symmetry (`LIFT_SYM`) never fires at $E = 6$.
- Silver's shift lemma (S), which needs HypH and is weak when most coordinates are units (§1).

Silver's own trees, which would settle this, are not published (`silver-audit-divisor.md` §1.1). Any tree that uses only (W) and (V) must go to $M = 1024$ for $2^5$ and $2^6$, because of our survivors at 512. The audit's survivors, which satisfy (P) and (S) too, show that even trees with HypH must go beyond 256 for $2^8$ and beyond 486 for $3^4$.

## 6. Failed routes (kept)

- **`lift.c` and `lift2.c` (first versions).** Both were too slow for $2^5$ beyond $M = 128$, so `lift3.c` replaced them. Both files are kept for the record.
  - `lift.c` stored minimal covers by full classes mod $M$ and also imposed the audit's (P) and (S), so it used HypH. Each step re-enumerated lifts of subsets of the parent together with new classes, then minimised and tested completability. The same cover arose from many (lift subset, new set) pairs.
  - `lift2.c` had elements of mixed precision, as here. Its candidates were either a refinement of a parent element or a new element. The same class could therefore enter as "refinement of $e$" or as "new", so equal covers were reached along several paths.
  - `lift3.c` branches on items only, and a parent element counts as lifted exactly when an item reduces to it. The overlap enters only through the budget matching (Lemma 1), so each cover is reached once.
- **SAT, slot encoding (`slot_cnf.py`).** This encodes the base-$p$ digits of 17 ordered coordinates, and a cube is a tree node. It was too slow on the instances tried; the run logs were not kept. The ordered coordinates carry a $17!$ symmetry that the class-set encoding below avoids.
- **SAT, class-set encoding (`cube_cnf.py`).** This is a relaxation (necessary conditions only), so UNSAT would be a valid certificate:
  - for $2^5$ at $M = 512$ (satisfiable) CaDiCaL found no model in 120 s;
  - for $3^3$ at $M = 729$ it was undecided after 30 min, and the LRAT proof grew at about 1 GB/min.
- **Python reference (`ref_lift.py`).** It is correct (it agrees at $M \le 64$) but needs over 10 minutes for one parent at $64 \to 128$. It is replaced by `ref_lift.c` as the independent check.
- **Lexicographic enumeration (`ref_lift` lex mode).** It is a genuinely different enumeration and agrees at $M = 128$, but it took over 10 min for 3 parents at $128 \to 256$ (`lift3`: 30 s). It is kept as a mode for small levels; the full check uses the time-branching mode.
- **$p = 3$, $E = 3$:** the step $81 \to 243$, the double step $81 \to 729$, and the mixed step $81 \to 162$ (§4).
- **Lost run (operational).** The first $E = 6$ batch was started as a detached child of a background shell and was killed when that shell returned, which lost about 1 h of wall time. Runs are now started directly as background jobs.

## 7. Files

All under `computations/lonely-runner/forced17/`.

| file | role |
| --- | --- |
| `lift3.c` | one tree step (§2); `run_chain.sh` (whole chain, 4 parallel parts), `run_parts.sh` (resumable parts and merge) |
| `ref_lift.c` | second implementation of a step (§3.2); `ref_chain.sh`; `ref_lift canon p` puts a list in full-orbit canonical form; `compare_lists.sh` compares two lists as orbit sets |
| `csp.c` | direct test "does some $v \in \mathcal S(M_t)$ contain node $C$?" (§3.2), with a witness for every feasible answer |
| `audit.py` | brute-force checks: node validity, a concrete survivor for every node, capture of a given survivor |
| `ref_lift.py` | first (Python) reference, small levels only |
| `test_forced17.py` | 15 tests, including negative controls; `python3 -m pytest computations/lonely-runner/forced17/test_forced17.py` (under 1 min on 4 cores) |
| `results/e5_M*.txt.gz` | the complete $E = 5$ node lists, $M = 1, \dots, 1024$, sorted, gzip (650 KB) |
| `results/e6_M*.txt.gz` | the complete $E = 6$ node lists, $M = 1, \dots, 512$, and the empty list at 1024, sorted, gzip (6.3 MB); `e6_M256_feasible512.txt.gz` holds the 33 nodes at 256 that the CSP finds feasible at 512 |
| `results/e7_M*.txt.gz` | the $E = 7$ node lists, $M = 1, \dots, 128$ (3.8 MB gzip), $M = 512$ (148 nodes) and the empty list at 1024; `e7_M256_feasible512.txt.gz` holds the 149 nodes at 256 that the CSP finds feasible at 512. The list at 256 is **not** committed (5,977,614 nodes, 685 MB, 36 MB gzip); reproduce it with `run_parts.sh 2 7 128 2 DIR 256 i i+1` for $i = 0..255$ from the list at 128 and then `run_parts.sh merge 2 7 128 2 DIR 256` (62 CPU-h), and compare with the hash below |
| `lift.c`, `lift2.c`, `slot_cnf.py`, `cube_cnf.py` | failed routes (§6), kept |

SHA-256 of the sorted, uncompressed lists:
- $E = 5$: $M = 128$ `6653c376a648c40da74114a42b42d76e0a0590ee9770458191db69812e07eafd`, $M = 256$ `09ce122731bb9e62b0e65f217e523cf7105b0552d6b17060e870147f2a1b0e9c`, $M = 512$ `3acf0ab4a1789f0cb0c0f0197b91c9573ee1cc7334c2af21d06b26775a0fcbbf`;
- $E = 6$: $M = 128$ `d0bea790091de6736d7fe04a7a5ce59380ea4d20a48777dbb0199c6b6eb7a3d6`, $M = 256$ `7746778be0207c2f7a38b86d4c1a26ce2bd1e6936e54ab5ac14cf09d829c5114`, $M = 512$ `c99454e90144f634cb65048cae6ccae2c97aa263bd68807fee07e822aa02affc`, feasible-at-512 subset of 256 `c8ebbe71e810e2f1a884dcb905a1140667c4b63229518c8203f941c3dd51f23c`;
- $E = 7$: $M = 128$ `73286bfba625384da70b287b6ecb6c88183ad0eca10c04d661af0d1deac0b18c`, $M = 256$ `ba015dbdbd4abf693ee806ca48e2ad6a0133efb62b4c8f2e8513931a03a6c8c2`, feasible-at-512 subset of 256 `41d08c9212d8586286b0a49a66374c22abadc32fe72649659dd7c79ef69138ff`, $M = 512$ `547ea99c38f8c675b8e4804e27813deba461c0bc40f0eb20a9d152229fe44990`.

**Code versions.** The $E = 5$ run used `lift3.c` with root symmetry on (`LIFT_SYM`, now off by default; at $E = 6$ it never fires). The later runs used the file as of 13:58 UTC. Since then the file gained two changes. One is a faster but equivalent count of admissible candidates when no free coordinate is left; it gives identical output and identical DFS node counts on samples at $E = 5$ ($128 \to 256$) and $E = 6$ ($256 \to 512$). The other is a sharper `LIFT_BOUND` test, which is off by default and was not used in any run. `ref_lift.c` gained its tight mode (§3.2 item 2) after its $E = 5$ run $128 \to 256$ and before its runs $256 \to 512 \to 1024$; the committed file is the version used for those.

## 8. Sources

- D. H. Silver, Zenodo 10.5281/zenodo.24641893, v1.0.1 (record 24662550), 2026-11-29, unrefereed: the claim $2^8\cdot3^4 \mid \prod v$ (`D17_dvd_of_trees`). Read as data only, via `silver-audit-divisor.md`.
- `notes/lonely-runner/silver-audit-divisor.md`: the survivor notion with (P), (S), and the MILP / SAT survivors used above as comparison.
- No other external result is used. In particular nothing about $\mathrm{LRC}(m)$ for $m \le 16$ enters any statement on this page: neither $\mathrm{LRC}(16)$ (17 runners; Toner, Silver) nor $\mathrm{LRC}(15)$ (16 runners; Allikvere), both claimed and unrefereed.
