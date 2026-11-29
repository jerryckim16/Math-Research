# Lonely runner: new structural ideas for LRC(17) (18 runners)

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/new-ideas17.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: ideas that change the *structure* of the 18-runner argument, not its constants. The current route needs closed gate primes $p \ge 251$ with $\sum \ln p > 641.29$ (problem file, "Gate target"), at an estimated $10^{7}$ CPU-h. The bound track (`bound-rank4-exclusion.md`, `bound-rank5.md`), enumeration-free closure through Lemma T families (`midprimes17.md` §4) and general-$n$ bounds are covered by other agents, so they are not repeated here.

Code and tests: `computations/lonely-runner/ideas17/`. Labels follow `README.md`: **proved**, **computed** (exact computation with tested code), **heuristic** (sampling, extrapolation, cost models), **failed**.

Every statement below that uses Lemma S or the gcd clause inherits their hypotheses, $\mathrm{LRC}(m)$ for $m \le 16$ at $k = 17$. These are the same hypotheses as the existing gates. At $k = 10$ they are $\mathrm{LRC}(m)$ for $m \le 9$, which is refereed.

## 0. Summary

| rank | idea | verdict | key evidence | label |
| --- | --- | --- | --- | --- |
| 1 | **Pair certificates**: prove "$p \mid \prod v$ or $q \mid \prod v$" at the composite modulus $N = pq$ for primes that cannot be single gates; with all pairs of a set $S$, every prime of $S$ but one divides $\prod v$ | **promising; the one idea worth a pilot** | Lemma J (validity) and Lemma JT (obstruction) proved. At $k = 10$, the primes 13 and 17 are provably not J-empty gates (Lemma T) and do not close under the extended cascade to level 24, yet the pair $N = 221$ closes: 380 joint orbits, 379 close at level 2 and the tight orbit at level 11. At $k = 10$, $\tau_{\mathrm{joint}}(221) = 10 = k$, against $\tau = 6, 8$ for the single primes. At $k = 17$, $N = 437 = 19 \cdot 23$: the tight orbit closes at level 18, and all 35 joint orbits of a partial sample close (34 at level 2) | proved (lemmas); computed ($k = 10$; the $k = 17$ tight orbit); heuristic ($k = 17$ sample, cost) |
| 2 | Higher-order gates: show $p^2 \mid \prod v$ ("silent runner") | **failed** | a compactness obstruction (no finite certificate without a size bound) and a tight *half-shifted* configuration: 12 runners at $1/18$, valid at every prime, so the order-2 level-2 universe has $\tau_2 \le 12$ against $\tau_{17}(251) = 15$ | proved (obstruction); computed (the configuration, exact) |
| 3 | Valuation payoff: turn a non-closing gate into "$p \mid \prod v$, or many speeds divisible by $L$" | **weak** | zero-rich survivors at $p = 113$ (11 zeros at levels 18 and 36), but at $p = 31$ retained tuples at level 3 have as few as 1 zero coordinate | computed (samples) |
| 4 | Bootstrapping closed gates into the relation-rank bound | **killed** | divisibility imposes congruences that do not restrict the relation space or the shape | argument (§2.1) |
| 5 | Max-speed bound plus bin packing | **killed** | $v_{\max} \le A_{17} = e^{43.97}$ (proved here), but $17 \cdot 43.97 = 747 > 657$, so the bins never bind | proved bound; killed by arithmetic |
| 6 | Reuse LRC(16) lonely times | **killed** | grid information is already in the cascade; off-grid information is Lemma S and the gcd clause | argument |
| 7 | Mod-$p$ relation filter on level one (rank $\le 5$ spaces) | **killed** at $p \approx 250$ | $17!\,p^{-r} \gg 1$ for $r \le 5$: a random base satisfies some permutation of the relations | heuristic count |
| 8 | Literature after 25 Nov 2026 | nothing new | no 18-runner claim found; shifted-LRC work (Blanco–Criado–Santos, Poliakova) explains idea 2's failure | search |

