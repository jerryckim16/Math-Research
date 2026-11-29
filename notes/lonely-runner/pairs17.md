# Lonely runner: pair certificates for LRC(17), audit and pilot at $N = 437$

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/pairs17.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This note audits Lemmas J, JD, JR and JT of `new-ideas17.md` §5 and pilots the pair-certificate design at the smallest pair, $N = 437 = 19 \cdot 23$, for $k = 17$. The lemmas hold. The pilot fails on cost: the joint level one at $437$ is a search of about $10^{13}$ to $10^{14}$ nodes, not under $10^{11}$, so no full enumeration and no certificate was produced. Every number below carries its label: proved, computed, or heuristic.

Source of the idea: `notes/lonely-runner/new-ideas17.md` §5 (a Draft). Setting and notation: `notes/lonely-runner/midprimes17.md` §1. Code: `computations/lonely-runner/pairs17/`.

## 0. Summary

Fix $k = 17$. A *joint base* at an odd modulus $N$ is a $k$-multiset of folded units of $\mathbb Z_N$ with no witness on $\frac1N\mathbb Z$: every nonzero time $a \in \mathbb Z_N$, including the times with $\gcd(a, N) > 1$, has some class $w$ with $(k+1)\, d_N(a w) < N$. The least number of distinct classes in a joint base is $\tau_{\mathrm{joint}}(N)$.

| # | statement | label |
| --- | --- | --- |
| 1 | Lemma J, Lemma JD, Lemma JR and Lemma JT of `new-ideas17.md` are correct as stated. Lemma J needs $\gcd(L_b, N) = 1$ and gives "some $v_i$ shares a prime factor with $N$", under the same hypotheses as Remark L | proved (audit, §1) |
| 2 | `xcasc.c` and `xcascq.c` run correctly with $p := N$ composite **only if every level is coprime to $N$**; the code does not check this | checked by reading (§1.2) |
| 3 | Lemma JD′: with pair certificates on the edges of a graph $H$ on $S$, the primes of $S$ not dividing $\prod v$ form an independent set of $H$ | proved (§1.3) |
| 4 | `jfast.c` enumerates one representative per orbit of joint bases. It agrees exactly with brute force on 24 pairs $(k, N)$ and with `jcover.c` orbit by orbit on 5 pairs, and reproduces the 380 orbits and 36,000 joint bases at $k = 10$, $N = 221$ in $1.2 \cdot 10^{7}$ nodes against $1.7 \cdot 10^{9}$ | computed (§3) |
| 5 | $\tau_{\mathrm{joint}}(437) \ge 16$ at $k = 17$ | computed: exhaustive search, $1.87 \cdot 10^{10}$ nodes, no cover with 15 classes (§4.1) |
| 6 | The joint level-one search tree of `jfast` at $N = 437$ has $7.6 \cdot 10^{13}$ nodes (Knuth estimate, standard error $1\%$), and $1.6 \cdot 10^{13}$ with the pigeonhole normalisation of §2.3. Without the dual bound it has $2.3 \cdot 10^{14}$ nodes, against $8.9 \cdot 10^{14}$ and $5.9 \cdot 10^{14}$ at the neighbouring primes $433$ and $439$ | heuristic (unbiased estimator, §4.2) |
| 7 | There are about $5 \cdot 10^{6}$ joint orbits at $437$ (order of magnitude). All 1231 sampled joint bases close at level 2 | heuristic (stratified sample, §4.3); computed on the sample |
| 8 | Level one at $437$ costs about $5 \cdot 10^{3}$ to $2 \cdot 10^{4}$ CPU-h with this code. The pair is **too big** for the pilot budget. The design does **not** beat single gates | heuristic (§5) |

**Verdict.** The mathematics of pair certificates is sound, but the cost is not what the cost model of `new-ideas17.md` §5.5 hoped. The joint level one at $N = pq$ behaves like level one at a prime of size $N$, about $3$ times cheaper, and not like level one at $p$ or at $q$. The cheapest of the 1035 pairs already costs about as much as the break-even *average*, and the others are far larger (§5).

## 1. Audit of the lemmas

### 1.1 Lemma J (validity): correct

