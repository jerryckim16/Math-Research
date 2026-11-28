# Lonely runner: a deep-point bound for the binding rank-4 cases of LRC(17) (bound track)

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/bound-rank4-exclusion.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Reviewed by the coordinator (2026-11-28).** Lemmas P and U were re-read step by step: the one-dimensional Helly box test, the section $E\cap U$, the Bernstein coefficients, the free–free identity, and the core–core adjugate step. An independent float check with the exact metric $C$ at about 6,000 random shapes (core direction, scale and free speeds) gives a minimum $\rho^2 \approx 0.0428$ for $\mathcal F_{133}$ against the certified $1989/62500 \approx 0.0318$. The arithmetic for $\gamma$, $J(4)$ and the target was recomputed. `gate_set.py` was rerun at both targets, and all 7 tests pass. The result still rests on the inputs of `bound-rank5.md` and on LRC($m$) for $m\le16$; LRC(15) and LRC(16) are claimed but unrefereed.

Scope: the rank-4 factor $J(4)$ of the relation-rank bound for LRC(17) (18 runners), which binds the gate target after `bound-rank5.md`. The rank-4 classification of `bound-rank4.md` leaves only sections of support $a=6$: six speeds carrying four independent relations, so they lie in a rank-2 group. Here that structure is used directly. The six core speeds are values of six integral linear forms in two variables. Their relation torus contains an explicit point far from every coordinate hyperplane, and this strengthens the final prefix bound of the section flag. The method is Allikvere's "support-five/six metric argument" ("Sixteen lonely runners", Zenodo 10.5281/zenodo.23304361, `proof_rank4_geometry.tex`, Lemmas `rank4-pair-facets`, `rank4-mixed-pairs`, `rank4-six`; `main_geometry.tex`, Lemma `analytic-center`), re-derived at $n=17$. We use a simpler, uniform version that keeps the Schur constant and needs no shape subdivision.

Code: `computations/lonely-runner/bound/rank4x/` (`rank4x.py`, `sanity.py`, `test_rank4x.py`). Labels follow `README.md`.

## 0. Summary

| item | value | label |
| --- | --- | --- |
| binding rank-4 configurations | all 34 admitted sections have $a=6$; their kernels are, up to $\mathrm{GL}_2(\mathbb Z)$ and coordinate signs, the form sets $\mathcal F_{48}$, $\mathcal F_{55}$, $\mathcal F_{133}$ of §1. Old factors $47.99$, $41.88$, $17.32$. Only $\mathcal F_{133}$ was within the factor $1.57$. | computed (exact), from the census of `bound-rank4.md` |
| Lemma P (deep point, pair radius) | $\sum_{i\le12}t_i>4\rho^2$ for the section flag | **proved** (§3), re-derivation of Allikvere's lemmas at $n=17$ |
| Lemma U (uniform radius for a two-variable core) | a lower bound on $\rho^2$ valid for every shape | **proved** (§4) |
| certified $\rho^2$, $\gamma$ | $\mathcal F_{133}$: $\rho^2\ge1989/62500$, $\gamma=6003716/1171875\approx5.123$; $\mathcal F_{55}$: $\gamma\approx7.650$; $\mathcal F_{48}$: $\gamma\approx2.236$ | **machine-checked (exact)**, every one of the 34 records |
| new rank-4 factor | $J(4)\ge88.7366$ (was $17.3206$) | **proved**, given the inputs of `bound-rank5.md` |
| **new $n=17$ target** | rank 5 binds ($J_5=30.2766$, coarse at $a=10$): $670.281725-\tfrac{17}2\ln J_5=\mathbf{641.293533}$ ($-4.7471$ against $646.040584$) | **proved**, given LRC($m$) for $m\le16$ and the inputs of `bound-rank5.md` |
| gate set (`k17/gate_set.py 17 641.293533`) | **100 gates** (was 101): 977 drops, $\sum\ln p=642.255$; level-one cost about $6.37\cdot10^7$ CPU-h (was $6.77\cdot10^7$) | heuristic cost model |

Rank 4 is no longer binding, with a margin factor of $88.74/30.28=2.93$. The bound track is now capped by the coarse rank-5 bound at support $a=10$, and then by rank 6 ($J_6=50.93$). A second gate needs a target below $635.41$, that is $J\ge60.5$ at every rank (§6).