**Bottom line.** The only idea here that could change the cost by a large factor is idea 1. If pair certificates existed for every pair of primes $19 \le p \le 250$, the gate target would fall from $641.29$ to $433.33$. The largest gate would then fall from about 911 to 683, and the level-one cost model drops by a factor of about $8$ (§5.5, heuristic). Whether pair certificates are cheap at $k = 17$ is **not yet known**; §5.6 lists what a pilot must measure.

## 1. Setting

Fix $k = 17$, write $v = (v_1, \ldots, v_{17})$ for a primitive counterexample to $\mathrm{LRC}(17)$, and let $\lVert x \rVert$ be the distance to the nearest integer. A tuple $w$ at modulus $M$ has a *witness* on $\frac1M\mathbb Z$ if some $a$ has $18\, d_M(a w_i) \ge M$ for all $i$. Extended properness (witness, gcd clause, Lemma S at divisors of the level) and the cascade are as in `midprimes17.md` §1. The cascade code `midp17/xcasc.c` is used unchanged.

**The max-speed bound (proved).** Lemma 3.2 of Approach 11 gives $\mathrm{covol}_E(\Lambda)^2 = 1/(\prod_i q_i \cdot \sum_i v_i^2/q_i) \ge K_n$, with $q_i = 1 + 2u_i - u_i^2 \in [1, 2]$ and $u = v/\max v$. The largest coordinate has $q = 2$, and every $q_i \ge 1$, so $\prod_i q_i \cdot \sum_i v_i^2/q_i \ge 2 \cdot v_{\max}^2/2$. Hence $v_{\max} \le K_n^{-1/2} = A_n$. At $n = 17$ this is $\ln v_{\max} < 43.965010$, with the same hypotheses as the flag bound. It is used in §3.2.

## 2. Ideas killed quickly

### 2.1 Bootstrapping closed gates into the bound (idea 4)

*The hope.* Many large primes must divide the speeds. Perhaps this could feed back into the relation-rank or flag bound.

*Why it fails.* The product bound depends on $v$ only through the lattice $\Lambda = P\mathbb Z^{17}$, the odd relation space $O$ and the shape $u$. A gate conclusion "$p \mid v_i$ for some $i$" is a congruence condition. For any rational relation space $T$ and any finite set of conditions $p \mid v_{i(p)}$, the integer points of $T^\perp$ that satisfy them form a sublattice of finite index. That sublattice spans $T^\perp$ and contains vectors with relation space exactly $T$ and shape arbitrarily close to any shape in the cone. So divisibility constrains neither the relation structure nor the shape. A geometric bound that is uniform in $(T, u)$ therefore cannot improve from gates alone.

Relations do propagate divisibility, but only when a prime divides two of the speeds in a relation $v_k = v_i + v_j$. A prime that divides a single speed, which is the generic case, propagates nothing. *(Argument; not a theorem about every conceivable bound.)*

A related "concentration" bootstrap uses $v_{\max} < 17\, v_{\mathrm{second}}$ (from $\mathrm{LRC}(16)$). It gains only when the gate primes cluster in one speed, and an adversary spreads them. Killed.

### 2.2 Max speed and bin packing (idea 5)

By §1, each speed has $\ln v_i < 43.97$, so the gate primes must be packed into 17 bins of log-capacity 43.97. The total capacity is $17 \cdot 43.97 = 747$, which exceeds the product bound $641.29 + 16.32 = 657.6$. Each prime is under 7 nats, far smaller than a bin, so packing loses at most a few nats in total. The bins never bind. Killed. The bound is still useful in §3.2.

### 2.3 Reusing LRC(16) lonely times (idea 4 of the task)

For each $i$, the 16 speeds $v_{-i}$ have times with all $\lVert t v_j \rVert \ge 1/17$, and $v_i$ must be close at each of them. Restricted to grid times $\frac1{Lp}\mathbb Z$, this is a statement about $v \bmod Lp$, which the 17-runner cascade already decides exactly. Off the grid, the usable consequences are the shift lemmas (Lemma S, the gcd clause) and the Giri–Kravitz interval argument of the flag bound, all of which are already used. Toner's 16-runner gate certificates assert loneliness at threshold $1/17$ for 16-tuples, so the same remark applies. Killed.