**Statement audited.** Let $N \ge 3$ be odd. Suppose every joint base $b$ at $N$ closes at some level $L_b$ with $\gcd(L_b, N) = 1$, in the extended cascade of `midprimes17.md` §1 at the moduli $lN$. Then every counterexample $v$ to $\mathrm{LRC}(k)$ has an index $i$ with $\gcd(v_i, N) > 1$. For $N = pq$: $p \mid v_i$ or $q \mid v_i$ for some $i$.

The proof in `new-ideas17.md` is right. The audit went through each place where the prime $p$ of Remark L could have been used, with $v$ a primitive integer tuple and $w = v \bmod LN$.

1. **The three discard rules are statements about integers.** Each of them, when it holds for $w$, makes every integer lift of $w$ lonely, and none mentions the modulus $N$ beyond the grid.
   - (a) A witness $n$ on $\frac1{lN}\mathbb Z$ is the real time $n/(lN)$, and $\lVert n v_i/(lN) \rVert$ depends only on $v_i \bmod lN$. This holds for any modulus.
   - (b) The gcd clause $\gcd(l, w_j : j \ne i) > 1$ gives a prime $r \mid l$ that divides every $v_j$ with $j \ne i$. Only $l$ enters.
   - (c) Lemma S at a divisor $d \mid l$ reads $v \bmod d$. Only $l$ enters.
2. **The assumption used on $\gcd(v_i, N)$** is exactly: *every* $v_i$ is a unit modulo $N$. It is used once, to say that $v \bmod N$ is a $k$-multiset of units, so that it lies in the orbit of an enumerated representative or has a witness on $\frac1N\mathbb Z$. Nothing weaker is proved: the certificate says nothing about a tuple with one speed divisible by $p$, even if no speed is divisible by $q$.
3. **The orbit reduction** multiplies $w$ by a unit $u$ of $\mathbb Z_{LN}$ with $u \equiv 1 \pmod L$ and $u \equiv u_0 \pmod N$. This needs $\gcd(L, N) = 1$ (CRT). Rules (a) to (c) are invariant under units of $\mathbb Z_{LN}$, signs and permutations, so $w$ is extended-proper if and only if its normalised form is.
4. **All nonzero times modulo $N$ must be covered** by a joint base, including the $p + q - 2$ times that are not units. The definition does this, and so do `jcover.c` and `jfast.c`. Dropping the non-unit times would still be sound, since it would only enlarge the list of bases.
5. **"Closes" gives the conclusion.** If the retained set of $b$ is empty at level $L_b$, then every $w \in \mathbb Z_{L_b N}^k$ over $b$ satisfies (a), (b) or (c). These persist to lifts, so $v \bmod LN$ satisfies one of them and $v$ is lonely.

So the contrapositive is: a counterexample has a speed that is not a unit modulo $N$. For squarefree $N = pq$ this is "$p$ or $q$ divides some $v_i$", hence $p \mid \prod v$ or $q \mid \prod v$. The lemma does **not** give $pq \mid \prod v$, and it does not say which of the two primes divides.

**Hypotheses.** They are those of Remark L: rule (c) uses $\mathrm{LRC}(m)$ for $m \le 15$, and rule (b) uses the lower cases in the same way as the single gates. Squarefreeness of $N$ is not used in the proof. The condition "prime factors $> k + 1$" is not used either, but without it there is no joint base to close (§3, the pairs with a prime factor $\le k + 1$ have none).

### 1.2 The cascade code at a composite modulus

`midp17/xcasc.c` and `gate251/xcascq.c` were read line by line for uses of primality.

- The base is folded with $h = (N-1)/2$; the good-time tables are built for every residue modulo $lN$ and every time $1 \le m < lN$. No primality is used.
- The lifts of a level-$l$ tuple are all $c^k$ tuples $w_i + j_i\, lN$, with no unit restriction on $w_i \bmod l$. This is needed and is correct.
- The symmetry used is the unit group of $\mathbb Z_l$ (units of $\mathbb Z_{lN}$ that are $1$ modulo $N$) and permutations inside blocks of equal base classes.
- **Caveat.** The CRT step finds $N^{-1} \bmod l$ by a search and silently uses $0$ if there is none. So the levels must be coprime to $N$. For a prime $p > 255$ this is automatic, because the final level is at most $255$. For composite $N$ the caller must check it. At $N = 437$ the chains $2, 3, \ldots$ are fine.
- The code never checks that the base classes are units modulo $N$ or that the base is a joint base. It reports a level-one witness as `lvl1_witness`. Completeness of the list of bases is the job of the enumerator.