## 1. Which rank-4 configurations bind

Setting and notation are those of `bound-rank4.md` §1 and `bound.md` §5. A counterexample whose odd relation space $O$ has rank 4 has, by the complete census of `bound-rank4.md` §4, one of 34 admitted row-sign orbit representatives. All have support $a=6$ and Gram determinant $g\in\{48,55,133\}$. Let $T=O\cap\mathbb Z^{17}$ and let $K$ be an integral basis of $\ker(H_c)\cap\mathbb Z^6$, where $H_c$ is the $4\times6$ core block. Then $\det(K^TK)=g$, since a primitive lattice and its orthogonal complement have equal determinants; `rank4x.py` checks this for every record.

Writing $K_i$ for the rows of $K$, the core speeds of the counterexample are $v_i=\lvert K_i\cdot p\rvert$ for an integral $p\in\mathbb Z^2$. Up to $\mathrm{GL}_2(\mathbb Z)$ and signs (tested in `test_census_records_and_kernels`), the six forms are

| class | forms $K_i\cdot(x,y)$ | records | old $J$ (constrained $C_4$, $\gamma=1$) |
| --- | --- | --- | --- |
| $\mathcal F_{48}$ | $x,\ y,\ x+y,\ x-y,\ 2x-y,\ x-2y$ | 16 | $17.3206\cdot133/48=47.99$ |
| $\mathcal F_{55}$ | $x,\ y,\ x+y,\ x-y,\ x+2y,\ x-2y$ | 12 | $17.3206\cdot133/55=41.88$ |
| $\mathcal F_{133}$ | $x,\ y,\ x+y,\ x-y,\ 3x-y,\ x-3y$ | 6 | $\mathbf{17.3206}$ |

The two $(48,6)$ census classes and the two $(133,6)$ census classes of `bound-rank4.md` §4 coincide as form sets (for example $y\mapsto-y$ maps one $(133,6)$ kernel to the other). So that note's question whether they coincide "under a basis change" is answered: yes.

Gate 1021 needs $J\ge27.21$ at every rank. Only $\mathcal F_{133}$ is below that, by the factor $1.57$. Nothing else at rank 4 is within that factor: every other admitted section already has $J\ge41.88$.

## 2. The interface (recalled)

From `bound.md` §5 and Allikvere's Lemma `analytic-interface`, at $n=17$ with $r=4$ and $m=n-1-r=12$:

- $\Gamma=P(\mathbb Z^{17}\cap\ker A)$, with $A$ an integer basis of $T$, has rank $12$. Fix a KZ basis of $\Gamma$ in the $E$ metric, with squared Gram–Schmidt lengths $t_1,\dots,t_{12}$. Then $\sum_{i\le j}t_i>B_j$ for $j\le12$ (this uses LRC($17-j$)), and $t_{i+1}\ge\tfrac34t_i$.
- If $\gamma>0$ satisfies $\prod_it_i\ge\gamma\prod_{j\le12}c_j$, then
$$\Bigl(\prod_iv_i\Bigr)^{2/17}\le\frac{(2R)^2\det(AQA^T)\,\tau_4}{\gamma\cdot4\cdot17^2K_{17}},\qquad \tau_4=\prod_{j=13}^{16}c_j=\frac{310063}{1771470000}.$$
- Lemma `schur-shape` with the constrained constant of `constrained-shape.md` gives $(2R)^2\det(AQA^T)\le C_4\,g$ with $C_4=2243/1000$.
- So the factor against the plain flag bound is $J=(2r_{17})^2\gamma/(C_4\,g\,\tau_4)$. Before this note $\gamma=G(17,4,6)=1$, because $a=6\le r+2$ gives no support-prefix gain.

The new input is a better $\gamma$, obtained by strengthening the last prefix bound $j=12$.

## 3. Lemma P: a deep point strengthens the full prefix sum (proved)

*Notation.* $u=v/\max v$; $q(x)=1+2x-x^2$; $Q=\operatorname{diag}(q(u_i))$; $P$ is the orthogonal projection onto $v^\perp$; $E=PQ^{1/2}B_2^{17}$; $U=P(\ker A)=\ker A\cap v^\perp$, the span of $\Gamma$.