### 2.4 Relation-restricted level one (idea 7)

At ranks 4–5 the odd relation space is one of finitely many classified types, so $v \bmod p$ must satisfy $r$ independent ternary relations (up to signed permutation). The expected number of coordinate placements that a random base satisfies is about $C(17, a)\, a!\, p^{-r}$, where $a$ is the support. That is about $8.8 \cdot 10^{9} \cdot p^{-r}$ for $a = 9$, and up to $17!\, p^{-r} = 3.6 \cdot 10^{14} p^{-r}$ for larger supports. At $p \approx 250$ this exceeds 1 for $r = 4$ and for large supports at $r = 5$, so the filter is close to vacuous where it matters. It also helps only ranks 4–5, which are not the whole target. Killed (heuristic count). This agrees with the literature survey, idea 9.

### 2.5 Literature after 25 Nov 2026 (idea 8)

Web searches on 28 Nov 2026 ("eighteen lonely runners", shifted-LRC 2026) found nothing beyond `literature.md`. No 18-runner claim was located. The shifted-LRC counterexamples (Blanco–Criado–Santos, arXiv:2603.24784; Poliakova, arXiv:2609.23952) are relevant to §3: they predict the failure found there.

## 3. Higher-order gates, "silent runners" (idea 2): failed

### 3.1 The idea

A closed gate gives $p \mid v_i$ for some $i$. If one could also show that $p$ divides a *second* speed (an **order-2 gate**), the same prime would contribute $2\ln p$. Gate cost grows like $p^{6.6}$, so reusing small primes several times would be far cheaper than adding large ones.

**Statement.** For $j \ge 1$, an *order-$j$ certificate* at $p$ proves that every integer tuple with fewer than $j$ coordinates divisible by $p$ is lonely. Then every counterexample has $p^{j} \mid \prod v$.

Take the case of exactly one coordinate $v_1 = p m$ with $p \nmid m$, and fix a level $l$ coprime to $p$. Runner 1 sits at $0$ at every time $a/p$, so it is "silent" at level one: level one imposes nothing on the other 16 speeds. At level $l$ it sits at $m a / l \pmod 1$. For $l = 2$ and $m$ odd, it is at $1/2$, hence far, at every odd $a$, and the other 16 runners must cover all odd times $a/(2p)$.

### 3.2 Obstruction 1: the silent-runner tower (proved)

**Lemma ST.** Let $j \ge 2$. No finite certificate made of residue-class cases $m \equiv c \pmod L$ at levels $L$ coprime to $p$, each closed by extended properness at level $L$, can cover every $m$ without an upper bound on $m$.

*Proof.* In the class $m \equiv 0 \pmod L$, the silent runner $p m$ is at $0$ at every time of $\frac1{Lp}\mathbb Z$. So no level-$L$ tuple in that class has a witness, whatever the other coordinates are. A finite certificate uses finitely many levels $L_1, \ldots, L_r$. Take $m$ divisible by $\operatorname{lcm}(L_1, \ldots, L_r)$ and the other coordinates generic, so that the gcd clause and Lemma S fail. Then every case covering this $m$ fails. ∎

With the size bound of §1 the tower is finite but too tall. Since $v_1 < e^{43.97}$ and $p \ge 251$, we get $m < e^{38.44}$. The product of the primes up to 43 is $e^{37.11}$ and up to 47 is $e^{40.96}$, so some prime $\ell \le 47$ does not divide $m$ (**proved**). But the case $\ell(m) = \ell$ needs the 16 other runners enumerated at modulus $\ell p$ from scratch, because they carry no level-one constraint. At $\ell = 5$ this is already a level-one problem at modulus $1255$ with 16 runners. By the cost fit of `gates.md` §6.2 that is $10^{2}$–$10^{3}$ CPU-h per case per prime, and it grows like $\ell^{6.6}$ (heuristic).

Handling only $\ell(m) \in \{2, 3\}$ leaves the residual "the unique $p$-speed is divisible by $6$". Its payoff in $\nu_2$ and $\nu_3$ of $\prod v$ is shared by all gate primes. The worst case is about $24$ nats in total, only if *every* gate also carries an order-2 certificate, which doubles the cost. Not worth it.