### 1.3 Lemma JD (design): correct, with a generalisation

For each counterexample $v$, let $B(v)$ be the set of primes of $S$ that do not divide $\prod v$. A pair certificate for $\{p, q\}$ says that not both $p, q \in B(v)$. With all pairs certified, $\lvert B(v) \rvert \le 1$. The primes of $S$ and $G$ exceed $k + 1$ and are distinct, so they are coprime to each other and to $\operatorname{lcm}(2..k+1)$, and the bound

$$\ln \prod v \ \ge\ \ln \operatorname{lcm}(2..k+1) + \sum_{g \in G} \ln g + \sum_{p \in S} \ln p - \max_{p \in S} \ln p$$

follows. The exceptional prime may depend on $v$; the bound holds for each $v$ because the largest $\ln p$ is subtracted.

**Lemma JD′ (proved).** Let $H$ be a graph on $S$ whose edges are the certified pairs. Then $B(v)$ is an independent set of $H$, and
$\ln \prod v \ge \ln \operatorname{lcm}(2..k+1) + \sum_{g \in G} \ln g + \sum_{p \in S} \ln p - \max \{ \sum_{p \in I} \ln p : I \text{ independent in } H \}$.

*Proof.* Two adjacent primes in $B(v)$ would contradict their certificate. ∎

So a design does not need all pairs, only a graph with small weighted independence number. With the 46 primes from 19 to 241 and all 1035 pairs, $\sum_{p \in S} \ln p - \ln 241 = 207.97$ (computed).

### 1.4 Lemma JR and Lemma JT: correct

- **JR.** For $a = q a'$ we have $q a' w \bmod pq = q\,(a' w \bmod p)$, so $d_N(q a' w) = q\, d_p(a' w)$ and the covering condition is the one at $p$. Correct. `test_pairs17.py` checks it on the joint bases of four small moduli.
- **JT.** The construction was checked: the reduction modulo $N$ is the joint base $(c_1, \ldots, c_s, 1, \ldots, 1)$; a time $n/(lN)$ with $N \nmid n$ is covered by a cover coordinate $w_i = l x_i$, because $n w_i/(lN) = n x_i/N$ and $n x_i \equiv n l^{-1} c_i \pmod N$ with $n l^{-1} \not\equiv 0$; a time with $N \mid n$ has the cover coordinates at integers; and the gcd clause fails since two coordinates are $\equiv 1 \pmod l$. This needs $1 \le s \le k - 2$. The lemma claims only that the gcd clause fails. Lemma S can still discard such lifts: with $k - s = 2$ free coordinates and $d = l = 18$ the cost is $2 \lceil 36/18 \rceil = 4 < 18$. The sentence "governed by Lemma TF verbatim" was **not re-audited** here.
- No small composite modulus with $\tau_{\mathrm{joint}} \le k - 2$ was found to test Lemma JT numerically: in all twelve composite cases of §3 that have joint bases (the ten in the brute-force list, $(7, 143)$ and $(10, 221)$), $\tau_{\mathrm{joint}} = k$ (computed).

## 2. The joint enumerator `jfast.c`

### 2.1 Search

Classes are the folded units of $\mathbb Z_N$, times are all folded nonzero residues. By the unit action, every orbit of joint bases has a member containing class $1$, so class $1$ is forced.

The search keeps a set $A$ of chosen classes and a set $F$ of forbidden classes. It picks the uncovered time $t$ with the fewest admissible covering classes $c_1, \ldots, c_m$. Ties go to the times with $\gcd(t, N) > 1$, which are the level-one constraints at $p$ and at $q$ (Lemma JR), so both primes are branched on together with the mixed times. Child $j$ adds $c_j$ to $A$ and $c_1, \ldots, c_{j-1}$ to $F$.

- A covering set $C \supseteq A$ with $C \cap F = \emptyset$ goes to exactly one child, the one of its first candidate. So every covering set containing $1$ reaches exactly one leaf $(A, F)$, with $A$ covering.
- At a leaf, every $k$-multiset $M$ with $A \subseteq \operatorname{supp} M \subseteq F^{c}$ is generated once.
- $M$ is printed if and only if it is the lexicographic minimum of $\{ w^{-1} M : w \in M \}$, after folding and sorting. These are the orbit members containing $1$, and all of them are generated, so exactly one line is printed per orbit. No hash table is needed, and the output can be cut into shards.

### 2.2 Pruning bounds (proved sound)

Let $X$ be the set of uncovered times and $r = k - \lvert A \rvert$ the number of slots left. A node is cut if no $r$ admissible classes can cover $X$, shown by one of:

- **type bound**: for some $g \mid N$, more than $r \cdot m_g$ times of $X$ have $\gcd(t, N) = g$, where $m_g$ is the largest number of such times covered by one class;
- **strong bound**: the $r$ largest values of $\lvert \operatorname{cov}(c) \cap X \rvert$ over admissible $c$ sum to less than $\lvert X \rvert$;
- **dual bound**: weights $y_t \ge 0$ on $X$ with $\sum_{t \in \operatorname{cov}(c)} y_t \le 1$ for every admissible $c$, and $\sum_t y_t > r$. Indeed $r$ classes covering $X$ carry total load at most $r$ and at least $\sum_t y_t$. The code uses $y_t = 1/\max_{c \ni t} \lvert \operatorname{cov}(c) \cap X \rvert$, which is feasible because each term of a class's load is at most $1/\lvert \operatorname{cov}(c) \cap X \rvert$.

The tests check that switching the bounds off changes no output.

### 2.3 Lemma P (pigeonhole normalisation; proved)

Let $p \mid N$ be a prime with $k + 1 < p < 2(k + 1)$, and let $C$ be a joint cover with fewer than $p - 1$ elements, counted with multiplicity. Then some orbit member of $C$ contains class $1$ and no other class $\equiv \pm 1 \pmod p$.

*Proof.* A class $w$ covers the time $(N/p)\, a'$ if and only if $(k+1)\, d_p(a' w) < p$, that is $a' w \equiv \pm 1 \pmod p$, since $2(k+1) > p$. So each of the $(p-1)/2$ folded classes modulo $p$ must occur among the reductions of $C$. With fewer than $2 \cdot (p-1)/2$ elements, some folded class modulo $p$ contains exactly one element $w_0$. Then $w_0^{-1} C$ is as claimed. ∎

