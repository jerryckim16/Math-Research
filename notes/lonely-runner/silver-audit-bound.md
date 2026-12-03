# Lonely runner: audit of the product bound in Silver's claimed proof of LRC(17)

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/silver-audit-bound.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.
>
> **Coordinator spot check (2026-12-03).** The central gap was confirmed by reading the archive. The Lean code has an end-to-end theorem for 18 runners, `lrc17_master` (`Master.lean`), which uses a staged cell-table bound of 583.78. Its gate list `P17` (`GlueNumerics.lean`) has 95 primes, including 727, 733, 739 and 743, which are not among the 91 certified gates. The theorem at 561.98, `lrc17_of_arrows_prod` (`ProductionNumerics.lean`), takes the product bound as a bare hypothesis `hprod`.

Scope: the **product bound** in D. H. Silver, *Unconditional computer-assisted proofs and Lean 4 verification of the lonely runner conjecture up to 18 runners*, Zenodo 10.5281/zenodo.24641893, v1.0.1, 2026-11-29 (unrefereed). The claim audited is: every primitive counterexample $v$ to $\mathrm{LRC}(17)$ has $\ln\prod v < B_{17} = 561.98$. The gate certificates and the forced divisor $D_2$ are audited elsewhere and are **not** verified here.

How the material was used: the archive was read as data. None of its code was run and its Lean project was not built. Everything labelled *computed* below comes from our own code, `computations/lonely-runner/silver/bound/` (`silver_bound.py`, `test_silver_bound.py`, 26 tests, all pass, about 6 seconds). The only file derived from the archive is `data/budget_tables_claimed.json`, which is the four literal tables of `BudgetTables.lean` copied as text.

Notation: $n = 17$ speeds, $L = \ln\prod_i v_i$, $D_2 = 2^8 3^4\cdot 5\cdot 7\cdot 11\cdot 13\cdot 17 = 1764322560$, $N_L = \prod_{q \in P} q$ for the gate list $P$ (91 primes). File names without a path are in `lean/LRC17/LonelyRunner/` of the archive.

## 0. Summary

**Bottom line.** The published material does not let anyone check the product bound $561.98$. The seven-stage table is a list of numbers. Of the results it names, Theorems K, P, P1, Lemma PB and the "integer-relation sharpening" are stated nowhere in the paper or the archive, and no cell table, pool vector or certificate for $n = 17$ is published. The Lean development proves a set of general lemmas and reduces the bound to two hypotheses (`hStage17`, `hFinal17`) that carry the whole analytic content and are never discharged. We found **no error** in anything that is actually stated, and the logical skeleton (staged closure, the two-stage PB → PD argument) is sound and non-circular as stated. So the verdict on the bound is *unverifiable from the published material*, not *refuted*.

| stage | claimed $\ln\prod v <$ | named source | verdict | what we did |
| --- | --- | --- | --- | --- |
| 1. flag | $686.600750$ | Allikvere flag bound | **verified (independently re-derived)**, with a sixth-decimal rounding remark | our exact bound is $686.602944$; the constant is at least $686.600750115$ (§2.1) |
| 2. relation bound R | $662.883067$ | "integer-relation sharpening" | **statement verified** by our own stronger bound $651.2030$; **derivation unverifiable** | value reproduced by a rank-4 cell $(a, g) = (7, 375)$, our inference (§2.2) |
| 3. relation cells | $654.170878$ | "relation-cell classification" | **statement verified** by our $651.2030$; **derivation unverifiable** | value reproduced by a rank-4 cell $(6, 48)$ (§2.2) |
| 4. cells + Theorem K | $647.806943$ | Theorem K | **unverifiable** (Theorem K is not stated) | value reproduced by a rank-4 cell $(11, 432)$; not implied by our bounds (§2.2) |
| 5. planes | $614.641427$ | Theorems P, P1 | **unverifiable** (not stated; no data) | none possible |
| 6. multi-step flags | $583.779615$ | Theorem G, Lemma X | **unverifiable** as a bound; the general lemmas are **verified by reading**; budget tables **verified (re-derived)** | both budget tables recomputed, identical (§2.3) |
| 7. PB + $R^{++}$ staged closure | $561.98$ (scenario $551.074377$) | Lemma PB, Lemma $R^{++}$, Lemma A.8 | **unverifiable** as a bound; closure logic **verified by reading**; final numeric row **verified (re-derived)** | $\ln D_2 + \sum\ln q = 561.989374310$, margin $0.009374$ (§2.4) |

