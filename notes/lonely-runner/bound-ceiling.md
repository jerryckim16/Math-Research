# Lonely runner: how far the relation-rank bound can go at 18 runners (bound track)

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/bound-ceiling.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: the gate target for LRC(17) (18 runners), currently $634.881845$ with 99 gates (`bound-rank5-deep.md`). This note asks how low the relation-rank framework can push that target, and compares it with the bound claimed in a new preprint (D. H. Silver, Zenodo 10.5281/zenodo.24641893). The planned work on the third gate cap (98 gates) was **stopped at the coordinator's request** when that preprint appeared; §4 records where it stood. No new target is claimed here.

Code: `computations/lonely-runner/bound/ceiling/` (`ceiling.py`, `test_ceiling.py`). Labels follow `README.md`.

## 0. Summary

| item | value | label |
| --- | --- | --- |
| structure of the target | $670.281725-\tfrac{17}2\ln\min_rJ(r)$, the minimum over the odd relation ranks $r=4,\dots,16$. No other term exists: ranks $0$–$3$ are excluded, and the radius $r_{17}$ cancels | proved (arithmetic on `bound.md` §5) |
| ceiling with ranks 4–6 dealt with completely, ranks $\ge7$ coarse | rank 7 at support $a=12$ binds, $J=215.909$: target $\mathbf{624.595445}$, **98 gates** | proved arithmetic; the hypothesis (all rank 4–6 cells at $J\ge215.9$) is **not** achieved |
| 97-gate line | needs $J\ge307.1$ in every cell, so also a rank-7 classification at $a=12$ | proved arithmetic |
| rank ladder | each further rank dealt with buys 15–35 nats: $609.15$ (96 gates), $589.80$ (93), $565.42$ (89), $537.57$ (85), …, $388.41$ (63) if ranks 4–14 were all done | proved arithmetic; costs heuristic |
| cost at the ladder rungs (`gate_set.py`) | $5.66\cdot10^7$ CPU-h at 98 gates, $5.02\cdot10^7$ at 96, $3.30\cdot10^7$ at 89, $5.7\cdot10^6$ at 63 | heuristic cost model |
| rank 4, class $\mathcal F_{133}$ | certified $J=88.74$. With the smallest sampled exact pair radius ($\rho^2\approx0.0428$) the same argument would give $J\approx129.0<136.7$ | heuristic (float sample) |
| third cap (98 gates) | not attempted; the open cells are those of `bound-rank5-deep.md` §8 | — |
| Silver's claimed bound | $\ln\prod v<561.98$ against our $651.20$; forced divisor $D_2=1{,}764{,}322{,}560$ against our $12{,}252{,}240$; 91 gates with largest prime 719 against our 99 gates up to 1021 | **from reading the preprint; not checked** |
| his bound in our units | target $561.98-\ln D_2=540.69$, which our framework would reach only with $J\ge4.2\cdot10^6$ in every cell, i.e. ranks 4–10 all dealt with | arithmetic on a claimed number |

**Bottom line.** Inside our framework the bound track is worth one more gate with the work already planned (ranks 4–6), and about two to four gates per additional rank classified after that. Each rank is a much larger classification than the last. It cannot change the feasibility of the campaign. Silver's claimed gain of about 89 nats in the product bound does not come from finer relation cells; most of it comes from refinements of the flag itself that our framework does not have (§5).

## 1. What the target is made of

Notation as in `bound.md` §5 and `bound-rank5-deep.md` §1. For a counterexample $v$ to LRC(17) with odd relation space of rank $r$ and support $a$,
$$J(r,a)=\frac{(2r_{17})^2\,G(17,r,a)}{C_r\,\tau_r\,g(r,a)},\qquad \text{target}=670.281725-\tfrac{17}2\ln\min_{r,a}J(r,a).$$

**Claim 1 (proved, given the inputs of `bound.md` §5).** Every counterexample falls in a cell with $4\le r\le16$. So if every such cell had $J=\infty$ there would be no counterexample at all, and there is no further term that "binds next".

*Proof.* The rank is at most $16$ because $v\ne0$. Ranks $1$–$3$ are excluded by the signed Riesz inequality and our enumeration (`bound.md` §5, `rank_exclusion.py`). Rank $0$ is excluded by the same inequality: with no odd relation the left side is empty, and $0>\delta_{17}$ is false. ∎

Three consequences.