**Lemma P.** Let $\theta\in\ker A+\mathbb Z^{17}$ with $\lVert\theta_i\rVert\ge\tfrac1{18}+h_i$ and $h_i>0$ for all $i$. Let $K_*$ be any real basis of $\ker A$ (as columns), $C=K_*(K_*^TQ^{-1}K_*)^{-1}K_*^T$, and $n_{ij}=u_je_i-u_ie_j$. Put
$$\rho^2=\min_{i<j,\ n_{ij}^TCn_{ij}>0}\frac{(h_iu_j+h_ju_i)^2}{n_{ij}^TCn_{ij}}.$$
Then $\sum_{i=1}^{12}t_i>4\rho^2$.

*Proof.*

1. *Box test.* For $x\in v^\perp$, $x\in P\prod_i[-h_i,h_i]$ if and only if some real $s$ has $\lvert x_i+su_i\rvert\le h_i$ for all $i$. These are 17 intervals in $s$. By Helly's theorem in dimension one they have a common point if and only if they meet pairwise, which (since $u_i>0$) is the condition $\lvert u_jx_i-u_ix_j\rvert\le h_iu_j+h_ju_i$ for all pairs.
2. *The ellipsoid section.* $E\cap U=P\{y\in\ker A:y^TQ^{-1}y\le1\}$: a point $Py$ of $E$ lies in $U$ exactly when $APy=Ay=0$, since $Av=0$. The functional $n_{ij}$ annihilates $u$, so $n_{ij}\cdot Py=n_{ij}\cdot y$. Writing $y=K_*w$, its maximum on that set is $(n_{ij}^TCn_{ij})^{1/2}$. By step 1, $\rho(E\cap U)\subseteq P\prod_i[-h_i,h_i]$. Pairs with $n_{ij}^TCn_{ij}=0$ impose nothing.
3. *Rounding.* $P\theta\in U$ (after subtracting an integer vector, which changes no $\lVert\theta_i\rVert$). Nearest-plane rounding in the basis $b_1,\dots,b_{12}$ gives integers $k_i$ and an error $e=P\theta-\sum k_ib_i\in U$ with $\lVert e\rVert_E^2\le\tfrac14\sum_it_i$.
4. *Contradiction.* Suppose $\sum_it_i\le4\rho^2$. Then $e\in\rho(E\cap U)$, so $e=Py$ with $\lvert y_i\rvert\le h_i$. With integer lifts $z_i\in\ker A$ of $b_i$ and $z=\sum k_iz_i$, we get $P(\theta-z-y)=0$, so $\theta-z-y=\tau v$ for a real $\tau$. Then $\lVert\tau v_i\rVert=\lVert\theta_i-y_i\rVert\ge\tfrac1{18}$ for every $i$, and $\tau$ is a witness. This is impossible for a counterexample. ∎

No lower case of the conjecture is used.

**Product factor.** Take $F_j=B_j$ for $j\le11$ and $F_{12}=\max(B_{12},4\rho_0^2)$ for any proved lower bound $\rho_0^2\le\rho^2$. The pooled certificate (`bound.md` §5; `audit_relations.pooled`, which asserts the certificate inequalities) gives $\gamma=\prod d_i/\prod c_i$. When $4\rho_0^2-B_{11}\ge\tfrac43c_{11}$ no blocks merge, and $\gamma=(4\rho_0^2-B_{11})/c_{12}$, with $B_{11}=121/3969$ and $c_{12}=25/1323$. As a cross-check, Lemma M (`hyperplane.block_min`, exact minimum over all $2^{11}$ block points) returns the same $\gamma$ (`test_gamma_matches_block_minimisation`).

## 4. Lemma U: a uniform radius for a two-variable core (proved)

Let the core be the six coordinates of $\operatorname{supp}O$, with integral kernel basis $K\in\mathbb Z^{6\times2}$ and $g=\det(K^TK)$; the other 11 coordinates are free. Since $A$ vanishes on the free coordinates, $\ker A=K\mathbb R^2\oplus\mathbb R^{11}$. So $\theta$ may be taken to be $K\theta'$ on the core, for any $\theta'\in\mathbb R^2$, and $\tfrac12$ on every free coordinate. Put
$$h_i=\lVert K_i\cdot\theta'\rVert-\tfrac1{18}\ (\text{core}),\qquad \eta=\tfrac12-\tfrac1{18}=\tfrac49\ (\text{free}),\qquad \pi_i=K_i(K^TK)^{-1}K_i^T,\qquad d_{ij}=\lvert\det(K_i,K_j)\rvert.$$
Coordinate signs change neither $h_i$, $\pi_i$, $d_{ij}$ nor $g$, so we may assume the actual signed kernel is $K$ and that the core speeds are $u_i=\lambda\,c_i$ with $c_i=K_i\cdot p>0$ for a direction $p$ and some $\lambda>0$.