At $N = 437$ and $k = 17$ this applies with $p = 19$ to every joint base ($17 < 18$) and with $p = 23$. It forbids 21 classes at the root. `jfast` uses it in the $\tau$ search only (`JF_SINGLE=19`); the program checks the hypotheses and refuses otherwise. It is special to primes below $2(k+1) = 36$.

## 3. Validation (computed)

All of the following are in `test_pairs17.py` (40 tests, 52 s) or `validate.sh`.

- **Brute force.** `bf.c` runs over all $k$-multisets of folded units with no symmetry and no pruning, tests coverage from the definition, and canonicalises over all units. `jfast` agrees on the number of orbits, the number of joint bases (the sum of the orbit sizes) and $\tau$ for 24 pairs: primes ($k = 7$: $11, 13, 17, 19$; $k = 8$: $19$; $k = 9$: $23$; $k = 10$: $13, 17$), composites with joint bases ($(k, N) = (3, 35), (4, 77), (4, 91), (4, 143), (5, 77), (5, 91), (5, 143), (5, 187), (5, 221), (6, 143)$) and composites with none ($(4, 35), (6, 77), (6, 91), (7, 55), (8, 91), (9, 65)$). `validate.sh` adds $(7, 143)$, $(8, 55)$, $(8, 77)$, $(9, 55)$, $(9, 77)$, $(10, 77)$, $(10, 91)$.
- **Independent check of every printed base** in Python: units, coverage from the definition, canonical over all units, no repeats.
- **`jcover.c`**: identical sorted orbit lists at $(7, 143)$, $(6, 221)$, $(8, 143)$, $(7, 17)$, $(9, 187)$.
- **$k = 10$, $N = 221$**: 380 orbits, identical to `ideas17/data/jc_10_221.txt`, and 36,000 joint bases, as in `orbit_total.py`. This closes the gap of `new-ideas17.md` §5.3: the level-one list at 221 now rests on two implementations. `jfast` uses $1.2 \cdot 10^{7}$ nodes (4 s); `jcover` used $1.7 \cdot 10^{9}$ (9 min).
- **Shards** partition the output; **Knuth and stratified estimates** agree with exact counts at $(8, 143)$ within 6 standard errors.
- **Negative controls.** A build with `-DBROKEN_FORBID` (forbids a candidate one step too early) disagrees with brute force. The Python checker rejects a non-covering and a non-canonical multiset. `xcasc` flags a base with a level-one witness. `tau_check.py` rejects a missing shard, a shard with a cover, and mixed parameters.
- **Estimator calibration at $p = 251$**, where the truth is known from the closed gate (647,472,221 bases): the stratified estimate of the number of orbits is $(9.1 \pm 3.6) \cdot 10^{8}$, and the Knuth estimate of joint bases containing class $1$ is $(0.8 \text{ to } 1.2) \cdot 10^{10}$ against about $17 \cdot 6.5 \cdot 10^{8} = 1.1 \cdot 10^{10}$.