Findings, in order of weight (details in §3):

1. **(G1) Missing statements.** Theorems K, P, P1, Lemma PB and the relation bound R have no statement anywhere, although the paper says its appendix gives "self-contained human-readable statements and proofs of all" components. Appendix A.5 has only Lemmas A.5–A.8.
2. **(G2) The formal end-to-end theorem is not the claimed one.** `Master.lean` `lrc17_master` is at $B = 583.78$ with a 95-prime list that contains $727, 733, 739, 743$. These four are not among the 91 certified gates. The production theorem `lrc17_of_arrows_prod` (`ProductionNumerics.lean:211`) takes $L < 561.98$ as a bare hypothesis. The PB → PD theorems of `RppBound.lean` are never instantiated at $K = 17$.
3. **(G3) The bound lives in undischarged hypotheses.** `hStage17` and `hFinal17` quantify over an abstract type `Cell17`. No cell data for $n = 17$ exists in the archive. The only concrete cell is one cell for $K = 16$.
4. **(G7) $561.98$ is conditional on the gates.** It is not a prime-free bound: stage 7 uses $q \mid \prod v$ for all 91 gates. This is logically fine, and non-circular provided the gate proofs do not use the bound. The prime-free pre-bound $B_{PB}$ is not published.
5. **(G8) Rank-1 flats.** The literal budget test passes in only 50 of 254 cases, all in the last three levels. Everything hinges on a separate treatment of classes of proportional speeds. The published lemma for this handles one class at a time, has its key inequality as a hypothesis, and its use over all classes is not published.
6. Smaller: the constant $C_4$ is an unproved decimal literal in Lean (G5; we confirm it is valid); `BudgetTables.lean` carries a "NOTE (unbuilt)" (G4; we confirm the tables); $686.600750$ is rounded down (G6; immaterial).

What is needed to verify the bound is listed in §4.

## 1. Map of the argument

### 1.1 The seven stages as published

The stage values are in `data/canonical_state.json` (`bound_progression`) and `paper_source/tables/bounds.tex`; the paper's text names the method of each stage in one sentence (paper §1, lines 138–170 of the text extraction). The last column of `bounds.tex` is the capacity $\ln D + \sum_{q \in P}\ln q$ of the prime list needed at that stage.

| row | divisor | $B$ | primes | largest | capacity (ours, computed) | margin (ours) | claimed margin |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 17a | $D_1 = D_2/2$ | $662.883067$ | 106 | 829 | $668.015257651$ | $5.132191$ | $5.1322$ |
| 17b | $D_1$ | $654.170878$ | 104 | 823 | $654.577232801$ | $0.406355$ | $0.4064$ |
| 17c | $D_1$ | $647.806943$ | 103 | 821 | $647.864276600$ | $0.057334$ | $0.0573$ |
| 17d | $D_2$ | $647.806943$ | 103 | 821 | $648.557423780$ | $0.750481$ | $0.7505$ |
| 17e | $D_2$ | $614.641427$ | 98 | 773 | $615.103750773$ | $0.462324$ | $0.4623$ |
| 17f | $D_2$ | $583.78$ | 95 | 743 | $588.391440455$ | $4.611440$ | $4.6114$ |
| 17g | $D_2$ | $561.98$ | 91 | 719 | $561.989374310$ | $0.009374$ | $0.0094$ |

Rows 17a–e use all primes of $[173, \text{largest}]$. Rows 17f–g drop $181$ and add $31, 53, 71$. All counts, capacities and margins are **computed** (interval arithmetic, width below $10^{-12}$) and agree with the claims. Margins of rows 17a–e are relative to the six-decimal stage values; rows 17f–g to the two-decimal values.

### 1.2 Per stage: where stated, what Lean proves