**Lemma U.** Assume $h_i>0$ for every core $i$. For every counterexample shape with this core,
$$\rho^2\ \ge\ \min\Bigl\{\eta^2,\ \min_{\text{core }i}\Bigl(\tfrac{\eta^2}2+\tfrac{h_i\eta}2\Bigr),\ \min_{\text{core }i}\ \min_{0\le w\le1}\frac{(h_i+\eta w)^2}{2\pi_i+2w^2},\ \min_{\lvert p\rvert=1}\ \min_{d_{ij}\ne0}\frac{(h_ic_j+h_jc_i)^2g}{2d_{ij}^2\sum_kc_k^2}\Bigr\},$$
where $c_k=\lvert K_k\cdot p\rvert$ in the last term.

*Proof.* $C$ is block diagonal: $KG^{-1}K^T$ on the core with $G=K^TQ_c^{-1}K$, and $\operatorname{diag}(q(z_j))$ on the free speeds $z_j$. Since $q\le2$ on $[0,1]$, $G\succeq\tfrac12K^TK$ and so $G^{-1}\preceq2(K^TK)^{-1}$. The three kinds of pair are handled as follows.

- *Free–free* ($z_i,z_j\in(0,1]$). The ratio is $\eta^2(z_i+z_j)^2/(z_j^2q(z_i)+z_i^2q(z_j))\ge\eta^2$, because $(x+y)^2-y^2q(x)-x^2q(y)=2xy(1-x)(1-y)\ge0$.
- *Core $i$, free $z$.* The ratio is $f(z)=(h_iz+\eta u)^2/(V_iz^2+u^2q(z))$, with $u=u_i\in(0,1]$ and $V_i=C_{ii}\le2\pi_i$. Take $\alpha$ at most the right side and expand $(h_iz+\eta u)^2-\alpha(V_iz^2+u^2q(z))$ in the degree-two Bernstein basis on $[0,1]$. The coefficients are $u^2(\eta^2-\alpha)$, $u^2(\eta^2-2\alpha)+h_i\eta u$ and $(h_i+\eta u)^2-\alpha(V_i+2u^2)$. All three are nonnegative, using $u\le1$ in the middle one, so $f\ge\alpha$ on $[0,1]$. This is Allikvere's (R2), with $V_i$ replaced by its upper bound.
- *Core–core.* $K^Tn_{ij}=\lambda\bigl((K_j\cdot p)K_i-(K_i\cdot p)K_j\bigr)=\mp\lambda\,\det(K_i,K_j)\,Jp$, where $J$ is the rotation by a right angle. Hence
$$n_{ij}^TCn_{ij}\le2\lambda^2d_{ij}^2(Jp)^T(K^TK)^{-1}(Jp)=2\lambda^2d_{ij}^2\,\frac{p^TK^TKp}{g}=\frac{2\lambda^2d_{ij}^2}g\sum_kc_k^2.$$
  This uses $J^T\operatorname{adj}(X)J=X$ for symmetric $2\times2$ matrices $X$. The numerator is $\lambda^2(h_ic_j+h_jc_i)^2$, and $\lambda$ cancels.

The bound does not depend on the core scale, on the free speeds, or on which speed is the maximum. ∎

**Certificate** (`rank4x.certify_cc`, `certify_mixed`; exact rationals). Directions are covered by the two charts $p=(1,s)$ and $p=(s,1)$ with $s\in[-1,1]$, split at every zero of a form. On a piece each $c_k$ is affine, so the numerator is smallest at an end and the convex quadratic $\sum_kc_k^2$ is largest at an end. A piece is accepted when the resulting ratio is at least the target; otherwise it is bisected. The $w$-term is handled the same way: the numerator increases and the denominator increases in $w$. The target is set to $0.999$ times a float estimate, rounded down to a multiple of $10^{-6}$, and then certified exactly.