### 3.3 Obstruction 2: tight half-shifted configurations (computed)

The order-2 level-2 problem, with silent runner $p$ and $m$ odd, is a **shifted** lonely-runner problem with shifts in $\{0, \tfrac12\}$. A type $w \equiv s$ near $0 \pmod{2p}$ is an unshifted runner of speed $s$. A type $w \equiv p - s$ sits at $\tfrac12 - s t$ at the odd time $t = a/(2p)$, so it is a half-shifted runner of speed $s$. Shifted LRC is false (Blanco–Criado–Santos), and here is the quantitative form for 18 runners.

**Computed (exact rationals, `halfshift.py`).** The 12 runners with unshifted speeds $\{1, 3, 5, 7\}$ and half-shifted speeds $\{1, 2, \ldots, 8\}$ cover every $t \in \mathbb R/\mathbb Z$ at threshold $1/18$ except the points $t = j/18$ with $3 \nmid j$, where the minimum distance is exactly $1/18$. The close sets are open intervals, so their endpoints are the only candidate gaps, and all of them are checked. The configuration is *tight*, as $(1, \ldots, 17)$ is for the unshifted problem, but with **12 runners instead of 17**.

No point $j/18$ with $3 \nmid j$ is an odd point of $\frac1{2p}\mathbb Z$: that would need $9a = pj$ with $a$ odd and $a < 2p$, so $a = p$ and $j = 9$. So the configuration is a cover of the order-2 universe at every prime $p > 16$. `tau2.c` finds it at $p = 263, 401, 1021$, and a test re-checks all odd times at $p = 251, 263, 401, 1021$.

At $p = 251$ the search first found another 12-cover: unshifted $\{1, 3, 5, 7, 12\}$ with half-shifted $\{1, 2, 3, 4, 5, 7, 8\}$. That one has a genuine gap $(19/216, 4/45)$ of length $0.0009$. It covers only at primes whose odd grid misses the gap: 251 and 263, but not 401 or 1021. At $k = 7$ the analogue is $\{1, 3\}$ unshifted with $\{1, 2, 3\}$ half-shifted: 5 runners, tight at $1/8$.

**Consequence.** At $p = 251$ the order-2 covering number is $\tau_2 \le 12$, against $\tau_{17}(251) = 15$. So order-2 families keep $16 - 12 = 4$ free coordinates, where first order keeps $17 - 15 = 2$. These are continuous families, present at every prime. The level-2 set therefore grows by roughly two powers of $p$ over first-order level one (heuristic), on top of the tower.

**Small-$k$ data** (`ccount.c`, exact multiset counts; mode $j$ is order $j$ at level 2 with $j - 1$ odd silent runners and $k - j + 1$ free runners). At good first-order primes ($\tau_k$ close to $k$), order 2 is at best comparable to order 1 and up to $465\times$ dearer:

| $k$ | $p$ | $\tau_k(p)$ | order 1 | order 2 ($\tau_2$) | order 3 | order 4 |
| --- | --- | --- | --- | --- | --- | --- |
| 7 | 97 | 7 | 18,768 | 16,032 (5) | 96 | 0 |
| 8 | 71 | 8 | 13,125 | 110,425 (6) | 665 | 0 |
| 9 | 59 | 8 | 24,099 | 1,197,526 (6) | 11,919 | 58 |
| 10 | 43 | 9 | 7,770 | 3,616,368 (7) | 106,680 | 924 |

$\tau_2 = \tau_k - 2$ at every prime in the table, so order 2 has one more free coordinate than order 1 (it has one runner fewer and a covering number 2 lower). This is the half-shift effect of the configurations above, and it is why the order-2/order-1 ratio grows with $k$. Full tables: `ideas17/data/survey_k*.txt`. **Verdict: failed.** Both obstructions are structural, not constant-factor.

## 4. Valuation payoff (idea 3): weak