**Stage 1 (flag).** Statement: Allikvere's flag bound, $\ln\prod v \le \tfrac n2\ln\!\big(\Phi/(4n^2K_n)\big)$ with $B_r = \big(\tfrac{2r}{(n+1)(n+1-r)}\big)^2$, $c_i = B_i - B_{i-1}$, $K_n = \prod_{i<n} c_i$. Lean: `UpTo15/FlagNumerics.lean` (`HypFlagCovolume`, the shape bound) and `FlagGeometry.lean:1014` `hypFlagCovolume_of_kz_bound`. The latter takes the existence of a Korkine–Zolotarev basis with the prefix bounds as hypothesis `hKZ`, and `kzRatios_4_to_16` (`FlagNumerics.lean:74`) covers $n \le 16$ only. The paper's own status table says "KZ prefix LP hyp." (text line 405). So **Lean does not prove the $n = 17$ flag bound**; it is taken from Allikvere.

**Stages 2–4 (relation bound R, relation cells, Theorem K).** Statement: none. Lean has the *interface* for a cell: `StagedBounds.lean:348` `SectionBoundHolds v r m X tSum`, and the check `checkCellFinal n r m X F ds B' B cert`, which certifies
$$\tfrac n2\ln\!\Big(\frac{X\,\tau_r}{\gamma\cdot 4n^2K_n}\Big) < B,\qquad \tau_r = \prod_{j=n-r}^{n-1}c_j,\quad \gamma = \frac{\prod_j d_j}{\prod_j c_j},$$
for a pool vector $d$ with $d_j > 0$, $3d_{j+1} \ge 4d_j$ and prefix sums below the thresholds $F$. `staged_cells_log_prod_lt` (`StagedBounds.lean:401`) proves: if every counterexample lies in some cell whose section bound holds and whose thresholds can be upgraded stage by stage, and every cell passes `checkCellFinal`, then $L < B$. That is proved. What is **hypothesis**: that the cells cover all counterexamples, the section constants $X$, and every threshold. The only concrete instance is `checkCellFinal_16_4_7` / `thmR_16_log_bound` (`StagedBounds.lean:498`, `:270`): for $K = 16$, rank 4, support 7, $X = C_4\,g$ with $C_4 = 2.543008$, $g = 375$, $\gamma = 9648/3425$, giving $< 564.703886$.

**Stage 5 (Theorems P, P1).** Statement: none. Lean: nothing specific that we could identify with these names; `NearestPlane.lean` contains Babai nearest-plane lemmas, `kz_prod_ge_of_pooled` (`:1258`) and `section_bound_R2` (`:1276`), which are general tools.

**Stage 6 (Theorem G, Lemma X).** Statements are in Lean only.
- *Theorem G (T1)*, `FlagBound.lean:368` `theorem_G_T1` and `:438` `theorem_G_T1_tSum_gt`: at level $j$, if the budget test passes at shift $\sigma = a/8$, the prefix threshold $B_j$ improves to $4(\delta - g)^2$ with $g = \tfrac1{n+1}$, $\delta = \big(n+1-j-\tfrac a8\big)^{-1}$. Proved, given the torus-point hypotheses.
- *Budget test*, `Budget.lean` `withinQ`, `AllOK` (paper Lemma A.7): for every flat of size $k$ and rank $\rho$, $2gk + 2R\sqrt{2k\min(\rho, j)} \le \rho$ with $R = \delta - g$, in exact rational form. `BudgetTables.lean` lists the largest passing shift for $n = 16, 17$, $1 \le j \le n-2$, $0 \le s \le j$ (254 cases): table A tests all flats ($\rho \ge 1$), table B only flats of rank $\rho \ge 2$.
- *Theorem G (T3w)*, `FlagBound.lean:472`, and *Lemma W+ / L3+*, `TorusPoints.lean:1497`, `:1516`: the treatment of one rank-1 flat (a class $C$ of $k$ speeds with a common divisor), under the side condition $\sqrt2\,R \le \tfrac1{k+1} - \tfrac1{n+1}$.
- *Lemma X*, `NearestPlane.lean:1329` `lemma_X1_mass` and `U_bound`: a bound $L \le U(d)$ for a class with common divisor $d$. The key inequality `hprod` ($\eta^2 2^{-j}\rho_C/d^2 \le \prod t_i$) is a **hypothesis** of `lemma_X1_mass`.
- *Heavy-class closure*, `NearestPlane.lean:1629` `heavy_class_closed_PD`: combines Lemma X with the waste inequality.