**Centre.** $\theta'$ is chosen by searching the rationals with denominator at most 24 for the largest float estimate of the bound. The maximiser of $\min_i\lVert K_i\cdot\theta'\rVert$ is *not* the best centre (§7).

## 5. Results (machine-checked, exact)

All 34 records are certified (`test_all_certified_and_J4`). One representative per class:

| class | $\theta'$ | $\min h_i$ | certified $\rho^2\ge$ | $4\rho^2$ vs $B_{12}=4/81$ | $\gamma$ | $J$ |
| --- | --- | --- | --- | --- | --- | --- |
| $\mathcal F_{133}$ | $(2/7,10/21)$ | $17/126$ | $1989/62500$ | $0.1273$ vs $0.0494$ | $6003716/1171875\approx5.1232$ | $\mathbf{88.737}$ |
| $\mathcal F_{55}$ | $(5/18,1/2)$ | $1/6$ | $43763/10^6$ | $0.1751$ | $\approx7.6504$ | $320.43$ |
| $\mathcal F_{48}$ | $(1/7,10/21)$ | $11/126$ | $3637/200000$ | $0.0727$ | $\approx2.2361$ | $107.31$ |

The $\theta'$ shown is for the representative listed by `rank4x.py`; other bases of the same class get the transformed centre. For example, for the $\mathcal F_{133}$ basis with rows $(-3,-1),(-1,-3),(-1,-1),(-1,1),(1,0),(0,1)$, the centre $(2/7,10/21)$ gives coordinate distances $1/3,2/7,5/21,4/21,2/7,10/21$.