*The idea.* At a prime $p$ where the first-order cascade cannot close (Lemma T families survive), suppose every retained tuple at a level $L$ had at least $z$ coordinates $\equiv 0 \pmod L$. Then every counterexample would satisfy "$p \mid \prod v$, or at least $z$ speeds are divisible by $L$". Survivors could then be parked instead of lifted, and the second branch would pay off in $\nu_2, \nu_3$ of $\prod v$. For example, $z = 11$ at $L = 36$ gives $\nu_2 \ge 22$ and $\nu_3 \ge 22$, which is $34.4$ nats beyond $\operatorname{lcm}(2..18)$. That payoff is a single shared event, so it is capped once over all primes using it.

*Test* (repo code `xcasc`, retained tuples dumped):

- $p = 113$ ($\tau_{17} = 11$), the stored non-closing sample base $(3, 4, 10, 10, 11, 12, 17, 19, 22, 23, 27, 28, 29, 39, 40, 52, 55)$: all 200 retained orbits at level 18 and all 4 at level 36 have exactly 11 zero coordinates. These are Lemma T families with $f = 6$. Zero-rich: **yes**.
- $p = 31$, base $(1, 1, 1, 2, \ldots, 15)$: 589,101 retained orbits at level 3, with zero-set sizes from 1 to 14 (mode 4). Zero-rich: **no**. The level-9 run was stopped at the 10-minute cap.

*Verdict.* The payoff works only where survivors are Lemma T families (the $\tau \le 11$ mid primes). It fails at the smallest primes, which carry most of the small-prime $\sum \ln p$. Its total is capped at about $27$–$35$ nats, and it needs full cascades at the primes that use it. Kept as a minor option. It also overlaps the Lemma T work of `midprimes17.md` §4.

## 5. Pair certificates (idea 1): the promising route

> **Pilot result (added later; see `pairs17.md`).** Lemmas J, JD, JR and JT pass an audit, and $\tau_{\mathrm{joint}}(437) \ge 16$ is now computed. But the joint level one at $N = 437$ is a search of about $7.6 \cdot 10^{13}$ nodes, close to that of a prime of the same size, so the cost model of §5.5 does not hold and scenarios B and C fail. Only a small clique such as $\{19, 23, 29, 31\}$ remains as a lead.

### 5.1 Statements (proved)

Let $N$ be squarefree with every prime factor greater than $k + 1$. A **joint base** at $N$ is a sorted $k$-multiset of folded units of $\mathbb Z_N$ with no witness on $\frac1N\mathbb Z$. Here *every* nonzero time $a \in \mathbb Z_N$ must be covered, including those with $\gcd(a, N) > 1$. Its cascade is the extended cascade of `midprimes17.md` §1 at the moduli $LN$, with $\gcd(L, N) = 1$.

**Lemma J (validity).** If every joint base at $N$ closes at some level $L_b$ coprime to $N$, then every counterexample to $\mathrm{LRC}(k)$ has a speed divisible by some prime factor of $N$.

*Proof.* Suppose $\gcd(v_i, N) = 1$ for all $i$. Put $L = \operatorname{lcm}_b L_b$, which is coprime to $N$. Reduce $v$ modulo $LN$.

1. Multiplying by a unit of $\mathbb Z_{LN}$ preserves witnesses, the gcd clause and Lemma S, because $\gcd(u w_i, d) = \gcd(w_i, d)$. So does permuting coordinates or changing signs.
2. By CRT and a unit that is $1$ modulo $L$, $v \bmod N$ may be taken to be an orbit representative. Either it has a witness on $\frac1N\mathbb Z \subset \frac1{LN}\mathbb Z$, and $v$ is lonely, or it is a joint base $b$.
3. In the second case, the projection of $v \bmod LN$ to level $L_b$ is extended-proper, since the retained set there is empty. Each discard rule persists to lifts and gives loneliness of every integer lift: Lemma S and the gcd clause by their statements, a witness because it is a real time.

So $v$ is lonely, a contradiction. ∎

This is Remark L with $p$ replaced by $N$; no step used primality. `xcasc.c` uses $p$ only as a modulus coprime to the level, so it runs unchanged with $p := N$.