**Stage 7 (Lemma PB, Lemma $R^{++}$, staged closure).**
- *Waste inequality* (paper Lemma A.5; `Waste.lean:23` `waste`, `:70` `waste_log`): if $P$ is a set of distinct primes each dividing $\prod v$ and $g \mid v_i$ for $i \in M$, then $\big(\prod_{q\in P} q\big)\, g^{|M|-1} \le \prod v$. Proved in Lean; statement checked by us.
- *Lemma $R^{++}$* (`RppBound.lean`, `phiUpQ`, `rppRadQ`, `withinRppQ`): replaces the radius $2k\min(\rho, j)$ of the budget test by a smaller one obtained by subtracting the trace carried by the class. Proved as a general lemma.
- *Staged closure* (paper Lemma A.8; `Staged.lean:29` `staged_closure`): if $B \le L$ implies $\mathrm{Sat}(F_0)$ and $\mathrm{Sat}(F_t) \Rightarrow \mathrm{Sat}(F_{t+1})$, and $\mathrm{Sat}(G) \Rightarrow L < \mathrm{Bound}(G)$, then $L < \max(B, \mathrm{Bound}(F_T))$. Proved; trivially correct.
- *PB → PD* (`RppBound.lean:1549` `staged_pb_pd_closure`, `:1588` `staged_pb_pd_contradiction`, `:1619` `lrc_of_staged_pb_pd`): see §1.3. Proved as abstract statements over arbitrary `Sat`, `F`, `Bound`.
- *Lemma PB*: no statement. From the Lean docstring it is the prime-free stage 1 of the two-stage closure. Its value $B_{PB}$ at $n = 17$ is not given.
- *T7*, `RppBound.lean:1915` `proper_flat_card_le`: a proper flat of rank $\rho$ has at most $n - j - 2 + \rho$ elements in the relevant matroid. Proved; statement checked by reading.

### 1.3 The logic of the two-stage closure, and where the gates enter

`staged_pb_pd_closure` has this shape, for a fixed counterexample with $L = \ln\prod v$:

1. **Stage 1, prime-free (PB).** From a prior $L < B_{\text{prior}}$ and a staged closure that uses no prime list, $L < B_{PB}$.
2. **Stage 2 (PD).** Hypotheses: $D\cdot N_L \mid \prod v$, and $B_{\text{target}} \le \ln(D N_L)$. Under $L < B_{PB}$, $q \mid \prod v$ for all $q \in P$, and $B_{\text{target}} \le L$, a second staged closure reaches a scenario bound $B_{\text{scen}}$. Conclusion: $L < \max(B_{\text{scen}}, B_{\text{target}})$.
3. **Contradiction.** $\ln(D N_L) \le L$ by divisibility, and $\max(B_{\text{scen}}, B_{\text{target}}) < \ln(D N_L)$ is the numeric row 17g.

At $n = 17$: $B_{\text{target}} = 561.98$, $B_{\text{scen}} = 551.074377$, $\ln(D_2 N_L) = 561.989374$.

Points worth stating exactly.