- *The plain flag part is only the base.* The value $670.28$ enters as the constant that $J$ multiplies. Its own improvements (Lemma H and Lemma M, $-2.35$; the constrained radius $r_{17}\le433/1000$, $-1.59$) do not reach the target: $r_{17}$ cancels because each $J$ is proportional to $(2r_{17})^2$, and Lemma H improves a different flag (`bound.md` §5, `constrained-shape.md` §0).
- *High ranks are not a floor, but they are a ladder.* The coarse factors grow fast with $r$ (below), so ranks $\ge7$ do not bind today. They bind one after another as the lower ranks improve.
- *The "uniform part" of the literature.* Toner reports $577.08$ for the uniform part at $n=16$ against a final $557.80$ (`literature.md`), a gap of $19.3$ nats. Our coarse bound $659.67$ against the current $634.88$ is a gap of $24.8$ nats. So our classified cells already carry about as much as the classifications of the $n=15,16$ papers did. This is a comparison of reported numbers, not a check.

## 2. The rank ladder (proved arithmetic)

Current proved factors (`rank5x/assemble5.py`; ranks $\ge7$ are the coarse values of `relrank_n.py` with the unconstrained $C_r$):

| $r$ | $J(r)$ | what it is |
| --- | --- | --- |
| 4 | $88.74$ | deep points, three classes |
| 5 | $64.62$ | census and windows; $a=10$ binds |
| 6 | $64.37$ | windows; $a=11$ binds (coarse) |
| 7 | $215.9$ | coarse; $a=12$ binds |
| 8 | $1328$ | coarse; $a=14$ binds |
| 9 | $1.29\cdot10^4$ | coarse |
| 10 | $2.28\cdot10^5$ | coarse |
| 11 | $6.04\cdot10^6$ | coarse |
| 12 | $2.41\cdot10^8$ | coarse |
| 13 | $1.49\cdot10^{10}$ | coarse |
| 14 | $8.95\cdot10^{11}$ | coarse |
| 15, 16 | $2.52\cdot10^{14}$ | coarse (selection) |

`ceiling.ladder` computes, for each $R$, the target that results if **every cell of rank below $R$ is dealt with completely** (excluded, or raised to the value shown) while ranks $\ge R$ keep the factors above. Gate counts and costs are from `k17/gate_set.py` (heuristic cost model, `gates.md` §6).

| ranks dealt with | binding | $\min J$ | target | gates | level-one cost (CPU-h) |
| --- | --- | --- | --- | --- | --- |
| none beyond today | rank 6, $a=11$ | $64.37$ | $634.881845$ | 99 | $6.01\cdot10^7$ |
| 4–6 | rank 7, $a=12$ | $215.9$ | $624.595445$ | 98 | $5.66\cdot10^7$ |
| 4–7 | rank 8, $a=14$ | $1328$ | $609.151639$ | 96 | $5.02\cdot10^7$ |
| 4–8 | rank 9 | $1.29\cdot10^4$ | $589.802509$ | 93 | $4.18\cdot10^7$ |
| 4–9 | rank 10 | $2.28\cdot10^5$ | $565.422502$ | 89 | $3.30\cdot10^7$ |
| 4–10 | rank 11 | $6.04\cdot10^6$ | $537.568612$ | 85 | $2.56\cdot10^7$ |
| 4–11 | rank 12 | $2.41\cdot10^8$ | $506.245246$ | 81 | $2.01\cdot10^7$ |
| 4–14 | ranks 15, 16 | $2.52\cdot10^{14}$ | $388.406286$ | 63 | $5.7\cdot10^6$ |

**Label.** The targets are exact arithmetic on proved factors. The left column is a hypothesis in every row but the first.

**Gate lines.** The 98-gate line is a target below $628.483$, i.e. $J\ge136.7$ in every cell. The 97-gate line is $621.636$, i.e. $J\ge307.1$. Per-support coarse factors at rank 7 are $868, 676, 383, 475, 216, 326, 498, \dots$ for $a=8,\dots,14$, so exactly one rank-7 cell, $a=12$ ($g\le19{,}487{,}171=11^7$), lies below $307.1$. Rank 8 is above $1328$ everywhere.