**Lemma JD (design).** Let $S$ be a finite set of primes $> k + 1$. Suppose Lemma J holds at $N = pq$ for every pair $\{p, q\} \subseteq S$. Then every counterexample is divisible by all primes of $S$ except at most one. Hence, together with closed single gates $G$ disjoint from $S$,

$$\ln \prod v \ \ge\ \ln \operatorname{lcm}(2..k+1) + \sum_{g \in G} \ln g + \sum_{p \in S} \ln p - \max_{p \in S} \ln p .$$

*Proof.* Two primes of $S$ that both fail to divide $\prod v$ would contradict their pair certificate. ∎

**Lemma JR (reductions).** Every joint base $b$ at $N = pq$ reduces mod $p$ to a level-one base at $p$, and likewise mod $q$. Hence $\tau_{\mathrm{joint}}(N) \ge \max(\tau_k(p), \tau_k(q))$.

*Proof.* At the time $a = q a'$ we have $d_N(q a' w) = q\, d_p(a' w)$, so $(k+1)\, d_N(a w) < N$ if and only if $(k+1)\, d_p(a' w) < p$. Covering these times is exactly level one at $p$. ∎

**Lemma JT (obstruction).** If $\tau_{\mathrm{joint}}(N) \le k - 2$, then at every level $l$ coprime to $N$ some lift is improper and fails the gcd clause. So $N$ is not a J-empty pair. With Lemma S added, the surviving families are governed by Lemma TF verbatim: they die exactly when their free residues admit no Lemma TN pattern.

*Proof.* This is Lemma T of `gates.md` with $p$ replaced by $N$. Take a joint cover $c_1, \ldots, c_s$ with $s \le k - 2$. At level $l$, put the cover coordinates $\equiv c_i \pmod N$ and $\equiv 0 \pmod l$, and the other $k - s \ge 2$ coordinates $\equiv 1 \pmod N$ and $\equiv 1 \pmod l$.

- A time $n/(lN)$ with $N \nmid n$ is covered by the cover coordinates, since the joint cover covers *every* nonzero residue $n l^{-1} \bmod N$.
- A time with $N \mid n$ lies in $\frac1l\mathbb Z$, where the cover coordinates are integers.
- The gcd clause fails, because two coordinates are $\equiv 1 \pmod l$.

Lemma TF's proof uses only these facts and the residues of the free coordinates modulo $l$, so it applies unchanged. ∎

So, exactly as for single primes, $\tau_{\mathrm{joint}} \ge k - 1$ is necessary for a J-empty pair. With Lemma S, smaller $\tau_{\mathrm{joint}}$ can still work, and at $k = 17$ families with at most 5 free coordinates die by level 18 (Lemma TF). The point is that Lemma T's single-prime obstruction **does not transfer**. That obstruction puts the cover coordinates $\equiv 0$ modulo the level, and at a joint modulus this would mean $\equiv 0 \pmod q$, which is excluded. Joint covers must cover the mixed times as well, which raises $\tau$.

### 5.2 The test at $k = 10$ (computed)

At $k = 10$ the threshold is $1/11$ and $\mathrm{LRC}(m)$ for $m \le 9$ is known. The pair is $\{13, 17\}$:

- $\tau_{10}(13) = 6$ and $\tau_{10}(17) = 8$, both $\le k - 2 = 8$. **By Lemma T, neither prime can be a J-empty gate** at any level coprime to it (proved).
- Lemma S could still kill the Lemma T families (Lemma TF). But the extended cascade $2, 3, 2, 2$, which includes Lemma S, leaves **every** one of the 22 (resp. 5) level-one orbits open at level 24, with up to about $2.5 \cdot 10^{4}$ retained orbits per base (computed). So neither prime is a usable single gate with these levels.
- **Joint modulus $N = 221$.** `jcover.c` finds **380** joint orbits, about 9 min of a slow DFS. Every one has 10 distinct classes, so $\tau_{\mathrm{joint}}(221) = 10 = k$.
- `xcasc 10 221` closes **379 orbits at level 2**, in 2 s in total. The last one is the tight orbit $(1, \ldots, 10)$, which closes at **level 11**, in 11 s. This is the behaviour Lemma T1 proves for prime moduli: the tight orbit needs $k + 1 \mid L$.

