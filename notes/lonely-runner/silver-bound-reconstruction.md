# Lonely runner: a multi-step flag bound for 18 runners, reconstructed from Silver's Lean statements and proved independently

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/silver-bound-reconstruction.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Reviewed (2026-12-05).** Written by a research agent. An independent referee agent re-checked Lemmas D, S and S′ step by step (with an exact random-lattice test of Lemma D), the exhaustiveness of the scenario table (brute force over 4000 random linear matroids), Theorem G, Lemma W (Barthe's theorem cited, not re-proved), Lemma 3.4 and Proposition 6.1, and re-derived all ten steps of the main chain with its own code at 40 digits. No error was found. The coordinator restated Theorem C below, which first read as if valid for any $D$. **Second review (2026-12-05), Lemma F and §6.4:** the same referee checked Lemma F prime by prime (brute force shows the constant $\beta_p(k)$ is attained, so it cannot be improved), checked that it replaces the old waste inequality everywhere it is used, and re-derived all four chains of §6.4 with its own code (smallest Lemma E margin $0.0045$). No error. It also found that the floor $571.4216$ comes from bounding $\Psi$ on 2000 cells: finer grids give a lower floor in floating point, so "the floor" is a property of this code, not of the scenario table.

*Update 2026-12-06 (reviewed by two independent referees): §9 lowers every target by a further $11.41$ by evaluating the radii and the product bound cell by cell over the set of shapes.*

*Update 2026-12-10 (reviewed by two referees; depends on unrefereed $\mathrm{LRC}(15)$, $\mathrm{LRC}(16)$ more heavily than §9): §10 lowers every target by a further $20$, to $T=540$. The search of §9 was profiled first (§10.0): it stopped at $560$ because large classes could not be excluded at the start of the cascade. A shift lemma bounds the gcd of a class of $k\ge9$ speeds without any gate prime (Lemma SH, §10.1), which removes that obstacle; a finer dynamic programme for the cell radii (§10.3) and layers of the total weight (§10.5) then bring the cell bounds closer to the floor.*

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
| **Shape cells (§9), new 2026-12-06, reviewed** | the radii of the scenario table, the class exclusion and the product bound are evaluated cell by cell over a cover of all shapes. Closes at $T=560$: **gate target $543.678781$** with $\operatorname{lcm}(2,\ldots,18)$, **$541.599340$** with $D_7$, **$539.402115$** with $2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ | **proved** given the inputs of §6.3 (plain flag bound as prior) and the divisor named; $22432$ cells checked in exact and interval arithmetic; **not yet reviewed** |
| **Shift lemma in the exclusion, fine cell programme, layers (§10), new 2026-12-10** | a class of $k\ge9$ speeds of a primitive counterexample has gcd at most $D(k)=1,2,6,24,240,\ldots$ for $k=16,15,14,13,12,\ldots$ (Lemma SH, from $\mathrm{LRC}(k')$, $k'\le16$), which is used next to the waste inequality in the exclusion of §9.4. Closes at $T=540$: **gate target $523.678781$** with $\operatorname{lcm}(2,\ldots,18)$, **$521.599340$** with $D_7$, **$519.402115$** with $2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$. With Lemma SH alone (the verifier of §9 otherwise unchanged): $T=552$ | **proved** given the inputs of §6.3 and the divisor named; $5828$ cells checked in exact and interval arithmetic; reviewed by two referees; depends on unrefereed $\mathrm{LRC}(15)$, $\mathrm{LRC}(16)$ more heavily than §9 |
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

- *The rank-one representative, split by the size of the coloop speeds (2026-12-06; not pursued).* The gain would have been a factor of at most $1.2$ in the radius. The shape cells of §9 give $1.15$ at the shapes that matter, with a proof, so the split was not attempted.
- *Eliminating the gcd from Lemma D (failed).* For a class $C$ with $v_C=d\,m$, $W_C/d^2=\sum_Cm_c^2/q_c\ge k(k+1)(2k+1)/12$ because the $m_c$ are distinct positive integers, so Lemma D gives $\prod_{i\le j}t_i\ge k(k+1)(2k+1)/(12\,Q_jW)$ with no $d$ and no gate prime. But $W=v_{\max}^2\Sigma$ is of order $e^{80}$ and $(F/j)^j$ of order $e^{-60}$, so this excludes nothing in the range of interest. The waste inequality is what makes the $m_c$ large.
- *Cells without Jensen (failed, floating point).* Covering by boxes on the order statistics $u_{(1)}\ge\dots\ge u_{(16)}$, with $q$ and $x$ bounded at the ends of each interval, closes $T=571$ only with about $60000$ cells and did not finish at $563$: the loss is of first order in the width of every interval. The block means of §9.1 lose nothing on flat profiles.
- *Pinning only the fastest few runners (failed, floating point).* If the top $r$ runners are prescribed and the others only bounded by the $r$-th, the best bound is $591$, $585$, $580$, $575$, $566$, $558$ for $r=1,2,3,4,6,8$: worse than the floor until $r\ge6$. All sixteen runners must be accounted for.
- *One step from the flag bound, exclusion (W) only (failed, floating point).* Without the chain and without the light branch (L), cells that contain slow runners never close ($X^{\mathrm{bot}}_k=0$), and the search did not finish with $50000$ cells at $T=560$. The chain of lower values and (L) are what handle slow runners.
- *A caution on Jensen.* $\ln\varphi_n$ is concave in $x$ only for $u\le0.1367$. A tangent line at $u=0.13$ has slope $-44$ and lies far below $\ln\varphi_n$ for larger $u$, so tangents are not majorants; an early prototype used them and was too optimistic. §9.2 uses the concave hull, and the concave or convex zone only when all elements of a block lie in it.
- *Shape cells at $T=552$ (computed, floating-point search only; did not close, stopped 2026-12-06).* `cells_search.py d74_552 552 d74 5 80000 4`, the search of §9 with at most $80000$ nodes per step and steps halved on failure, ran for about nine hours on four cores. It closed $45$ steps with $759119$ cells in total ($22432$ suffice for the whole chain at $T=560$), but the steps between $633.5$ and $616$ still failed at step length $0.625$ and the steps between $553.5$ and $552$ failed at length $0.5$; the step from $554$ to $553.5$ alone took $36976$ cells. No certificate was produced and nothing was verified, so no bound below $560$ is claimed. The cost grows quickly below $560$ with this cell family; reaching the heuristic limit near $545$ would need a better cover (a different split rule or a finer shape description), not more time. *(2026-12-10: the profile of §10.0 shows that the obstacle was the bound for the gcd of large classes, not the cover; with Lemma SH the same search closes $T=552$ with $10736$ cells.)*
- *Shorter steps or more cells for the start of the cascade (2026-12-10; floating point; negative).* The profile of §10.0 shows why the search at $T=552$ did not close between $633.5$ and $616$: for single shapes the closure of §9 succeeds only for $T$ above about $545.3$ at the prior $625$, whatever the step length ($625\to620$ and $625\to624$ give the same critical $T$), and a cell that is a factor $1.8$ wide in every coordinate already loses $3.8$ of the margin $6.7$. More nodes would not have helped. What helped is a bound for the gcd of a large class that does not depend on $\Delta$ (Lemma SH, §10.1).
- *Sharper coverage of the giant scenario at levels 13 and 14 (2026-12-10; hand computation at one shape; no gain; not implemented).* After levels 1 and 2, the levels that hold the first stage back are $13$ and $14$, where the scenario of $j$ coloops and one class of $4$ or $3$ speeds only has Allikvere's radius. For a parallel class $C$ one has the exact bound $c_c\le q_c\,(w_c/w_C)(1-w_C)$ for $c\in C$ (every vector of $V_j$ is proportional to $v_C$ on $C$, so $(\Pi_V)_{cc}\le w_c/w_C$; then (h2)). With margins $\tfrac1{k+1}$ from $\mathrm{LRC}(k)$ this gives $R\le R_A/\sqrt{\max_cc_c}$, which is better than $R_A$ only if no runner dominates the class. With margins from Lemma W on the rank-one flat $C$ (any $\delta_c$ with $\sum2\delta_c\le1$) one gets $R\le(1-2gk)\big/\bigl(2\sum_C\sqrt{c_c}\bigr)$, which is better than $R_A$ only if one runner dominates strongly. For a class of four in which one runner has $q=1.41$ and a share of about $0.75$ of the class weight, the two give $0.140$ and $0.143$, against $R_A=0.1444$; for a class of three and share $0.72$, both give about $0.194=R_A$. A lonely time for the class with one large and $k-1$ small margins would be needed, and neither $\mathrm{LRC}(k)$ nor the union bound provides it. With Lemma SH the cascade starts without these levels, so this was dropped.
- *Using more of the flag at the start of the cascade (2026-12-10; no gain).* (i) Replacing the arithmetic-geometric mean in Lemma D by the maximum of $\prod_{i\le j}t_i$ under the thresholds already proved for $T_i$, $i<j$: the equal split $t_i=T_j/j$ satisfies them (the thresholds grow faster than linearly in $i$), so the maximum is the same. (ii) The size of the largest class does not increase with the level (§7, "Not used"): at the shapes that fail, the scenario that binds at level $j$ already has a class size that decreases with $j$ ($16,14,11,9,7,6,6,5,5,5,4,4,4,3$ for $j=1,\dots,14$), so taking the worst case over monotone sequences gives nothing.
- *The complement form of the weight share (2026-12-10; implemented, floating point; no gain; removed).* $w_F=1-X_{F^c}/\Sigma\ge1-X^{\mathrm{hi}}_{F^c}/\Sigma^{\mathrm{lo}}$, a second dynamic programme over the complement. On $26$ leaves of the cover for $552$ the cell bound did not change by more than $1.7$, and in most not at all: the worst set $F$ drops one fast runner of a block whose elements are only bounded by $x\le\tfrac12$, so the complement is heavy. The pieces of §10.3 and the layers of §10.5 are what removes the inconsistency.
- *Thinning the fronts by merging in $Q$ (2026-12-10; floating point; too lossy).* Rounding $X$ down to a grid of $0.002$ and merging points whose $Q$ differ by at most $0.02$ after every block cost $2.7$ in the cell bound, as much as the finer pieces gained: one unit of $\ln\Psi$ at all levels is worth about $55$ in the bound. §10.3 rounds $X$ to $2^{-11}$, does not merge in $Q$, and keeps the fronts in arrays.
- *A joint bound for the product and the radii (2026-12-10; not found).* In a wide cell the product bound is largest at the slow end of the block intervals and the radii are smallest at the fast end, and the cell bound adds the two. A linear majorant of $-\ln K$ in the $\ln F_j$ would allow a joint bound runner by runner, but $\ln K$ is a minimum of concave functions of $(\ln F_j)$, so tangent planes are majorants of $\ln K$, the wrong direction; and the uniform scaling $K(cF)=c^{16}K(F)$ needs the largest ratio over the levels, which loses more than it gains at the levels with few runners. **No proof found.** Even after §10.3 and §10.5, a cell bound of $541$ can sit above shapes whose floor is $531$.
- *Choosing the split by trying every candidate with the full closure (2026-12-10; done only for four candidates).* `fev` costs $20$ to $50$ ms and a node has $20$ to $40$ candidates. The search of §10.4 ranks all candidates with a cheap estimate of the floor, which is $6$ to $17$ below the true cell bound on the leaves examined, and only the best few with `fev`; that alone cut a cover from $3276$ to $764$ cells. A faster evaluator would allow the full choice.
- *Below $T=540$ (2026-12-10; floating-point search only; did not finish).* At $T=538$ the last step $538.5\to538$ was stopped unfinished after 45 minutes ($8000$ leaves); the other steps closed. At $T=536$ nothing was completed. Details in §10.6. The floor of the method is about $532.3$, and in the cost model of `gate_set.py` no gate is saved between $T=540$ and $T\approx533.3$.
- *Not used:* a parallel class of $M(V_j)$ has rank one in every $M(V_{j'})$ with $j' < j$, so the size of the largest class does not increase with the level. The closure takes the worst scenario at each level independently.

**What would lower the number further** (heuristic): a table split by the number of coloops; a second pinned class; Lemma R on the pinned class; the forced powers of $2$ and $3$.

## 8. Reproduction

From `computations/lonely-runner/bound/multistep/`:

- `python3 multistep.py`: verifies the chains of §6.3 and §6.4 (about 2 minutes, single core).
- `python3 search.py`: the greedy chain search that produced them (uses the same rigorous step).
- `python3 -m pytest test_multistep.py`: 29 tests (the last six are for Lemma F and the chains of §6.4). Exact arithmetic of the predicates; the block minimum against the enumeration of `hyperplane.py`; the published targets $670.281725$ and $667.928566$ from the same code path; $\Phi_n$ and $\Psi$ against dense floating-point maxima; Lemma 4.1 by brute force; the numerical cross-checks of Theorem G, Lemmas W, R, D, S described above; the chains; negative controls (a target below the floor of the table does not close; no gates, no closure; an inflated radius is rejected by `check_stage_list`).

- `python3 cells.py`: verifies the cell certificates of §9 (`cells_cert/`), every leaf (about 9 minutes on 4 cores for `d74_560`). `python3 cells_search.py NAME T d74 5`: the floating-point search that writes a certificate. `python3 -m pytest test_cells.py`: 18 tests (facts about $\ln\varphi_n$, Lemma C against brute force, covers, float against exact, a sample of the leaves of every step, negative controls); `CELLS_FULL=1` checks every leaf.

- §10: `python3 cells.py d74_shift_552 d74_shift_545 d74_shift_540` verifies the certificates that use Lemma SH (about 3.5, 2 and 4 minutes on 4 cores). `python3 cells_search2.py NAME T d74 LOWER_1 LOWER_2 ...` is the floating-point search that writes such a certificate (the chain of `d74_shift_540` took about 3 minutes on 4 cores). `python3 -m pytest test_shift.py`: 20 test functions (the constants of Lemma SH against their definitions, the counting step and the construction of its proof by brute force, the capped $\Delta$, the strict weight test, (C2) in fine form against brute force, the dense programme against the exact front, the layers, the gate targets, negative controls, a cover from the guided search).

Dependencies: `mpmath`, `numpy` (tests, and the verifier for certificates with `"pieces"`), and `bound/flag_n.py`, `bound/hyperplane.py`.

## 9. Shape cells: the radii and the product bound at the same shape (new 2026-12-06; reviewed)

> **Not yet reviewed.** Written by a research agent. The lemmas of this section are ours. The proofs are complete as written, the finite part is checked by `cells.py` in exact and interval arithmetic, but no second reader has gone through it.

### 9.0 The idea

The floor of §6.4 adds two worst cases that cannot occur together.

- The radius of the binding scenario (§4.3: $j-1$ coloops, $E'$ of rank $2$ with $m=n-j+1$ elements) is $R=\frac{j}{n+1}\big/\sqrt{\Psi(m,2,2)}$, and $\Psi(m,2,2)\approx3.0\,m$ is a supremum over shapes. It is attained when the runners of $E'$ have $u\approx0.6$ and all the coloops have $u$ close to $1$.
- The product bound uses $P(u)\le(r_n/n)^{2n}$, which is attained when sixteen runners have $u\approx0.07$.

At the second shape, $\sum_{E'}q_i\approx1.14\,m$ and the weight share of $E'$ is small, so $(\sum_{E'}\sqrt{c_i})^2\le2.3\,m$ and every radius is larger by a factor of about $1.15$. At the first shape $\ln P$ is smaller than its maximum by more than $100$. A counterexample has one shape. In floating point, the supremum over all shapes of "product bound with the radii of that shape" is about $532.2$ (attained near four runners at $u=0.133$, three between $0.09$ and $0.11$, nine at $0.074$), against the floor $571.40$.

To make this rigorous the set of shapes is covered by **cells**, and the staged closure of §6 is run in every cell with bounds that are valid in that cell. The class exclusion of §5 is also sharper in a cell, because the cell bounds the weight share of every set of $k$ runners from below.

What limits the result is again the start of the cascade (§6.3), not the new floor: with a lower $T$ the quantity $\Delta=B-T+\ldots$ is larger at every stage, fewer classes can be excluded at the beginning, and the cells have to be finer for the cascade to start. The targets below are what a search of moderate size reached. They are not the limit of the method.

### 9.1 Cells

Let $v$ be a counterexample, $i_0$ its fastest runner ($u_{i_0}=1$, $x_{i_0}=\tfrac12$, $q_{i_0}=2$; it is unique because the speeds are distinct). Order the other $n-1$ runners by decreasing $x_i=u_i^2/q(u_i)$, which is the order of decreasing speed: $x_{(1)}\ge\dots\ge x_{(n-1)}$. This sequence is the **profile** of $v$.

A **cell** is given by block sizes $s_1,\dots,s_G\ge1$ with $\sum s_g=n-1$ and rationals $0\le a_g\le b_g\le1$. Block $g$ consists of the ranks $s_1+\dots+s_{g-1}+1,\dots,s_1+\dots+s_g$, and $\mu_g$ is the mean of $x$ over block $g$. A profile lies in the cell if
$$x(a_g)\le\mu_g\le x(b_g)\qquad\text{for all }g.$$
Here $x(u)=u^2/q(u)$ is increasing on $[0,1]$, with $x(0)=0$ and $x(1)=\tfrac12$.

Because the profile decreases, $\mu_1\ge\mu_2\ge\dots\ge\mu_G$, and every element of block $g$ is at most every element of block $g-1$ and at least every element of block $g+1$. Hence, with $b_0=1$ and $a_{G+1}=0$,
$$x(a_{g+1})\le\mu_{g+1}\le x_i\le\mu_{g-1}\le x(b_{g-1})\qquad\text{for every rank }i\text{ in block }g.\tag{9.1}$$
Write $\alpha_g=a_{g+1}$ and $\beta_g=b_{g-1}$ for these bounds on the elements. For the same reason one may assume $a_g\ge a_{g+1}$ and $b_g\le b_{g-1}$ (`tighten`); a cell with some $a_g>b_g$ after this is empty.

**Lemma 9.1 (covers).** (i) The cell with one block, $a_1=0$, $b_1=1$, contains every profile. (ii) *Mean split.* For $a_g<\theta<b_g$, every profile of a cell lies in the cell with $a_g$ replaced by $\theta$ or in the cell with $b_g$ replaced by $\theta$. (iii) *Rank split.* If $s_g\ge2$, every profile of a cell lies in the cell in which block $g$ is replaced by two blocks, of sizes $\lfloor s_g/2\rfloor$ (the top ranks) and $s_g-\lfloor s_g/2\rfloor$, with intervals $[a_g,\beta_g]$ and $[\alpha_g,b_g]$.

*Proof.* (i) $0\le\mu\le\tfrac12$. (ii) $\mu_g\ge x(\theta)$ or $\mu_g\le x(\theta)$. (iii) The mean $\mu'$ of the top ranks of the block is at least $\mu_g\ge x(a_g)$ and, by (9.1), at most $x(\beta_g)$; the mean $\mu''$ of the other ranks is at most $\mu_g\le x(b_g)$ and at least $x(\alpha_g)$. ∎

A **cover tree** is a tree of such splits starting from the cell of (i). By the lemma its leaves cover all profiles. `leaves` replays a tree with these three operations only, so a tree that is stored in a file cannot produce a family that fails to cover.

### 9.2 Facts about $\varphi_n$

Write $\ell(u)=\ln\varphi_n(u)=2\ln u-n\ln q(u)$, regarded as a function of $x=x(u)\in(0,\tfrac12]$. By the proof of Lemma S, step 2,
$$\frac{d\ell}{dx}=\Gamma(u)=\frac{q(u)\,D_n(u)}{u^2(1+u)},\qquad D_n(u)=(n-1)u^2-(n-2)u+1,$$
and $\Gamma'(u)$ has the sign of the polynomial $N_n(u)=(qD_n)'(u)\,u(1+u)-q(u)D_n(u)(2+3u)$ of degree $5$. For $n=17$ (`check_shape_facts`, exact rational arithmetic except (F3), which is interval arithmetic):

- **(F1)** $D_{17}(\tfrac{361}{5000})>0>D_{17}(\tfrac{181}{2500})$ and $\tfrac{181}{2500}<\tfrac{15}{32}$. So $\tfrac{361}{5000}<u^*<\tfrac{181}{2500}<u^{**}$: $\varphi_n$ increases on $(0,\tfrac{361}{5000}]$, and on $[\tfrac{181}{2500},1]$ it first decreases and then increases, so its maximum over a subinterval is at an end point.
- **(F2)** $N_{17}<0$ on $(0,\tfrac{17}{125}]$ and $N_{17}>0$ on $[\tfrac{11}{80},1]$ (on each of $4000$ subintervals the positive and the negative monomials are bounded separately). So $\ell$ is a concave function of $x$ for $u\le0.136$ and a convex one for $u\ge0.1375$. (The inflection is at $u\approx0.1367$.)
- **(F3)** $\ell(u)\le-7.429-8.7\,x(u)$ for all $0<u\le1$ (adaptive subdivision; on $[u_1,u_2]$ the left side is at most $2\ln u_2-n\ln q(u_1)$ and the right side at least its value at $u_2$). The line is within $0.002$ of the upper concave hull of $\ell$, which touches $\ell$ near $u=0.076$ and at $u=1$.

Consequently $\hat\ell(x)=\min\bigl(\ln\bar\psi(x),\,-7.429-8.7x\bigr)$ is concave on $(0,\tfrac12]$ (a minimum of two concave functions; $\ln\bar\psi$ is concave by Lemma S, step 2) and $\ell\le\hat\ell$.

### 9.3 Lemma C: bounds that hold in a cell

Fix a cell and a counterexample $v$ with profile in it. Put $\Sigma=\sum_ix_i=\tfrac12+\sum_gs_g\mu_g$, so that
$$\Sigma^{\mathrm{lo}}:=\tfrac12+\sum_gs_gx(a_g)\ \le\ \Sigma\ \le\ \tfrac12+\sum_gs_gx(b_g)=:\Sigma^{\mathrm{hi}}.$$
Let $q_x(t)$ denote $q$ as a function of $x$, that is $q_x(x(u))=q(u)$; it is increasing and concave (proof of Lemma R).

**Lemma C0 (part of a block).** Let $A$ be a set of $c$ ranks of block $g$, $1\le c<s_g$, and $t=\sum_{i\in A}x_i$. Then
$$t^{\mathrm{lo}}:=\max\bigl(c\,x(\alpha_g),\ s_gx(a_g)-(s_g-c)x(\beta_g)\bigr)\ \le\ t\ \le\ \min\bigl(c\,x(\beta_g),\ s_gx(b_g)-(s_g-c)x(\alpha_g)\bigr)=:t^{\mathrm{hi}},$$
$$\sum_{i\in A}q_i\le\min\bigl(c\,q_x(t/c),\ s_gq(b_g)-(s_g-c)q(\alpha_g)\bigr),\qquad\prod_{i\in A}q_i\le q_x(t/c)^c.$$
For $A$ the whole block: $t=s_g\mu_g\in[s_gx(a_g),s_gx(b_g)]$, $\sum_Aq_i\le s_gq(b_g)$ and $\prod_Aq_i\le q(b_g)^{s_g}$.

*Proof.* The bounds on $t$ are (9.1) applied to the elements of $A$, and $t=s_g\mu_g-\sum_{i\notin A}x_i$ with (9.1) applied to the other elements. By Jensen, $\sum_Aq_i\le c\,q_x(t/c)$. Also $\sum_Aq_i=\sum_{\text{block}}q_i-\sum_{i\notin A}q_i\le s_gq_x(\mu_g)-(s_g-c)q(\alpha_g)$. The product is at most the $c$-th power of the mean. ∎

**Lemma C.** In a cell:

- **(C1)** $\ln P(u)\le\sum_gs_gJ_g-n\ln(2\Sigma^{\mathrm{lo}})$, where $J_g$ is the smallest of the following numbers that are available. (a) $\max\{\ell(u):\alpha_g\le u\le\beta_g\}$, or for a block of one runner $\max\{\ell(u):a_g\le u\le b_g\}$. (b) $\max\{\hat\ell(x):x(a_g)\le x\le x(b_g)\}\le\min\bigl(\ln\bar\psi(x(b_g)),\,-7.429-8.7\,x(a_g)\bigr)$. (c) If $\beta_g\le\tfrac{17}{125}$: $\max\{\ell(u):a_g\le u\le b_g\}$. (d) If $\alpha_g\ge\tfrac{11}{80}$ and $\alpha_g<\beta_g$: the larger of the values at $x(a_g)$ and $x(b_g)$ of the chord of $\ell$ between $x(\alpha_g)$ and $x(\beta_g)$.
- **(C2)** For every $F\subseteq[n]$ with $k$ elements, every $\rho\ge1$ and $m>0$: $\bigl(\sum_Fq_i\bigr)\min(m,\rho-w_F)\le\Psi_{\mathrm{cell}}(k,\rho,m)$, the number defined in the proof.
- **(C3)** Every set of $k\le n-1$ runners has $\sum x_i\ge X^{\mathrm{bot}}_k$, hence weight share at least $X^{\mathrm{bot}}_k/\Sigma^{\mathrm{hi}}$. Here $X^{\mathrm{bot}}_k$ is the sum of $s_gx(a_g)$ over the lowest blocks that fit into $k$ ranks, plus $t^{\mathrm{lo}}$ of Lemma C0 for the remaining $c$ ranks of the next block (or $0$ if that is negative).
- **(C4)** The product of the $j$ largest $q_i$ is at most $Q^{\mathrm{top}}_j:=2\prod q(b_g)^{s_g}\cdot q_x(t^{\mathrm{hi}}/c)^c$, the product over the highest blocks that fit into $j-1$ ranks, and $t^{\mathrm{hi}}$ for the remaining $c$ ranks of the next block.
- **(C5)** For every set $A$ of $m$ of the $n-1$ ranks, $\sum_{i\in A}\ell(x_i)\le\mathrm{rest}_m$, the sum of the $m$ largest of the numbers $E_i$, where $E_i$ is the bound (a) of the block of rank $i$.

*Proof.* (C1) By (5.1), $P(u)=(2\Sigma)^{-n}\prod_{i\ne i_0}\varphi_n(u_i)$, so $\ln P=-n\ln(2\Sigma)+\sum_g\sum_{i\in g}\ell(x_i)$, and $\Sigma\ge\Sigma^{\mathrm{lo}}$. For one block: (a) is (9.1). (b) is Jensen for the concave majorant $\hat\ell$ of §9.2: $\tfrac1{s_g}\sum\ell(x_i)\le\hat\ell(\mu_g)$; $\ln\bar\psi$ is non-decreasing and the line decreases. (c) If $\beta_g\le\tfrac{17}{125}$, all elements lie where $\ell$ is concave (F2), so $\tfrac1{s_g}\sum\ell(x_i)\le\ell(\mu_g)$. (d) If $\alpha_g\ge\tfrac{11}{80}$, all elements lie where $\ell$ is convex, so $\ell(x_i)$ is at most the chord at $x_i$; the chord is linear, so the mean is at most the chord at $\mu_g$, which is at most its larger end value on $[x(a_g),x(b_g)]$. The maxima of $\ell$ over intervals are evaluated by (F1).

(C2) Let $F$ contain $e\in\{0,1\}$ times the fastest runner and $c_g$ ranks of block $g$, with sums $t_g$ of $x$. Then $\sum_Fq_i=2e+\sum_g\sum_{F\cap g}q_i$ and $w_F=(\tfrac e2+\sum_gt_g)/\Sigma$. For each block with $0<c_g<s_g$ the interval $[t^{\mathrm{lo}},t^{\mathrm{hi}}]$ of Lemma C0 is cut into finitely many pieces $[p_i,p_{i+1}]$; on the piece that contains $t_g$, $\sum_{F\cap g}q_i\le\min\bigl(c_gq_x(p_{i+1}/c_g),\ s_gq(b_g)-(s_g-c_g)q(\alpha_g)\bigr)$ and $t_g\ge p_i$. For a whole block the pair is $(s_gq(b_g),\ s_gx(a_g))$. So there is a choice of one option $(Q_g,X_g)$ per block, with total count $k-e$, such that $\sum_Fq_i\le2e+\sum Q_g$ and $w_F\ge(\tfrac e2+\sum X_g)/\Sigma^{\mathrm{hi}}$. Since $0\le\rho-w_F$, the left side of (C2) is at most $(2e+\sum Q_g)\min\bigl(m,\rho-(\tfrac e2+\sum X_g)/\Sigma^{\mathrm{hi}}\bigr)$. $\Psi_{\mathrm{cell}}(k,\rho,m)$ is the maximum of this expression over all choices of options with total count $k-e$, $e\in\{0,1\}$; it is computed by dynamic programming over the blocks, keeping for each count the pairs $(\sum Q,\sum X)$ that are not dominated (larger $Q$ and smaller $X$ give a larger value).

(C3) A set of $k$ runners has $\sum x_i$ at least the sum over the $k$ lowest ranks (the fastest runner has the largest $x$). Apply Lemma C0 block by block.

(C4) The largest $q$ is $2$, the next ones are those of the top ranks. Apply Lemma C0.

(C5) is (9.1), rank by rank. ∎

*Remarks.* For a cell of one block, (C2) is Lemma R with the weight $w_F$ computed from $\Sigma^{\mathrm{hi}}$ instead of the worst case $x_i=\tfrac12$ off $F$. For a cell with $a_g=b_g$ for all $g$ and equal means, all the bounds are attained by the profile with all $x_i$ equal. So nothing is lost on flat profiles, and the profiles that matter are nearly flat.

*Arithmetic.* The $a_g,b_g$ are rationals, $q$ and $x$ are exact rationals. $q_x(t)$ is bounded by $q(u')$ for a rational $u'$ with $x(u')\ge t$, checked exactly (`u_of_x_hi`). Before the dynamic programme the $Q$ are rounded up and the $X$ down to multiples of $2^{-64}$. $\Psi_{\mathrm{cell}}$ is then an exact rational, and the code uses $\min(\Psi_{\mathrm{cell}},\Psi)$ with the $\Psi$ of Lemma R. *Numerical cross-check* (`test_lemma_C_numeric`): for random profiles in random cells, (C1), (C3), (C4), (C5) hold, and (C2) holds against the maximum over all subsets $F$ of sizes $1,2,3,17$ and two random sizes, by brute force.

### 9.4 The scenario table and the exclusion in a cell

**Theorem 4.2 in a cell.** Theorem 4.2 holds for a counterexample with profile in a given cell when every $\Psi(k,\rho,m)$ in the definition of "passes" and in the conditions on $\Psi(1,1,1)$ is replaced by $\min(\Psi,\Psi_{\mathrm{cell}})(k,\rho,m)$.

*Proof.* In the proof of Theorem 4.2, $\Psi$ enters only as an upper bound for $(\sum_{i\in F'}\sqrt{c_i})^2$ over a set $F'$ with $k$ elements, rank at most $\rho$ and $\sum_{F'}h_i\le m$, and (for $k=1$) as an upper bound for $c_i$. By Cauchy–Schwarz and (h2), (h3), as in the proof of Lemma R, $(\sum_{F'}\sqrt{q_ih_i})^2\le(\sum_{F'}q_i)\min(m,\rho-w_{F'})$, which is at most $\Psi_{\mathrm{cell}}(k,\rho,m)$ by (C2). For one coordinate, $c_i=q_ih_i\le q_i\min(1,1-w_i)$. ∎

In the binding scenario this gives $R=\frac j{n+1}\big/\sqrt{\Psi_{\mathrm{cell}}(n-j+1,2,2)}$ (`test_cell_radii_improve_on_the_table`).

**Lemma E′ (exclusion in a cell).** Let $v$ be a counterexample with profile in a given cell, with $DN_L\mid\prod v$ as in Lemma F, $\ln(DN_L)\ge T$, and $\ln\prod v<B$. Let $C$ be a parallel class of $M(V_j)$ with $k\ge2$ elements, $R>0$, and
$$\ln\rho^*=\frac{2\Delta(k)}{k-1}+\ln Q^{\mathrm{top}}_j+j\ln\frac{4R^2}j,\qquad\Delta(k)=B-T+\sum_{p\mid D}\beta_p(k)\ln p.$$
Then $T_j>4R^2$ in each of the following cases.

- **(W) weight.** $X^{\mathrm{bot}}_k/\Sigma^{\mathrm{hi}}\ge\rho^*$.
- **(L) light.** $\ln\prod v\ge\Lambda_0$, $\prod_{i\le d}t_i\ge K$, $\rho^*<\tfrac1{n-k+1}$, and
$$\tfrac12\Bigl[k\ln\bar\psi\Bigl(\frac{\rho^*\Sigma^{\mathrm{lo}}}k\Bigr)-n\ln(2\Sigma^{\mathrm{lo}})+\mathrm{rest}_{n-1-k}\Bigr]-\tfrac n2\ln K<\Lambda_0.$$
- **(S′)** $\ln\prod v\ge\Lambda_0$, $\prod_{i\le d}t_i\ge K$, $j\le n-k$, $\rho_0\,2^j<\tfrac1{n-k+1}$ for $\ln\rho_0=\frac{2\Delta(k)}{k-1}+j\ln\frac{4R^2}j$, and the second inequality of Lemma E holds with $F=4R^2$, $\Delta=\Delta(k)$ and $\Lambda_0$ (`joint_ok` checks all of these).

A class at level $j$ has $k\le n-j\le n-1$ elements, so $X^{\mathrm{bot}}_k$ and $\mathrm{rest}_{n-1-k}$ are defined.

*Proof.* Suppose $T_j\le4R^2$. By Lemma F, $d=\gcd(v_C)$ has $d^2<e^{2\Delta(k)/(k-1)}$. By Lemma D and (C4), $\rho_C\le d^2Q_j(4R^2/j)^j<\rho^*$.

(W) By (C3), $\rho_C\ge X^{\mathrm{bot}}_k/\Sigma^{\mathrm{hi}}\ge\rho^*$, a contradiction.

(L) As in the proof of Lemma S, $\rho_C<\tfrac1{n-k+1}$ shows that the fastest runner is not in $C$, and (5.1) gives $\ln P=-n\ln(2\Sigma)+\sum_C\ell(x_c)+\sum_{i\notin C\cup\{i_0\}}\ell(x_i)$. The last sum is at most $\mathrm{rest}_{n-1-k}$ by (C5). By steps 2 and 3 of that proof, $\sum_C\ell(x_c)\le k\ln\bar\psi(\rho_C\Sigma/k)\le k\ln\bar\psi(\rho^*\Sigma/k)$. By step 4, $f(\Sigma)=-n\ln\Sigma+k\ln\bar\psi(\rho^*\Sigma/k)$ is decreasing, and $\Sigma\ge\Sigma^{\mathrm{lo}}$. So $\ln P$ is at most the bracket, and (2.1) gives $\ln\prod v<\Lambda_0$, a contradiction.

(S′) is Lemma E; it uses nothing about the cell. ∎

*Remarks.* For the cell of one block with $[a,b]=[0,1]$: $Q^{\mathrm{top}}_j=2^j$, $\Sigma^{\mathrm{lo}}=\tfrac12$, $\mathrm{rest}_m=m\ln\Phi_n$, and (L) is the first alternative of Lemma E. (W) is new: it needs no lower value $\Lambda_0$, and in a cell in which no runner is very slow it excludes classes that Lemma E cannot. $\ln\bar\psi(x)$ is bounded by $\ell(u')$ for a rational $u'\le\tfrac{361}{5000}$ with $x(u')\ge x$ (F1), and by $\ln\Phi_n$ otherwise (`ln_psibar_hi`).

### 9.5 The closure over a cover

**Proposition 9.2 (one step).** Let $\Lambda_1>\Lambda_0\ge T$. Suppose every counterexample $v$ with $DN_L\mid\prod v$ and $\ln(DN_L)\ge T$ has $\ln\prod v<\Lambda_1$. Suppose a finite family of cells contains every profile, and in each cell the following procedure ends with a number $B^{\mathrm{fin}}<\Lambda_0$. Then every such $v$ has $\ln\prod v<\Lambda_0$.

*Procedure in a cell.* As in Proposition 6.1, with these changes. $B^{(\sigma)}=\min\bigl(\Lambda_1,\ \tfrac12L-\tfrac n2\ln K^{(\sigma)}\bigr)$, where $L$ is the smaller of the bound (C1) and $2n\ln\tfrac{r_n}n$. A scenario is covered by Theorem 4.2 in the cell. A class is excluded by Lemma E′ with $B=B^{(\sigma)}$, $K=K^{(\sigma)}$ and the given $\Lambda_0$.

*Proof.* Let $v$ be such a counterexample with $\ln\prod v\ge\Lambda_0$, and take a cell that contains its profile. The induction of Proposition 6.1 goes through: at each stage $T_j>4(R^{(\sigma)}_j)^2$ for all $j$, $\prod t_i\ge K^{(\sigma)}$, and $\ln\prod v<B^{(\sigma)}$ by (2.1) and (C1). At the end $\ln\prod v<B^{\mathrm{fin}}<\Lambda_0$, a contradiction. ∎

**Theorem C″.** Let $686.602945=\Lambda^{(0)}>\Lambda^{(1)}>\dots>\Lambda^{(m)}=T$ and suppose Proposition 9.2 applies to each pair $(\Lambda^{(i-1)},\Lambda^{(i)})$ with a cover of its own. Then no primitive counterexample has $\prod v$ divisible by $DN_L$ with $N_L$ squarefree, prime to $D$, and $\ln(DN_L)\ge T$.

*Proof.* $\ln\prod v<\Lambda^{(0)}$ is the plain flag bound. Step $i$ gives $\ln\prod v<\Lambda^{(i)}$, and the last step contradicts $\ln\prod v\ge\ln(DN_L)\ge T$. ∎

**How it is checked.** A certificate (`cells_cert/NAME.json.gz`) holds $T$, $D$, the chain, and one cover tree per step. `cells.verify_cert` checks that the chain starts at the plain flag bound, that consecutive steps fit and that the last lower value is $T$; replays each tree (Lemma 9.1); and for every leaf builds the bounds of Lemma C (`RCell`) and runs `check_stages`, which justifies every radius from the previous stage with the exact predicates of Theorem 4.2 and the interval predicates of Lemma E′, exactly as `multistep.check_stage_list` does. The radii that are tried come from a floating-point copy of the procedure (`fev`); a radius that the rigorous predicates do not confirm is lowered or dropped, so the floating-point code is not part of the proof. The trees are found by `cells_search.py` (depth-first, floating point).

### 9.6 Result (computed, exact and interval arithmetic; reviewed)

**Review (2026-12-06).** Two independent referee agents checked §9. The first read every lemma of §9 against the code and tested 822 adversarial cells with about 6,260 extremal profiles (brute force over all $2^{17}$ subsets for (C2)): zero violations, with the bounds attained, so they are tight rather than loose by accident. The second re-derived (F1)–(F3) by numerical differentiation, replayed all 26 split trees with its own code (identical leaf sets), re-ran the full certificate `verify_cert("d74_560")` (every step ok; it closes; gate target $539.4021145$), and re-verified **all 22,432 leaves** with its own implementation of Lemma C, the cell DP, the triple lists and Lemma E′ (floating point, corroborating the interval-arithmetic run). No error was found. The heuristic remarks below ($532.2$, "about $T=545$") are floating point and were not checked.


**One verification serves the three divisors.** $\beta_p(k)$ of Lemma F is non-decreasing in the exponent $e_p$: it is the maximum over integers $a\ge0$ of $(k-1)a-(ka-e_p)^+$, and each of these terms is non-decreasing in $e_p$ (also tested in `test_beta_is_monotone_in_the_exponent`), so for a divisor $D'$ of $D$ the number $\Delta(k)$ of $D'$ is at most that of $D$ at the same $B$ and $T$. Every condition of Lemma E′ is monotone in $\Delta(k)$: $\ln\rho^*$ increases with it, and $\bar\psi$ is non-decreasing. So a certificate checked with the $\Delta$ of $D=2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ proves Theorem C″ for the same $T$ and for each of $\operatorname{lcm}(2,\ldots,18)$, $D_7$ and $D$ in the hypothesis "$D'N_L\mid\prod v$, $\ln(D'N_L)\ge T$".

| certificate | $T$ | chain of lower values | cells | gate target $T-\ln D'$ |
| --- | --- | --- | --- | --- |
| `d74_560` | $560$ | $681,\ 676,\ \ldots,\ 566,\ 561,\ 560$ (steps of $5$ from $681$ to $561$) | $22432$ in $26$ steps; the largest covers have $5257$ ($636\to631$), $3844$, $3176$ and $2608$ cells; the first seven steps need one cell | $<543.678781$ with $\operatorname{lcm}(2,\ldots,18)$; $<541.599340$ with $D_7$ (forced $2^7$); $<539.402115$ with $2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ |

**Theorem C″ (result).** Assume the inputs of §6.3 (without the relation-rank prior: the chain starts at the plain flag bound). Let $D'$ be one of the three divisors, known to divide $\prod v$ for every primitive counterexample, and $P$ a set of primes $p > 18$ each dividing $\prod v$ for every primitive counterexample. If $\sum_{p\in P}\ln p$ is at least the gate target of $D'$ in the table, then $\mathrm{LRC}(17)$ holds.

Every one of the $22432$ leaves passed `verify_leaf` (`python3 cells.py d74_560`, about 9 minutes on 4 cores). *Run record:* 2026-12-06, `python3 cells.py d74_560` from `computations/lonely-runner/bound/multistep/`; output: the three facts about $\ell$ `True`, each of the 26 steps `ok` with the cell counts of the table, and `closes: True;  gate target T - ln D < 539.402115`. The improvement over §6.4 is $11.41$ in every target.

Observations.

- *What limits $T$.* Not the new floor. In floating point, for a single shape (a cell reduced to a point, exclusion (W) only, no chain) the closure succeeds for $T$ above a critical value between $532$ and $544.3$ for every shape tried (two-block shapes on a grid of 15 values of $u$, and the shapes near the optimum of §9.0); the largest values, about $544$, occur for one fast runner at $u\approx0.2$–$0.3$ and fifteen at $u\approx0.02$–$0.07$. So with fine enough cells the method should reach about $T=545$. The cost is the number of cells at the start of the cascade (priors $645$ to $600$), where $\Delta$ is large. *(2026-12-10: §10 removes this limit; with Lemma SH single shapes close down to about $523$, below the floor $532.3$.)*
- *The search is not optimised.* Splits bisect the widest interval in a fixed metric. A search that splits at the thresholds of Lemma E′ would need fewer cells.
- *Silver's number.* The target $539.40$ is below the $540.69$ that corresponds to his claimed $561.98$ (§0). The two are not comparable in detail: his divisor is $D_2$, and his is a claim without published proof.

## 10. The shift lemma in the exclusion: large classes have a small common factor (new 2026-12-10; reviewed)

> **Reviewed (2026-12-10) by two independent referee agents; the targets depend on the unrefereed $\mathrm{LRC}(15)$ and $\mathrm{LRC}(16)$ more heavily than those of §9** (§10.2). Written by a research agent. Lemma SH is a restatement of Lemma S of `gates.md` (itself the weighted form of Allikvere's few-exception shift, his Lemma 3.12); its use in the exclusion of §9.4 is new here. The finite part is checked by `cells.py` in exact and interval arithmetic. The review is summarised in §10.6.

### 10.0 Why §9 stops at 560: a profile of the failing cells

Before changing anything, the search of §9 was profiled at $T=552$ (floating point; `cells.fev` with counters, the first 5000 to 6000 nodes of the depth-first search of each step). For a cell, call its **floor** the bound it gives when every class is excluded (the column $k_1=1$ of the scenario table in the cell).

| step | failing nodes | floor $\ge$ lower | what binds in the cells that fail |
| --- | --- | --- | --- |
| $640\to635$ | $3209$ | $0$ | the floor of the deepest failing cells is about $552.5$, but the bound stays at the prior: no radius improves enough. Scenarios $(j,k_1)$ at which the radius is stuck: $(1,16)$, $(2,14)$, $(3,11)$, $(4,9$–$10)$, $(5,7)$, …, $(13,4)$, $(14,3)$ |
| $625\to620$ | $3263$ | $0$ | the same; floor about $547$ |
| $600\to595$ | $3197$ | $0$ | the same at levels $1$–$4$ and $12$–$14$; floor about $554.5$ |
| $553\to552$ | $3232$ | $3224$ | the floor itself: cells with several runners at $u\in[0.3,1]$, where the cell bound is far above the bound of any single shape in it |

So there are two different obstacles.

**(a) The start of the cascade** (priors $640$ to $600$). For a single shape (a cell reduced to a point) and one step, let the *critical $T$* be the smallest $T$ at which the floating-point closure succeeds. A hill climb over shapes gives a critical $T$ of about $545.3$ for the step $625\to620$ (worst shape found: one runner at $u\approx0.23$, the others between $0.016$ and $0.11$), $540.5$ at $640\to635$ and $531$ at $600\to595$. The critical $T$ is the same for the step $625\to624$, so shorter steps do not help. At the worst shape, widening every runner to an interval $[ue^{-w},ue^{w}]$ raises the critical $T$ by $0.3$, $1.0$, $1.8$, $3.8$ for $w=0.02$, $0.1$, $0.2$, $0.3$. At $T=552$ the margin is $6.7$, so a cell may be about a factor $1.8$ wide in each of sixteen coordinates. That is a cover of very many cells: this is the blow-up.

At that shape with $T=545$, the first stage of the closure gives the bound $624.86$ against the prior $625$, so the cascade does not start. The block minimum of Lemma M depends there on four levels only: raising $R_j$ by $10\%$ lowers the bound by $1.4$, $1.7$, $10.6$, $2.4$ for $j=1,2,13,14$ and by nothing for the other levels. Raising $R_1$ or $R_2$ to the floor value is worth $7.5$ and $7.9$. At levels $1$ and $2$ the radius is held down by classes of $14$, $15$ and $16$ speeds: such a class is excluded by weight only if its gcd $d$ is small, and the waste inequality gives only $\ln d<\Delta/(k-1)\approx6$ when $\Delta\approx87$.

**(b) The floor** (the last steps). Single shapes have floor at most $532.3$ (local maxima $532.28$, $529.35$, $527.43$, with zero, one and two extra runners at $u=1$; hill climbs from eight starts). A shape with four runners at $u=0.75$ has floor $521$, but a cell that lets four runners range over $[0.58,1]$ has floor $552$: the product bound is evaluated at the slow end of each block and the radii at the fast end, and the two errors add. The split rule of §9 (bisect the widest interval in a fixed metric) does not see this.

### 10.1 Lemma SH

Recall $g=\tfrac1{n+1}$.

**Lemma SH (shift; Lemma S of `gates.md` for integer speeds).** Let $v\in\mathbb Z^n_{>0}$, let $C\subseteq[n]$ have $k$ elements, $1\le k\le n-1$, and let $d\ge1$ divide $v_c$ for every $c\in C$. Assume $\mathrm{LRC}(k')$ for all $k'\le k$. For $i\notin C$ put $e_i=\gcd(v_i,d)$ and $d_i=d/e_i$. If
$$\sum_{i\notin C}\frac{\lceil 2g\,d_i\rceil}{d_i}<1,$$
then $v$ has a lonely time: some real $\tau$ has $\lVert\tau v_i\rVert\ge g$ for all $i\in[n]$.

*Proof.* The $v_c$, $c\in C$, are positive integers; by $\mathrm{LRC}(k)$ (repeated speeds are allowed: for $k'$ distinct values use $\mathrm{LRC}(k')$, $k'\le k$) there is $t_0$ with $\lVert t_0v_c\rVert\ge\tfrac1{k+1}\ge g$ for $c\in C$. For $a\in\{0,\dots,d-1\}$ put $\tau_a=t_0+a/d$. Since $d\mid v_c$, $\tau_av_c\equiv t_0v_c\pmod 1$, so the runners of $C$ are at distance at least $g$ at every $\tau_a$.

Fix $i\notin C$ and write $v_i=e_ir_i$ with $\gcd(r_i,d_i)=1$. Then $\tau_av_i=t_0v_i+ar_i/d_i$, and as $a$ runs through $0,\dots,d-1$ the residue $ar_i\bmod d_i$ takes each value exactly $e_i$ times. The points $t_0v_i+l/d_i$, $l\in\mathbb Z/d_i$, are equally spaced on the circle with gap $1/d_i$. An open arc of length $2g<1$ contains at most $\lceil2gd_i\rceil$ of them: if it contains $N$ points, they span $(N-1)/d_i<2g$, so $N<2gd_i+1$. So at most $e_i\lceil2gd_i\rceil$ values of $a$ have $\lVert\tau_av_i\rVert<g$. The number of $a$ that are bad for some $i\notin C$ is at most $\sum_{i\notin C}e_i\lceil2gd_i\rceil=d\sum_{i\notin C}\lceil2gd_i\rceil/d_i<d$. Some $a$ is good for every $i$, and $\tau_a$ is a lonely time. ∎

For $m\ge1$ with $2gm<1$ let
$$\mu(m)=\max\Bigl\{\delta\in\mathbb Z_{\ge1}:\ \frac{\lceil2g\delta\rceil}{\delta}\ge\frac1m\Bigr\}.$$
The set is finite: $\lceil2g\delta\rceil<2g\delta+1$, so $\delta\le m\lceil2g\delta\rceil$ forces $\delta<m/(1-2gm)$. It contains $1$.

**Corollary 10.1.** Let $v$ be a primitive counterexample to $\mathrm{LRC}(n)$ and assume $\mathrm{LRC}(k')$ for all $k'\le n-1$. Define $D(n)=1$ and $D(k)=D(k+1)\,\mu(n-k)$ for $k<n$ with $2g(n-k)<1$. If an integer $d\ge1$ divides at least $k$ of the speeds, then $d\le D(k)$.

*Proof.* By downward induction on $k$. For $k=n$, $d$ divides every speed and $v$ is primitive, so $d=1$. Let $k<n$ and let $d$ divide $v_c$ for $c\in C$, $\lvert C\rvert=k$. Since $v$ has no lonely time, Lemma SH gives $\sum_{i\notin C}\lceil2gd_i\rceil/d_i\ge1$. The sum has $n-k$ terms, so some $i\notin C$ has $\lceil2gd_i\rceil/d_i\ge\tfrac1{n-k}$, that is $d_i\le\mu(n-k)$. The integer $e_i=\gcd(v_i,d)$ divides the $k+1$ speeds of $C\cup\{i\}$, so $e_i\le D(k+1)$. Hence $d=d_ie_i\le\mu(n-k)D(k+1)$. ∎

**Values for $n=17$** ($g=\tfrac1{18}$, so the condition is $\delta\le m\lceil\delta/9\rceil$; `shift_mu`, `shift_D`, computed exactly and compared with a search over $\delta<5000$ in `test_mu_against_definition`):

| $m=n-k$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $\mu(m)$ | 1 | 2 | 3 | 4 | 10 | 12 | 28 | 64 |
| $k$ | 16 | 15 | 14 | 13 | 12 | 11 | 10 | 9 |
| $D(k)$ | 1 | 2 | 6 | 24 | 240 | 2880 | 80640 | 5160960 |
| $\ln D(k)$ | 0 | 0.69 | 1.79 | 3.18 | 5.48 | 7.97 | 11.30 | 15.46 |

For $k\le8$ there is no bound of this kind ($\lceil2g\delta\rceil/\delta\ge\tfrac19$ for every $\delta$).

*Remarks.* The bound uses no gate prime and does not depend on $\Delta$. A class of $16$ speeds of a primitive counterexample has gcd $1$; a class of $15$ has gcd at most $2$. §7 mentions a cruder form of the recursion ($1,2,8,56,\dots$) and sets it aside as too weak to replace the gates. Here it is not a replacement: it is used together with the waste inequality, and only for the large classes, where the waste inequality is weak at the start of the cascade. The recursion bounds one term of the sum; using the whole sum and the gcds of several $e_i$ should give smaller $D(k)$ for $k\le14$. That was not worked out, because it is not what limits $T$ any more.

*Checks.* `test_counting_step_by_brute_force` (the count of bad $a$, 4000 random cases); `test_shift_construction_end_to_end` (for $n=7$, 150 random speed vectors that satisfy the hypothesis: the time $\tau_a$ of the proof is found); `test_D_bounds_every_admissible_d_for_small_n`.

### 10.2 The exclusion with the capped gcd

**Lemma E″.** In Lemma E′ (§9.4), assume in addition that $v$ is primitive and that $\mathrm{LRC}(k')$ holds for $k'\le n-1$. Then the three cases (W), (L), (S′) remain valid with $\Delta(k)$ replaced by
$$\Delta'(k)=\min\bigl(\Delta(k),\ (k-1)\ln D(k)\bigr)\qquad(\Delta'(k)=\Delta(k)\text{ for }k\le8),$$
provided the inequality in (W) is strict: $X^{\mathrm{bot}}_k/\Sigma^{\mathrm{hi}}>\rho^*$.

*Proof.* The proof of Lemma E′ uses Lemma F only through $d^2<e^{2\Delta(k)/(k-1)}$ for $d=\gcd(v_C)$. Here $C$ has exactly $k$ elements, so $d=\gcd(v_C)$ divides $k$ speeds and Corollary 10.1 applies. By Corollary 10.1, also $d^2\le D(k)^2$. So $d^2\le e^{2\Delta'(k)/(k-1)}$, and Lemma D with (C4) gives $\rho_C\le\rho^*$ (no longer strict), where $\rho^*$ is formed with $\Delta'(k)$. In (W), $\rho_C\ge X^{\mathrm{bot}}_k/\Sigma^{\mathrm{hi}}>\rho^*$ is a contradiction. In (L), the hypothesis $\rho^*<\tfrac1{n-k+1}$ is strict, so $\rho_C<\tfrac1{n-k+1}$ as before; the rest uses only $\rho_C\le\rho^*$ and the monotonicity of $\bar\psi$, and ends with the strict inequality $\ln\prod v<\Lambda_0$. In (S′), Lemma S′ is stated for $\rho_C\le\rho_0Q_j$. ∎

**Proposition 9.2 and Theorem C″ with Lemma E″.** Both hold verbatim with Lemma E″ in place of Lemma E′, for primitive counterexamples; the hypothesis $\mathrm{LRC}(m)$, $m\le16$, is already among the inputs of §6.3. The remark of §9.6 that one verification serves the three divisors also stands: $\Delta'(k)$ is non-decreasing in $\Delta(k)$, and the cap does not depend on the divisor.

**Dependence on the lower cases.** Lemma E″ uses $\mathrm{LRC}(k')$ for $9\le k'\le16$ in an essential way (through $D(k)$); in §9, $\mathrm{LRC}(16)$ was used only for the distinctness of the speeds. The targets of §10 therefore depend on the unrefereed $\mathrm{LRC}(15)$ and $\mathrm{LRC}(16)$ more heavily than those of §9.

In the code: `WasteShift` returns $\Delta'(k)$ as an upper interval end point; `RCell.weight_ok` uses a strict comparison (for every certificate, including `d74_560`); a certificate declares the use of Lemma E″ by `"shift": true`, and `verify_cert` then checks every leaf with `WasteShift`. Certificates without the flag are checked as before.

**What it does to obstacle (a).** In floating point, with the cap, the worst single shapes found close every step of a chain with critical $T$ at most $523$ (step $570\to565$; about $510$ at $580\to575$, $517$ at $600\to595$, below $500$ for priors $620$ and above), and they close the single step from the plain flag bound $686.60$ to $540$ with critical $T\approx523$. So the start of the cascade is no longer what limits $T$: the limit of the method is now the floor, about $532.3$. The chain of lower values is still needed, but only for cells with very slow runners, where the exclusion (L) needs a lower value close to the prior.

### 10.3 Obstacle (b): a finer dynamic programme for (C2)

The profile of §10.0 (b) was continued on the leaves of a cover found for the target $552$. Inside twelve leaves with cell bound $548$ to $551.5$, a hill climb over single shapes found no shape with floor above $531$: the cell bounds are $20$ to $26$ above the shapes they contain (floating point). Of this, about $19$ comes from the radii and $2$ to $5$ from the product bound. Example: the cell with blocks of sizes $4,4,4,2,1,1$ and intervals $[0.187,0.289]$, $[0.1,0.289]$, $[0.0272,0.108]$, $[0.0272,0.108]$, $[0.0255,0.108]$, $[0,0.00825]$ has bound $551.23$; the best shape found in it has floor $530.5$. For the eight runners of the first two blocks, (C2) of §9.3 gives $\Psi_{\mathrm{cell}}(8,2,2)=22.29$, while every shape tried has at most $18.8$. The reason is in the options of the dynamic programme: a whole block contributes the pair $(s_gq(b_g),\,s_gx(a_g))$, its largest possible $\sum q$ together with its smallest possible weight. No profile has both. For part of a block the programme already cuts the range of the partial sum into pieces; for a whole block it did not.

**Lemma C, (C2) in fine form.** Let $n_p\ge1$. (C2) holds with $\Psi_{\mathrm{cell}}$ replaced by the number $\Psi^{\mathrm{fine}}_{\mathrm{cell}}(k,\rho,m)$ defined as in the proof of (C2), with these options.

- *Part of a block* ($0<c<s_g$): the interval $[t^{\mathrm{lo}},t^{\mathrm{hi}}]$ of Lemma C0 is cut into $n_p$ pieces of equal length $[p_i,p_{i+1}]$ (one piece if $t^{\mathrm{hi}}\le1.02\,t^{\mathrm{lo}}$ or $t^{\mathrm{hi}}\le0$), with the pairs $\bigl(\min(c\,q_x(p_{i+1}/c),\ s_gq(b_g)-(s_g-c)q(\alpha_g)),\ p_i\bigr)$, as before.
- *A whole block:* the interval $[s_gx(a_g),\,s_gx(b_g)]$ of $t=s_g\mu_g$ is cut in the same way, with the pairs $\bigl(\min(s_g\,q_x(p_{i+1}/s_g),\ s_gq(b_g)),\ p_i\bigr)$.
- *Rounding:* in every pair the first entry is rounded up to a multiple of $2^{-40}$ and the second down to a multiple of $2^{-11}$.

*Proof.* Only the whole block is new. The sum $t$ of $x$ over the block lies in one of the pieces, so $t\ge p_i$. By Jensen for the concave increasing function $q_x$ (the same step as in Lemma C0, which does not use $c<s_g$), $\sum_{i\in g}q_i\le s_gq_x(t/s_g)\le s_gq_x(p_{i+1}/s_g)$, and $\sum_{i\in g}q_i\le s_gq(b_g)$ as before. So for every set $F$ there is again one option $(Q_g,X_g)$ per block with $\sum_Fq_i\le2e+\sum Q_g$ and $w_F\ge(\tfrac e2+\sum X_g)/\Sigma^{\mathrm{hi}}$, and the left side of (C2) is at most $(2e+\sum Q_g)\min\bigl(m,\rho-(\tfrac e2+\sum X_g)/\Sigma^{\mathrm{hi}}\bigr)$. Rounding $Q_g$ up and $X_g$ down keeps both inequalities. The maximum of that expression over all choices of options is $\Psi^{\mathrm{fine}}_{\mathrm{cell}}$. ∎

Nothing else in Lemma C, Theorem 4.2 in a cell, Lemma E′/E″ or Proposition 9.2 changes: they use (C2) only as an upper bound.

*In the code* (`RCell(cell, fine)` with `fine` $=n_p$; a certificate declares it by `"pieces": 12`). After the rounding every partial sum of $X$ is a multiple of $2^{-11}$, so for each count the programme keeps one number per value of $X$: the largest sum of $Q$ (`dense_dp`; exact 64-bit integers, each $Q$ below $2^{46}$ in units of $2^{-40}$, at most 16 blocks). The front for a count can have several hundred points. The maximum over the front is taken exactly, after a floating-point pass that discards only points whose value is below the largest by more than $2^{-30}$ of its size (`_near_max`; the bound on the rounding error is in its docstring, and `test_near_max_filter_is_exact` compares with the plain maximum). `numpy` is now needed by the verifier in this mode.

*Effect.* In the example cell, $\Psi(8,2,2)$ drops from $22.29$ to $19.62$ and the cell bound from $551.23$ to $541.00$ ($n_p=12$). On a sample of $26$ leaves of the cover for $552$ the bound drops by $4$ to $13$ wherever the floor is what binds (floating point). *Checks:* `test_fine_lemma_C2_numeric` ((C2) against brute force over all subsets, fine mode), `test_dense_dp_dominates_the_exact_front`, `test_fine_mode_is_tighter_here_and_float_agrees`.

### 10.4 The search

`cells_search2.py` (floating point; nothing it produces is trusted). The depth-first search of §9 is kept, with a different choice of the split.

- For a cell, `pfloor` is a cheap lower estimate of its floor: the binding scenario of §4.3 only, and only the sets "the $k$ fastest" with and without the fastest runner. It is $6$ to $17$ below the bound of the full closure on the leaves examined.
- Candidates are the mean split of every block at the midpoint of the metric of §9, and, for every block of at least two runners, the rank split followed by the mean split of either half. A mean interval that is already narrow is not split again.
- The candidates are ranked by the sum, over the children, of the excess of `pfloor` over the target. The best two, and the best of each of the two kinds, are then ranked again by the bounds that the full floating-point closure `fev` gives in their children, and the best is taken.
- `fev` is not called when `pfloor` is more than $4$ above the target. A cell is accepted as a leaf if `fev` closes it, as it is or in layers (§10.5). If it does not close although its floor is below the target (the cascade is the obstacle: cells with very slow runners), the split rule of §9 is used.

Measured: on the step $565\to560$ at $T=552$, with the programme of §9.3, the rule of §9 needs $2202$ cells and the ranking by `pfloor` alone $428$. With the fine programme and layers at $T=545$, the cover for the lower value $548$ from the prior $565$ has $3276$ cells with the ranking by `pfloor` alone and $764$ with the second ranking. An intermediate version without the "best of each kind" could bisect the mean intervals of two blocks of eight runners for ever without splitting them by rank; this is what stopped a first attempt at $T=536$.

### 10.5 Layers of the total weight

After §10.3 the largest remaining inconsistency in a wide cell is between the two bounds for $\Sigma=\sum_ix_i$: the product bound (C1) and the exclusion (L) use $\Sigma\ge\Sigma^{\mathrm{lo}}$, while every weight share, in (C2) and (C3), is divided by $\Sigma^{\mathrm{hi}}$. In the example cell of §10.3, $\Sigma^{\mathrm{lo}}=0.643$ and $\Sigma^{\mathrm{hi}}=1.015$.

**Lemma 10.2 (layers).** Let a cell and numbers $\Sigma^{\mathrm{lo}}=\sigma_0<\sigma_1<\dots<\sigma_L=\Sigma^{\mathrm{hi}}$ be given. In Proposition 9.2 the requirement for the cell may be replaced by: for every $i=1,\dots,L$, the procedure ends with $B^{\mathrm{fin}}<\Lambda_0$ when $\Sigma^{\mathrm{lo}}$ and $\Sigma^{\mathrm{hi}}$ are replaced by $\sigma_{i-1}$ and $\sigma_i$ in Lemma C, in Theorem 4.2 in the cell and in Lemma E′/E″.

*Proof.* Let $v$ be a counterexample with profile in the cell. Then $\Sigma^{\mathrm{lo}}\le\Sigma\le\Sigma^{\mathrm{hi}}$, so $\sigma_{i-1}\le\Sigma\le\sigma_i$ for some $i$ (closed layers; a shared end point may be assigned to either). The proofs of Lemma C and Lemma E′ use the two numbers $\Sigma^{\mathrm{lo}},\Sigma^{\mathrm{hi}}$ only through $\Sigma^{\mathrm{lo}}\le\Sigma$ (in (C1): $-n\ln(2\Sigma)\le-n\ln(2\Sigma^{\mathrm{lo}})$; in (L): $f$ is decreasing and $\Sigma\ge\Sigma^{\mathrm{lo}}$) and $\Sigma\le\Sigma^{\mathrm{hi}}$ (in (C2): $w_F\ge(\tfrac e2+\sum X_g)/\Sigma^{\mathrm{hi}}$; in (C3) and (W): the weight share of a set is at least $X^{\mathrm{bot}}_k/\Sigma^{\mathrm{hi}}$). The options of the dynamic programme, $X^{\mathrm{bot}}_k$, $Q^{\mathrm{top}}_j$ and $\mathrm{rest}_m$ do not involve them. So all these statements hold for $v$ with $\sigma_{i-1},\sigma_i$, and the induction of Proposition 9.2 runs in layer $i$. ∎

*In the code.* `RCell.layer(lo, hi)` is the cell with the two bounds replaced (the dynamic programme is shared). `verify_leaf` first tries the cell as it is; if that fails and the certificate has `"layers": 8`, it tries $2$, $4$ and $8$ layers with end points in geometric progression (`layer_edges`; the first and last are exactly $\Sigma^{\mathrm{lo}}$, $\Sigma^{\mathrm{hi}}$, and the code asserts that the sequence increases), and accepts the leaf if for one of these numbers every layer closes. The cover tree does not record the layers.

*Effect (floating point).* On $52$ leaves of the cover for $552$, four layers lower the bound by $2.5$ on average and eight by about $3$. *Checks:* `test_layer_bounds_hold_for_profiles_in_the_layer` ((C1), (C2) by brute force and (C3) in the layer that contains $\Sigma$), `test_a_leaf_that_needs_layers`.

### 10.6 Result (computed, exact and interval arithmetic; reviewed)

**Theorem C‴.** Assume the inputs of §6.3 (with the plain flag bound as prior). Let $D'$ be one of $\operatorname{lcm}(2,\ldots,18)$, $D_7=2^7\cdot3^2\cdot5\cdot7\cdot11\cdot13\cdot17$, $2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$, known to divide $\prod v$ for every primitive counterexample, and $P$ a set of primes $p>18$ each dividing $\prod v$ for every primitive counterexample. If $\sum_{p\in P}\ln p\ge540-\ln D'$, then $\mathrm{LRC}(17)$ holds. The three targets are $523.678781$, $521.599340$ and $\mathbf{519.402115}$.

*Proof.* Theorem C″ with Lemma E″, the fine form of (C2) and Lemma 10.2, for the chain and the covers of the certificate `d74_shift_540`, which `cells.verify_cert` checks leaf by leaf. ∎

| certificate | uses | $T$ | chain of lower values | cells | gate target with $2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ |
| --- | --- | --- | --- | --- | --- |
| `d74_shift_552` | Lemma E″ only (the programme of §9.3, no layers) | $552$ | $620,\ 615,\ \ldots,\ 565$ (steps of $5$), $552$ | $10736$ in $13$ steps; $10399$ in the last | $<531.402115$ |
| `d74_shift_545` | Lemma E″, fine (C2) with $n_p=12$, layers | $545$ | $620,\ 615,\ \ldots,\ 565$, $545$ | $1187$ in $13$ steps; $1127$ in the last | $<524.402115$ |
| `d74_shift_540` | the same | $540$ | $620,\ 615,\ \ldots,\ 565$, then $556,\ 550,\ 546,\ 543,\ 541,\ 540$ | $5828$ in $18$ steps; the largest covers have $1182$ ($541\to540$), $1074$ ($543\to541$), $852$ and $828$ cells | $<\mathbf{519.402115}$ |

With $\operatorname{lcm}(2,\ldots,18)$ and with $D_7$ the targets are larger by $\ln72=4.276666$ and $\ln9=2.197225$.

*Run record.* 2026-12-10, from `computations/lonely-runner/bound/multistep/`, with the code of this commit (after the hardening of the review below): `python3 cells.py NAME` for each of `d74_shift_545`, `d74_shift_540`, `d74_shift_552`, `d74_560`. Output for each: `facts about ell: {'u_star': True, 'concave_convex': True, 'far_line': True}`, every step `ok` with the cell counts of the table ($13$, $18$, $13$ and $26$ steps), and `closes: True;  gate target T - ln D <` $524.402115$, $519.402115$, $531.402115$, $539.402115$. Wall time on 4 cores: 108 s, 234 s, 204 s, 426 s. Then `python3 -m pytest test_shift.py test_cells.py test_multistep.py -q`: `74 passed in 336.08s`. (For `d74_560` the comparison in (W) is now strict, as for every certificate.)

**Review (2026-12-10).** Two independent referee agents checked §10. *Mathematics:* Lemma SH, Corollary 10.1 (the values $D(k)$ recomputed), Lemma E″, the fine form of (C2) with `dense_dp` and `_near_max`, Lemma 10.2, the composition into Theorem C‴ and the targets were found sound; a random test of Lemma SH at $n=4,5,6$ (400 cases) found no violation. The referee asked for sharper wording (the hypothesis $\mathrm{LRC}(k')$, $k'\le k$, in Lemma SH; "at least $k$" in Corollary 10.1; closed layers in Lemma 10.2) and for the paragraph on the dependence on $\mathrm{LRC}(15)$ and $\mathrm{LRC}(16)$ in §10.2; all are in the text. *Code:* the second referee re-ran `d74_shift_540` in full (18 steps `ok`, $5828$ cells, closes) and the tests, found `dense_dp`, `_near_max`, the shift bound, the layers and the chain check sound, and checked that adversarial mutations of a certificate are rejected. It found one defect in the tree replay that was already present in §9 and is not used by any committed certificate: `leaves` accepted a negative block index, which Python's slicing turned into a wrong cell whose two children were both empty, so a cell could be dropped silently. `leaves` now requires an integer index in range, the exact node length, and at least one non-empty child of a mean split (`test_tree_with_a_bad_block_index_is_rejected`). `verify_cert` now also requires $D$ to be one of the three divisors and non-negative `pieces` and `layers`, and the floating-point filter `_near_max` is used in fine mode only, where its exactness claim holds. No error was found in the result. The heuristic statements (the floor $532.3$, critical $T$, the cost model) were not checked.

**What each certificate rests on.** `d74_shift_552` needs §10.1 and §10.2 only: it is checked by the verifier of §9 with $\Delta'(k)$ in place of $\Delta(k)$ and the strict comparison in (W). So $T=552$ does not depend on §10.3 or §10.5. The other certificates need all of §10.

Observations.

- *The hard steps of §9 are gone.* The steps between $640$ and $600$, which took about $19000$ cells at $T=560$ and did not close at $T=552$ in nine hours, now take at most $23$ cells each; the step from the flag bound to $620$ takes five to eight.
- *What limits $T$ now* (floating point, heuristic): the floor, whose largest value over single shapes is about $532.3$ (§10.0), plus what the cells lose. The last step of a chain costs most: $1182$ cells for $541\to540$ at $T=540$. Knuth estimates of the search tree (`cells_search2.estimate`, 600 probes, heavy-tailed and usually too small) give about $1300$ leaves for $538.5\to538$ at $T=538$ (the run below had more than $8000$ when it was stopped) and $4000$ to $5000$ for each of the last two steps at $T=536$. A search at $T=538$ (the chain of `d74_shift_540` with the lower values $539.25$, $538.5$, $538$ added) closed every step but the last in a few minutes ($1268$ cells for $540\to539.25$, $1935$ for $539.25\to538.5$); the step $538.5\to538$ was stopped after 45 minutes at $16000$ nodes and $8000$ leaves, unfinished. No certificate below $540$ is claimed. A first attempt at $T=536$ was stopped after about half an hour because of the defect of the split rule described in §10.4, and was not repeated.
- *The prior of a step matters again near the floor.* At $T=542$ the cover for the lower value $548$ has $1484$ cells from the prior $565$, $382$ from $552$ and $311$ from $550$: the closure in a cell converges to the largest fixed point below the prior, and from a distant prior it stops at a higher one. This is why the chains end with short steps.
- *Gate count (heuristic cost model of `k17/gate_set.py`).* Target $519.402115$: $82$ gates, primes $313$ to $881$, $\sum\ln p=519.483$, about $2.14\cdot10^7$ CPU-h at level one; target $539.402115$: $85$ gates and $2.56\cdot10^7$ CPU-h. In that model the next gate is saved only below a target of about $512.7$ ($T\approx533.3$), which is $1$ above the floor.
- *Silver's number.* His claimed $561.98$ with his divisor corresponds to the target $540.69$ (§0); the targets here are far below it, but they are gate-conditional in the same way and the comparison of §9.6 applies.

## Sources

- D. H. Silver, *Unconditional computer-assisted proofs and Lean 4 verification of the lonely runner conjecture up to 18 runners*, Zenodo, doi:10.5281/zenodo.24641893, record 24662550, v1.0.1 (2026-11-29). Unrefereed. Ideas taken: weighted rounding (Lemma A.6, Theorem G), torus margins from the matroid polytope (Lemma W+), contraction of a parallel class (Lemma L3+, T3w), the flat bound T7, trace subtraction and the concavity of $q$ (Lemma $R^{++}$), the mass bound for a class (Lemma X, stated there with its key inequality as a hypothesis), the waste inequality (Lemma A.5), the staged closure (Lemma A.8) and the PB → PD bootstrap.
- Allikvere, arXiv:2609.02604v2, §3 (flag bound, Prop. 3.4) and the affine density lemma of *Sixteen lonely runners*, Zenodo 10.5281/zenodo.23304361, as audited in `bound.md` §4.
- F. Barthe, On a reverse form of the Brascamp–Lieb inequality, *Invent. Math.* 134 (1998), 335–361: the realisation of the points of the base polytope by leverage scores (used in Lemma W, step 3; cited, not re-proved).
- J. Edmonds, Submodular functions, matroids, and certain polyhedra (1970): domination of the independence polytope by the base polytope.
- L. Babai, On Lovász' lattice reduction and the nearest lattice point problem, *Combinatorica* 6 (1986): nearest-plane rounding.
- Our notes: `bound.md` (Lemmas H, M, shape lemma), `bound-rank5-deep.md` (the prior $651.2030$), `silver-audit-bound.md`.
- For §10.1: `gates.md` §2 (Lemma S, our weighted form of Allikvere's few-exception shift lemma, his Lemma 3.12 as cited there). Lemma SH is the same counting argument for integer speeds.