## 4. Pilot at $N = 437 = 19 \cdot 23$, $k = 17$

There are 198 classes and 218 times: 198 unit times, 9 multiples of 23 (level one at 19) and 11 multiples of 19 (level one at 23). Each class covers exactly 24 times: 22 unit times, one multiple of 23 and one multiple of 19. So a joint base contains every folded class modulo 19 and every folded class modulo 23, which is Lemma JR with $\tau_{17}(19) = 9$ and $\tau_{17}(23) = 11$.

### 4.1 $\tau_{\mathrm{joint}}(437)$

**$\tau_{\mathrm{joint}}(437) \ge 16$ (computed).** `jfast` in mode `tau` searched for a joint cover with at most 15 classes, with class 1 forced and normalised by Lemma P at $p = 19$ (§2.3; valid because $15 < 18$). The search was cut into 8 shards at prefix depth 5 and run two at a time, each shard under 40 minutes.

- Result: **18,747,234,171 nodes, 0 leaves**, in 18,253 CPU-s (5.1 CPU-h). `tau_check.py` confirms that all 8 shards are present with the same parameters and no cover.
- The Knuth estimate made beforehand was $1.85 \cdot 10^{10}$ nodes.
- So $\tau_{\mathrm{joint}}(437) \in \{16, 17\}$. The lower bound from Lemma JR alone was 11. With $\tau_{\mathrm{joint}} \ge k - 1$, Lemma JT does not obstruct the pair.
- This rests on one implementation. Its $\tau$ mode agrees with brute force on the 24 pairs of §3, and Lemma P is tested against the search without it on six small moduli, but there is no second code at 437.

The exact value is not known. The same search at budget 16 is estimated at $6.8 \cdot 10^{12}$ nodes without Lemma P and the dual bound (Knuth, $10^{6}$ samples), which was not run. All 1231 sampled joint bases of §4.3 and the 35 bases of `new-ideas17.md` §5.4 have 17 distinct classes, so $\tau_{\mathrm{joint}}(437) = 17$ is likely (heuristic).

### 4.2 Size of the joint level one (heuristic: unbiased estimates)

Knuth's estimator follows a random root-to-leaf path of the `jfast` tree and is unbiased for the number of nodes. The table gives the estimate and its standard error.

| modulus | bounds | nodes | samples |
| --- | --- | --- | --- |
| $437$ | type, strong | $(2.271 \pm 0.007) \cdot 10^{14}$ | $2 \cdot 10^{6}$ |
| $437$ | type, strong, dual (default) | $(7.64 \pm 0.07) \cdot 10^{13}$ | $2 \cdot 10^{5}$ |
| $437$ | default, stratified at depth 8 | $(7.69 \pm 0.19) \cdot 10^{13}$ | 2500 subtrees |
| $437$ | default with two dual rounds | $3.5 \cdot 10^{13}$ | $3 \cdot 10^{5}$ |
| $437$ | default plus Lemma P at 19 | $(1.56 \pm 0.01) \cdot 10^{13}$ | $10^{6}$ |
| $433$ (prime) | type, strong | $(8.90 \pm 0.04) \cdot 10^{14}$ | $2 \cdot 10^{6}$ |
| $439$ (prime) | type, strong | $(5.86 \pm 0.02) \cdot 10^{14}$ | $2 \cdot 10^{6}$ |
| $251$ (prime) | type, strong | $(2.25 \pm 0.01) \cdot 10^{12}$ | $2 \cdot 10^{6}$ |