**So every counterexample to $\mathrm{LRC}(10)$ has a speed divisible by 13 or by 17.** This is computed, with level-one completeness from `jcover.c`. That code is cross-checked against an independent Python enumeration at $k = 7$ ($N = 11, 13, 17, 143$). The multiset total at $N = 221$ is recorded by `orbit_total.py`, but its independent re-count is still open (§5.3). The certificate is not needed for $\mathrm{LRC}(10)$, which is known; it is a test of the mechanism. The mechanism behaves as hoped: two primes that fail as single gates become a cheap J-empty-type pair.

At $k = 7$ the pattern is the same: $N = 143 = 11 \cdot 13$ has 3 joint orbits and $\tau_{\mathrm{joint}} = 7 = k$, while the prime 139 has 3,588 covering multisets against 180 at 143.

### 5.3 Completeness check for the $k = 10$ data

`orbit_total.py` re-checks three things: each of the 380 representatives has no witness on $\frac1{221}\mathbb Z$, no two share an orbit, and their orbits contain **36,000** covering multisets (computed). The intended independent count, `ccount.c` mode 0 (an include/exclude DFS with no symmetry, a different algorithm), **did not finish within 25 minutes**, so that cross-check is still open.

Completeness at $N = 221$ therefore rests on `jcover.c` alone. That code agrees exactly with the independent Python enumerator `joint.py` at $k = 7$ for $N = 11, 13, 17, 143$, and its symmetry reduction (forcing class 1) is proved in its header. The lack of a second implementation at $N = 221$ is the main gap in the $k = 10$ claim.

### 5.4 First data at $k = 17$ (heuristic so far)

- $N = 437 = 19 \cdot 23$. By Lemma JR, $\tau_{\mathrm{joint}} \ge 11$. The tight orbit gives $\tau_{\mathrm{joint}} \le 17$, because $(1, \ldots, 17)$ consists of units mod 437 and is tight. A 15-minute DFS (`tau2.c` mode 0) found **no joint cover with 15 or fewer classes**. This is not exhaustive, so $\tau_{\mathrm{joint}}(437) \ge 16$ is only suggested. If it holds, Lemma JT does not obstruct the pair, and by Lemma TF the families with $f \le 1$ free coordinates die at level 3.
- **The tight orbit closes.** $(1, \ldots, 17)$ is always a joint base. At $N = 437$ it closes at level 18 along $3, 2, 3$ (retained 1, 1, 0; 0.08 s; computed). This is the joint analogue of Theorem K.
- **A partial sample closes.** The full joint enumeration at 437 did **not** finish in 25 minutes: `jcover.c` is a slow proof of concept that rescans every time at every node. Capped at $3 \cdot 10^{8}$ DFS nodes (2.5 min), it output 35 joint orbits, all with 17 distinct classes. Under `xcasc 17 437 2,3,3,2`, **34 close at level 2 and the tight orbit at level 18**, with at most 1 retained orbit at any step and 0.08 s in total. This is the first branches of the DFS, not a uniform sample, so it is **heuristic**. The data is in `data/jc_17_437_partial.txt`.

### 5.5 What it would buy (heuristic cost model)

`cost_pairs.py` uses the level-one fit of `gates.md` §6.2, $N_{17}(p) \approx 2.9 \cdot 10^{-4} p^{6.62}$ nodes at $1.8 \cdot 10^{6}$ nodes/s. It counts level one only, and it overestimates the measured cost at 251 by $5\times$, so only the ratios are meaningful.

| scenario | target | gates $\ge 251$ | level-one model |
| --- | --- | --- | --- |
| A: current route | $641.29$ | 103, up to 911 | $3.1 \cdot 10^{7}$ CPU-h |
| C: all 105 pairs of the 15 primes 19–79 | $588.56$ | 95, up to 857 | $2.0 \cdot 10^{7}$ ($-37\%$) |
| B: all 1035 pairs of the 46 primes 19–250 | $433.33$ | 71, up to 683 | $4.0 \cdot 10^{6}$ ($\div 7.8$) |

