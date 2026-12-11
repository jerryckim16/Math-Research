# Lonely runner: a cheaper gate pipeline for the prime-gate sieve (`closefam`, `engine17b`)

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/engine17b.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: the cost of closing one gate prime $p$ for $\mathrm{LRC}(17)$ (18 runners) with the pipeline of `gate359.md`: `engine17` (one minimal cover per unit orbit) $\to$ `expand` $\to$ `xcascq` ($\times2$) $\to$ `xcascq` ($3,3,2,2$). The task was to cut the cost per gate by a factor of 3 or more, soundly, without touching `engine17.c`. This note states and proves two changes, records their validation and speed, and lists what was tried and did not work. Code: `computations/lonely-runner/engine17b/`.

Labels follow `README.md`: *proved*, *computed*, *heuristic*, *failed*.

**Sources.** No external code or paper was used for this note. The cascade (discard rules (a), (b), (c)) is that of `midprimes17.md` §2 as implemented in `gate251/xcascq.c`; the search of the generator and its Lemmas 1, 2, 4 and Theorem 5 are those of `engine17.md`. `engine17.c`, `expand.c`, `xcascq.c`, `cascade_verify.c` are unchanged.

## 0. Summary

- **Where the time goes (computed, §1).** At $p=251$ the generator is about 2% of a shard; the level-2 step is about 35% and the level-3 step about 63%. At $p=359$ and above the generator is nearly everything.
- **Proved (§2).** For $L\in\{2,3\}$ and $k\ge5$, a lift of a level-one base to level $L$ is retained by the extended cascade iff it solves a small constraint problem: $k$ variables in $\mathbb Z_L$, one clause per time $t\in\mathbb Z_p$, and a lower bound on the number of non-zero variables (Lemma A). So "the base closes at level $L$" is the unsatisfiability of that problem, and a backtracking search decides it exactly (Lemma B). For $k\ge17$ the same holds at level 9 along the chain $3,3$, with variables in $\mathbb Z_9$ and $3p$ clauses (Lemma A9).
- **Proved (§3).** For a cover $C$ with $r=k-\lvert C\rvert$ free slots, the set of bases $C+\text{extras}$ that are open at level 2 can be listed without visiting the others (Lemma C). The bases closing at level 2 are counted, not materialised. (The program uses this for $r\le2$ and tests each base on its own for $r\ge3$.)
- **New program `closefam.c` (§2–3).** It replaces `expand | xcascq x2` and the level-3 and level-9 steps. Bases still open after level 9 go to the unchanged `xcascq 3,3,2,2`. The 1% independent re-check with `cascade_verify.c` is kept at the same rate, on the same sampled bases.
- **New generator `engine17b.c` (§4).** The same search as `engine17.c` with another choice of weights (each child starts from its previous sibling's final weights). Any weights are valid by `engine17.md`, Lemma 2, so nothing new has to be proved; each shard prints the same set of covers as `engine17.c` (tested).
- **Validation (computed, §5).** `closefam` equals a brute force written from the definition at five small $(k,p)$ (levels 2 and 3); it equals `expand | xcascq` in full at seven small gates, on real $(17,251)$ covers with 15 and 16 classes, and on a sample shard of $(17,251)$; its level 9 agrees with the stored `xcasc` results on $22{,}481$ sampled bases at 46 primes; two deliberately wrong builds are detected. On real gates, shard by shard, the old and the new pipeline give identical records (covers, bases, closing-level histogram): $p=251$ (8 shards, $9.3\cdot10^6$ bases), $p=359$ (8 shards), $p=173$ (4 small shards, $180{,}438$ bases). A full gate was then run with the new pipeline (§5a): $p=251$, all 512 shards, default policy, `GEN=b`; every total equals the stored `gate251` run.
- **Speed (computed, §6).** Same shards, same machine, 4 jobs, wall time including every re-check. $p=251$: **16 times** faster (18 with `engine17b`). $p=173$: **19 times** faster with the default re-check of every level-9 closure (`L9EVERY=1`); the figure of 66 assumes `L9EVERY=0`, which re-checks no level-9 closure beyond the 1% sample and is refused by the script unless `L9ZERO_OK=1` is set. $p=359$: 1.0 with the old generator, **1.35** with `engine17b`. Generator alone on nine slices from $p=251$ to $829$: 1.1 to 1.6 times faster, growing with $p$.
- **Cost model (heuristic, §7).** Cost model C and the first set of figures assumed `L9EVERY=0`. Under the policy the script actually uses by default (`L9EVERY=1`: every level-9 closure re-run with `xcascq` and `cascade_verify`), the remaining gate set for $\sum\ln p\ge539.402115$ drops from about $93{,}000$ to about $54{,}000$ CPU-h: a factor **1.7** (1.4 against the published figure of about $75{,}000$, which was too low for the gates below 200). With `L9EVERY=0` (not allowed by default) the figure is $42{,}000$, a factor 2.2; with `L9EVERY=100`, $42{,}000$ as well. The target of a factor 3 **is not reached per gate below $p\approx200$ under `L9EVERY=1`** (the re-check of the level-9 closures costs as much as the closure; 137 to 199: 1.1 to 2.5 times against model B; under `L9EVERY=0` 15 to 30 times), **is reached for $p$ from about 223 to 311** (about 3 to 14 times), and **is not reached for the gate set as a whole**: most of what remains is level one at $p>500$, where the gain is the generator's 1.5.
- **Failed or limited (§8).** Pushing level 2 into the generator as a pruning rule; more orbit symmetry; a faster top-$s$ scan; a child pre-test; root-time and tie-break choices; a gain-aware branching rule; two other warm starts; more weight rounds. Numbers in §8.
- **What changes for the re-check.** Before, every closure at level $\ge9$ was re-run with `cascade_verify`, and the closures at levels 2 and 3 outside a 1% sample rested on `xcascq` alone. Now the closures at levels 2, 3 and 9 outside the sample rest on `closefam` alone, unless `L9EVERY=1` is kept (then every level-9 closure is still re-run with both `xcascq` and `cascade_verify`, at a cost). This is a decision for the coordinator; the default keeps the old behaviour. The policy is "the first 100 level-9 closures of a shard, then every `L9EVERY`-th" (so a shard with fewer than 100 is re-checked in full); `L9EVERY=0` is refused unless `L9ZERO_OK=1`; the policy is written into every shard record (`recheck_policy`).

## 1. Where the time goes (computed)

**A cover-rich gate, $p=251$.** Shard 7 of 4096 (depth 5), one core, each stage on its own:

| stage | input | seconds |
| --- | --- | --- |
| `engine17` | — | 2.5 ($636{,}713$ covers, $3.26\cdot10^6$ nodes) |
| `expand` | covers | 0.7 ($773{,}237$ bases) |
| `xcascq` $\times2$ | bases | 34.8 ($45$ µs per base; $9{,}686$ stay open) |
| `xcascq` $3,3,2,2$ | open bases | 63.2 ($6.5$ ms per base; all close at 3) |
| re-check of the 1% sample (`cascade_verify`, `verify_bases.py`) | $7{,}732$ bases | 2.1 |

The $9{,}686$ bases that pass level 2 cost twice as much as the $773{,}237$ that enter it.

**A cover-poor gate, $p=359$.** Shard 100 of 4096: $6.76\cdot10^6$ nodes, 653 covers, 7.1 s, all of it in the generator. By function (`gprof`, helpers kept out of line): top-$s$ scan 44%, gain updates 19%, the node body 18%, the orbit rules 17%. By depth (nodes / nodes cut by the bound (B)), $d$ = number of selected classes:

| $d$ | 9 | 10 | 11 | 12 | 13 | 14 |
| --- | --- | --- | --- | --- | --- | --- |
| $p=359$, shard 100/4096 | $28{,}138$ / $33$ | $252{,}210$ / $3{,}884$ | $2{,}019{,}157$ / $905{,}975$ | $3{,}889{,}581$ / $3{,}550{,}050$ | $527{,}571$ / $506{,}503$ | $22{,}926$ / $21{,}550$ |
| $p=719$, slice `E17_PATH=5,5,5,5` | $202{,}452$ / $0$ | $3{,}409{,}147$ / $940{,}811$ | $13{,}528{,}667$ / $13{,}525{,}590$ | $2{,}440$ / $2{,}440$ | — | — |

At $p=719$ the tree is three layers: a node with 9 classes is never cut and has about 17 children; 72% of those survive four weight rounds and have 5.5 children each; all of those are cut. With 32 rounds per node, 99% of the nodes with 10 classes are cut directly ($3.15\cdot10^6$ nodes, $3.1\cdot10^6$ cut) and the tree has $4.9$ times fewer nodes, but the run takes as long (24.4 s against 23.0 s): the time follows the number of rounds, not of nodes. This is the observation behind §4.

## 2. Levels 2 and 3 as constraint problems (proved)

### 2.1 Setting

Fix $k\ge5$, a prime $p>k+1$, $h=(p-1)/2$, and a *level-one base* $b=(b_1,\dots,b_k)$: folded classes $b_i\in\{1,\dots,h\}$, repeats allowed, such that every time $t\in\{1,\dots,h\}$ has an $i$ with $(k+1)\,d_p(tb_i)<p$. Let $L\in\{2,3\}$. A *lift* of $b$ to level $L$ is $w=(w_1,\dots,w_k)$ with $w_i\in\mathbb Z_{Lp}$, $w_i\equiv b_i \pmod p$; put $e_i=w_i \bmod L$. By the Chinese remainder theorem the lifts are the vectors $e\in\mathbb Z_L^k$.

`xcascq k p L` (one step from level one; header of `xcascq.c`, `midprimes17.md` §2) *discards* a lift if

- **(a)** it has a witness: some $m\in\{1,\dots,Lp-1\}$ with $(k+1)\,d_{Lp}(mw_i)\ge Lp$ for all $i$; or
- **(b)** $\gcd(L,\,w_j: j\ne i)>1$ for some $i$; or
- **(c)** (Lemma S at $d=L$, the only divisor $\ge2$ of $L$) with $E=\{i: L\nmid w_i\}$ and $g_i=\gcd(w_i,L)$: $\lvert E\rvert\ge2$ and $\sum_{i\in E}g_i\lceil 2L/((k+1)g_i)\rceil<L$.

The lift is *retained* otherwise, and $b$ *closes at level $L$* iff no lift is retained. (The program also identifies lifts up to units of $\mathbb Z_L$ and permutations of equal classes, and prunes its search; neither changes whether the retained set is empty.)

For a class $x$ and $t\in\mathbb Z_p$ let $\rho_x(t)\in(-p/2,p/2)$ be the signed residue of $tx$ modulo $p$. For $e\in\mathbb Z_L$ put
$$S_L[x][e]=\{t\in\mathbb Z_p:\ (k+1)\lvert\rho_x(t)\rvert<Lp\ \text{ and }\ \rho_x(t)\equiv e \pmod L\}.$$
So $0\in S_L[x][e]$ iff $e=0$, and for fixed $x$ the sets $S_L[x][e]$, $e\in\mathbb Z_L$, are disjoint. Let
$$\nu(L)=\min\{n\ge2:\ n\,\lceil 2L/(k+1)\rceil\ge L\}.$$
For $k=17$: $\nu(2)=2$, $\nu(3)=3$.

### 2.2 Lemma A

**Lemma A.** Let $b$ be a level-one base, $L\in\{2,3\}$, $k\ge5$. The lift $e\in\mathbb Z_L^k$ is retained iff

1. every $t\in\mathbb Z_p$ lies in $S_L[b_i][e_i]$ for some $i$, and
2. at least $\nu(L)$ of the $e_i$ are non-zero.

For $L=2$, $S_2[x][e]$ is closed under $t\mapsto -t$, so in 1 it is enough to take $t\in\{0,1,\dots,h\}$.

*Proof.* **Witnesses.** Let $m\in\{1,\dots,Lp-1\}$.

*Case $L\mid m$,* $m=Lm'$ with $1\le m'<p$. Then $mw_i \bmod Lp=L\,(m'b_i \bmod p)$ and $d_{Lp}(mw_i)=L\,d_p(m'b_i)$. So $m$ is a witness iff $(k+1)d_p(m'b_i)\ge p$ for all $i$, that is iff the time $m'$ (or $p-m'$) is not covered by $b$. This never happens, because $b$ is a level-one base.

*Case $L\nmid m$.* Put $t=m\bmod p$ and $\mu=m\bmod L\ne0$. The residue $y=mw_i \bmod Lp$ is determined by $y\equiv tb_i\pmod p$ and $y\equiv\mu e_i\pmod L$. Let $j$ be the representative of $y$ in $(-Lp/2,Lp/2]$, so $d_{Lp}(mw_i)=\lvert j\rvert$. Say that *$i$ hits $m$* if $(k+1)\lvert j\rvert<Lp$; $m$ is a witness iff no $i$ hits it. If $i$ hits $m$ then $\lvert j\rvert<Lp/(k+1)\le p/2$ (here $k+1\ge 2L$ is used), and $j\equiv tb_i\pmod p$, so $j=\rho_{b_i}(t)$; hence $(k+1)\lvert\rho_{b_i}(t)\rvert<Lp$ and $\rho_{b_i}(t)\equiv\mu e_i\pmod L$. Conversely, if these two hold then $\rho_{b_i}(t)\equiv y\pmod{Lp}$ by the Chinese remainder theorem, and $\lvert\rho_{b_i}(t)\rvert<p/2\le Lp/2$, so $j=\rho_{b_i}(t)$ and $i$ hits $m$. So
$$i\text{ hits }m\iff (k+1)\lvert\rho_{b_i}(t)\rvert<Lp\ \text{ and }\ \rho_{b_i}(t)\equiv\mu e_i \pmod L.$$
The map $m\mapsto(t,\mu)$ is a bijection from $\{m: L\nmid m\}$ onto $\mathbb Z_p\times\mathbb Z_L^{*}$, and $\mathbb Z_L^{*}\subseteq\{1,-1\}$ for $L\in\{2,3\}$. For $\mu=1$ the condition is $t\in S_L[b_i][e_i]$. For $\mu=-1$ (only when $L=3$) it is $-\rho_{b_i}(t)\equiv e_i$, that is $\rho_{b_i}(-t)\equiv e_i$ with $\lvert\rho_{b_i}(-t)\rvert=\lvert\rho_{b_i}(t)\rvert$: the condition $-t\in S_L[b_i][e_i]$. As $t$ runs over $\mathbb Z_p$ so does $-t$. Hence there is no witness iff 1 holds. (For $t=0$: $\rho=0$, and the condition is $e_i=0$: some $w_i$ is divisible by $L$. This is the witness $m=p$, and $m=2p$ when $L=3$.)

**Clauses (b), (c).** $L$ is prime, so $\gcd(L, w_j: j\ne i)>1$ iff $L\mid w_j$ for all $j\ne i$. So (b) holds iff at most one $e_i$ is non-zero. In (c), $g_i=1$ for $i\in E$, and the condition is $n\ge2$ and $n\lceil2L/(k+1)\rceil<L$ with $n=\lvert E\rvert$ the number of non-zero $e_i$. So neither (b) nor (c) holds iff $n\ge2$ and $n\lceil 2L/(k+1)\rceil\ge L$, and the set of such $n$ is $\{n\ge\nu(L)\}$. This is 2.

**$L=2$.** $\rho_x(-t)=-\rho_x(t)$ has the same absolute value and the same parity. $\square$

**Corollary.** $b$ closes at level $L\in\{2,3\}$ (one step from level one, as in `xcascq k p 2` and as the first step of `xcascq k p 3,3,2,2`) iff the constraint problem "1 and 2" has no solution $e\in\mathbb Z_L^k$.

**Remarks.** (i) For $L=2$ and $t\ne0$: $t\in S_2[x][e]$ iff $f=d_p(tx)$ satisfies $(k+1)f<2p$ and $f\equiv e\pmod2$: a window twice as wide as at level one, cut in half by parity. (ii) Coordinates with equal classes are separate variables; nothing in the proof uses that the $b_i$ are distinct. (iii) The proof needs $k+1\ge2L$ and that the units of $\mathbb Z_L$ are $\pm1$; the program refuses $k<5$. Level 9 is treated in §2.4.

### 2.3 The solver (proved)

`solve()` in `closefam.c` decides the problem for a list of coordinates with classes $x_i$ and value sets $M_i\subseteq\mathbb Z_L$, $M_i\ne\emptyset$ (a coordinate is *assigned* if $\lvert M_i\rvert=1$, *free* otherwise), and an integer `bonus` $\ge0$:

> is there $e$ with $e_i\in M_i$ such that every time of the universe ($\{0,\dots,h\}$ for $L=2$, $\mathbb Z_p$ for $L=3$) lies in some $S_L[x_i][e_i]$, and at least $\nu(L)-\texttt{bonus}$ of the $e_i$ are non-zero?

Let $V$ be the union of $S_L[x_i][v_i]$ over the assigned coordinates, $O$ the times not in $V$, and for a free $i$ let $a_i=O\cap\bigcup_{v\in M_i}S_L[x_i][v]$. For $t\in a_i$ there is exactly one $v\in M_i$ with $t\in S_L[x_i][v]$ (the sets are disjoint in $e$); call it $v_i(t)$. The procedure:

- **(S0)** $O=\emptyset$: answer yes iff the number of coordinates with $M_i\ne\{0\}$ is at least $\nu(L)-\texttt{bonus}$.
- **(S1)** some $t\in O$ lies in no $a_i$: answer no.
- **(S2)** some $t\in O$ lies in exactly one $a_i$: for every free $i$ collect the values $v_i(t)$ over all such $t\in a_i$; two different values for one $i$: answer no; one value: set $M_i=\{v\}$. Start again.
- **(S3)** otherwise choose $t\in O$ (one lying in exactly two $a_i$ if there is one, else the least). Let $i_1<\dots<i_n$ be the free coordinates with $t\in a_i$. For $j=1,\dots,n$: solve the problem with $M_{i_j}=\{v_{i_j}(t)\}$ and $M_{i_l}\setminus\{v_{i_l}(t)\}$ for $l<j$. Answer yes iff some branch does.

**Lemma B.** The procedure terminates and its answer is correct.

*Proof.* Induction on $\sum_i\lvert M_i\rvert$, which strictly decreases in (S2) and in every branch of (S3).

(S0) Every choice $e_i\in M_i$ satisfies the hitting condition, since the assigned coordinates alone hit everything. A set $M_i$ with at least two elements of $\mathbb Z_L$ contains a non-zero value, so the largest possible number of non-zero $e_i$ is the number of $i$ with $M_i\ne\{0\}$.

(S1) No assigned coordinate hits $t$ (as $t\in O$) and no free one can.

(S2) Every solution hits $t$ by the one free coordinate $i$ that can, so it has $e_i=v_i(t)$. If two such times ask for different values of the same $e_i$ there is no solution; otherwise restricting $M_i$ loses no solution. The set of forcing times is computed once per pass; restricting other coordinates during the pass does not change the set of solutions, so every forced value found in the pass is valid.

(S3) Let $e$ be a solution. It hits $t$ by some free $i_l$ with $e_{i_l}=v_{i_l}(t)$; let $j$ be the least such $l$. Then $e$ is a solution of branch $j$ (for $l<j$, $e_{i_l}\ne v_{i_l}(t)$) and of no other. Each restricted set is non-empty: $\lvert M_{i_l}\rvert\ge2$ before. Conversely a solution of a branch is a solution. $\square$

The time $t=0$ needs no special rule: it lies in $S_L[x][0]$ for every $x$ and in no other set, so it is the clause "some $e_i=0$".

`solve()` first checks whether some time lies in no $S_L[x_i][v]$ at all (case (S1) at the start). For a level-one base this never happens at the start (§3.1, remark); it does after a few forced values.

### 2.4 Level 9 along the chain $1\to3\to9$ (proved; only for $k\ge17$)

A lift of $b$ to level 9 is $e\in\mathbb Z_9^k$ ($w_i\equiv b_i \bmod p$, $w_i\equiv e_i\bmod 9$); write $\bar e=e\bmod 3$. In the chain $3,3$ the retained set at level 9 consists of the lifts $e$ of retained level-3 tuples $\bar e$ that are not discarded at level 9 by a witness $m\in\{1,\dots,9p-1\}$, by the gcd clause at $L=9$, or by Lemma S at $d=3$ or $d=9$. For $e\in\mathbb Z_9$ put $c(e)=0$ if $e=0$ and $c(e)=g\,\lceil 18/((k+1)g)\rceil$ with $g=\gcd(e,9)$ otherwise (for $k=17$: $c=1$ for the six units, $c=3$ for $e=3,6$).

**Lemma A9.** Let $k+1\ge18$, $b$ a level-one base, and $e\in\mathbb Z_9^k$ such that $\bar e$ is retained at level 3 (Lemma A). Then $e$ is retained at level 9 iff

1. for every $t\in\mathbb Z_p$ and every $\mu\in\{1,2,4\}$ some $i$ has $(k+1)\lvert\rho_{b_i}(t)\rvert<9p$ and $\rho_{b_i}(t)\equiv\mu e_i\pmod 9$, and
2. $\sum_i c(e_i)\ge9$.

For $k=17$ the size condition in 1 always holds, so every coordinate hits every pair $(t,\mu)$ with exactly one value of $e_i$.

*Proof.* **Witnesses.** Let $m\in\{1,\dots,9p-1\}$. If $9\mid m$, $m=9m'$: $d_{9p}(mw_i)=9\,d_p(m'b_i)$, and $m$ is a witness iff $m'$ is a level-one witness: never. If $3\mid m$, $9\nmid m$, $m=3m'$: $mw_i\bmod 9p=3\,(m'w_i\bmod 3p)$ and $d_{9p}(mw_i)=3\,d_{3p}(m'\bar w_i)$ with $\bar w=w\bmod 3p$, the level-3 tuple; so $m$ is a witness iff $m'$ is a witness of $\bar w$ at level 3: never, as $\bar e$ is retained. If $\gcd(m,9)=1$: put $t=m\bmod p$, $\mu=m\bmod 9\in\mathbb Z_9^{*}$, and let $j\in(-9p/2,9p/2]$ represent $mw_i\bmod 9p$, so $j\equiv tb_i\pmod p$, $j\equiv\mu e_i\pmod 9$. As in Lemma A: $i$ hits $m$ (that is $(k+1)\lvert j\rvert<9p$) implies $\lvert j\rvert<9p/(k+1)\le p/2$, hence $j=\rho_{b_i}(t)$; and conversely $(k+1)\lvert\rho_{b_i}(t)\rvert<9p$ with $\rho_{b_i}(t)\equiv\mu e_i\pmod 9$ gives $j=\rho_{b_i}(t)$ by the Chinese remainder theorem. $\mathbb Z_9^{*}=\{\pm1,\pm2,\pm4\}$, and $(t,-\mu)$ is hit by $i$ iff $(-t,\mu)$ is (as $\rho_{b_i}(-t)=-\rho_{b_i}(t)$). So there is no witness iff 1 holds. For $k+1=18$: $18\lvert\rho\rvert\le9(p-1)<9p$.

**Clauses.** The gcd clause at $L=9$ holds iff $3\mid w_j$ for all $j$ but one, that is iff at most one $\bar e_j$ is non-zero; Lemma S at $d=3$ is the level-3 clause for $\bar e$. Both fail because $\bar e$ is retained at level 3 (at least $\nu(3)\ge2$ non-zero entries). Lemma S at $d=9$: $E=\{i:e_i\ne0\}$ has at least two elements for the same reason, $g_i=\gcd(e_i,9)$, and the clause holds iff $\sum_{i\in E}c(e_i)<9$. $\square$

**How `closefam` uses it.** By the proof of Lemma B, the leaves (S0) of the level-3 search are disjoint "cubes" $\prod_iM_i$ whose members with at least $\nu(3)$ non-zero entries are exactly the level-3 solutions (in a leaf every completion hits every time). For each leaf with a solution, `rec9()` runs the procedure of §2.3 with $\mathbb Z_9$ in place of $\mathbb Z_L$: value sets $\{e: e\bmod3\in M_i\}$, universe the $3p$ pairs $(t,\mu)$, and at its own leaves the question whether the free coordinates can be chosen with at least $\nu(3)$ entries not divisible by 3 and $\sum c\ge9$. That question is answered exactly: a coordinate whose set contains a unit and one of $3,6$ is *flexible*; every other coordinate has a choice that is best for both conditions; start with all flexible coordinates at $3$ or $6$ and move them to a unit one at a time until $\nu(3)$ is reached (each move costs $c(3)-c(1)\ge0$); the cost left is the largest possible. Lemma B's proof applies word for word to `rec9()` (the sets $S_9[x][e]$ are disjoint in $e$). The base closes at level 9 iff no leaf has a level-9 solution.

Two give-up rules keep this safe: more than `CF_CUBECAP` $=200{,}000$ level-3 leaves, or a recursion deeper than 31 (impossible: every branch assigns a new coordinate), make the answer "open", and the base goes to `xcascq`, which decides. The tight base $(1,\dots,17)$ takes this path at large $p$.

## 3. Whole families at level 2 (proved)

### 3.1 The family of a cover

Let $C$ be a set of $c\le k$ distinct classes covering every time at level one, and $r=k-c$. Its *bases* are the multisets $C\uplus X$, $X$ a multiset of $r$ classes from $\{1,\dots,h\}$ (the *extras*); there are $\binom{h+r-1}{r}$ of them. This is `expand.c`: every level-one base contains a minimal cover, so the bases of one cover per unit orbit of minimal covers reach every unit orbit of bases at least once (`gate251.md` §1, item 3). A base that contains several minimal-cover orbits is processed once per cover, by `expand` and by `closefam` alike.

A *half-class* is a pair $(y,e)$, $y\in\{1,\dots,h\}$, $e\in\mathbb Z_2$; it *hits* $S_2[y][e]$. By Lemma A, the base $C\uplus X$ is open at level 2 iff there are parities $\varepsilon: C\to\mathbb Z_2$ and a multiset $Y$ of $r$ half-classes whose classes form $X$, such that every time of $\{0,\dots,h\}$ is hit by some $(x,\varepsilon(x))$, $x\in C$, or by a member of $Y$, and at least $\nu(2)$ of the $k$ parities are $1$. Call $(\varepsilon,Y)$ a *solution*, and let $O_2(C)$ be the set of extras multisets $X$ of the solutions.

Order the half-classes by $q(y,e)=2y+e$.

**Remark (every time can be hit).** If $x$ covers $t\ne0$ at level one then $(k+1)\lvert\rho_x(t)\rvert<p<2p$, so $t\in S_2[x][e]$ for one of the two parities $e$; and $0\in S_2[x][0]$. So for a level-one cover $C$ every time can be hit by some class of $C$ with a suitable parity. The difficulty at level 2 is never a time out of reach; it is that the parities asked for by different times conflict. (The same holds at level 3.)

### 3.2 The search

`famrec(Y0, minq)` in `closefam.c` takes a multiset $Y_0$ of at most $r$ half-classes and a bound $\texttt{minq}$, with $\sigma=r-\lvert Y_0\rvert$ slots left:

- call the solver with the classes of $C$ free, the members of $Y_0$ assigned, and bonus $\sigma$;
- **(F1)** if it says yes: record **every** multiset of $r$ classes that contains the classes of $Y_0$ (for $\sigma=0$: the classes of $Y_0$; for $Y_0=\emptyset$, $\sigma>0$: mark the whole family open);
- **(F3)** if it says no and $\sigma>0$: call `famrec(Y0 + z, q(z))` for every half-class $z$ with $q(z)\ge\texttt{minq}$.

The top call is `famrec(∅, 2)` (every half-class has $q\ge2$). Recorded multisets go into a hash set of sorted $r$-tuples, so repeats do no harm.

**Lemma C.** After `famrec(∅, 2)` the recorded set is exactly $O_2(C)$.

*Proof.* *Only members of $O_2(C)$ are recorded.* The solver gives parities for $C$ such that $C$ and $Y_0$ hit every time and at least $\nu(2)-\sigma$ parities are $1$. Add any $\sigma$ further classes, each with parity $1$: every time is still hit and at least $\nu(2)$ parities are $1$. So every multiset containing the classes of $Y_0$ is in $O_2(C)$.

*Every member is recorded.* Claim: if $(\varepsilon,Y)$ is a solution, $Y\supseteq Y_0$ as multisets, and every member of $Y\setminus Y_0$ has $q\ge\texttt{minq}$, then `famrec(Y0, minq)` records the classes of $Y$ (or marks the family open). Induction on $\sigma$. If the solver says yes, everything containing the classes of $Y_0$ is recorded, in particular the classes of $Y$. If it says no then $\sigma>0$ (for $\sigma=0$, $Y=Y_0$ and $\varepsilon$ is a solution of the solver's problem), so $Y\setminus Y_0$ is non-empty; let $z$ be a member with the least $q$. Then $q(z)\ge\texttt{minq}$, so the loop visits $z$; $Y\supseteq Y_0+z$, and the members of $Y\setminus(Y_0+z)$ have $q\ge q(z)$, the bound passed down. $\square$

**What the program does with it.** For covers with at most two free slots `closefam` runs this search (one free slot: one solver call, then at most $2h$ more). For three or more free slots (rare: none at $p\ge251$, 1305 of $1.27\cdot10^9$ covers at $p=173$) it tests every base of the family on its own, because (F3) may then branch over $(2h)^2$ pairs or more; `CF_EXPLICIT=2` forces the search for every cover, and the two are compared in the tests. In every real family with two or more free slots that we ran, $C$ alone was already satisfiable at level 2, so the whole family was open at the top call; families with one free slot are partly open.

**The order.** Without the bound $\texttt{minq}$, (F3) would reach the same multiset in up to $r!$ orders. The induction only needs that the bound never exceeds the least $q$ among the members not yet chosen.

### 3.3 What the program prints and counts

For each cover, with $T=\binom{h+r-1}{r}$:

- `closed2` $\mathrel{+}=T-\lvert O_2(C)\rvert$; these bases are never written anywhere;
- each base of $O_2(C)$ is tested at level 3 by the solver (all $k$ coordinates free, bonus 0) and, if open there and $k\ge17$, at level 9 (§2.4): `closed3`, `closed9` (listed in a file), or printed to stdout for `xcascq k p 3,3,2,2`, which then repeats levels 3 and 9 for these few bases and goes on to 18 and 36;
- **sample.** `expand.c` numbers the bases $1,2,\dots$ (covers in input order, extras in lexicographic order of non-decreasing tuples) and samples every 100th. `closefam` computes the same base numbers from $T$, finds the sampled extras tuple by unranking, and writes it with its verdict ($2$, $3$, $9$, or $0$ for "passed on"). The sample is the same list of bases as before (tested).

The input is checked: a line that is not a set of at most $k$ distinct classes in range, or that is not a level-one cover, makes the exit status 1. Minimality of the covers is not needed for soundness and is not checked.

## 4. The generator `engine17b.c`: sibling start (validity proved in `engine17.md`; effect computed)

`engine17.c` gives every node integer weights on its uncovered times; a child inherits its parent's final weights, with the newly covered times set to 0, and then runs up to four rounds. `engine17.md`, Lemma 2 shows that the cut (B) and the deletion (E) are valid for **any** non-negative integer weights, at every node, and §4.1 there requires only that the node function is deterministic and that the candidate lists of the nodes with one and two selected classes (the orbit levels 0 and 1, $D=2$) are computed with the lower levels only.

`engine17b.c` changes, at nodes with at least `E17B_HDEPTH` $=6$ selected classes only:

- **Sibling start (`E17B_SIB=2`).** At a node with children $x_1,x_2,\dots$ (in the candidate order), the first ordinary child starts from the parent's weights, as before. A later child $x_{j}$ starts from the **final** weights of the previous ordinary child $x_i$ (after that child's rounds): the times covered by $x_j$ get weight 0, and a time covered by $x_i$ but not by $x_j$ gets the last weight it had under an earlier child of the same node (the parent's weight if it never had one). The gains are updated by the same exact integer operations (`E17_CHECK=1` recomputes weights and gains from scratch at every node; tested).
- **Annealed step (`E17B_ANNEAL=3`).** Round number $\mathit{it}=0,1,2,\dots$ uses the shifts $(\texttt{UPSH}+q,\ \texttt{DNSH}+q)$ with $q=\min(\mathit{it},3)-1$: a step of $1/4$ and $1/8$ first, then $1/8$ and $1/16$, then smaller.

**Validity.** Both change only which weights a node holds. The weights are non-negative 8-bit integers with weight 0 on covered times, the gains are their exact sums, so Lemma 2 of `engine17.md` applies at every node. The weights of a node now depend on the earlier children of its parent, which is still a deterministic function of the path as long as the same children are entered; sharding and `E17_PATH` select children only at depths below `E17B_HDEPTH` (the program requires `E17B_HDEPTH` $\ge3$; the pipeline uses shard depth 5), so the nodes at depth $<$ `E17B_HDEPTH`, their candidate lists and their allowed sets are those of `engine17.c`. Below such a node $\nu$ the program prints the canonical minimal covers of $E(\nu)$, whatever valid cuts are used (`engine17.md`, Lemma 1 and Theorem 5; the canonical test at a leaf uses the lists of depths 0 and 1 only). Hence:

**Proposition D.** With `E17B_HDEPTH` $\ge3$, `engine17b.c` prints the same set of covers as `engine17.c`. With shard depth $<$ `E17B_HDEPTH`, each shard prints the same set of covers as the same shard of `engine17.c`.

This is a consequence of statements proved in `engine17.md` (itself a draft); it is also tested directly (§5).

**Why it helps.** At large $p$ nearly every node with 10 selected classes is infeasible already for the linear relaxation, but the weights inherited from the parent need about seven rounds to show it (§1). The 17 children of one node are similar problems; weights tuned on one sibling are a better start for the next than the parent's. Two variants of the same idea are worse (§8).

## 5. Validation (computed)

**Tests** (`test_engine17b.py`; exact comparisons):

1. `closefam` against a Python brute force written from the definition (§2.1: every lift, every $m$, clauses (b), (c)), for every base of every cover family at $(k,p)=(5,31),(5,41),(6,37),(7,43),(7,61)$: the same bases are open at level 2, and the same ones close at level 3.
2. `closefam` against `expand | xcascq x2 | xcascq 3,3,2,2` on all covers of $(7,43)$, $(7,61)$, $(8,67)$, $(8,101)$, $(9,83)$, $(10,89)$, and on the 40 covers with two free slots of $(11,97)$: the same multiset of bases open at level 2, the same closing level for each of them, the same bases passed on, the same counts.
3. The same on real covers of $(17,251)$: one with 15 classes (7875 bases) and 150 with 16 classes (125 bases each, families partly open).
4. The family search (`CF_EXPLICIT=2`: for every cover) against the explicit mode (`CF_EXPLICIT=1`: every base on its own) and the default, on $(8,67)$, $(9,83)$ and the covers of $(12,73)$ with at most 10 classes (2, 3 and 4 free slots).
5. **Partly open families with 2 and 3 free slots.** Every real family with two or more free slots that we met was open at level 2 as a whole, so rule (F3) below the top call is exercised on artificial inputs: 17-class covers of $(17,251)$ with their last 1, 2, 3 classes removed (not covers; a test switch skips that check, and the comparison is then about the constraint problem only). Family search and explicit mode agree; the families are partly open.
6. The sample file is `expand`'s sample, in order, with the right verdicts.
7. Negative controls. Two wrong builds (`-DCF_BREAK=1`: condition 2 dropped; `-DCF_BREAK=2`: the odd half-classes forgotten in (F3)) are detected by comparisons 3 and 5. A dropped cover changes the counts. Five kinds of bad input give exit status 1.
8. The pipeline `run_gate_e17b.sh` against `engine17/run_gate_e17.sh` at $(8,67)$ and $(9,83)$, with both generators and two shardings: same covers by size, bases, closing-level histogram; $(7,43)$ is reported as failed.
9. One sample shard of $(17,251)$ (shard 7 of 40960): comparison 2.
10. Level 9 ($k=17$): `closefam` on the $3{,}900$ sampled bases of `midp17` at $p=97,107,127,137,157,173,199,251$ (random base orbits with the stored result of `xcasc`'s chain $3,3,2,2$): every verdict 3 or 9 is `xcasc`'s closing level, every base passed on is one that `xcasc` closed at 18 or 36. A cap of one level-3 leaf makes `closefam` pass bases on, never close them. (`sample_times.py` repeats this at all 46 primes with a stored sample, $20{,}900$ bases: no disagreement where `xcasc` finished; `results/cf_sample_times.txt`.)
11. `engine17b.c` against `engine17.c`: the same set of covers in each of 3 shards at $(8,101)$, $(9,137)$, $(10,127)$, $(14,89)$, for nine settings of the switches; byte-identical output with the switches off; the weight self-check passes for every setting.
12. **Real $k=17$ shards, cover sets.** `engine17.c` against `engine17b.c` (default settings): the sorted cover sets (sets of sorted class lists) of $p=251$ shard 7/4096 and $p=359$ shard 100/4096, depth 5, are equal (counts and SHA-256).
13. **Level 9 on bases with repeated classes.** `closefam` (levels 2, 3, 9, single-base mode) against `xcascq 3,3,2,2` from level one on level-one bases of $k=17$ with repeated classes (sampled bases of `midp17` with classes replaced by copies of other classes wherever the result is still a level-one base), at $p=139$, 127, 89: a base not closed at level 2 gets 3 or 9 iff `xcascq` closed it there, and 0 iff `xcascq` closed it at 18 or 36.
14. The script refuses `L9EVERY=0` without `L9ZERO_OK=1`, a non-numeric `L9EVERY`, `GEN=b` with `DEPTH` $\ge$ `E17B_HDEPTH`, and `CF_TEST_NOCOVERCHECK` in `CFENV`, before any work is done.

**Real gates, shard by shard.** `compare_records.py` requires, for every shard, equality of: the generator's node count, the number of covers, the covers by size, the number of bases, the size of the 1% sample, and the closing-level histogram; and that every per-shard check of both pipelines passed (for the new one: `shard_check_b.py`, which among other things requires that `xcascq` closes none of the bases passed on at level 3 or 9, that `cascade_verify` finds no survivor among the sampled bases closed at 2 or 3, and that both `xcascq` and `cascade_verify` close the sampled level-9 bases at 9). Records: `engine17b/results/compare_k17_*.json`.

| gate | shards | covers (by size) | bases | closing level 2 / 3 / 9 | records |
| --- | --- | --- | --- | --- | --- |
| $p=251$ | 200–207 of 512 (depth 5) | $7{,}401{,}964$ ($5$ / $15{,}284$ / $7{,}386{,}675$ with 15 / 16 / 17 classes) | $9{,}336{,}550$ | $9{,}149{,}755$ / $186{,}715$ / $80$ | identical, generator a and b |
| $p=359$ | 200–207 of 512 (depth 5) | $117{,}669$ ($29$ / $117{,}640$ with 16 / 17) | $122{,}831$ | $122{,}761$ / $70$ / $0$ | identical, generator a and b |
| $p=173$ | 2000–2003 of 262144 (depth 6) | $84{,}473$ ($2$ / $1{,}041$ / $83{,}430$ with 15 / 16 / 17) | $180{,}438$ | $105{,}594$ / $74{,}202$ / $642$ | identical, three settings of the new pipeline |

At $p=251$ and $359$ the old runs are those of `engine17/run_gate_e17.sh` on the same shards; with generator b the node counts differ by design ($60.4\cdot10^6$ against $69.7\cdot10^6$ at 251, $339\cdot10^6$ against $511\cdot10^6$ at 359) and everything else is equal.

**The real-gate records compare counts, not cover sets.** The records above (and `compare_records.py`) compare the number of covers, the covers by size, the bases and the closing-level histogram, not the sets of covers. That `engine17b` prints the same set as `engine17` was tested on small gates (comparison 11) and on real shards (comparison 12 below). Referee's check (2026-12-10), on five real shards: the sorted cover sets of `engine17.c` and `engine17b.c` have identical SHA-256 for $p=251$ shard 7/4096 depth 5 ($636{,}713$ covers), $p=359$ shard 100/4096 depth 5 (653), $p=173$ shard 2001/262144 depth 6 (670), $p=251$ shard 9/4096 depth 6 ($180{,}902$), $p=251$ shard 11/40960 depth 7 ($17{,}726$). Comparison 12 repeats the first two in the test suite.

**What this is and is not.** It is agreement of two programs (`closefam` and `xcascq`) on every base of these shards, at the level of counts by closing level, plus exact agreement base by base in the tests and on the 1% samples (where `cascade_verify.c`, a third program, also agrees). It is not a formal proof of Lemma A, B or C, and `xcascq` and `closefam` share the definitions of `midprimes17.md`. As before, the closures at levels 2 and 3 outside the sample rest on one program: now `closefam`, before `xcascq`.

**Review (2026-12-10).** An independent referee checked the note and the programs. Found sound: Lemmas A, A9, B, C, `closefam.c` and the warm start of §4. The referee's checks: (i) a brute force written from the definition of the `xcascq` cascade agrees with `closefam` at $(k,p)=(5,23),(6,23),(6,29),(7,29),(7,37),(8,31)$ — 0 mismatches on $8{,}677$ bases and in all family modes; (ii) `famrec` against a direct evaluation of Lemma A on 950 random partly open class sets: 0 mismatches; (iii) level 9 against `xcascq` on random $k=17$ bases at $p=139,109,89$: 0 mismatches; (iv) the cover-set equality of `engine17` and `engine17b` on the five shards above. The referee asked for, and this version contains: the re-check policy "the first 100 level-9 closures of a shard, then every `L9EVERY`-th" (the old `NR % n == 0` re-checked nothing in a shard with fewer than $n$ closures), `L9EVERY=0` refused without `L9ZERO_OK=1`, the policy recorded in every shard record; the exit status of `cascade_verify` checked (`PIPESTATUS`) and `reps N` in its output required to equal the sample size; `GEN=b` with `DEPTH` $<$ `E17B_HDEPTH` enforced and `CF_TEST_NOCOVERCHECK` refused in `CFENV`; the tests 12–14 above; an overflow guard in `closefam.c`'s binomial; and the figures of §0, §6, §7 restated for the default policy.

## 5a. A full gate with the new pipeline: $p=251$ (computed)

Run: `GEN=b LO=a HI=b JOBS=4 run_gate_e17b.sh WORKDIR 251` in two chunks (shards 0–127 and 128–511; `NSH=512`, `DEPTH=5`, `EVERY=100`, default `L9EVERY=1`, `E17ENV` and `CFENV` empty), work directory outside the repository; sources `engine17b.c` sha256 `59809ec8…`, `closefam.c` `7eb33548…` (`results/gate251_e17b_settings.txt`). All 512 shards finished with every check of `shard_check_b.py` passing, none failed. Per-shard records: `results/gate251_e17b_shards.jsonl.gz` (the output of `gate251/summarize.py`). Comparison with the stored run (`gate251/results`, 1024 covergen shards of depth 6, `gate251.md`) by `compare_gate_totals.py`, record `results/compare_gate251_full_stored_vs_e17b.json`:

| | stored `gate251` | new, `engine17b` pipeline |
| --- | --- | --- |
| shards | 1024 (covergen, depth 6) | 512 (`engine17b`, depth 5) |
| minimal covers (15 / 16 / 17 classes) | $482{,}629{,}287$ ($897$ / $1{,}272{,}419$ / $481{,}355{,}971$) | **identical** |
| bases | $647{,}472{,}221$ | **identical** |
| closing level 2 / 3 / 9 / 18 | $625{,}667{,}896$ / $21{,}742{,}149$ / $62{,}175$ / $1$ | **identical** |
| bases closing at level $\ge9$ | $62{,}176$ | $62{,}176$; the same multiset of unit orbits ($60{,}171$ orbits, equal multiplicities) |
| generator nodes | $1.049\cdot10^{11}$ | $3.61\cdot10^{9}$ |
| sum of the shard times | $228{,}100$ s $=63.4$ h | $7{,}566$ s $=2.10$ h: **30 times less** |
| wall time | — | 2,006 s (33 min, 4 jobs, 4 cores) |

The shards of the two runs do not line up (different generator, different sharding), so the comparison is of totals, not shard by shard; for the level $\ge9$ closures it is of the multisets of bases up to the unit group (the generators choose other representatives of a cover; as listed the bases differ). The sample sizes differ for the same reason ($6{,}474{,}459$ against $6{,}474{,}223$ bases in the 1% sample). Re-checks: all $62{,}175$ level-9 closures of `closefam` were re-run with `xcascq` and `cascade_verify` (policy `L9EVERY=1`, recorded in each shard record), the per-base checks covered $61{,}163$ distinct bases (a base repeated within a shard is checked once), no disagreement; no survivor among the sampled bases closed at level 2 or 3. This is the validation asked for in §9 and it is a stronger check than any shard: two different generators and two different cascade programs reach the same counts at every closing level for $6.5\cdot10^8$ bases.

It is still agreement of counts and of the high closures, not of every base; the closures at level 2 and 3 outside the 1% sample rest on `closefam`. The sum of shard times counts wall seconds of 4 shards at once on 4 cores, so it is about CPU time; the stored run's `seconds` are the same quantity from its own machine and degree of parallelism (not recorded), so the factor 30 is approximate.

## 6. Speed (computed)

All figures: this machine (4 cores, Xeon 2.3 GHz, AVX-512), 4 jobs at once, wall time of the whole range of shards, including every re-check. "old" is `engine17/run_gate_e17.sh`, "new" is `engine17b/run_gate_e17b.sh`.

**Whole pipeline, same shards** (wall seconds; in brackets the sum of the per-shard times):

| gate, shards | old | new, generator a | ratio | new, generator b | ratio |
| --- | --- | --- | --- | --- | --- |
| $p=251$, 200–207 of 512 | 484.8 (1500) | 29.7 (100) | **16.3** | 26.7 (87) | **18.2** |
| $p=359$, 200–207 of 512 | 135.2 (538) | 134.0 (526) | 1.01 | 100.5 (399) | **1.35** |
| $p=173$, 2000–2003 of 262144 (depth 6) | 807.6 (954) | 12.1 (14) with `L9EVERY=0`; 43.2 with the default `L9EVERY=1` | 66 (`L9EVERY=0` only); **19** (default) | — | — |

At $p=251$ the new pipeline spends its time in the generator and in the re-checks; `closefam` itself takes 1.6 s for the $773{,}237$ bases of the shard of §1, against 98 s for the two `xcascq` stages. At $p=359$ there is nothing to gain after the generator.

At $p=173$ the old pipeline spends its time on the $74{,}202$ bases closing at level 3 and the 642 closing at level 9, and re-runs each of the latter with `cascade_verify`. The figure 12.1 s (ratio 66) is with `L9EVERY=0`, which the script now refuses unless `L9ZERO_OK=1`: the level-9 closures are re-checked only where they fall into the 1% sample (7 of them here). The setting actually used, re-checking all 642 as the old pipeline did (`L9EVERY=1`, the default), takes 43.2 s (ratio 19), and leaving level 9 to `xcascq` (`CF_L9=0`) takes 67.0 s (ratio 12). All three give the same records. The four shards are small and uneven ($139{,}060$ of the bases are in one), because the old pipeline needs about 5 ms per base here; a shard of the usual size would have taken it an hour.

**Generator alone** (`bench_gen.sh`, one job at a time, exact node counts; `results/gen_slices.txt`). The slices at $p\le359$ are shards, the others subtrees (`E17_PATH`); no covers above 359.

| $p$ | slice | nodes, `engine17` | nodes, `engine17b` | node ratio | seconds | time ratio |
| --- | --- | --- | --- | --- | --- | --- |
| 251 | shard 7 of 4096 | $3{,}256{,}157$ | $2{,}892{,}386$ | 1.13 | 2.1 / 1.9 | 1.11 |
| 277 | shard 100 of 4096 | $4{,}207{,}754$ | $3{,}455{,}102$ | 1.22 | 3.9 / 3.0 | 1.30 |
| 359 | shard 100 of 4096 | $6{,}762{,}373$ | $4{,}503{,}384$ | 1.50 | 7.1 / 5.3 | 1.34 |
| 431 | `3,3,3,3` | $2{,}153{,}228$ | $1{,}373{,}551$ | 1.57 | 2.2 / 1.6 | 1.38 |
| 503 | `3,3,3,3` | $7{,}143{,}027$ | $4{,}405{,}692$ | 1.62 | 8.0 / 6.3 | 1.27 |
| 601 | `5,5,5,5` | $8{,}532{,}900$ | $4{,}410{,}944$ | 1.93 | 10.1 / 6.7 | 1.51 |
| 719 | `5,5,5,5` | $17{,}154{,}360$ | $6{,}585{,}536$ | 2.60 | 22.9 / 14.2 | 1.61 |
| 719 | `8,3,6` | $41{,}311{,}067$ | $25{,}226{,}773$ | 1.64 | 84.2 / 56.8 | 1.48 |
| 829 | `5,5,5,5` | $103{,}927{,}510$ | $39{,}342{,}217$ | 2.64 | 129.0 / 82.2 | 1.57 |

`engine17b` has 1.1 to 2.6 times fewer nodes and takes 1.1 to 1.6 times less time; the gain grows with $p$. These are nine slices, not whole trees: a heuristic for the gain on a whole gate, except at 251 and 359 where the eight full shards above give 1.11 and 1.35.

## 7. Cost model (heuristic)

**Policy.** Model C as first computed, and the figures of the first version of this note (factor 2.2, $42{,}000$ CPU-h), assumed `L9EVERY=0`: no re-check of the level-9 closures beyond the 1% sample. The pipeline's default is `L9EVERY=1` (every level-9 closure re-run with `xcascq` and `cascade_verify`), and `L9EVERY=0` is refused without `L9ZERO_OK=1`. `gate_cost_b.py` now takes `L9EVERY` (default 1) and adds $2\times$ the sampled `xcasc` time of the bases closing at level $\ge9$ to model C, divided by `L9EVERY`; the tables below are for the default, the `L9EVERY=0` and `L9EVERY=100` figures are given beside them (`results/gate_cost_b_539.txt`, `results/gate_cost_b_539_l9every0.txt`).

`gate_cost_b.py` redoes the model of `engine17.md` §7 (`engine17/gate_cost.py`) with the cascade term replaced. Cost of a gate $=$ level one $+$ (number of bases) $\times$ (seconds per base). Level one is unchanged (`engine17.c`: timed stratified probes or corrected Knuth estimates), except in model D. The seconds per base come from the samples of `midp17` (100 to 600 random base orbits per prime, 46 primes from 73 to 401, with the stored result and time of `xcasc`'s chain $3,3,2,2$), on which `closefam` was run in single-base mode (`sample_times.py`; $22{,}500$ bases, no disagreement with `xcasc` on the $22{,}481$ where `xcasc` finished; `results/cf_sample_times.txt`).

| model | seconds per base |
| --- | --- |
| A | the published one: 250 µs flat from $p=173$ on, the sampled `xcasc` time below |
| B | old pipeline, sampled: `xcasc` time (the cheaper of $3,3,2,2$ and $\times2$ first) $+$ its re-checks (1% of the bases; every base closing at level $\ge9$ once more with `cascade_verify`) |
| C | new pipeline, sampled: `closefam` time $+$ twice the `xcasc` time of the bases passed on (levels 18, 36: `xcascq` and `cascade_verify`) $+$ the re-check of the sample (1 in `EVERY`) $+$ twice the `xcasc` time of the bases closing at level 9, over `L9EVERY`; 12 µs flat where there is no sample ($p\ge313$) |
| D | C with level one divided by the measured time ratio `engine17` / `engine17b` (§6) |

Model A turned out to be too low between 173 and 200 (it ignores the bases closing at level 3 and 9, which cost milliseconds each in `xcascq`): at $p=173$ it gives 409 CPU-h, model B gives $8{,}200$. Per gate (CPU-h, cascade only; C for the default `L9EVERY=1` and for `L9EVERY=0`):

| $p$ | bases | A | B | C, `L9EVERY=1` | C, `L9EVERY=0` |
| --- | --- | --- | --- | --- | --- |
| 137 | $3.33\cdot10^{9}$ | $14{,}847$ | $25{,}954$ | $22{,}790$ | $1{,}148$ |
| 157 | $6.56\cdot10^{9}$ | $20{,}386$ | $36{,}389$ | $32{,}486$ | $1{,}355$ |
| 163 | $4.44\cdot10^{10}$ | $82{,}006$ | $128{,}577$ | $94{,}395$ | $4{,}616$ |
| 167 | $1.90\cdot10^{10}$ | $19{,}733$ | $28{,}118$ | $17{,}401$ | $1{,}459$ |
| 173 | $5.89\cdot10^{9}$ | $409$ | $8{,}226$ | $4{,}933$ | $400$ |
| 191 | $1.63\cdot10^{10}$ | $1{,}133$ | $10{,}399$ | $5{,}535$ | $450$ |
| 199 | $4.45\cdot10^{10}$ | $3{,}093$ | $33{,}302$ | $13{,}528$ | $1{,}738$ |
| 223 | $3.74\cdot10^{10}$ | $2{,}600$ | $7{,}280$ | $2{,}044$ | $346$ |
| 241 | $1.85\cdot10^{10}$ | $1{,}287$ | $3{,}225$ | $822$ | $156$ |
| 251 | $6.47\cdot10^{8}$ | $45$ | $13$ | $1.7$ (level one 1.1) | $1.7$ |
| 271 | $1.74\cdot10^{10}$ | $1{,}209$ | $841$ | $60$ (level one 80) | $60$ |
| 311 | $1.08\cdot10^{9}$ | $75$ | $8.2$ | $2.7$ (level one 14) | $2.7$ |

**The level-9 term is an upper bound below $p\approx200$.** It is the sampled `xcasc` time of the bases that close at level $\ge9$ times their share in the sample of random orbits; at $p=173$ that share is $28/600=4.7\%$, whereas in the real shards of §6 it is $642/180{,}438=0.36\%$. The measured cost of the default pipeline at $p=173$ is $4\times43.2$ s $/\,180{,}438\approx960$ µs of CPU per base, against 3,017 µs for model C at `L9EVERY=1` (245 µs at `L9EVERY=0`, measured 270 µs). The truth for the gates 137–199 is therefore between the two columns, closer to the left one only if the pipeline's bases resemble the sample.

Gate sets, greedy by cost per $\ln p$ until $\sum\ln p>539.402115$, each model with its own best set (CPU-h). A, B, C, D as above; C and D for the default `L9EVERY=1` (`results/gate_cost_b_539.txt`; `L9EVERY=0`: `results/gate_cost_b_539_l9every0.txt`):

| | A | B | C | D | B / D | A / D |
| --- | --- | --- | --- | --- | --- | --- |
| from scratch | $85{,}483$ | $105{,}472$ | $87{,}383$ | $61{,}507$ | 1.71 | 1.39 |
| remaining (closed and running gates given, $\sum\ln p=86.76$) | $75{,}273$ | $92{,}728$ | $78{,}334$ | $54{,}407$ | 1.70 | 1.38 |
| remaining, re-check sample 1 in 1000 | $75{,}273$ | $92{,}728$ | — | $53{,}948$ | 1.72 | 1.40 |
| remaining, `L9EVERY=100` | $75{,}273$ | $92{,}728$ | — | $41{,}949$ | 2.21 | 1.79 |
| remaining, `L9EVERY=0` (refused by the script without `L9ZERO_OK=1`) | $75{,}273$ | $92{,}728$ | $56{,}592$ | $42{,}309$ | 2.19 | 1.78 |

Remaining work by band, models B and D (default policy; gates, CPU-h):

| primes | B | D |
| --- | --- | --- |
| below 173 | 2 gates, $3{,}093$ | 1 gate, $608$ |
| 173–311 | 15 gates, $13{,}258$ | 17 gates, $6{,}285$ |
| 313–401 | 7 gates, $777$ | 7 gates, $546$ |
| 409–503 | 16 gates, $3{,}104$ | 16 gates, $2{,}334$ |
| 509–601 | 14 gates, $11{,}562$ | 14 gates, $8{,}105$ |
| 607–719 | 18 gates, $46{,}865$ | 17 gates, $27{,}452$ |
| 727 and above | 3 gates, $14{,}069$ | 3 gates, $9{,}078$ |

(With `L9EVERY=0` the model picks six gates below 173 for $6{,}556$ CPU-h and none above 727; the set depends on the policy.)

**Reading (heuristic).**

- Under the default policy the remaining work drops from about $93{,}000$ to about $54{,}000$ CPU-h, a factor of 1.7 (1.4 against the published model A, whose 75,000 is too low). **This is short of the factor 3 asked for.** The earlier figure 2.2 (about $42{,}000$) needs `L9EVERY=100` or `0`.
- Per gate: for the primes 223 to 311 the factor against model B is 3 to 14 (cascade-bound); for 137 to 199 it is 1.1 to 2.5 under `L9EVERY=1` (the re-check of the level-9 closures costs as much as the closures) and 15 to 30 under `L9EVERY=0`; from 313 on it is 1.3 to 1.6 (generator-bound).
- Two things carry the total: `engine17b` at $p\ge500$ ($72{,}500\to44{,}600$ CPU-h in the last three bands) and the gates 173 to 241 that become affordable.
- The primes 127, 131, 149, 151 stay out of reach (levels 18 and 36, or level 9 too slow). Under `L9EVERY=1` the gates 137, 157, 163 are not cheap either (22,000 to 94,000 CPU-h by the upper bound above); under `L9EVERY=0` 137 and 157 would cost about 1,200 to 1,400 each.
- Caveats, in addition to those of `engine17.md` §7: the samples are random base orbits, not the bases of the pipeline; a sample of 300 to 600 bases says nothing about rare bases that close late or not at all; the level-one cost of the gates below 173 is not in any model (at $p=173$ it was 3 CPU-h); nothing says that a gate not yet run closes; and models C and D assume the sampling rate of the re-check stays 1% and, for the level-9 term, the share of level-9 closures in the sample.

## 8. Failed or limited routes (kept)

All node counts are exact; the printed covers never changed. Slices: **S359** = shard 100 of 4096 (depth 5) at $(17,359)$, $6{,}762{,}373$ nodes and 7.1 s with `engine17.c`; **S719** = `E17_PATH=5,5,5,5` at $(17,719)$, $17{,}154{,}360$ nodes and 23.0 s. Times are single runs on a shared machine, good to about 10%.

- **Level 2 as a pruning rule inside the generator (heuristic; not coded).** The task suggested pushing the level-2 cascade into the generator. Closure at level 2 is not inherited by supersets (more runners make a witness harder), so a partial selection cannot be discarded because "it closes". What a partial selection $S$ can offer is the necessary condition of Lemma A for the bases above it: the times that no class of $S$ can hit at level 2, at either parity, must be hit by the $s$ remaining classes. A class can hit a fraction $2/9$ of the times ($k=17$), so after $d$ classes about $(7/9)^d$ of the $h$ times remain, and the times that exactly one class can hit are split by its parity. At $d=11$ (where the tree is, §1) this is about $1.5\,m$ times against a capacity of $6m$ for the six remaining classes: no cut. The condition only bites with 15 or more classes selected, where 0.4% of the nodes are. Level 2 is therefore applied after the generator (`closefam`), not inside it.
- **More orbit symmetry (heuristic).** The unit group is the whole symmetry used by the cascade, and `engine17.c` already keeps one representative per unit orbit of covers. For partial selections: at level 0 a selection survives only if no unit translate of it contains an earlier root candidate, which leaves the translates with the least root index; level 1 breaks most remaining ties. `engine17.md` §8 measured no gain from levels beyond the second at $k=17$. Not pursued.
- **Weight-round schedules (computed).** Shard 100 of 512 at $p=359$ ($64.4\cdot10^6$ nodes, 66.7 s): more rounds at depths up to 8, 9, 10 (`E17_DTOP`, 8 to 30 rounds): 59.7 to 77.7 s; 8 rounds everywhere: $43.0\cdot10^6$ nodes, 71.0 s; 2 rounds: $103\cdot10^6$ nodes, 72.9 s; smaller steps with 6 rounds: 84.4 s. Nothing better than the default by more than 10%.
- **The linear-programming limit (computed).** S359 with 4 / 16 / 60 / 200 rounds per node: $6.76$ / $3.26$ / $1.99$ / $1.58\cdot10^6$ nodes in 7.1 / 9.5 / 16.3 / 35.0 s. S719 with 4 / 8 / 16 / 32 / 64 rounds: $17.2$ / $7.4$ / $4.3$ / $3.5$ / $3.2\cdot10^6$ nodes in 23.0 / 21.2 / 21.8 / 24.4 / 28.7 s. A perfect bound would give 4 to 5 times fewer nodes; rounds as they are cost as much as they save.
- **A faster top-$s$ scan (failed).** Idea: one vector pass keeps the classes with gain above a hint (the previous threshold minus a margin), then a scalar selection on those few. With margins of $1/8$ to $1/64$ the pass keeps 16 to 22 classes on average (the top gains are flat) and 0.1% to 28% of the scans have to be repeated: 8.2 to 9.2 s on S359 against 7.1 s. The bitwise search of `engine17.c` stays.
- **Bound before orbit rules (failed).** Testing (B) on a child before `orderly_add`/`forward` gives the same tree (the test uses a superset of the child's allowed set) and saves the orbit rules for the $1.86\cdot10^6$ children cut at once, but costs a second scan for every other child: 7.8 s against 7.1 s on S359.
- **Root time (no effect).** Full tree at $(14,251)$, $135.70\cdot10^6$ nodes by default (root time $m+1=17$): root time 30, 60, 90, 125 give $133.9$, $135.1$, $136.4$, $134.9\cdot10^6$.
- **Tie-break of the branching time by weight (small).** Among the times with the fewest coverers, the one with the smallest weight: $128.2\cdot10^6$ nodes at $(14,251)$ ($-5.5\%$); the largest weight: $147.1\cdot10^6$ ($+8.4\%$). Not adopted.
- **A gain-aware branching rule (failed; `E17B_BRULE=1`).** Score of a time = number of coverers $+\ \beta\,\times$ number of coverers whose gain is at least $\mathit{del}+(\mathit{thr}-\mathit{del})\alpha/4$ ($\mathit{del}$ the threshold of (E), $\mathit{thr}$ the $s$-th largest gain). For $(\alpha,\beta)\in\{(4,7),(2,7),(4,2),(2,2)\}$: S719 $21.7$, $19.3$, $20.2$, $18.0\cdot10^6$ nodes (default $17.2$); S359 $9.96$, $7.57$, $8.53$, $7.09\cdot10^6$ (default $6.76$). "Fewest coverers" is better.
- **Sibling start with the parent's weights on the re-opened times (limited; `E17B_SIB=1`).** S359: $5.66\cdot10^6$ nodes; S719: $15.5\cdot10^6$ nodes and no time gain. With more rounds it is worse than no sibling start (S719, 8 rounds: $1.31\cdot10^6$ nodes with 10 classes cut, against $2.43\cdot10^6$): the re-opened times carry untuned weights. `E17B_SIB=2` (§4) repairs exactly this.
- **Cousin start (failed; `E17B_SIB=3`).** The first child of a node starts from the weights tuned under the children of the node's previous sibling, rescaled. S719: $15.9\cdot10^6$ nodes against $9.2\cdot10^6$ for `E17B_SIB=2` alone.
- **Compacting the class vectors to the allowed classes (not coded).** On entry to a node with 10 or 11 selected classes the allowed set has 100 to 110 of 179 classes at $p=359$ and about 206 of 359 at $p=719$: at most a factor 1.6 on the vector width, for the scans and updates only.
- **Levels 2 and 3 only (superseded).** The first version of `closefam` stopped at level 3. At $p=173$ four shards (of 32768, depth 5; $5.3\cdot10^6$ bases) took 1726 s of wall time, nearly all of it `xcascq` on the 0.3% of the bases that close at level 9 (about 0.13 s each). This is why level 9 was added (§2.4).

## 9. Not done

- **Levels 18 and 36** stay with `xcascq`. Below about $p=135$ many bases close there; the gates 127 and 131 remain out of reach for that reason (§7).
- **A faster level-9 search.** `rec9()` takes about 2 ms per base that reaches level 9 at $p\approx150$ (several level-3 leaves each); below $p=200$ this is most of `closefam`'s time. No tuning was done.
- **A full gate with the new pipeline (done for $p=251$ after the first version of this note, §5a).** Not done for any other gate.
- **Level one at large $p$** is still four fifths of the remaining cost (§7). The linear-programming limit of the bound is about 5 times fewer nodes at $p=719$ (§1); `engine17b` gets part of it. A dual method that needs about one round per node instead of two to four would be worth another factor of about 2.
- No formal verification of Lemmas A–C.

## 10. Files and reproduction

`computations/lonely-runner/engine17b/`:

| file | what |
| --- | --- |
| `closefam.c` | exact level-2 and level-3 closure per cover family (§2–3) |
| `engine17b.c` | `engine17.c` with the sibling start (§4) and the switches of the failed variants (§8) |
| `run_gate_e17b.sh` | the gate pipeline; `GEN=a` (default) uses `engine17/engine17.c` unchanged, `GEN=b` uses `engine17b.c`; records the source hashes and refuses to resume after a change |
| `verify_sample_b.py`, `shard_check_b.py` | re-check of the sampled bases and per-shard checks; the shard records have the fields of `gate251/shard_check.py`, so `gate251/summarize.py` reads them |
| `compare_records.py` | shard-by-shard comparison of two work directories |
| `compare_gate_totals.py` | totals comparison of a full run with a stored gate whose shards do not line up (§5a) |
| `bench_gen.sh` | timing slices of `engine17.c` against `engine17b.c` (§6) |
| `sample_times.py`, `gate_cost_b.py` | `closefam` on the stored samples of `midp17`, and the cost model of §7 |
| `test_engine17b.py` | the tests of §5 |
| `results/` | comparison records (also the full gate 251 of §5a), timing slices, cost-model output (default policy and `L9EVERY=0`) |

Build: `gcc -O3 -march=native -o closefam closefam.c`; `gcc -O3 -march=native -DWFIX=n -o engine17b engine17b.c -lm` with $n=\lceil((p-1)/2+1)/64\rceil$.

Reproduce a gate: `engine17b/run_gate_e17b.sh WORKDIR P` (resumable; `LO=a HI=b` for a range; `GEN=b` for the new generator, which needs `DEPTH` $<$ `E17B_HDEPTH`; `L9EVERY=n` re-checks the first 100 level-9 closures of a shard and then every $n$-th, default 1, and `L9EVERY=0` needs `L9ZERO_OK=1`), then `python3 -I gate251/summarize.py WORKDIR/pP OUT`.
