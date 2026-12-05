# Lonely runner: a multi-step flag bound for 18 runners, reconstructed from Silver's Lean statements and proved independently

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/silver-bound-reconstruction.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Reviewed (2026-12-05).** Written by a research agent. An independent referee agent re-checked Lemmas D, S and S′ step by step (with an exact random-lattice test of Lemma D), the exhaustiveness of the scenario table (brute force over 4000 random linear matroids), Theorem G, Lemma W (Barthe's theorem cited, not re-proved), Lemma 3.4 and Proposition 6.1, and re-derived all ten steps of the main chain with its own code at 40 digits. No error was found. The coordinator restated Theorem C below, which first read as if valid for any $D$. **Second review (2026-12-05), Lemma F and §6.4:** the same referee checked Lemma F prime by prime (brute force shows the constant $\beta_p(k)$ is attained, so it cannot be improved), checked that it replaces the old waste inequality everywhere it is used, and re-derived all four chains of §6.4 with its own code (smallest Lemma E margin $0.0045$). No error. It also found that the floor $571.4216$ comes from bounding $\Psi$ on 2000 cells: finer grids give a lower floor in floating point, so "the floor" is a property of this code, not of the scenario table.

Scope: the product bound for $\mathrm{LRC}(17)$ (18 runners). D. H. Silver's preprint (Zenodo 10.5281/zenodo.24641893, record 24662550, v1.0.1, unrefereed) claims $\ln\prod v<561.98$ through seven stages whose key results are not stated (`silver-audit-bound.md`). This note

1. reconstructs, from his Lean statements, precise statements of the results that can be reconstructed, and proves them in our notation (§2–§5);
2. supplies the two pieces that the archive leaves as hypotheses: the determinant inequality behind his "Lemma X" (our Lemma D) and a complete case analysis over all matroids of the flag subspaces (our scenario table, §4);
3. assembles them into a **gate-conditional** bound with exact arithmetic (§6): if the forced divisor $\operatorname{lcm}(2,\ldots,18)$ and a set of gate primes with $\sum\ln p\ge563.93$ divide $\prod v$ for every primitive counterexample, then $\mathrm{LRC}(17)$ holds. The corresponding target of our relation-rank framework is $634.88$.

How his material was used: the paper and the source tarball were downloaded fresh from Zenodo (MD5 `ab31d2de…` and `a77ddfd1…`, as listed by the Zenodo API) into a scratch directory and read as data. None of his code was run and his Lean project was not built. Every idea taken from him is attributed where it is used. All proofs below are ours, and all numbers come from our own code, `computations/lonely-runner/bound/multistep/`.

Labels follow `README.md`: **proved**, **computed (exact)**, **numerically cross-checked** (floating point, proves nothing), **heuristic**, **failed**.

## 0. Summary

| item | value | label |
| --- | --- | --- |
| Theorem G (weighted rounding), Lemma 3.4 (pinned class), Lemma 4.1 (flat sizes), Lemma R (trace subtraction) | statements reconstructed from Silver's Lean files; proofs written out in our notation | **proved** (§3, §4) |
| Lemma W (torus margins) | Allikvere's affine density lemma; uses Barthe's theorem | proved **given Barthe's theorem** (cited); the step is missing from Silver's Lean files (§1, G9) |
| **Lemma D** (a parallel class makes the partial determinant large) | $\prod_{i\le j}t_i\ge\rho_C/(d^2Q_j)\ge\rho_C/(d^22^j)$. This is the inequality `hprod` that Silver's `lemma_X1_mass` takes as a hypothesis | **proved; new** (§5.1) |
| **scenario table** (Theorem 4.2) | for every matroid of $V_j$, classified by its largest parallel class: a proved radius at every level | **proved**; table **computed (exact)** (§4) |
| **Lemmas S and S′** (a light class makes $\prod v$ small) | self-contained replacements for Silver's Lemma X (X2), (X3) | **proved; new** (§5.2) |
| **Theorem C, gate-conditional target** with $D=\operatorname{lcm}(2,\ldots,18)$, prior $651.2030$ | closes at $T=580.25$: **gate target $563.928781$** (was $634.881845$); $89$ gates in the model of `gate_set.py` (was $99$) | **proved** given the inputs listed in §6.3; computed in exact and interval arithmetic; reviewed 2026-12-05 |
| the same from the plain flag bound $686.6029$ as prior (no relation-rank input) | closes at $T=581$: gate target $564.678781$ | same |
| the same with $D=4\operatorname{lcm}(2,\ldots,18)$ (forced $2^6$) | closes at $T=582$: gate target $564.292486$. A larger divisor does not help here | same, plus `forced-divisor17.md` |
| **Lemma F (refined waste inequality), new 2026-12-06, reviewed** | the forced divisor enters the bound for the gcd of a class: $(k-1)\ln d<B-T+\sum_{p\mid D}\beta_p(k)\ln p$, with at most $3\ln2+\ln3$ in place of $\ln D$ for $D=\operatorname{lcm}(2,\ldots,18)$ | **proved** (§5.4); brute-force checked |
| **Theorem C′ with Lemma F** (§6.4), reviewed | every chain now reaches the floor: $T=571.41$. **Gate target $555.088781$** with $D=\operatorname{lcm}(2,\ldots,18)$; **$553.009339$** with $D_7=2^7\cdot3^2\cdot5\cdot7\cdot11\cdot13\cdot17$ (forced $2^7$, `forced-divisor17.md`); **$550.812115$** with $2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ (forced $3^4$, computed and reviewed, `forced-divisor17-odd.md`) | **proved** given the same inputs and the divisor named: $2^7$ and $3^4$ are on main (computed, no hypotheses); computed in exact and interval arithmetic |
| floor of this code | with $\Psi$ bounded on a grid of 20000 cells (exact rationals), $\ln\prod v<571.404458$ is the best any chain can give ($T>571.40$). With 2000 cells it was $571.4216$. The true floor of the scenario table is at most this; how much lower is not known | computed (exact) |
| Silver's claim, for comparison | $561.98$ with $D_2$: target $540.69$, conditional on his 91 gates | from his paper; not verified |
| Theorems K, P, P1, Lemma PB | not stated anywhere in the archive | **not reconstructed** |
| statements of Silver's found false | none | — |

**What "gate-conditional" means.** The statement proved is of the following form, for an explicit number $T$.

> **Theorem C.** Assume $\mathrm{LRC}(m)$ for $m\le16$ and the inputs of §6.3. Let $P$ be a finite set of primes $p > 18$ such that every $p\in P$ divides $\prod v$ for every primitive counterexample $v$ to $\mathrm{LRC}(17)$. If $\sum_{p\in P}\ln p\ge 563.928781$, then $\mathrm{LRC}(17)$ holds.

Here the forced divisor $D=\operatorname{lcm}(2,\ldots,18)$ is built into the number $563.928781 = T-\ln D$ with $T = 580.25$ (§6.3, precise form). **A larger forced divisor must not be subtracted from this target.** The chain of §6 depends on $\ln N_L$, the gate part, and not on $\ln D$. With $D' = 2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ the same greedy chain search closes at $563.93$ but stalls at $563.68$ and below, including at $563.93-\ln 72$ (referee check, 2026-12-05). A stall is not a proof that no chain exists, but no lower target is claimed. The statement stays valid with any larger forced divisor, since $\operatorname{lcm}(2,\ldots,18)$ divides it. *(Update 2026-12-06: with the refined waste inequality, Lemma F of §5.4, the forced divisor does count; see Theorem C′ in §6.4, where each target is tied to its divisor. The warning stands for the number $563.928781$ and the chains of §6.3.)*

So $T-\ln D$ is a gate target in exactly the sense of the table in `problems/lonely-runner.md`: it is the amount of $\sum\ln p$ that the gates have to supply. The difference from the earlier rows is that Theorem C is not derived from an unconditional inequality $\ln\prod v<T$. The proof uses the divisibility by the gate primes inside the argument, through the waste inequality (§5.3). This is the same logical shape as the last stage of Silver's argument (`silver-audit-bound.md` §1.3, finding G7), and it is not circular: the gate certificates prove $p\mid\prod v$ without any product bound.

**What is not achieved.**

- Silver's Theorems K, P, P1 and Lemma PB have no statement anywhere in the archive beyond one line each (§1). They cannot be reconstructed, and nothing here is evidence for or against them.
- His number $561.98$ is not reproduced. Our scenario table is coarser than his unpublished cell table must be (§7).
- No result of his was found to be false.

## 1. What the archive states, and what it leaves open

File names are in `lonely-runner/lean/LRC17/LonelyRunner/` of the archive. "Stated" means that a Lean statement exists; whether the Lean project builds was not checked.

| his name | where | content, in our notation | status in the archive | here |
| --- | --- | --- | --- | --- |
| weighted rounding core (paper Lemma A.6; `rounding_core`) | `ProductBound.lean`, paper App. A.5 | the minimal-norm representative of a rounding error has $\lvert y_k\rvert\le\lVert y\rVert\sqrt{c_k}$ | stated and proved | Lemma 3.1 |
| Theorem G (T1) | `FlagBound.lean:368`, `NearestPlane.lean:425` | a point of $V_j$ with margins $g+R\sqrt{c_k}$ gives $T_j>4R^2$ | proved, **given** the margin point (hypothesis `hmargin`) | Theorem G, §3 |
| Lemma W+ | `TorusPoints.lean` | points of the independence polytope of $M(V)$ are realised as torus margins | proved for $0/1$ bases, for leverage scores of positive weights, and closure under limits. **No theorem in the archive derives it for a general point of the polytope**; the step from leverage scores to the whole polytope (Barthe's theorem) is absent | Lemma W, §3.2, citing Barthe as Allikvere does |
| Lemma L3+ and Theorem G (T3w) | `TorusPoints.lean:1497`, `:1516`, `FlagBound.lean:472` | one parallel class is given a lonely time by $\mathrm{LRC}(k)$; the rest is handled in the contraction | proved, **given** torus margins on the contraction | Lemma 3.4 |
| budget test (paper Lemma A.7), tables | `Budget.lean`, `BudgetTables.lean` | $2gk+2R\sqrt{2k\min(\rho,j)}\le\rho$ for flats of size $k$, rank $\rho$ | proved as arithmetic; that it covers every matroid, with several classes and coloops, is not in the archive (finding G8) | scenario table, §4 |
| T7 | `RppBound.lean:1915` | a proper flat of rank $\rho$ of the coloop-free part has at most $n-j-2+\rho$ elements | proved | Lemma 4.1 |
| Lemma $R^{++}$ | `RppBound.lean` §1–§2 | the trace on a set is at most its rank minus its weight share; $q$ is concave in $u^2/q$ | proved as general lemmas; where it is applied is not published | Lemma R, §4.3 |
| Lemma X (X1) | `NearestPlane.lean:1329` | a parallel class of gcd $d$ at level $j$ with $T_j\le F$ has weight share $\rho_C\le d^22^j(F/j)^j/\eta^2$ | the key inequality `hprod` ($\eta^22^{-j}\rho_C/d^2\le\prod_{i\le j}t_i$) is a **hypothesis**; no derivation in the archive | **Lemma D, §5.1: proved, with $\eta=1$** |
| Lemma X (X2), (X3) | `FlagBound.lean:572`, `NearestPlane.lean:1382` | a light class makes the shape factor small | proved, relative to an unpublished constant `pref` | Lemma S, §5.2 (our own, self-contained form) |
| waste inequality (paper Lemma A.5) | `Waste.lean` | $\prod v\ge g^{m-1}N_L$ | proved | §5.3 |
| heavy-class closure | `NearestPlane.lean:1629` | waste and Lemma X exclude a class for every $d$ | proved from its hypotheses | §5.3, Lemma E |
| staged closure (paper Lemma A.8), PB → PD | `Staged.lean`, `RppBound.lean:1549` | iterate "assume $L\ge B$, improve thresholds, conclude $L<B'$" | proved as abstract statements; never instantiated at $K=17$ | Theorem C, §6 |
| relation bound R, relation cells | `StagedBounds.lean` (interface only) | rank-4 cell values (`silver-audit-bound.md` §2.2) | one cell for $K=16$ | not used here |
| **Theorem K** | none | "kernel-torus LP certificates" (archive `README.md`, one line) | **no statement** | not reconstructed |
| **Theorems P, P1** | none | "prefix gcd rounding", "closing case (b) by rounding" (README and paper §4.1, one line each) | **no statement** | not reconstructed |
| **Lemma PB** | none | the name of the prime-free first stage of the two-stage closure (`RppBound.lean:1527`, `stage1_pb_bound`); its content at $K=17$ is the unpublished cell table | **no statement** | not reconstructed |

New observations about the archive, beyond `silver-audit-bound.md`:

- **(G9) Lemma W+ is not proved in Lean for the points that are used.** `HasTorusMargins` is established for indicator vectors of bases (`hasTorusMargins_of_matroid_base`), for leverage-score vectors of positive weights (`hasTorusMargins_of_positive_weights`), and it is closed under limits (`hasTorusMargins_of_tendsto`). `indep_polytope_le_convex_bases` shows that a point of the independence polytope is dominated by a convex combination of bases. But the set of realisable margin vectors is not shown to be convex, and no theorem concludes `HasTorusMargins V ℓ` for a general $\ell$ in the polytope. `theorem_G_T1` and `lemma_L3_plus` take the margins as hypotheses. The mathematical statement is true (Lemma W below; it needs Barthe's theorem, which is not formalised there).
- **(G8, sharpened) The inequality `hprod` of Lemma X is true.** Lemma D proves it with $\eta=1$.
- The search for "Theorem K", "Theorem P", "P1", "Lemma PB", "case (b)" over all `.lean`, `.tex`, `.md`, `.json`, `.py`, `.sh` files of the source tarball finds only the one-line mentions quoted in the table.

## 2. Setting and notation

As in `bound.md` §2 and `problems/lonely-runner.md`, Approach 11.

- $n=17$ in the application; the lemmas hold for all $n\ge3$. $g=\tfrac1{n+1}$. $\lVert x\rVert$ is the distance from the real number $x$ to $\mathbb Z$.
- $v\in\mathbb Z^n_{>0}$ is a primitive counterexample to $\mathrm{LRC}(n)$: every real $\tau$ has some $k$ with $\lVert\tau v_k\rVert<g$. Assuming $\mathrm{LRC}(m)$ for $m<n$, the $v_k$ are distinct.
- $u=v/\max v$, $q_k=1+2u_k-u_k^2\in(1,2]$, $x_k=u_k^2/q_k\in(0,\tfrac12]$.
- The **star inner product** on $\mathbb R^n$ is $\langle x,y\rangle_*=\sum_kx_ky_k/q_k$. $W=\lVert v\rVert_*^2=\sum_kv_k^2/q_k$, and $w_k=(v_k^2/q_k)/W=x_k/\sum_lx_l$ is the **weight share** of coordinate $k$; $w_F=\sum_{k\in F}w_k$.
- $\pi(x)=x-\frac{\langle x,v\rangle_*}{W}v$ is the star-orthogonal projection off $v$.
- $H=v^\perp$, $P$ the Euclidean projection onto $H$, $\Lambda=P\mathbb Z^n$, $d=n-1$, and $E=PQ^{1/2}B_2^n$. By Lemma 3.2 of Approach 11, $\lVert Px\rVert_E=\min_\tau\lVert x-\tau v\rVert_*=\lVert\pi(x)\rVert_*$. So $Px\mapsto\pi(x)$ is an isometry from $(H,\lVert\cdot\rVert_E)$ onto $(v^{\perp_*},\lVert\cdot\rVert_*)$.
- $b_1,\dots,b_d$ is a Korkine–Zolotarev basis of $\Lambda$ for $E$, $t_i=\lVert b_i^*\rVert_E^2$, $T_j=t_1+\dots+t_j$, and $z_i\in\mathbb Z^n$ are lifts, $Pz_i=b_i$.
- For $1\le j\le d-1$: $V_j=\operatorname{span}(v,z_1,\dots,z_j)$, of dimension $j+1$, rational. $L_j=\pi(V_j)=V_j\cap v^{\perp_*}$, of dimension $j$.
- $M(V)$ is the linear matroid of the coordinate functionals on a subspace $V\subseteq\mathbb R^n$: $r_V(F)=\dim V|_F$ for $F\subseteq[n]$. Because $v\in V_j$ has no zero coordinate, $M(V_j)$ has no loops. A **coloop** is a $k$ with $e_k\in V$. A **parallel class** is a maximal set $C$ with $r_V(C)=1$, that is, a maximal set on which every vector of $V$ is proportional to $v_C$.
- **Leverage weights.** $c_k=c_k^{(j)}=\max\{y_k^2:y\in L_j,\ \lVert y\rVert_*\le1\}$ and $h_k=c_k/q_k$.
- Known thresholds: $T_j>B_j=4\bigl(\tfrac1{n+1-j}-g\bigr)^2$ (Allikvere, Prop. 3.4), $T_{d-1}>B'_{d-1}$ (Lemma H), $t_{i+1}\ge\tfrac34t_i$.
- $P(u)=\prod_ku_k^2\big/\bigl(\prod_kq_k\cdot\sum_kx_k\bigr)^n$. Since $\prod_{i\le d}t_i=\det\nolimits_E(\Lambda)^2=1/(\prod q_k\cdot W)$,
$$\Bigl(\prod_kv_k\Bigr)^2=\frac{P(u)}{\bigl(\prod_{i\le d}t_i\bigr)^n}.\tag{2.1}$$
  The plain flag bound is (2.1) with $\prod t_i\ge K_n$ and $P(u)\le(r_n/n)^{2n}$, $r_{17}=951/2000$ (`bound.md` §3).

**Facts about $h$.** Put $x'=Q^{-1/2}x$, so that the star product becomes the Euclidean one. Let $\Pi_V$, $\Pi_L$ be the Euclidean orthogonal projections onto $V'=Q^{-1/2}V_j$ and $L'=Q^{-1/2}L_j$. Then

- (h1) $h_k=(\Pi_L)_{kk}$, because $\max\{(y'_k)^2:y'\in L',\lvert y'\rvert\le1\}=\lvert\Pi_Le_k\rvert^2=(\Pi_L)_{kk}$ and $y_k^2=q_k(y'_k)^2$.
- (h2) $\Pi_L=\Pi_V-v'v'^{\top}/\lvert v'\rvert^2$, because $L'=V'\cap v'^{\perp}$ and $v'\in V'$. Since $(v'_k)^2/\lvert v'\rvert^2=w_k$, this gives $h_k=(\Pi_V)_{kk}-w_k$. (This is the core of Silver's Lemma $R^{++}$.)
- (h3) For every $F$: $\sum_{k\in F}(\Pi_V)_{kk}\le r_V(F)$ and $\sum_{k\in F}h_k\le r_{L_j}(F)\le\min(r_V(F),j,\lvert F\rvert)$. Proof: with $D_F$ the coordinate projection, $\sum_F\Pi_{kk}=\operatorname{tr}(D_F\Pi D_F)$, and $D_F\Pi D_F$ is positive semidefinite with eigenvalues at most $1$ and rank at most $\dim D_F(\text{range of }\Pi)$.
- (h4) $0\le h_k\le1-w_k$ and $c_k\le q_k(1-w_k)<2$.

## 3. Theorem G: weighted rounding with torus margins

### 3.1 The rounding step

**Lemma 3.1 (weighted rounding core; Silver, paper Lemma A.6).** For $y\in L_j$ and every $k$: $\lvert y_k\rvert\le\lVert y\rVert_*\sqrt{c_k}$.

*Proof.* This is the definition of $c_k$. ∎

**Theorem G (Silver's Theorem G (T1), `theorem_G_T1_tSum_gt`).** Let $1\le j\le d$ and $R\ge0$. If there is $s\in V_j$ with
$$\lVert s_k\rVert\ge g+R\sqrt{c_k}\qquad\text{for all }k,$$
then $T_j>4R^2$.

*Proof.* Suppose $T_j\le4R^2$. $Ps$ lies in $\operatorname{span}(b_1,\dots,b_j)$. Nearest-plane rounding (Babai; step 3 of Prop. 3.4 in Approach 11) gives integers $k_i$ with $\lVert P(s-\sum_{i\le j}k_iz_i)\rVert_E\le\tfrac12\sqrt{T_j}\le R$. Put $x=s-\sum k_iz_i\in V_j$ and $y=\pi(x)\in L_j$. Then $\lVert y\rVert_*=\lVert Px\rVert_E\le R$ and $x-y=\tau v$ for a real $\tau$. For every $k$, since $\sum k_iz_i\in\mathbb Z^n$,
$$\lVert\tau v_k\rVert=\lVert s_k-y_k\rVert\ge\lVert s_k\rVert-\lvert y_k\rvert\ge g+R\sqrt{c_k}-R\sqrt{c_k}=g$$
by Lemma 3.1. So $\tau$ is a lonely time, a contradiction. ∎

*Remark.* Allikvere's Prop. 3.4 is the case of the uniform margin $\tfrac1{n+1-j}$, with $E\subseteq D$ in place of Lemma 3.1. The gain of Theorem G is that $\sum_kc_k\le2j$ (h3), while the uniform version pays the full error in all $n$ coordinates. Nothing in Theorem G uses that the basis is reduced.

*Numerical cross-check.* The statement makes sense for any integer vector $v$ if $g$ is replaced by any $g'$ above the true loneliness of $v$. `numeric_checks.theorem_G_ratios` computes, for 55 vectors with $4\le n\le7$, the exact loneliness, a reduced basis, the true $c_k$ and the true matroid, and the largest $R$ for which Lemma W below supplies the margins. $T_j>4R^2$ holds in all 89 cases (smallest ratio $3.79$). With the rounding term halved (margins $g'+\tfrac12R\sqrt{c_k}$) the same inequality fails in one case (ratio $0.95$), so the test detects a wrong constant (`test_theorem_G_end_to_end_numeric`).

### 3.2 Torus margins

**Lemma W (affine density; Allikvere's affine density lemma, Silver's Lemma W+).** Let $V\subseteq\mathbb R^n$ be a rational subspace and $\ell\in\mathbb R^n_{\ge0}$ with
$$\sum_{k\in F}\ell_k\le r_V(F)\qquad\text{for every }F\subseteq[n].\tag{3.1}$$
Then for every $x_0\in\mathbb R^n$ there is $\theta\in x_0+V+\mathbb Z^n$ with $\lVert\theta_k\rVert\ge\ell_k/2$ for all $k$.

*Proof (as in Allikvere, arXiv:2609.02604v2, affine density lemma; checked by reading in `bound.md` §4, re-derived here except for the cited theorem).*

1. *Shortest vector.* Let $a\in\mathbb R^n_{>0}$, $U=V^\perp$, $W_a=\{(a_ku_k)_k:u\in U\}$, with the inner product $\langle x,y\rangle_a=\sum x_ky_k/a_k$ and projection $\Pi_a$ onto $W_a$. The set $\{\Pi_a(b+z):z\in\mathbb Z^n\}$, $b=\tfrac12\mathbf 1-x_0$, is the image of a coset of a lattice (because $U$ is rational, $\ker\Pi_a=V$ is rational and $\Pi_a\mathbb Z^n$ is discrete), so it has an element $\delta=\Pi_a(b+z_0)$ of minimal norm. Comparing with $\delta\pm\Pi_ae_k$ gives $2\lvert\langle\delta,\Pi_ae_k\rangle_a\rvert\le\lVert\Pi_ae_k\rVert_a^2$, that is $\lvert\delta_k\rvert\le p_k/2$, where $p_k=a_k\lVert\Pi_ae_k\rVert_a^2$ is the leverage score of $W_a$.
2. *The point.* $\theta=\tfrac12\mathbf 1-\delta$ satisfies $\theta-x_0+z_0=(b+z_0)-\Pi_a(b+z_0)\in W_a^{\perp_a}=U^\perp=V$, and $\lVert\theta_k\rVert\ge\tfrac12-\tfrac{p_k}2$.
3. *Which margins occur.* $1-p_k$ is the $k$-th leverage score of the subspace $\{(a_k^{-1/2}y_k)_k:y\in V\}$. By Barthe's theorem (F. Barthe, *Invent. Math.* 134 (1998); the form used is: the closure of the set of leverage-score vectors of $\operatorname{diag}(\lambda)V$, $\lambda\in\mathbb R^n_{>0}$, is the base polytope of $M(V)$; this is the citation on which Allikvere's lemma rests, and we did not re-prove it), every point of the base polytope $\{\ell\ge0:\ (3.1),\ \sum_k\ell_k=\dim V\}$ is a limit of such vectors.
4. *Limit.* $(x_0+V+\mathbb Z^n)/\mathbb Z^n$ is compact because $V$ is rational, so the set of realisable margin vectors is closed.
5. *Domination.* Every $\ell$ with (3.1) is dominated coordinatewise by a point of the base polytope (Edmonds; greedy raising of coordinates, using submodularity of $r_V$). ∎

*Numerical cross-check.* For 25 random rational planes in $\mathbb R^4$ and random $\ell$ scaled to $0.9$ of the boundary of (3.1), a grid search finds the point (`test_torus_margin_lemma_on_rank_two_subspaces`). The lemma is only sufficient: for $V=\operatorname{span}(\mathbf 1,(0,1,2,3))$ the point $\tfrac12\mathbf 1$ does better.

It suffices to check (3.1) on flats, because $\ell\ge0$ and the closure of $F$ has the same rank.

**Corollary 3.3.** If $\ell_k=2g+2R\sqrt{c_k}$ satisfies (3.1) for $V=V_j$, then $T_j>4R^2$.

*Proof.* Lemma W with $x_0=0$ gives $\theta=s+z$, $s\in V_j$, $z\in\mathbb Z^n$, and $\lVert s_k\rVert=\lVert\theta_k\rVert$. Apply Theorem G. ∎

### 3.3 Pinning a parallel class

**Lemma 3.4 (Silver's Lemma L3+ with Theorem G (T3w)).** Assume $\mathrm{LRC}(k)$. Let $C$ be a parallel class of $M(V_j)$ with $k$ elements, and $\ell\in\mathbb R^{[n]\setminus C}_{\ge0}$ with
$$\sum_{i\in G}\ell_i\le r_{V_j}(G\cup C)-1\qquad\text{for every }G\subseteq[n]\setminus C.\tag{3.2}$$
Then there is $s\in V_j$ with $\lVert s_c\rVert\ge\tfrac1{k+1}$ for $c\in C$ and $\lVert s_i\rVert\ge\ell_i/2$ for $i\notin C$. Hence, if $R\sqrt{c_c}\le\tfrac1{k+1}-g$ on $C$ and $\ell_i=2g+2R\sqrt{c_i}$ off $C$ satisfies (3.2), then $T_j>4R^2$.

*Proof.* Write $v_C=d\,m$ with $d=\gcd(v_C)$; the $m_c$ are distinct positive integers. $\mathrm{LRC}(k)$ gives $x$ with $\lVert xm_c\rVert\ge\tfrac1{k+1}$. Put $x_0=(x/d)v\in V_j$. The subspace $V'=\{y\in V_j:y_C=0\}$ is rational and $r_{V'}(G)=r_{V_j}(G\cup C)-r_{V_j}(C)$ (contraction). Lemma W for $V'$, translate $x_0$ and the margin vector that is $\ell$ off $C$ and $0$ on $C$ gives $\theta=x_0+y+z$. On $C$, $\theta_c=xm_c+z_c$. Take $s=x_0+y\in V_j$ and apply Theorem G. ∎

## 4. The scenario table: every matroid at every level

Silver's budget test asks for (3.1) with the worst-case bound $\sum_F\sqrt{c_k}\le\sqrt{2\lvert F\rvert\min(\rho,j)}$. The archive does not contain the argument that the test, with one class pinned, covers every matroid (finding G8). This section gives such an argument. It is coarser than his cells: it classifies the matroid only by the size $k_1$ of its largest parallel class.

### 4.1 Sizes of flats

**Lemma 4.1 (Silver's T7, `proper_flat_card_le`).** Let $S$ be the set of coloops of $M(V_j)$, $s=\lvert S\rvert$, and $E'=[n]\setminus S$. Then $r(E')=j+1-s$, and every $F\subseteq E'$ with $r(F)<r(E')$ has
$$\lvert F\rvert\le n-j-2+r(F).$$

*Proof.* $M(V_j)$ is the direct sum of $M|E'$ and $s$ coloops, and $M|E'$ has no coloop. Contract $F$ in $M|E'$. The contraction has rank $r'=r(E')-r(F)\ge1$ on $E'\setminus F$, its loops are the elements of the closure of $F$, and it has no coloop (a coloop of a contraction is a coloop of the matroid). A matroid of rank $r'\ge1$ without coloops has at least $r'+1$ non-loops: a basis has $r'$ elements, and if there were no other non-loop every basis element would be a coloop. So $\lvert E'\setminus F\rvert\ge r'+1$, that is $\lvert F\rvert\le(n-s)-(j+1-s-r(F))-1$. ∎

Checked by brute force on 300 random matroids with planted classes and coloops (`test_T7_flat_bound_on_random_matroids`).

Consequences, for $1\le j\le d-1$. Either $s=j$, and then $E'$ is one parallel class with $n-j$ elements (the **giant** scenario). Or $s\le j-1$, $r(E')\ge2$, every parallel class has at most $n-j-1$ elements, and a proper flat of rank $\rho$ in $E'$ has at most $n-j-2+\rho$ elements.

### 4.2 The radius of a set

**Lemma R (trace subtraction; Silver's Lemma $R^{++}$, our statement and proof).** Let $F\subseteq[n]$, $k=\lvert F\rvert$, $r_{V_j}(F)\le\rho$ and $\sum_{i\in F}h_i\le m$. Then
$$\Bigl(\sum_{i\in F}\sqrt{c_i}\Bigr)^2\le\Psi(k,\rho,m):=\min\Bigl(2km,\ \sup_{0<u\le1}k\,q(u)\min\Bigl(m,\ \rho-\frac{k\,x(u)}{k\,x(u)+(n-k)/2}\Bigr)\Bigr),$$
with $q(u)=1+2u-u^2$, $x(u)=u^2/q(u)$. In particular $c_i\le\Psi(1,1,1)<2$ for every $i$.

*Proof.* By Cauchy–Schwarz, $(\sum_F\sqrt{q_ih_i})^2\le(\sum_Fq_i)(\sum_Fh_i)$. The plain bound is $\sum_Fq_i\le2k$.

For the second bound, by (h2) and (h3), $\sum_Fh_i=\sum_F(\Pi_V)_{ii}-w_F\le\rho-w_F$. Let $\bar x=\tfrac1k\sum_Fx_i$. Since $x_i\le\tfrac12$ off $F$, $w_F=\frac{k\bar x}{k\bar x+\sum_{i\notin F}x_i}\ge\frac{k\bar x}{k\bar x+(n-k)/2}$.

$q$ is a concave function of $x$ on $(0,\tfrac12]$: with $x'(u)=2u(1+u)/q^2$ and $q'(u)=2-2u$, $\frac{dq}{dx}=\frac{(1-u)q^2}{u(1+u)}=:G(u)$, and $(\ln G)'=-\frac1{1-u}-\frac1u-\frac1{1+u}+\frac{4(1-u)}q<0$ on $(0,1)$, because $\frac1u+\frac1{1-u}\ge4>\frac{4(1-u)}q$. As $x$ increases with $u$, $dq/dx$ decreases in $x$. By Jensen, $\sum_Fq_i\le k\,q(\bar u)$ with $x(\bar u)=\bar x$. So the left side is at most $k\,q(\bar u)\min(m,\rho-\frac{kx(\bar u)}{kx(\bar u)+(n-k)/2})$. ∎

*Size of the gain.* $\Psi(10,2,2)\le30.3$ against the plain $40$; $\Psi(16,2,2)\le34.2$ against $64$; $\Psi(1,1,1)\le1.89$ against $2$; $\Psi(17,2,1)=34$ (no gain for the whole set at level 1). $\Psi$ is computed as an exact rational upper bound on a grid of 20000 cells (2000 until 2026-12-06) (`Psi_hi`; both $q$ and $x$ increase on $[0,1]$).

*Numerical cross-check.* On the lattices of 30 integer vectors, the inequality holds for every level and every subset $F$ with the true $c$ and the true rank, and is attained to within $40\%$ (`test_lemma_R_numeric`).

### 4.3 The three schemes

Fix a level $1\le j\le d-1$ and a radius $R\ge0$. Say that a triple $(k,\rho,m)$ **passes with budget $\beta$** if
$$2gk+2R\sqrt{\Psi(k,\rho,m)}\le\beta.$$

**Theorem 4.2 (scenario table).** Assume $\mathrm{LRC}(m)$ for $m<n$. Let $k_1$ be the largest size of a parallel class of $M(V_j)|E'$. Then $T_j>4R^2$ if one of the following holds.

- **(A)** $R\le\tfrac1{n+1-j}-g$.
- **(N)** $k_1\le n-j-1$; $R\sqrt{\Psi(1,1,1)}\le\tfrac12-g$; and the following pass with budget $\rho$: $(k,1,1)$ for $k\le k_1$; $(k,\rho,\min(\rho,k))$ for $2\le\rho\le j$ and $\rho\le k\le n-j-2+\rho$; and $(n-s,\rho,\min(\rho,j))$ with $\rho=j+1-s$, for $0\le s\le j-1$.
- **(P)** $2\le k_1\le n-j-1$; $R\sqrt{\Psi(1,1,1)}\le\tfrac1{k_1+1}-g$; and the following pass with budget $\rho-1$: $(k,\rho,\min(\rho,k))$ for $2\le\rho\le j$ and $1\le k\le n-j-2+\rho-k_1$; and $(n-s-k_1,\rho,\min(\rho,j,n-s-k_1))$ with $\rho=j+1-s$, for $0\le s\le j-1$.

In the giant scenario ($k_1=n-j$) only (A) is used.

*Proof.* (A) is Allikvere's Prop. 3.4.

(N). Define $\ell_i=1$ on coloops and $\ell_i=2g+2R\sqrt{c_i}$ on $E'$. We check (3.1) on $F=F'\cup S'$ with $F'\subseteq E'$, $S'\subseteq S$: $r(F)=r(F')+\lvert S'\rvert$, so it suffices that $\sum_{F'}\ell_i\le r(F')$, and it suffices to take $F'$ a flat of $M|E'$. Let $\rho=r(F')$, $k=\lvert F'\rvert$. By (h3) and Lemma R, $\sum_{F'}\ell_i\le2gk+2R\sqrt{\Psi(k,\rho,\min(\rho,j,k))}$. If $\rho=1$, $F'$ is a parallel class and $k\le k_1$. If $2\le\rho<r(E')$, then $\rho\le j-s\le j$ and $k\le n-j-2+\rho$ by Lemma 4.1. If $F'=E'$, then $k=n-s$ and $\rho=j+1-s$. All these triples are in the list. Lemma W gives $s\in V_j$ with $\lVert s_i\rVert\ge g+R\sqrt{c_i}$ on $E'$ and $\lVert s_i\rVert\ge\tfrac12\ge g+R\sqrt{c_i}$ on coloops, by the second condition and $c_i\le\Psi(1,1,1)$. Theorem G applies.

(P). Let $C$ be a parallel class with $k_1$ elements, $\ell_i=1$ on coloops and $\ell_i=2g+2R\sqrt{c_i}$ on $E'\setminus C$. Condition (3.2) for $G=G'\cup S'$ reduces as before to $G'\subseteq E'\setminus C$, and then to $G'=F\setminus C$ for a flat $F\supsetneq C$ of $M|E'$ (the closure of $G'\cup C$). With $\rho=r(F)\ge2$ and $k=\lvert F\setminus C\rvert$: $r_{V_j}(F\setminus C)\le\rho$, so $\sum_{F\setminus C}\ell_i\le2gk+2R\sqrt{\Psi(k,\rho,\min(\rho,j,k))}$, and the budget is $\rho-1$. Sizes: $k\le n-j-2+\rho-k_1$ for a proper flat, $k=n-s-k_1$ for $F=E'$. On $C$, $R\sqrt{c_c}\le R\sqrt{\Psi(1,1,1)}\le\tfrac1{k_1+1}-g$. $\mathrm{LRC}(k_1)$ is available since $k_1\le n-2$. Lemma 3.4 applies. ∎

All conditions are exact rational inequalities after squaring (`flat_ok`, `single_ok`, `ok_N`, `ok_P`).

**The table at $n=17$ (computed, exact; radii rounded down to $10^{-4}$).** Largest $R$ proved by the best of (A), (N), (P), by level $j$ and largest class $k_1$:

| $j$ | (A) | $k_1=1$ | $k_1=2$ | $k_1=3$ | $k_1=4$ | $k_1=5$ | $k_1=6$ | $k_1=7$ | $k_1=8$ | $k_1=9$ | $k_1=10$ | $k_1=11$ | $k_1=12$ | $k_1=13$ | $k_1=14$ | $k_1=15$ | $k_1=16$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.0033 | 0.0095 N | 0.0095 N | 0.0095 N | 0.0095 N | 0.0095 N | 0.0095 N | 0.0095 N | 0.0095 N | 0.0138 P | 0.0256 P | 0.0201 P | 0.0155 P | 0.0115 P | 0.0080 P | 0.0050 P | 0.0032 |
| 2 | 0.0069 | 0.0190 N | 0.0190 N | 0.0190 N | 0.0190 N | 0.0190 N | 0.0190 N | 0.0190 N | 0.0165 N | 0.0230 P | 0.0256 P | 0.0201 P | 0.0155 P | 0.0115 P | 0.0080 P | 0.0069 |  |
| 3 | 0.0111 | 0.0283 N | 0.0283 N | 0.0283 N | 0.0283 N | 0.0283 N | 0.0283 N | 0.0283 N | 0.0230 P | 0.0322 P | 0.0256 P | 0.0201 P | 0.0155 P | 0.0115 P | 0.0111 |  |  |
| 4 | 0.0159 | 0.0375 N | 0.0375 N | 0.0375 N | 0.0375 N | 0.0375 N | 0.0375 N | 0.0347 N | 0.0368 P | 0.0322 P | 0.0256 P | 0.0201 P | 0.0158 | 0.0158 |  |  |  |
| 5 | 0.0214 | 0.0472 N | 0.0472 N | 0.0472 N | 0.0472 N | 0.0472 N | 0.0472 N | 0.0368 P | 0.0403 P | 0.0322 P | 0.0256 P | 0.0213 | 0.0213 |  |  |  |  |
| 6 | 0.0278 | 0.0575 N | 0.0575 N | 0.0575 N | 0.0575 N | 0.0575 N | 0.0552 N | 0.0504 P | 0.0403 P | 0.0322 P | 0.0277 | 0.0277 |  |  |  |  |  |
| 7 | 0.0354 | 0.0687 N | 0.0687 N | 0.0687 N | 0.0687 N | 0.0687 N | 0.0552 N | 0.0504 P | 0.0403 P | 0.0353 | 0.0353 |  |  |  |  |  |  |
| 8 | 0.0444 | 0.0808 N | 0.0808 N | 0.0808 N | 0.0808 N | 0.0789 N | 0.0634 P | 0.0504 P | 0.0444 | 0.0444 |  |  |  |  |  |  |  |
| 9 | 0.0556 | 0.0942 N | 0.0942 N | 0.0942 N | 0.0942 N | 0.0789 N | 0.0634 P | 0.0555 | 0.0555 |  |  |  |  |  |  |  |  |
| 10 | 0.0694 | 0.1094 N | 0.1094 N | 0.1094 N | 0.1081 N | 0.0807 P | 0.0694 | 0.0694 |  |  |  |  |  |  |  |  |  |
| 11 | 0.0873 | 0.1268 N | 0.1268 N | 0.1268 N | 0.1081 N | 0.0873 | 0.0873 |  |  |  |  |  |  |  |  |  |  |
| 12 | 0.1111 | 0.1473 N | 0.1473 N | 0.1465 N | 0.1111 | 0.1111 |  |  |  |  |  |  |  |  |  |  |  |
| 13 | 0.1444 | 0.1726 N | 0.1726 N | 0.1465 N | 0.1444 |  |  |  |  |  |  |  |  |  |  |  |  |
| 14 | 0.1944 | 0.2051 N | 0.2047 N | 0.1944 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 15 | 0.2778 | 0.2777 | 0.2777 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

N and P mark the scheme that gives the entry; unmarked entries are Allikvere's radius (A). Empty cells are impossible sizes. Source: `table.py`.

Reading: the column $k_1=1$ (no parallel class) is the best case. For large $k_1$ the table falls back to Allikvere's radius. The giant scenario is exactly the case in which Giri–Kravitz's Lemma 3.3 is tight (`bound.md` §6), so **no improvement of a threshold is possible without excluding large classes.** That is what §5 does.

What binds in the column $k_1=1$: at every level $j\ge2$ it is the scenario of $s=j-1$ coloops, in which $E'$ has $n-j+1$ elements and rank $2$.

## 5. Excluding a parallel class

### 5.1 Lemma D: a class makes the partial determinant large

**Lemma D (ours; it proves the hypothesis `hprod` of Silver's `lemma_X1_mass` with $\eta=1$).** Let $C$ be a set with $r_{V_j}(C)=1$, $d=\gcd(v_C)$ and $\rho_C=w_C$ its weight share. Let $Q_j$ be the product of the $j$ largest $q_i$ with $i\notin C$. Then
$$\prod_{i\le j}t_i\ \ge\ \frac{\rho_C}{d^2\,Q_j}\ \ge\ \frac{\rho_C}{d^2\,2^j}.$$
Consequently, if $T_j\le F$, then $\rho_C\le d^2\,Q_j\,(F/j)^j\le d^2\,2^j(F/j)^j$.

*Proof.* Let $M=\mathbb Z^n\cap V_j$, a lattice of rank $j+1$ containing $v$.

1. $PM=\Lambda\cap PV_j$: if $Pz=Pw$ with $z\in\mathbb Z^n$, $w\in V_j$, then $z-w\in\mathbb Rv\subseteq V_j$. And $\Lambda\cap\operatorname{span}(b_1,\dots,b_j)=\mathbb Zb_1+\dots+\mathbb Zb_j$ because the $b_i$ are part of a basis. So $\det\nolimits_E(PM)^2=\prod_{i\le j}t_i$.
2. $v$ is primitive in $M$, so $M$ has a basis $v,y_1,\dots,y_j$, and Gram–Schmidt from $v$ gives $\det\nolimits_*(M)^2=W\cdot\det\nolimits_*(\pi(M))^2=W\prod_{i\le j}t_i$, by the isometry of §2.
3. Restriction to $C$ maps $M$ into $\mathbb Z^C\cap\mathbb Rv_C=\mathbb Zm$, $m=v_C/d$. The image is $e\,\mathbb Zm$ for an integer $e\ge1$ (it contains $dm$). Let $x_1\in M$ restrict to $em$ and $M_0=\{x\in M:x_C=0\}$, of rank $j$; then $M=\mathbb Zx_1\oplus M_0$ and $\det\nolimits_*(M)^2=\det\nolimits_*(M_0)^2\cdot\operatorname{dist}_*(x_1,\operatorname{span}M_0)^2$.
4. Every vector of $x_1+\operatorname{span}M_0$ restricts to $em$ on $C$, so $\operatorname{dist}_*^2\ge e^2\sum_Cm_c^2/q_c=e^2W_C/d^2$ with $W_C=\sum_Cv_c^2/q_c$.
5. $M_0$ is an integer lattice of rank $j$ supported off $C$, with basis matrix $A$. By Cauchy–Binet, $\det(AQ^{-1}A^{\top})=\sum_J\det(A_J)^2\prod_{k\in J}q_k^{-1}\ge Q_j^{-1}\sum_J\det(A_J)^2=Q_j^{-1}\det(AA^{\top})\ge Q_j^{-1}$, the sum being over the $j$-subsets $J$ of $[n]\setminus C$.

So $W\prod_{i\le j}t_i\ge W_C/(d^2Q_j)$, and $q_i\le2$. The consequence is the inequality of arithmetic and geometric means, $\prod_{i\le j}t_i\le(T_j/j)^j$. ∎

*Numerical cross-check.* On 150 random lattices with a planted class, both inequalities hold, and the first is within a factor $30$ somewhere (`test_lemma_D_numeric`).

### 5.2 Lemma S: a light class makes the product small

Put $\varphi_n(u)=u^2/q(u)^n$ on $(0,1]$ and $\Phi_n=\sup\varphi_n$. The sign of $\varphi_n'$ is the sign of $D_n(u)=(n-1)u^2-(n-2)u+1$. For $n\ge7$ this has two roots $u^*<u^{**}$ in $(0,1)$, so $\varphi_n$ increases on $(0,u^*]$, decreases on $[u^*,u^{**}]$ and increases on $[u^{**},1]$, and $\Phi_n=\max(\varphi_n(u^*),2^{-n})$. For $n=17$: $u^*=(15-\sqrt{161})/32\approx0.0722$ and $\Phi_{17}=\varphi_{17}(u^*)$, since already $\varphi_{17}(\tfrac7{100})>2^{-17}$ (exact check in `ln_psibar_hi`). For $0<x\le\tfrac12$ let
$$\bar\psi(x)=\sup\{\varphi_n(u):\ x(u)\le x\}.$$
So $\bar\psi(x(u))=\varphi_n(u)$ for $u\le u^*$, $\bar\psi=\Phi_n$ beyond, and $\bar\psi(x)\le x$ because $\varphi_n(u)=x(u)\,q(u)^{1-n}$.

**Lemma S (ours; it plays the role of Silver's Lemma X (X2), (X3)).** Let $n=17$ (or any $n\ge7$ with $\varphi_n(u^*)\ge2^{-n}$). Let $C$ have $k$ elements and weight share $\rho_C\le\rho<\tfrac1{n-k+1}$. Then
$$\ln P(u)\le k\ln\bar\psi\Bigl(\frac{\rho}{2k}\Bigr)+(n-k-1)\ln\Phi_n.$$
With (2.1): if $\prod_{i\le d}t_i\ge K$, then $\ln\prod v\le\tfrac12\bigl[k\ln\bar\psi(\tfrac\rho{2k})+(n-k-1)\ln\Phi_n\bigr]-\tfrac n2\ln K$.

*Proof.* Let $X=\sum_Cx_c$ and $\Sigma=\sum_ix_i$, so $\rho_C=X/\Sigma$. If the fastest runner were in $C$, then $X\ge\tfrac12$ and $\Sigma-X\le\tfrac{n-k}2$ would give $\rho_C\ge\tfrac1{n-k+1}$. So the fastest runner is some $i_0\notin C$, with $x_{i_0}=\tfrac12$ and $q_{i_0}=2$. Writing $u_i^2=x_iq_i$ gives the exact formula
$$P(u)=\prod_ix_iq_i^{1-n}\cdot\Sigma^{-n}=2^{-n}\,\Sigma^{-n}\prod_{i\ne i_0}\varphi_n(u_i).\tag{5.1}$$

1. *Outside the class.* $\varphi_n(u_i)\le\Phi_n$ for the $n-k-1$ indices $i\notin C$, $i\ne i_0$.
2. *$\ln\bar\psi$ is concave and non-decreasing in $x$, with slope at most $1/x$.* As a function of $x$, $\ln\varphi_n=\ln x-(n-1)\ln q$ has derivative
$$\Gamma(u)=\frac q{u^2}\Bigl[1-(n-1)\frac{u(1-u)}{1+u}\Bigr],$$
using $dq/dx=(1-u)q^2/(u(1+u))$ from the proof of Lemma R and $1/x=q/u^2$. The bracket vanishes exactly at the roots of $D_n$. On $(0,u^*]$ both factors are positive and decreasing in $u$: $(q/u^2)'=-(2+2u)/u^3<0$, and $u(1-u)/(1+u)$ increases on $(0,\sqrt2-1)\ni u^*$. So $\Gamma$ decreases from $+\infty$ to $0$ on $(0,u^*]$, and $\Gamma\le q/u^2=1/x$. Beyond $x(u^*)$, $\bar\psi$ is constant.
3. *The class.* $\varphi_n(u_c)\le\bar\psi(x_c)$, and by Jensen $\prod_C\bar\psi(x_c)\le\bar\psi(X/k)^k=\bar\psi(\rho_C\Sigma/k)^k$.
4. *The total weight.* $f(\Sigma)=-n\ln\Sigma+k\ln\bar\psi(\rho_C\Sigma/k)$ has $f'\le-\tfrac n\Sigma+\rho_C\cdot\tfrac{k}{\rho_C\Sigma}=\tfrac{k-n}\Sigma<0$ by step 2. Since $\Sigma\ge x_{i_0}=\tfrac12$, $f(\Sigma)\le f(\tfrac12)=n\ln2+k\ln\bar\psi(\rho_C/(2k))$.

Together with (5.1): $P(u)\le\bar\psi(\rho_C/(2k))^k\,\Phi_n^{n-k-1}$, and $\bar\psi$ is non-decreasing. ∎

*Remarks.* The weaker form with $\bar\psi(x)\le x$, namely $\ln P\le k\ln\tfrac\rho{2k}+(n-k-1)\ln\Phi_n$, needs no Jensen step; the code uses the smaller of the two bounds. The factor $q^{1-n}$ kept by $\bar\psi$ is worth $2$ to $6$ in $\ln\prod v$ for the classes that matter and decides whether the chain of §6 gets started.

*Computation.* $\ln\Phi_{17}\le-7.4650$ and $\ln\bar\psi$ are exact upper bounds on a grid of $4000$ cells: on a cell $[a,b]$, $\varphi_n\le b^2/q(a)^n$ (`ln_Phi_hi`, `ln_psibar_hi`). *Numerical cross-check:* 1500 random shapes, and near-extremal shapes where the bound is within $3.5$ of $\ln P$; the monotonicity and concavity of step 2 on a fine grid (`test_lemma_S_numeric`).

**Lemma S′ (joint form; ours).** Let $n=17$, let $C$ have $k$ elements, $1\le j\le n-k$, and suppose $\rho_C\le\rho_0\,Q_j$ with $Q_j$ as in Lemma D and $\rho_0\,2^j<\tfrac1{n-k+1}$. Then
$$\ln P(u)\le k\ln\bar\psi\Bigl(\frac{\rho_0}{2k}\Bigr)+k\ln2+(j-1)\ln\Phi_{n-k}+(n-k-j)\ln\Phi_n.$$

*Proof.* $\rho_C\le\rho_02^j<\tfrac1{n-k+1}$, so the fastest runner $i_0$ is outside $C$ and (5.1) holds. Steps 2–4 of the proof of Lemma S give $2^{-n}\Sigma^{-n}\prod_C\varphi_n(u_c)\le\bar\psi(\rho_C/(2k))^k$. By step 2 the slope of $\ln\bar\psi$ in $\ln x$ is at most $1$, so $\bar\psi(\lambda x)\le\lambda\bar\psi(x)$ for $\lambda\ge1$, and $\bar\psi(\rho_C/(2k))\le Q_j\,\bar\psi(\rho_0/(2k))$. Since $q_{i_0}=2$ is the largest of all, $Q_j=2\prod_{i\in J'}q_i$ for a set $J'$ of $j-1$ indices outside $C\cup\{i_0\}$. Therefore
$$P(u)\le\bar\psi\Bigl(\frac{\rho_0}{2k}\Bigr)^k\,2^k\prod_{i\in J'}q_i^k\varphi_n(u_i)\prod_{i\notin C\cup J'\cup\{i_0\}}\varphi_n(u_i),$$
and $q^k\varphi_n(u)=\varphi_{n-k}(u)\le\Phi_{n-k}$. ∎

Lemma S′ is better than Lemma D followed by Lemma S because a runner cannot both have $q_i$ near $2$ (which weakens Lemma D) and $\varphi_n(u_i)$ near $\Phi_n$ (which weakens Lemma S): the first needs $u_i$ near $1$, the second $u_i\approx0.07$. *Numerical cross-check:* 1500 random shapes with $\rho_0=\rho_C/Q_j$ (`test_lemma_S_joint_numeric`).

### 5.3 The waste inequality and Lemma E

**Waste inequality (Silver, paper Lemma A.5; statement checked in `silver-audit-bound.md` §2.4).** If $N_L$ is a product of distinct primes each dividing $\prod v$, and $d$ divides $k$ of the $v_i$, then $\prod v\ge d^{k-1}N_L$.

*Proof.* $d^k$ and $N_L$ divide $\prod v$, and $\gcd(d^k,N_L)$ is squarefree, so it divides $d$. Hence $\prod v\ge\operatorname{lcm}(d^k,N_L)\ge d^{k-1}N_L$. ∎

**Lemma E (exclusion).** Let $v$ be a counterexample with $\Lambda_0\le\ln\prod v<\Lambda_1$, with $N_L\mid\prod v$ as above, and with $\prod_{i\le d}t_i\ge K$. Let $C$ be a parallel class of $M(V_j)$ with $k\ge2$ elements, and $F>0$. Put $\Delta=\Lambda_1-\ln N_L$ and
$$\ln\rho_0=\frac{2\Delta}{k-1}+j\ln\frac Fj,\qquad\rho=2^j\rho_0.$$
Suppose $\rho<\tfrac1{n-k+1}$ and at least one of
$$\tfrac12\bigl[k\ln\bar\psi(\tfrac\rho{2k})+(n-k-1)\ln\Phi_n\bigr]-\tfrac n2\ln K<\Lambda_0,$$
$$\tfrac12\bigl[k\ln\bar\psi(\tfrac{\rho_0}{2k})+k\ln2+(j-1)\ln\Phi_{n-k}+(n-k-j)\ln\Phi_n\bigr]-\tfrac n2\ln K<\Lambda_0.$$
Then $T_j>F$.

*Proof.* The waste inequality gives $(k-1)\ln d\le\ln\prod v-\ln N_L<\Delta$ for $d=\gcd(v_C)$. If $T_j\le F$, Lemma D gives $\rho_C\le d^2Q_j(F/j)^j<\rho_0Q_j\le\rho$. Lemma S or Lemma S′, with (2.1), gives $\ln\prod v<\Lambda_0$, a contradiction. ∎

This is Silver's heavy-class closure in one step: his `heavy_class_closed_PD` splits at a threshold $G_p$ and uses monotonicity in $d$; here the bound on $d$ is inserted directly. A class of $2$ or $3$ speeds is never excluded in practice ($2\Delta/(k-1)$ is too large); such classes are harmless in the scenario table.

### 5.4 Lemma F: the forced divisor in the waste inequality (new 2026-12-06; reviewed)

In Lemma E the gcd $d$ of a class is bounded through $\prod v\ge d^{k-1}N_L$, which ignores the forced divisor: $\Delta=B-\ln N_L=B-T+\ln D$. So a larger $D$ made $\Delta$ larger at a fixed $T$, and could not simply be subtracted from the target (remark after Theorem C). The following refinement removes most of that loss.

**Lemma F (refined waste inequality).** Let $D=\prod_pp^{e_p}$ and let $N_L$ be a product of distinct primes not dividing $D$, with $DN_L\mid\prod v$ and $\ln(DN_L)\ge T$. If $d$ divides $k\ge2$ of the $v_i$ and $\ln\prod v<B$, then
$$(k-1)\ln d\ <\ B-T+\sum_{p\mid D}\beta_p(k)\ln p,\qquad\beta_p(k)=\max\Bigl((k-1)\Bigl\lfloor\frac{e_p}k\Bigr\rfloor,\ e_p-\Bigl\lfloor\frac{e_p}k\Bigr\rfloor-1\Bigr).$$
In particular $\beta_p(k)=0$ if $e_p=1$, and $\beta_p(k)=e_p-1$ if $k>e_p$.

*Proof.* $d^k$ and $DN_L$ divide $\prod v$, so $\ln\prod v\ge\ln\operatorname{lcm}(d^k,DN_L)$. Write $a_p=v_p(d)$. Comparing exponents prime by prime, with exponent $\max(ka_p,e_p)$ for $p\mid D$, $\max(ka_p,1)\ge1+(k-1)a_p$ for $p\mid N_L$ and $ka_p$ otherwise,
$$\ln\operatorname{lcm}(d^k,DN_L)\ \ge\ \ln(DN_L)+\sum_{p\mid D}(ka_p-e_p)^+\ln p+(k-1)\ln d_2,$$
where $d_2$ is the part of $d$ prime to $D$. Hence $\sum_{p\mid D}(ka_p-e_p)^+\ln p+(k-1)\ln d_2<B-T$, and
$$(k-1)\ln d=\sum_{p\mid D}(k-1)a_p\ln p+(k-1)\ln d_2<B-T+\sum_{p\mid D}\bigl[(k-1)a_p-(ka_p-e_p)^+\bigr]\ln p.$$
The bracket is $(k-1)a$ for $a\le e_p/k$ and $e_p-a$ for $a\ge e_p/k$, so over integers $a\ge0$ its maximum is at $a=\lfloor e_p/k\rfloor$ or $\lfloor e_p/k\rfloor+1$, which gives $\beta_p(k)$. ∎

So Lemma E holds with $\Delta=B-T+\sum_p\beta_p(k)\ln p$ in place of $B-\ln N_L$ (`Waste.refined`). For $D=\operatorname{lcm}(2,\ldots,18)$ the sum is at most $3\ln2+\ln3\approx3.18$ in place of $\ln D\approx16.32$; for $2^7\cdot3^4\cdot5\cdots17$ it is at most $6\ln2+3\ln3\approx7.46$ in place of $20.60$. *Check:* for $D=2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$, $N_L=19\cdot23$, all $d<3000$ and $2\le k\le11$, the inequality between $(k-1)\ln d$ and $\ln\operatorname{lcm}(d^k,DN_L)-\ln(DN_L)$ holds with the stated constant, and the constant is attained for $k\le8$ (`test_refined_waste_bonus_by_brute_force`).

## 6. The staged closure

### 6.1 One step

Fix $T$ (the amount $\ln(DN_L)$ supplied by the divisor and the gates), a prior $\Lambda_1$ and a lower value $\Lambda_0\ge T$.

**Proposition 6.1.** Let $v$ be a counterexample with $\ln\prod v<\Lambda_1$ whose product is divisible by a squarefree product $N_L$ of primes with $\ln N_L\ge T-\ln D$. Suppose the following procedure ends with a number $B^{\mathrm{fin}}\le\Lambda_0$. Then $\ln\prod v<\Lambda_0$.

*Procedure.* Stage $0$: $R^{(0)}_j=\tfrac1{n+1-j}-g$. Given radii $R^{(\sigma)}_j$, let $F_j=\max(B_j,4(R_j^{(\sigma)})^2)$ for $j\le d-1$, with Lemma H at $j=d-1$ and $F_d=B_d$; lower the $F_j$ if necessary until the increments satisfy $e_{i+1}/e_i>\tfrac34$ (`repair`); let $K^{(\sigma)}$ be the exact block minimum of Lemma M, $B^{(\sigma)}=\min\bigl(\Lambda_1,\ n\ln\tfrac{r_n}n-\tfrac n2\ln K^{(\sigma)}\bigr)$ and $\Delta^{(\sigma)}=B^{(\sigma)}-(T-\ln D)$. Stage $\sigma+1$: for every level $j$ choose $R_j^{(\sigma+1)}\ge R_j^{(\sigma)}$ such that for every $k_1\in\{1,\dots,n-j\}$, either the scenario $k_1$ is covered at radius $R_j^{(\sigma+1)}$ by Theorem 4.2, or $k_1\ge2$ and Lemma E applies with $k=k_1$, $F=4(R_j^{(\sigma+1)})^2$, $K=K^{(\sigma)}$, $\Delta=\Delta^{(\sigma)}$ and the given $\Lambda_0$. Stop when the radii no longer change; $B^{\mathrm{fin}}$ is the last $B^{(\sigma)}$.

*Proof.* Suppose $\ln\prod v\ge\Lambda_0$. By induction on $\sigma$: $T_j>4(R_j^{(\sigma)})^2$ for all $j$, hence $\prod t_i\ge K^{(\sigma)}$ (Lemma M; lowering thresholds keeps them valid) and $\ln\prod v<B^{(\sigma)}$ (plain flag bound, (2.1)). For the step, fix $j$ and let $k_1$ be the largest class size of $M(V_j)|E'$. If the scenario is covered, Theorem 4.2 gives the threshold. Otherwise Lemma E applies to a largest class, with $\Lambda_1$ replaced by $B^{(\sigma)}$. At the end, $\ln\prod v<B^{\mathrm{fin}}\le\Lambda_0$, a contradiction. ∎

This is Silver's staged closure (paper Lemma A.8) with the thresholds and the exclusion made explicit.

### 6.2 Chains

**Theorem C (precise form).** Let $\Lambda^{(0)}>\Lambda^{(1)}>\dots>\Lambda^{(m)}=T$, where $\ln\prod v<\Lambda^{(0)}$ is known for every counterexample, and suppose Proposition 6.1 succeeds for each pair (prior $\Lambda^{(i-1)}$, lower $\Lambda^{(i)}$) with the same $T$. Then no primitive counterexample has $\prod v$ divisible by $DN_L$ with $N_L$ squarefree, coprime to $D$, and $\ln(DN_L)\ge T$.

*Proof.* Such a $v$ has $\ln N_L\ge T-\ln D$. Step $i$ gives $\ln\prod v<\Lambda^{(i)}$. The last step gives $\ln\prod v<T\le\ln(DN_L)\le\ln\prod v$. ∎

The chain is what Silver calls the two-stage PB → PD bootstrap, with more than two stages; each step lowers the prior, which shrinks $\Delta$ in the next one.

### 6.3 Result (computed, exact)

All numbers are for $n=17$. A chain is found by `search.py` (greedy: from the current prior, go to the smallest value that the rigorous step reaches) and re-verified by `multistep.py`.

| chain | $D$ | prior $\Lambda^{(0)}$ | $T$ | chain of lower values | gate target $T-\ln D$ |
| --- | --- | --- | --- | --- | --- |
| `main` | $\operatorname{lcm}(2,\ldots,18)$ | $651.203066$ (relation-rank bound, `bound-rank5-deep.md`) | $580.25$ | $644,\ 638.25,\ 631.25,\ 623.5,\ 615.75,\ 611.25,\ 604.5,\ 596,\ 585.75,\ 580.25$ | $<563.928781$ |
| `flag` | $\operatorname{lcm}(2,\ldots,18)$ | $686.602945$ (plain flag bound) | $581$ | $646,\ 640,\ 632.25,\ 623.75,\ 613.5,\ 606.75,\ 598,\ 587.25,\ 581$ | $<564.678781$ |
| `4lcm` | $4\operatorname{lcm}(2,\ldots,18)$ | $651.203066$ | $582$ | $641.25,\ 634,\ 626.25,\ 617.25,\ 613,\ 606.5,\ 598.25,\ 588,\ 582$ | $<564.292486$ |

So Theorem C holds with $T=580.25$ and $D=\operatorname{lcm}(2,\ldots,18)=12252240$: **gate primes with $\sum\ln p\ge563.928781$ suffice.**

Observations (computed).

- *All or nothing.* In every successful step the procedure of Proposition 6.1 ends at the same value $B^{\mathrm{fin}}=571.404458$ ($571.421564$ with the 2000-cell grid for $\Psi$ used until 2026-12-06), the bound given by the column $k_1=1$ of the scenario table at every level (`test_single_step_closes_at_620`). A step either cascades all the way to this floor or does not improve at all. The conclusion of a step is nevertheless only $\ln\prod v<\Lambda_0$.
- *What limits $T$.* Not the floor, but the start of the cascade: with a large $\Delta$ only large classes can be excluded. At $T=580$ the greedy chain stalls near a prior of $639$, with the classes of $14$, $11$, $9$, $6$ and $5$ speeds at levels $2$, $3$, $4$, $7$, $9$ each missing Lemma E by less than one unit. A sharper Lemma S or Lemma D lowers $T$ almost one for one, down to the floor.
- *Which refinements matter.* With the plain radius $2km$ instead of Lemma R the floor is $598.168779$ (run with `PLAIN = True`). With only the simple form of Lemma S and without Lemma S′, the first step of the chain `main` fails (`test_negative_controls`).
- *The prior hardly matters.* Starting from the plain flag bound costs $0.75$ in $T$. So the result does not depend on the relation-rank classification of `bound-rank4.md`–`bound-rank5-deep.md`.
- *The forced divisor.* $\Delta=B-\ln N_L$ does not involve $D$, and a larger $D$ only raises the known lower bound $\ln(DN_L)$. The gate target with $4\operatorname{lcm}$ is slightly worse here only because the search grid is coarse ($0.25$ in $T$); the true thresholds were not located more finely.
- *Gate count (heuristic cost model of `k17/gate_set.py`).* Target $563.93$: $89$ gates, primes $313$–$971$, about $3.30\cdot10^7$ CPU-h at level one, against $99$ gates and $6.01\cdot10^7$ CPU-h at $634.88$.

**Arithmetic.** Radii are rationals with denominator $10^6$, found by bisection with the rigorous predicates. Scenario conditions are exact rational inequalities. $K$ is an exact rational. Every comparison between logarithms is made in interval arithmetic (`mpmath.iv`, 50 digits), using the unfavourable endpoint. `check_stage_list` re-checks each stage from the previous one without the search. Tests: `test_multistep.py`.

**Label.** Proved, given: $\mathrm{LRC}(m)$ for $m\le16$ (as for every row of the gate-target table; $\mathrm{LRC}(15)$ and $\mathrm{LRC}(16)$ are claimed on Zenodo but unrefereed); the flag framework of Approach 11 with the shape lemma $R_{17}<951/2000$ and Lemmas H and M (`bound.md`); Allikvere's affine density lemma, which rests on Barthe's theorem (cited, not re-proved); and the prior named in each row. The finite part is computed in exact and interval arithmetic. **Not yet reviewed by the coordinator.**

### 6.4 Result with Lemma F (new 2026-12-06; computed, exact; reviewed)

Proposition 6.1 and Theorem C are unchanged except that $\Delta^{(\sigma)}$ depends on the class size: $\Delta^{(\sigma)}(k)=B^{(\sigma)}-T+\sum_{p\mid D}\beta_p(k)\ln p$. The hypotheses on $v$ are: $DN_L\mid\prod v$, $N_L$ squarefree and prime to $D$, $\ln(DN_L)\ge T$.

| chain | $D$ | prior | $T$ | chain of lower values | gate target $T-\ln D$ |
| --- | --- | --- | --- | --- | --- |
| `lcm+` | $\operatorname{lcm}(2,\ldots,18)$ | $651.203066$ | $571.41$ | $637.16,\ 625.16,\ 610.41,\ 597.66,\ 580.91,\ 571.41$ | $<555.088781$ |
| `d7+` | $D_7=2^7\cdot3^2\cdot5\cdot7\cdot11\cdot13\cdot17$ | $651.203066$ | $571.41$ | $638.91,\ 629.41,\ 617.91,\ 609.16,\ 598.41,\ 584.16,\ 571.41$ | $<553.009339$ |
| `d7+flag` | $D_7$ | $686.602945$ (plain flag bound) | $571.41$ | $644.41,\ 635.16,\ 625.16,\ 612.41,\ 602.16,\ 589.66,\ 571.41$ | $<553.009339$ |
| `d74+` | $2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ | $651.203066$ | $571.41$ | $641.16,\ 634.16,\ 626.41,\ 616.91,\ 609.41,\ 600.91,\ 589.66,\ 573.16,\ 571.41$ | $<550.812115$ |

*Update 2026-12-06 (reviewed: the coordinator re-ran the referee's independent checker at 20000 cells; all 29 chain steps close, smallest margin $0.0046$): $\Psi$ is now bounded on 20000 cells instead of 2000, still with exact rationals on every cell (`PSI_CELLS`). The floor of the code drops from $571.4216$ to $571.4045$, and all four chains were found again at $T=571.41$ instead of $571.43$. Each target improves by $0.02$.*

**Theorem C′.** Assume the inputs of §6.3. Let $D$ be one of the divisors in the table, known to divide $\prod v$ for every primitive counterexample, and $P$ a set of primes $p>18$ each dividing $\prod v$ for every primitive counterexample. If $\sum_{p\in P}\ln p$ is at least the gate target of the row, then $\mathrm{LRC}(17)$ holds.

- With $D=\operatorname{lcm}(2,\ldots,18)$ (proved): **$555.088781$**.
- With $D_7$: **$553.009339$**. This needs $2^7\mid\prod v$, which is on the main branch as computed, with no hypotheses (`forced-divisor17.md`, Theorem 3).
- With $2^7\cdot3^4$: $550.812115$. This uses $3^4\mid\prod v$, computed in `forced-divisor17-odd.md` (reviewed 2026-12-05; merged after this section was first written, when it was still conditional).

Observations.

- *The chain now reaches the floor.* $T=571.41$ is just above $571.4045$, the floor of the code with $\Psi$ bounded on 20000 cells, and with that grid no chain can end lower (`test_refined_gate_targets`: $T=571.40$ fails). The start of the cascade, which limited §6.3, is no longer the obstacle.
- *The forced divisor now counts in full.* With Lemma F every chain ends at the same $T$, so the gate target is $571.41-\ln D$. It drops by $\ln D'-\ln D$ for a larger forced divisor, as long as the chain still closes; that has to be checked for each divisor, and was for the three above.
- *What limits the target now* is only the scenario table: the column $k_1=1$, where at every level $j\ge2$ the scenario of $j-1$ coloops binds (§4.3).

## 7. Relation to Silver's stages, limits, and failed routes

**Where this sits in his sequence.** His stages 6 and 7 ("multi-step flag bounds via Theorem G and Lemma X", "Lemma PB and Lemma $R^{++}$ staged closure") are the ones reconstructed here. Stages 2–5 (relation cells, Theorem K, Theorems P and P1) are not used at all: the chain starts from the plain flag bound just as well as from our relation-rank bound (§6.3). His final $561.98$ is conditional on his 91 gates in the same way as Theorem C. The comparison in gate-target units is in §0.

**Why our number is weaker than his** (target $563.93$ against his $540.69$). We do not know. Candidates, none checked: his cells split by the number of coloops and by the classes present, where our table takes the worst case over both; his Theorems P and P1 may give thresholds that the scenario of many coloops (which binds at every level in §4.3) does not limit; his stages 2–5 lower the prior to $614.64$ before the multi-step stage, which makes the start of the cascade easier (§6.3); and his divisor $D_2$ adds $4.97$ to the capacity. Our floor $571.42$ is in the range of his stage values ($583.78$, $561.98$, scenario $551.07$), which suggests that the two tables are of similar strength.

**Failed and negative routes (kept).**

- *A prime-free version.* Without gate primes the waste inequality gives nothing, and Lemma E needs another bound for the gcd $d$ of a class. The weighted shift lemma gives one for classes of $k\ge9$ speeds: if $d\ge2$ divides $k$ speeds of a counterexample, some other speed has $\gcd(v_e,d)>d\frac{k-8}{9(n-k)}$, which recursively bounds $d$ by $1,2,8,56,\dots$ for $k=16,15,14,13,\dots$ (crude; not written up as a lemma). For $k\le8$ there is no bound, and classes of $5$ to $8$ speeds at the middle levels cannot be excluded. **Not pursued**; the run with $\ln N_L\ge0$ in place of the gates does not close (`test_negative_controls`).
- *Excluding small classes.* A class of $2$ or $3$ speeds can never be excluded by Lemma E in the range of interest: the gain of Lemma S is $\tfrac k2\ln\tfrac1\rho$. This is why the pinned scheme (P) and the column structure of the table are needed. It works because small classes cost little in (N) and (P).
- *The scenario of many coloops.* With $s=j-1$ coloops the coloop-free part has rank $2$ and $n-j+1$ elements, and it binds at every level. We looked for an analogue of Lemma D for it. The partial determinant factors as $\prod_Sq_s^{-1}\cdot(\rho_{E'}/d'^2)\cdot\tau'$, where $\tau'$ is the first Gram–Schmidt norm of the rank-one quotient of $\mathbb Z^{E'}\cap V'$, and the only general lower bound for $\tau'$ is of order $1/W_{E'}$, which cancels the weight share. **No exclusion found.** Lemma R is what improves this scenario instead.
- *A different representative in the binding scenario (2026-12-06; failed).* With $s=j-1$ coloops, write $V_j=\mathbb R^S\oplus V'$, $V'=\operatorname{span}(v_{E'},x)$. The rounding error may be replaced by any $y'=y+\lambda v$ with $\lambda$ linear in $y$. Choosing $\lambda$ so that $y'_{E'}=\beta\,(x-\lambda^*v_{E'})$, with $\lambda^*$ the star-minimiser, makes the error on $E'$ rank one with $\sum_{E'}(y'_k)^2/q_k\le R^2$. That would replace $\Psi(m,2,2)\approx3.0\,m$ by at most $2m$ on the binding set ($m=n-j+1$), a factor of about $1.2$ in the radius at every level. But the shift is $\lvert\lambda\rvert\le R/\sqrt{W_{E'}}$, so a coloop runner moves by up to $Rv_s/\sqrt{W_{E'}}$, which is unbounded when the coloops are the fast runners. The coloops then only need $\tau v_s\notin(-g,g)$ modulo $1$, but nothing forces that for a single time $\tau$, and varying the representative gives a one-parameter family of times in a window, for which no lower case of the conjecture applies. **No proof found.** A version that works when the coloop speeds are bounded by a multiple of $\sqrt{W_{E'}}$, combined with a separate argument when they are not, is the natural next attempt.
- *Rounding the coloop-free part separately* fails: the time $\tau$ is then fixed by $E'$ and the coloop runners are uncontrolled.
- *A better pinned margin.* On a class the error is a pure time shift $\lambda v_C$ with $\lvert\lambda\rvert\le R/\sqrt{W_C}$, so what is needed is a lonely time of the class that survives a shift. For a class dominated by one fast runner the crude bound of (P) is sharp for this argument; a class-size-dependent improvement would need a robust form of $\mathrm{LRC}(k)$. Not pursued.
- *Combining with the relation-rank cells* (`bound-rank5-deep.md`). Not attempted: the cells improve the top of the flag through a section lattice, and Theorem G would have to be re-proved on the section.

**What would lower the number further** (heuristic): a table split by the number of coloops; a second pinned class; Lemma R on the pinned class; the forced powers of $2$ and $3$.

## 8. Reproduction

From `computations/lonely-runner/bound/multistep/`:

- `python3 multistep.py`: verifies the chains of §6.3 and §6.4 (about 2 minutes, single core).
- `python3 search.py`: the greedy chain search that produced them (uses the same rigorous step).
- `python3 -m pytest test_multistep.py`: 29 tests (the last six are for Lemma F and the chains of §6.4). Exact arithmetic of the predicates; the block minimum against the enumeration of `hyperplane.py`; the published targets $670.281725$ and $667.928566$ from the same code path; $\Phi_n$ and $\Psi$ against dense floating-point maxima; Lemma 4.1 by brute force; the numerical cross-checks of Theorem G, Lemmas W, R, D, S described above; the chains; negative controls (a target below the floor of the table does not close; no gates, no closure; an inflated radius is rejected by `check_stage_list`).

Dependencies: `mpmath`, `numpy` (tests only), and `bound/flag_n.py`, `bound/hyperplane.py`.

## Sources

- D. H. Silver, *Unconditional computer-assisted proofs and Lean 4 verification of the lonely runner conjecture up to 18 runners*, Zenodo, doi:10.5281/zenodo.24641893, record 24662550, v1.0.1 (2026-11-29). Unrefereed. Ideas taken: weighted rounding (Lemma A.6, Theorem G), torus margins from the matroid polytope (Lemma W+), contraction of a parallel class (Lemma L3+, T3w), the flat bound T7, trace subtraction and the concavity of $q$ (Lemma $R^{++}$), the mass bound for a class (Lemma X, stated there with its key inequality as a hypothesis), the waste inequality (Lemma A.5), the staged closure (Lemma A.8) and the PB → PD bootstrap.
- Allikvere, arXiv:2609.02604v2, §3 (flag bound, Prop. 3.4) and the affine density lemma of *Sixteen lonely runners*, Zenodo 10.5281/zenodo.23304361, as audited in `bound.md` §4.
- F. Barthe, On a reverse form of the Brascamp–Lieb inequality, *Invent. Math.* 134 (1998), 335–361: the realisation of the points of the base polytope by leverage scores (used in Lemma W, step 3; cited, not re-proved).
- J. Edmonds, Submodular functions, matroids, and certain polyhedra (1970): domination of the independence polytope by the base polytope.
- L. Babai, On Lovász' lattice reduction and the nearest lattice point problem, *Combinatorica* 6 (1986): nearest-plane rounding.
- Our notes: `bound.md` (Lemmas H, M, shape lemma), `bound-rank5-deep.md` (the prior $651.2030$), `silver-audit-bound.md`.