**What the ladder costs.** Each rung needs every cell of one more rank raised by a factor of 6 to 40. The number of column types is $(3^r-1)/2$: $364$ at rank 6, $1093$ at rank 7, $3280$ at rank 8. The surviving greedy profiles number $648$, $1816$, $4471$. Rank 5 took a census of about $1.7\cdot10^4$ CPU-s for $a\le9$ plus windows, and still has open cells; no rank-6 census exists. We have no cost estimate for ranks $\ge7$ beyond "larger than everything done so far" (heuristic).

**Verdict (heuristic, from the table).** The whole planned third cap saves $5.9\%$ of the campaign. Halving the campaign cost needs about 87 gates, which means ranks 4–9 dealt with and most of rank 10. The bound track cannot matter at scale within this framework.

## 3. Limits inside the low ranks

**Rank 4 has real sections.** The three classes $\mathcal F_{48},\mathcal F_{55},\mathcal F_{133}$ pass every combinatorial test, so $g$ is fixed and only $\gamma$ and $C_4$ can move. For $\mathcal F_{133}$:

- The certified radius $\rho^2\ge1989/62500$ gives $J=88.74$ (`bound-rank4-exclusion.md`).
- The coordinator's exact-metric sample found shapes with $\rho^2\approx0.0428$ at the certified centre. Lemma P with that radius would give $\gamma\approx7.45$ and $J\approx129.0$, below the $136.7$ of the 98-gate line (`ceiling.rank4_J_from_rho2`). **Heuristic:** a float sample, one centre, and only the last prefix sum.
- So the third cap at rank 4 needs more than a sharper certificate of Lemma U. Candidates: another centre chosen for the exact metric; a shape subdivision that trades $\rho$ against the Schur constant, as Allikvere does at $n=15$ (his rank-4 factor there is about $150$); deep points on earlier prefix sums. None was tried.
- The largest value Lemma U can ever return is $\rho^2=\eta^2=16/81$, which would give $J=696$ for $\mathcal F_{133}$. That is a cap on this lemma, not on the method.

**Ranks 5 and 6.** The open cells are bounded by Hadamard products of unclassified profiles, so tighter windows are the next step there, as `bound-rank5-deep.md` §8 says. Nothing new was computed.

## 4. The third cap: not attempted

The plan was Lemma U with $k=1$ for rank 5 at $a=6,7$, windows at the new thresholds for rank 5 at $a=10$–$13$ and rank 6 at $a=8$–$12$, and deeper points at rank 4. It was stopped before any run. The cells below $J=136.7$ are unchanged from `bound-rank5-deep.md` §8:

| cell | $J$ |
| --- | --- |
| rank 4 ($\mathcal F_{133}$; $\mathcal F_{48}$ is at $107.3$) | $88.7$ |
| rank 5, $a=6,7$ | $105.8$, $99.5$ |
| rank 5, $a=10,11,12,13$ | $64.6$, $65.5$, $70.9$, $107.0$ |
| rank 6, $a=8,9,10,11,12$ | $79.6$, $115.5$, $65.5$, $64.4$, $97.6$ |

New information from this note: the rank-4 cell is harder than expected (§3), and even the full third cap stops at $624.60$ because of rank 7 (§2).

## 5. Comparison with Silver's preprint (from reading; not checked)

Source: D. H. Silver, "Unconditional computer-assisted proofs and Lean 4 verification of the lonely runner conjecture up to 18 runners", Zenodo 10.5281/zenodo.24641893, v1.0.1, 2026-11-29. Only a text copy of the paper was read. Nothing below was verified, none of its code or data was run, and the preprint is unrefereed. His $K=17$ is our $n=17$.

**The numbers.**

| | ours | Silver (claimed) |
| --- | --- | --- |
| plain flag bound on $\ln\prod v$ | $686.602944$ | $686.60$ (agrees) |
| final bound on $\ln\prod v$ | $634.881845+\ln12252240=651.2030$ | $561.98$ |
| forced divisor | $\operatorname{lcm}(2..18)=2^4\cdot3^2\cdot5\cdot7\cdot11\cdot13\cdot17$ | $D_2=2^8\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$, i.e. $4.97$ nats more |
| gate target | $634.88$ | $561.98-\ln D_2=540.69$ |
| gates | 99, primes $313$–$1021$ | 91: $\{31,53,71\}\cup([173,719]\setminus\{181\})$ |

His stated sequence of bounds at $K=17$ is $686.60\to662.88\to654.17\to647.81\to614.64\to583.78\to561.98$, with an "internal scenario ceiling" of $551.07$.