- The estimate at $251$ without the dual bound equals the fit of `gates.md` §6.2, $2.9 \cdot 10^{-4} \cdot 251^{6.62} = 2.2 \cdot 10^{12}$, so `jfast` without the dual bound is comparable to the generator behind that fit. The production run at 251 used $1.05 \cdot 10^{11}$ nodes with the orderly generator, $8$ times fewer than `jfast` with the dual bound ($8.4 \cdot 10^{11}$).
- **The pilot threshold is $10^{11}$ nodes. The joint level one at 437 is $150$ to $750$ times larger**, depending on which reductions are counted. The full enumeration was therefore not run.
- The reason is structural. On the 198 unit times a class covers 22 times, a density of $1/9$, exactly as at a prime near 437 (24 of 216). The joint constraints at 19 and 23 only add "all classes modulo 19 and modulo 23 occur", which a random 17-multiset satisfies with probability of the order of a few percent. The search tree does not see this until late. The measured gain over the neighbouring primes is a factor $2.6$ to $3.9$.

### 4.3 Number of joint orbits and behaviour under the cascade (heuristic sample)

The stratified mode draws a random prefix of depth 8 with its Knuth weight and enumerates the whole subtree below it. Weighted counts are unbiased for the totals, with heavy tails.

| run | subtrees | nodes searched | joint bases found | estimate of bases with class 1 |
| --- | --- | --- | --- | --- |
| $437$, no dual bound | 589 | $5.1 \cdot 10^{8}$ | 74 | $(2.8 \pm 0.7) \cdot 10^{7}$ |
| $437$, default | 2500 | $7.6 \cdot 10^{8}$ | 1231 | $(1.06 \pm 0.15) \cdot 10^{8}$ |
| $433$, no dual bound | 449 | $8.1 \cdot 10^{8}$ | 627 | $(4.2 \pm 2.2) \cdot 10^{8}$ |
| $439$, no dual bound | 618 | $8.1 \cdot 10^{8}$ | 227 | $(1.4 \pm 0.4) \cdot 10^{8}$ |

- Each orbit with 17 distinct classes and trivial stabiliser has 17 members containing class 1. So there are **about $5 \cdot 10^{6}$ joint orbits at 437**, with the two runs giving $1.6 \cdot 10^{6}$ and $6 \cdot 10^{6}$. The two runs differ by more than their standard errors, so this is an order of magnitude only.
- The search is about $10^{7}$ nodes per orbit. The cost is the search, not the output.
- **Cascade on the sample.** All 1231 joint bases of the second run were fed to `xcasc 17 437 2,3,3`. **Every one closes at level 2** with no retained tuple, in 0.25 s in total; none has a level-one witness; all have 17 distinct classes (computed, on this sample). The tight base $(1, \ldots, 17)$ closes at level 18 along $3, 2, 3$ (computed, in the tests). This is a weighted sample from random subtrees, not the first branches of the search as in `new-ideas17.md` §5.4, but it is still a sample: it proves nothing about the other orbits.
- So the extended cascade is not the obstacle at 437. No blow-up was seen.

### 4.4 Other moduli (heuristic)

Knuth estimates with the default bounds, $2 \cdot 10^{5}$ samples each (`scaling.sh`, `data/scaling_k17.jsonl`; standard errors are at most 2%).