Break-even: scenario B pays if the 1035 pair certificates cost under about $2.6 \cdot 10^{4}$ CPU-h each. Scenario C pays at under about $1.1 \cdot 10^{5}$ each, in model units. The primes $83$–$250$ with $\tau_{17} \ge 12$ may instead become single near-gcd gates (`midprimes17.md`, heuristic), and any prime closed as a single gate can be dropped from $S$. The design only needs the primes that *fail* as single gates to be paired.

Mixed designs are possible too: pair a hard prime with any other prime that is not a gate, at any size.

### 5.6 What is needed to turn this into a real saving

1. **A fast joint enumerator.** `jcover.c` is a correctness reference; it took 9 min and $1.7 \cdot 10^{9}$ nodes at $k = 10$, $N = 221$. A production version should branch first on the times $q a'$ and $p a''$, which are exactly the level-one constraints at $p$ and $q$ (Lemma JR). It should then fill the mixed times, with incremental candidate counts and the orderly rule of Toner's Lemma B.1.
2. **Pilot measurements at $k = 17$** for three pairs, $437 = 19 \cdot 23$, $551 = 19 \cdot 29$ and $3337 = 47 \cdot 71$. At 437 the tight orbit and a 35-orbit partial sample already close (§5.4). The pilot should:
   - prove $\tau_{\mathrm{joint}}$, or at least $\ge 16$, by exhausting the 15-class search;
   - count the joint orbits;
   - run `xcasc` with $p := N$ on all of them.

   The decision number is CPU-h per pair against the break-even figures of §5.5.
3. **Watch for blow-up.** The single small primes 19–31 blow up under the cascade from non-Lemma-T families (`k17-structure.md`). The pair test at $k = 10$ did not blow up (maximum retained 1), but that is one data point.
4. **Review.** Lemma J and Lemma JT should be checked by the coordinator. They are short, but they are load-bearing for any use of the design.

The idea does not touch the analytic side: it consumes the same target, given $\mathrm{LRC}(15)$ and $\mathrm{LRC}(16)$, as the single gates.

## 6. Failed routes kept

- **Order-2 gates** (§3): silent-runner tower (Lemma ST) and the tight half-shifted 12-runner configuration. Do not retry without a way to bound the smoothness of $v_i/p$ far below $e^{38}$, and a cheap answer to the shifted families.
- **Valuation payoff at the smallest primes** (§4): survivors at $p = 31$ are not zero-rich.
- **Bootstrapping through relations, bin packing, LRC(16) reuse, relation-restricted level one** (§2).

## 7. Files and reproduction

`computations/lonely-runner/ideas17/`:

- `ccount.c`: exact counts of covering multisets: first-order level one (mode 1), order-$j$ level 2 with silent runners (mode $j \ge 2$), and joint level one at a composite modulus (mode 0). Checked against brute force.
- `tau2.c`: least cover (modes 0, 1, 2), optionally restricted to small speeds; prints each improvement.
- `halfshift.py`: exact rational check of shifted covers.
- `jcover.c`: joint level-one orbit representatives at a composite modulus (class 1 forced; canonical form over the $k$ units $w_i^{-1}$). Output is in the input format of `midp17/xcasc.c`.
- `joint.py`: Python reference enumerator and cascade driver (uses `smallp/xcascade.py` and `liftfree.c`).
- `orbit_total.py`: completeness cross-check (§5.3).
- `cost_pairs.py`: the cost scenarios of §5.5.
- `data/`: the 380 joint orbits at $k = 10$, $N = 221$; the `xcasc` traces for the pair and for the single primes 13, 17; the small-$k$ surveys.
- `test_ideas17.py`: brute-force agreement of `ccount` (8 cases), `jcover` against Python (4 moduli), the half-shift configurations (exact, plus all odd times at four primes), the $k = 10$ pair closing from data, the single-prime negative control, and the $k = 17$ tight orbit and partial sample at $N = 437$.

Run `python3 -m pytest test_ideas17.py`.