**Statement.** Let $v$ be a counterexample to LRC(17) whose odd relation space has rank 4. Assume LRC($m$) for $m\le16$ and the analytic inputs of `bound.md` §5 (Allikvere's general lemmas, re-derived and checked by reading). Then
$$\Bigl(\prod v_i\Bigr)^{2/17}\le\frac{C_4\,g\,\tau_4}{\gamma\cdot4\cdot17^2K_{17}},$$
with $(g,\gamma)$ from the table. So $J(4)\ge88.7366$. **Proved**, with the finite inputs machine-checked.

**Assembly** (`rank4x.assemble`, exact; logarithms to 50 digits).

- *Regression.* With $\gamma=1$ it reproduces $646.040584$, with rank 4 binding.
- *Other ranks.* Rank 5 uses the census $g_{\max}(a)=905,963,960,1021$ for $a=6..9$ (cited from `bound-rank5.md` §4) and the coarse bound for $a\ge10$. $C_4,C_5,C_6$ are the constrained constants, and ranks $1$–$3$ are excluded.
- *Result.* With the new rank-4 factor,
$$J(4)=88.737,\quad J(5)=30.2766\ (a=10,\ \text{coarse}),\quad J(6)=50.931,\quad J(7)=215.9,$$
$$\text{target}=670.281725-\tfrac{17}2\ln30.2766=\mathbf{641.293533}.$$
- *Robustness.* Even with the unconstrained $C_4=2.37103$, $J(4)\ge83.9$, so the target is unchanged. The same holds for any $\gamma\ge1.75$ on $\mathcal F_{133}$.

## 6. Gates

`computations/lonely-runner/k17/gate_set.py 17 641.293533` returns **100 gates**, $313$–$1021$, with $\sum\ln p=642.255$. The prime $977$ is dropped: the greedy knapsack orders primes by cost per $\ln p$, so it is not $1021$ that goes. The level-one cost estimate falls from about $6.77\cdot10^7$ to $6.37\cdot10^7$ CPU-h. That is a heuristic cost model (`gates.md` §6), and every gate's admissibility is still "undetermined" in that script.

**The next cap.**
- A second gate needs a target below $635.41$ (checked with `gate_set.py` at $635.5$ and $635.3$). That means $J\ge e^{(670.281725-635.41)/8.5}=60.5$ at every rank.
- Now binding: rank 5 at supports $a=10,11$ (coarse $J_5=30.28$, $46.77$) and rank 6 ($J_6=50.93$, coarse).
- Rank 4 has room up to $88.7$. Lemma P is not limited to rank 4: for any classified relation space with an explicit core, a deep point gives the same kind of factor. But it needs the kernels, so the rank-5 supports $a\ge10$ would have to be classified first (§7).

## 7. Routes that failed or were not taken (kept)

- **Direct exclusion** (task idea 1: use LRC for fewer speeds, or a pair witness, to show that a counterexample cannot contain such a core). *Not achieved.* The six core speeds alone are far from extremal: on their own torus the point $\theta'$ already keeps them at distance at least $4/21$ (for $\mathcal F_{133}$). But a witness for all 17 speeds needs a single real $\tau$, and the 11 free speeds are unconstrained. We see no way to make the free speeds cooperate with the core point without a counting or analytic argument. LRC(11) for the free speeds gives a time with no control on the core, and the windows around it have length about $1/\max v$, far too short to steer the core. Lemma P is the analytic substitute: it turns the slack on the core torus into a factor $\gamma$ instead of a witness. Exclusion remains open.
- **Exact metric instead of the Schur bound.** Allikvere bounds the exact quantity $W$ of his (R3) on a subdivision in $(r,t)$, with 137 sign segments and about 29,000 cells at $n=15$. That is not needed here: the uniform Lemma U with $C_4$ already gives $\gamma\ge5.12$ against the $1.75$ required. Not attempted.
- **Max–min centre.** For $\mathcal F_{133}$, $\theta'=(1/4,1/2)$ maximises $\min_i\lVert K_i\cdot\theta'\rVert$ (value $1/4$), but it certifies only $\rho^2\approx0.0268$ ($\gamma\approx4.05$). $(2/7,10/21)$, with minimum distance $4/21$, gives $0.0318$, because the binding pair term weights the margins by $c_j/d_{ij}$. For $\mathcal F_{48}$ the max–min centre (distance $1/6$, $h=1/9$) gives $4\rho^2=4/81=B_{12}$ exactly, so $\gamma=1$; the searched centre gives $\gamma=2.24$.
- **The full-ellipsoid version** of the pair radius (denominator $q_iu_j^2+q_ju_i^2$, Allikvere's `analytic-center`). It only gives $\rho\ge\min h_i$, that is $F_{12}=4(\sigma-\tfrac1{18})^2$ for a point at distance $\sigma$. With the generic $\sigma=1/(r+1)$ of Lemma `support-clearance`, this is exactly the support-prefix bound already in $G(n,r,a)$, which gives nothing at $a=6$. The gain comes from restricting to $E\cap U$, where the two-variable core makes the core–core denominators small.
- **Generic deep points for rank 5 (idea, not tried).** A point at distance $\sigma$ on the torus of a rank-5 relation space gives $F_{11}=4(\sigma-\tfrac1{18})^2$. At $\sigma=1/4$ that is $0.151$ against $B_{11}=0.0305$, about $\gamma\approx5$. The affine density lemma gives $\sigma=(1-c)/2$, but dense subconfigurations (such as the rank-4, six-coordinate cores above, with density $2/3$) force $c\ge2/3$ and so $\sigma\le1/6$. This is the support-clearance value and gives nothing new. A rank-5 gain therefore needs the kernels, that is, a census at $a\ge10$.

## 8. Reproduction

From `computations/lonely-runner/bound/rank4/`:

- `gcc -O2 -DR=4 -o sect4 sect.c`
- `python3 run_census.py 17 4 OUT ./sect4 2` (about 3 min; only $(3,3,3,3)$ and $(3,3,5,5)$ admit records)

From `computations/lonely-runner/bound/rank4x/`:

- `python3 rank4x.py ../rank4/OUT` (about 2.5 min; prints every certified record, the regression and the new target)
- `python3 -m pytest test_rank4x.py` (about 4 min)

The tests:
- compile `sect.c` and rerun the two admitting profiles;
- check the three kernels, the certificates and the $J$ values;
- check $\gamma$ against Lemma M;
- check the regression $646.040584$ and the new target $641.293533$;
- run two float sanity checks (heuristic): (a) at random shapes the exact pair radius with the true metric $C$ is at least the certified $\rho^2$; (b) the pair lemma holds on sampled boundary points of $\rho(E\cap U)$;
- run the negative controls: at $1.02\rho$ a pair maximiser leaves the box; the factor-2 bound $q\le2$ is load-bearing (dropping it gives a "bound" above the exact radius at some shape); a centre with a coordinate distance $\le1/18$ is rejected; a record with $g$ off by one is rejected; a target 10% above the certified one fails to certify; with $\gamma=1$ rank 4 binds again.