| pair modulus | nodes | nearest primes | nodes at the primes | gain |
| --- | --- | --- | --- | --- |
| $437 = 19 \cdot 23$ | $7.6 \cdot 10^{13}$ | $433$, $439$ | $3.0 \cdot 10^{14}$, $2.0 \cdot 10^{14}$ | 3 to 4 |
| $551 = 19 \cdot 29$ | $1.1 \cdot 10^{14}$ | $547$, $557$ | $9.4 \cdot 10^{14}$, $5.4 \cdot 10^{14}$ | 5 to 9 |
| $589 = 19 \cdot 31$ | $7.8 \cdot 10^{13}$ | $587$, $593$ | $9.4 \cdot 10^{14}$, $6.5 \cdot 10^{14}$ | 8 to 12 |
| $667 = 23 \cdot 29$ | $4.8 \cdot 10^{14}$ | $661$, $673$ | $1.9 \cdot 10^{15}$, $2.7 \cdot 10^{15}$ | 4 to 6 |
| $703 = 19 \cdot 37$ | $2.1 \cdot 10^{15}$ | $701$, $709$ | $2.1 \cdot 10^{15}$, $3.8 \cdot 10^{15}$ | 1 to 2 |
| $713 = 23 \cdot 31$ | $3.3 \cdot 10^{14}$ | $709$, $719$ | $3.8 \cdot 10^{15}$, $2.5 \cdot 10^{15}$ | 8 to 12 |
| $851 = 23 \cdot 37$ | $8.5 \cdot 10^{15}$ | $853$ | $1.7 \cdot 10^{16}$ | 2 |
| $893 = 19 \cdot 47$ | $6.2 \cdot 10^{15}$ | $907$ | $3.0 \cdot 10^{16}$ | 5 |
| $899 = 29 \cdot 31$ | $8.5 \cdot 10^{14}$ | $907$ | $3.0 \cdot 10^{16}$ | 35 |
| $1147 = 31 \cdot 37$ | $1.2 \cdot 10^{16}$ | $1151$ | $7.3 \cdot 10^{16}$ | 6 |
| $1333 = 31 \cdot 43$ | $3.4 \cdot 10^{16}$ | $1327$ | $1.4 \cdot 10^{17}$ | 4 |

- The primes fit $N_{17}(p) \propto p^{7.2}$ between $251$ ($8.4 \cdot 10^{11}$) and $1327$.
- A pair modulus costs what a prime of the same size costs, divided by a factor between 1 and 35. The factor is largest when both primes are below $2(k+1) = 36$, where every class modulo each prime is forced.
- No pair is below $7 \cdot 10^{13}$ nodes.
- At $k = 10$ the same holds for the number of orbits (computed, exact): $N = 221$ has 380 orbits, and the primes $211$, $223$, $227$ have 1130, 769 and 170.

## 5. Cost per pair against the break-even

**Rate.** `jfast` ran the $\tau$ search of §4.1 at $1.0 \cdot 10^{6}$ nodes per CPU-second (computed: $1.87 \cdot 10^{10}$ nodes in 18,253 CPU-s).

**Cost at 437 (heuristic).** The cascade is free: 1231 bases took 0.25 s, so $5 \cdot 10^{6}$ orbits would take minutes. Level one is everything.

| generator | nodes | CPU-h |
| --- | --- | --- |
| `jfast` as it is | $7.6 \cdot 10^{13}$ | $2.1 \cdot 10^{4}$ |
| with Lemma P in the enumeration (not implemented) | $1.6 \cdot 10^{13}$ | $4.3 \cdot 10^{3}$ |
| and with an orderly generator, if it gains the factor 8 seen at 251 (not tested at composite $N$) | $2 \cdot 10^{12}$ | $5 \cdot 10^{2}$ |

So the real cost of the cheapest pair is **between about $5 \cdot 10^{2}$ and $2 \cdot 10^{4}$ CPU-h**, and $2 \cdot 10^{4}$ CPU-h is the only figure backed by running code. No certificate was produced, so "CPU-h per pair" is an estimate of level one, not a measurement of a finished pair.

**Against the break-even.** `new-ideas17.md` §5.5 needs the 1035 pairs of the primes 19 to 241 to cost under about $2.6 \cdot 10^{4}$ CPU-h **each on average**.

- The cheapest pair, 437, is already at that figure with the present code, and within a factor 50 of it under the most optimistic reading.
- Pair moduli run from $437$ to $57599$, with median $11773$. With cost $\propto N^{6.62}$ (the exponent of the model; the estimates above give $7.2$), the sum over the 1035 pairs is $2.5 \cdot 10^{15}$ times the cost of 437 (computed from the list of pairs). The median pair alone costs about $3 \cdot 10^{9}$ times the pair 437.
- For comparison, the whole single-gate route is about $6 \cdot 10^{7}$ CPU-h.

**So the design does not beat single gates.** Scenario B fails by more than ten orders of magnitude, and scenario C (the 105 pairs of the primes 19 to 79, moduli up to 5767) fails too: its largest pair costs about $(5767/437)^{6.62} \approx 2.6 \cdot 10^{7}$ times the pair 437. The cost model of §5.5 priced a pair at an unknown constant; the pilot shows that the price is that of a single gate at a prime of size $pq$, divided by a factor of at most 35.