- **The gate divisibility enters stage 2.** It enters through the waste inequality: a class of $k$ speeds with common divisor $d$ forces $L \ge \ln N_L + (k-1)\ln d$, while Lemma X gives $L \le U(d)$; `heavy_class_closed_PD` excludes every $d$ above a threshold. So $561.98$ is a bound **for counterexamples that satisfy all 91 gates**, and it depends on the prime list.
- **It is not circular**, provided the 91 gate proofs and the proof of $D_2 \mid \prod v$ do not use the bound $561.98$ (or any bound below $B_{PB}$). In the Lean formulation the gates (`hq`) and the divisor (`hD`) are separate hypotheses of `lrc_of_staged_pb_pd`, with no bound among their premises, so the structure is right. Whether the published gate certificates are bound-free is a question for the gate audit.
- **$561.98$ versus $551.07$.** The closure yields $L < \max(561.98, 551.07) = 561.98$ and nothing better (`test_staged_closure_gives_only_the_max`: a value $L = 555$ satisfies every hypothesis). The assumption $L \ge 561.98$ is what stage 2 is allowed to use. So the number that must be beaten by the capacity is $561.98$, and it is: margin $0.009374$. The "margin $0.0094$" is thus the slack of a *chosen* target, not of a computed bound; the computed scenario value is $10.915$ below capacity. This is consistent, but it means the thinness of the margin says nothing about how delicate the analytic part is. What it does show is that the list of 91 primes is minimal for this target: removing any single prime, or using $D_1$, gives a capacity below $561.98$ (`test_final_row_negative_controls`).
- The hypothesis shape of `lrc17_of_arrows_prod` (an unconditional $L < 561.98$) is stronger than what stage 2 proves (the bound for gate-satisfying counterexamples). Since the same theorem also assumes the gates, the difference is harmless.

## 2. Independent re-derivations

### 2.1 Stage 1: the flag bound, and "686.60 versus 670.28" (computed, exact)

Our tables record the *gate target* $\ln\prod v - \ln\operatorname{lcm}(2,\ldots,18)$, with $\ln 12252240 = 16.321219$. Our plain flag bound at $n = 17$ with shape radius $r_{17} < 951/2000$ (`notes/lonely-runner/bound.md`) is
$$\ln\prod v < 17\big(-\tfrac12\ln K_{17} + \ln\tfrac{951}{2000} - \ln 17\big) = 686.602944,$$
and $686.602944 - 16.321219 = 670.281725$, our published target. So the two numbers are the same bound in two normalisations. Silver's $686.600750$ differs from ours by $0.0022$ because he uses the numerical optimum of the shape radius ($\approx 0.4754386$) where we use the proved rational $0.4755$.

- $K_{16}$, $K_{17}$ and $\tau_4(16)$ as rational literals in the Lean sources equal our exact values (`test_flag_constants_equal_lean_rationals`).
- **Rounding direction (G6).** The flag inequality gives $2\ln\prod v < -n\ln K_n + \ln\sup_u P(u)$ with $P(u) = \prod u_i^2\big/\big(\prod q_i \cdot \sum u_i^2/q_i\big)^n$, $q_i = 1 + 2u_i - u_i^2$. Evaluating at $u = (1, t, \ldots, t)$ with $t = 63226/10^6$ gives the rigorous lower bound $686.600750115$ for the constant. So the six-decimal value $686.600750$ is the constant rounded **down** by about $1.2\cdot 10^{-7}$; a correct upper bound would read $686.600751$. Nothing downstream depends on this digit. At $n = 16$ the stated $587.249508$ is above the same family's value ($587.2495078$), so it is consistent.

### 2.2 Stages 2–4: the values are rank-4 cell values (computed; identification is our inference)