**Where we stand in his sequence.** Our $651.20$ lies between his second and third stages ($654.17$ after "relation-cell classification", $647.81$ after "Theorem K and further cells"). So the part of his argument that corresponds to our relation-rank cells ends at about the level we have reached, and by §2 it could not go much further. The remaining $85.8$ nats come from three steps that are not cell classifications.

**What our framework lacks, as far as the paper text shows.**

1. *A larger forced divisor* ($+4.97$ nats of capacity). He states that $2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ divides $\prod v$, and $2^8$ at $K=17$. We only use $\operatorname{lcm}(2..18)$. The argument is not in the text we read. This looks like the cheapest item to re-derive.
2. *Prefix inequalities "closing case (b) by rounding via Theorems P and P1"* ($647.81\to614.64$, $-33.2$). The statements are not in the paper text. By the name, these strengthen the prefix sums $\sum_{i\le j}t_i>B_j$ of the flag itself, for all counterexamples. Our only result of that kind is Lemma H ($-2.35$, and not combined with the relation-rank bound).
3. *Multi-step flag bounds "via Theorem G and Lemma X"* ($614.64\to583.78$, $-30.9$). His Appendix B has Theorems G1–G4 on the exact loneliness of near-tight sets such as $[n]\setminus\{r\}$. We have nothing comparable in the bound track.
4. *"Lemma PB and Lemma R++ staged closure"* ($583.78\to561.98$, $-21.8$). The appendix gives four ingredients:
   - a waste inequality: if $N_L$ is a squarefree product of primes dividing $\prod v$ and $g$ divides $m$ coordinates, then $\prod v\ge g^{m-1}N_L$;
   - a weighted rounding lemma, where the rounding error in coordinate $k$ is bounded by $\rho\sqrt{c_k}$ with leverage-type weights $c_k$, instead of our uniform box $E\subseteq D$;
   - an exact rational budget test for flats;
   - a staged-closure lemma: assume $\ln\prod v\ge B$, derive properties in stages, and conclude $\ln\prod v<B'$.

   The first and last use the closed gates and the size of the product *inside* the bound. Our note `new-ideas17.md` §2.1 judged "bootstrapping closed gates into the bound" useless for the relation space and the shape. That argument was explicitly not a theorem, and it left open the case of a common divisor of several speeds, which is what the waste inequality uses. If Silver's step is sound, that verdict should be revisited.
5. *Small gate primes.* His list uses $31$, $53$, $71$ and the primes $173$–$311$ through "census" and other routes that prove $q\mid\prod v$ without an empty cover list. Our `gate_set.py` excludes every prime below $313$ as "near-gcd only". This is a gate-side difference, not a bound-side one, but it is why his largest gate is $719$ and ours is $1021$.

**What this means for our track.** In our units his target $540.69$ would need $\min J\ge4.2\cdot10^6$ (`ceiling.J_needed`), which the ladder of §2 reaches only after rank 10. So his claim cannot be reproduced by pushing our cells. The useful next step is to obtain and audit the statements and proofs of his Theorems P, P1, G, Lemma X, Lemma PB and Lemma R++, which the paper text does not contain.

## 6. Routes not taken or failed (kept)

- **Third cap.** Stopped before any run (§4).
- **Constrained $C_7$.** The constrained Schur constants exist for $r=4,5,6$ only. By the pattern there (about $5\%$), $C_7$ would raise $J(7)$ from $215.9$ to about $228$, still below the $307.1$ of the 97-gate line. Not computed (heuristic estimate).
- **A floor for the method from below.** We looked for a statement of the form "no argument of this type can prove a target below $T$". None was found: every cell has a finite factor, but nothing prevents a finer argument from raising it. The ladder of §2 is a statement about the work needed, not an impossibility result.

## 7. Reproduction

From `computations/lonely-runner/bound/ceiling/`:

- `python3 ceiling.py` (about 1 min; prints the ladder, the rank-7 and rank-8 per-support factors, the rank-4 values and the $J$ needed at each line)
- `python3 -m pytest test_ceiling.py` (6 tests, about 1 min). They check the regression $634.881845$, the ladder values, the gate lines, the binding rank-7 support and the rank-4 factors. Negative controls: an unexcluded rank 3 puts the target above $660$; a weak rank-9 cell binds every rung below it.
- gate counts: `python3 ../../k17/gate_set.py 17 624.595445 609.151639 589.802509 565.422502 537.568612 506.245246 388.406286`