**What survives (heuristic lead, not pursued past this checkpoint).** By Lemma JD′ a small clique is enough. For $S = \{19, 23, 29, 31\}$ the six pair moduli $437, 551, 589, 667, 713, 899$ total about $1.9 \cdot 10^{15}$ `jfast` nodes, and the clique is worth $\ln(19 \cdot 23 \cdot 29) = 9.45$ in the target. A single gate near $900$ is worth $6.8$ and costs about $3.0 \cdot 10^{16}$ nodes in the same units. So this clique would buy $1.4$ of the largest gates for about $1/16$ of the price of one, which is a saving of a few percent of the whole route. It needs: the six pairs to close (only a sample at 437 has been tested), a full enumeration of each, and an orderly joint generator to make $10^{14}$ to $10^{15}$ nodes affordable. Adding 37 to the clique is worse than a single gate: the four new pairs $703$, $851$, $1073$, $1147$ cost more than $2 \cdot 10^{16}$ nodes for a gain of $\ln 31 = 3.4$.

## 6. Failed routes (kept)

- **Full joint enumeration at 437 within the pilot budget.** Not possible: $7.6 \cdot 10^{13}$ nodes against a budget of $10^{11}$ (§4.2).
- **Branching on the constraints at $p$ and $q$ first.** This is built into the choice of the branching time, but it does not shrink the tree by much: the constraints at 19 and 23 are satisfied by a few percent of random multisets, and the unit times dominate.
- **Further rounds of the dual bound** (`JF_DUAL=2`, `3`): fewer nodes ($3.5 \cdot 10^{13}$ at two rounds) but $2.5$ to $3$ times slower in total on the budget-13 search (16.5 s, 42 s, 54 s for one, two, three rounds).
- **A pairwise-incompatibility bound** ($r + 1$ uncovered times, no two of them covered by one class). Useless at this density: a class covers 24 of 218 times, and $49^2 > 437$, so almost any two times share a class (argument, not tested).
- **Knuth's estimator for the number of joint bases.** It saw no leaf in $4 \cdot 10^{6}$ paths at 437: solutions are about $10^{-6}$ of the nodes. The stratified estimator of §4.3 was written for this.
- **The exact value of $\tau_{\mathrm{joint}}(437)$.** The budget-16 search is about $10^{12}$ nodes or more; not run.
- **The first stratified runs at 437** were stopped by hand and their printed bases were lost in the output buffer; only their counts are used (recorded in `data/strat_k17.json`).

## 7. Files and reproduction

`computations/lonely-runner/pairs17/`:

- `jfast.c`: the joint enumerator. Modes `enum`, `count`, `tau`, `knuth`, `strat`; shards; bounds `JF_SB`, `JF_DUAL`; Lemma P as `JF_SINGLE`. Build with `gcc -O2 -march=native -o jfast jfast.c -lm`, and with `-DW=16` for $N > 1023$.
- `bf.c`: brute-force reference.
- `validate.sh BINDIR`: `jfast` against `bf` and `jcover` on 19 pairs (about 15 min; output in `data/validate.txt`, 19 OK and 0 FAIL).
- `test_pairs17.py`: the tests of §3 (`python3 -m pytest -q computations/lonely-runner/pairs17/test_pairs17.py`).
- `run_tau.sh`, `tau_check.py`: the sharded $\tau$ search and its completeness check. The run of §4.1 is `JF_SINGLE=19 ./run_tau.sh BINDIR data 17 437 15 8 5 0 7 2`.
- `scaling.sh`: the Knuth table of §4.4.
- `data/tau_17_437_b15.jsonl`: one line per shard of the $\tau$ search. `data/scaling_k17.jsonl`: §4.4. `data/strat_k17.json`: the stratified estimates and the cascade summary. `data/strat_17_437_bases.txt`: the 1231 sampled joint bases.

Commands for §4: `JF_MODE=knuth JF_SAMPLES=2000000 JF_SEED=5 JF_DUAL=0 ./jfast 17 437`; `JF_MODE=strat JF_ALL=1 JF_PDEPTH=8 JF_SAMPLES=2500 JF_SEED=21 ./jfast 17 437 > bases.txt`; `xcasc 17 437 2,3,3 < bases.txt`.