Inverting the interface formula of §1.2 at $n = 17$, $r = 4$, with $\gamma$ the pooled gain of the support-prefix thresholds (our `relrank_n.G`, which equals Silver's $9648/3425$ at $(n, r, a) = (16, 4, 7)$):

| stage | claimed | support $a$ | determinant $g$ | implied $C_4$ |
| --- | --- | --- | --- | --- |
| 2. relation bound R | $662.883067$ | 7 | 375 | $2.3710292$ |
| 3. relation cells | $654.170878$ | 6 (any $a \le 6$; $\gamma = 1$) | 48 | $2.3710291$ |
| 4. cells + Theorem K | $647.806943$ | 11 | 432 | $2.3710290$ |

One constant $C_4 = 2.371029$ reproduces all three values to $10^{-6}$, and neighbouring $(a, g)$ do not (`test_rank4_cells_reproduce_stages_2_to_4`). The same structure with $C_4 = 2.543008$, $(7, 375)$ is exactly the one Lean cell at $K = 16$. So each of stages 2–4 is the value of **one binding rank-4 cell**. Silver's text does not say this; it is an inference from the numbers (label: heuristic identification, exact arithmetic).

- **$C_4$ is valid (G5).** In Lean, $C_4 = 2.543008$ is a decimal literal inside `X`, with no proof attached. Our own rigorous rank-4 shape constant (`relrank_n.shape_constant`, AM–GM with an exact rational grid point) is $\le 2.543008$ at $n = 16$ and $\le 2.371029$ at $n = 17$ (`test_C4_is_a_valid_shape_constant`). So the constants are true upper bounds, by our derivation.
- **The one Lean cell checks out.** For `checkCellFinal_16_4_7` we recomputed: the pool vector equals the pooled thresholds, $\gamma = 9648/3425$, the logarithm certificate $(m, t, r) = (1129, 7, 101943/250000)$ passes, the cell value is within $10^{-6}$ below $564.703886$, and the check fails if $B$ is lowered by $10^{-3}$, the ratio is raised by $0.1\%$, or the pool is perturbed (`test_theorem_R_16_cell`).
- **Stages 2 and 3 are true statements.** Our own proved bound is $\ln\prod v < 634.881845 + 16.321219 = 651.2030$ (`notes/lonely-runner/bound-rank5-deep.md`; proved given $\mathrm{LRC}(m)$, $m \le 16$, and Allikvere's general lemmas). This is below $662.883067$ and $654.170878$. So those two statements hold whatever Silver's derivation is.
- **Stage 4 is not covered.** $647.806943 < 651.2030$. In our framework it would need $J \ge 95.98$ in every cell; our binding cell has $J = 64.37$ (rank 6, support 11, coarse).
- **A tension we cannot resolve from the published material.** In our classification of rank-4 sections at $n = 17$ (`bound-rank4.md`), every admitted section has support $a = 6$ and $g \in \{48, 55, 133\}$; no rank-4 section survives at $a = 7$ or $a = 11$. The fitted cells $(7, 375)$ and $(11, 432)$ therefore look like *coarse* cells (a determinant cap, not an attained section), with a finer treatment at $a = 6$. That reading is consistent, but it also means stage 4 would have to bound all ranks $\ge 5$ below the rank-4 value $647.81$, and nothing published says how.

### 2.3 Stage 6: budget tables (computed, exact), and what they show

We reimplemented `AllOK` from its definition and recomputed both tables for $n = 16, 17$ and shifts $a \le 24$.

- Both tables agree entry for entry with the literals of `BudgetTables.lean`: table A ($\rho \ge 1$) passes in 50 of 254 cases, table B ($\rho \ge 2$) in 219 of 254, with the same maximal shifts and the same failing sets (`test_budget_tables_recomputed`). This settles G4 for the *content* of the tables: the file's "NOTE (unbuilt)" is at odds with the README's "all 77 files compile", but the tables are right.
- **Table A passes only for $j \ge n - 3$**, and in each of the 169 cases where B passes and A fails, the first failing flat has rank 1 (`test_budget_table_counts_and_rank1_obstruction`). So the multi-step flag bound is available essentially nowhere unless rank-1 flats, that is classes of proportional speeds, are handled separately. This is what T3w, Lemma W+, Lemma X and the heavy-class closure are for.
- **Size of the possible gain (illustration, not a bound).** If table B's shifts could be used at every level with no coloops ($8\sigma = 13, 24, \ldots, 24, 22, 19, 17, 14, 11, 8, 4, 2$ at $n = 17$), pooling gives $\gamma \approx 2.26\cdot 10^6$ and $686.60 - 8.5\ln\gamma \approx 562.2$. So a bound near $560$–$585$ is the right order of magnitude for this method. It is *not* evidence that the side conditions hold.
- **T3w has a class-size limit.** The side condition $\sqrt2\,R \le \tfrac1{k+1} - \tfrac1{n+1}$ at shift 0 allows classes of size at most $k_{\max}(j) = 15, 14, 13, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 2, 1$ for $j = 1, \ldots, 15$; at table B's shifts, $13, 10, 9, 8, 7, 6, 5, 4, 4, 3, 3, 2, 2, 1, 1$. Larger classes at a given level need another argument (presumably the heavy-class closure). The case split is not published.
- $R^{++}$: `phiUpQ 17 12 6 2 16` $< 24 = 2k\rho$ as the Lean comment says, the $R^{++}$ radius never exceeds the plain one, and the $R^{++}$ test is implied by the plain test on the range we checked (`test_rpp_radius`).

### 2.4 Stage 7: what can be checked

- The numeric row: $\ln D_2 + \sum_{q \in P}\ln q \in [561.989374309, 561.989374311]$, matching `canonical_state.json` ($561.989374310$); margin over $561.98$ in $(0.00937, 0.00938)$. **Computed.** This takes $D_2$ and the 91 gates as given.
- With only the divisor we have proved, $\operatorname{lcm}(2,\ldots,18) = D_2/144$, the capacity is $557.02 < 561.98$. The claim needs the full $D_2$, including the forced $2^8$ and $3^4$.
- The waste inequality holds on 3000 random instances with all prime divisors of $\prod v$ as gates, and the natural false variants fail (non-squarefree $N_L$; exponent $|M|$ instead of $|M|-1$; a prime not dividing $\prod v$). It needs no coprimality between the gates and $g$, because $\operatorname{rad}(gW) \le gW$. So $N_L$ enters correctly as a squarefree product of distinct primes, and the divisor $D_2$ is correctly *not* multiplied into the waste term.
- The scenario value $551.074377$, the pre-bound $B_{PB}$, the number of stages and every threshold function are unpublished. **Nothing in stage 7 beyond the logic and the final row can be re-derived.**

## 3. Gaps and remarks

**G1. Statements missing (gap in the exposition; blocks verification).** Not stated anywhere: the relation bound R at $n = 17$, the relation-cell classification, Theorem K, Theorems P and P1, Lemma PB. Paper Appendix A.5 contains Lemmas A.5 (waste), A.6 (rounding core), A.7 (budget test) and A.8 (staged closure) only. The Lean comments refer to `bounds_audit.py`, `REPORT.md` and `audit/t7_tables.py`; none is in the archive. `verifiers/` contains gate checkers only.

**G2. Formal statement mismatch (gap in the formalisation).**
- `Master.lean:104` `lrc17_master` concludes $\mathrm{LRC}(17)$ from a staged cell table at $B = 58378/100$ and gate certificates for the 95-prime list `P17` of `GlueNumerics.lean:141`. That list contains $727, 733, 739, 743$, which are not in the 91-gate ledger. With the published certificates this theorem cannot be instantiated.
- `ProductionNumerics.lean:211` `lrc17_of_arrows_prod` uses the right list (`P17_prod`, 91 primes) and the right number, but its first hypothesis is the product bound itself.
- No theorem connects `staged_cells_pb_pd_closure` (`RppBound.lean:1659`) to $K = 17$.
So the sentence "Product-bound core … Proved" in the paper's status table is true only of the general lemmas.

**G3. Undischarged hypotheses carrying the content.** In `lrc17_master`, `hStage17` asserts that every primitive counterexample lies in a cell with a valid section bound and that the thresholds upgrade stage by stage under $583.78 \le L$; `hFinal17` asserts that every cell passes the final check. `Cell17`, `rank17`, `m17`, `X17`, `F_stage17`, `ds17`, `B'17`, `cert17` are parameters. This is the entire product bound.

**G4. "NOTE (unbuilt)".** `BudgetTables.lean:27`, `GlueNumerics.lean:23` and `TopSum.lean:15` say the heavy proofs were not built when the note was written. The README says all files compile. We did not build. The budget tables themselves are confirmed (§2.3).

**G5. $C_4$ unproved in Lean.** Confirmed valid by our own computation (§2.2).

**G6. Rounding of $686.600750$.** Rounded down by $1.2\cdot 10^{-7}$ (§2.1). Immaterial.

**G7. Conditionality of $561.98$.** §1.3. Any citation of "$\ln\prod v < 561.98$ for every primitive counterexample" should add "given the 91 gates and $D_2$". As a standalone bound only $B_{PB}$ (unpublished) is claimed.

**G8. Rank-1 flats and multi-class structure (the place where a real gap could hide).**
- `theorem_G_T3w` treats a single class $C$. A counterexample can have several classes of proportional speeds at once, of different sizes and divisors, and coloops. How the per-class statements combine at each level $j$ is not published.
- `lemma_X1_mass` has its central inequality as hypothesis `hprod`. Its derivation is not in the archive.
- The existence of a KZ-reduced basis with the prefix bounds at $n = 17$ is a hypothesis throughout (acknowledged in the paper's table).
- We checked that the hypotheses of T3w and of the heavy-class closure are *not vacuous or contradictory* in the ranges we could compute, and found no error in the statements. We could not check that they are *sufficient* to cover all counterexamples.

**Units and constants.** We checked the conventions that could go wrong: natural logarithms throughout; $n = K = 17$ speeds (18 runners); $g = 1/(n+1) = 1/18$; the factor $4n^2K_n$; $\tau_r$ as the product of the last $r$ differences. All agree with Allikvere's and our own conventions. No unit or normalisation error found.

**Failed route (ours).** We tried to reconstruct stages 5–7 the way that worked for stages 2–4: invert the interface formula for ranks $4 \le r \le 9$ and all supports, with our own shape constants, and look for an integer determinant $g$. For stages 2–4 the hits are small integers ($48$, $375$, $432$) matched to seven digits, which is meaningful. For $614.641427$, $583.779615$, $551.074377$ and $561.98$ the implied $g$ is of order $10^5$ or more at every rank and support that is not excluded outright, and at six published decimals an integer match of that size carries no information. So the search is **inconclusive**: these values cannot be identified from the numbers, as expected since they use thresholds (Theorems P, P1, G) that are not published.

## 4. What is unverifiable, and what would be needed

To verify the bound $561.98$ one needs, at $n = 17$:

1. Statements and proofs of the relation bound R, the cell classification, Theorem K, Theorems P and P1, and Lemma PB.
2. The cell table: for each cell its rank, support data, section constant $X$ with a proof, the stage thresholds $F^{(s)}$, pool vectors and logarithm certificates. That is, the data instantiating `hStage17` and `hFinal17`, at $561.98$ with the PB → PD theorem, not at $583.78$.
3. The proof that the cells cover every primitive counterexample, including several simultaneous classes of proportional speeds and coloops (G8).
4. The derivation of the inequality `hprod` of Lemma X.
5. The value of $B_{PB}$ and its (prime-free) derivation; the scenario computation giving $551.074377$.
6. The scripts named in the Lean comments (`bounds_audit.py`, `REPORT.md`, `audit/t7_tables.py`).
7. A proof of the KZ prefix bounds at $n = 17$ in the form used (or an exact citation to Allikvere for each use).
8. Confirmation that the gate certificates and the proof of $D_2 \mid \prod v$ use no product bound.

With items 1–5 the bound could be recomputed with exact arithmetic in the style of our `bound/` code.

## 5. Reproduction

```
python3 computations/lonely-runner/silver/bound/silver_bound.py
python3 -m pytest computations/lonely-runner/silver/bound/test_silver_bound.py
```

Single core, a few seconds. Dependencies: `mpmath`, and our own `computations/lonely-runner/bound/` (`relrank_n.py`, `audit_relations.py`).

## Sources

- D. H. Silver, *Unconditional computer-assisted proofs and Lean 4 verification of the lonely runner conjecture up to 18 runners*, Zenodo, doi:10.5281/zenodo.24641893, v1.0.1 (2026-11-29). Unrefereed. Paper, `lonely-runner/lean/`, `lonely-runner/data/canonical_state.json`, `paper_source/tables/bounds.tex`.
- Allikvere, arXiv:2609.02604v2, §3: the flag bound and relation-rank framework, as re-derived in `notes/lonely-runner/bound.md`.
- Our notes: `bound.md`, `bound-rank4.md`, `bound-rank5-deep.md`, `bound-ceiling.md`.
