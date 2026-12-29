# Lonely runner: Allikvere's flag bound (arXiv:2609.02604) at 18 runners — no gain over $T=540$

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/bound-allikvere17.html), where all the math is typeset.*

> **Draft, not externally reviewed.** Written by a research agent. An independent referee agent checked the derivation and the script (§8); its corrections are in the text. The coordinator has not reviewed it.

Scope: what the product bound of J. Allikvere, *Fourteen and fifteen lonely runners*, arXiv:2609.02604v2 (2 Sep 2026, revised 24 Sep 2026; unrefereed) gives for $\mathrm{LRC}(17)$ (18 runners), in the normalization of our gate target $T-\ln D=519.402115$ (`silver-bound-reconstruction.md` §10.6).

How the paper was used: the abstract page and the TeX source of v2 were downloaded from `export.arxiv.org` into a scratch directory and read as data. None of the author's code was run. Every number below comes from our own script, `computations/lonely-runner/bound/allikvere17.py`.

Labels follow `README.md`: **proved**, **computed (exact)**, **heuristic**, **from reading**.

## 0. Answer

| item | value | label |
| --- | --- | --- |
| Theorem 3.8 of the paper at $n=17$, with our shape bound $r_{17}=951/2000$ | $\ln\prod v<686.602945$ | **proved** given $\mathrm{LRC}(m)$ for all $m\le16$ and `bound.md` §3; computed (exact rationals, interval logarithms) |
| the same as a gate target, $D=\operatorname{lcm}(2,\ldots,18)$ (the paper's own divisor) | $670.281726$ | same |
| the same in our normalization, $D=2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ | $\mathbf{666.005059}$ | same, plus the forced divisor of `forced-divisor17.md`, `forced-divisor17-odd.md` |
| our current values | $T=540$, target $519.402115$ | `silver-bound-reconstruction.md` §10.6 |
| difference | the paper's method is **$146.60$ above** ours | computed (exact) |
| best the theorem could give with any shape lemma | at least $686.600748$ | **proved** (§4): $R_{17}$ evaluated at an explicit shape |

**No gain.** The method does not come below $540$, and not below $519.40$ after $\ln D$. No gate is removed and no CPU-h is saved.

**Why.** The method is not new to this repository. It is the *plain flag bound*, verified in `problems/lonely-runner.md` (Approach 11) and evaluated at $n=17$ in `bound.md` §3, where it gave the first 18-runner target, $670.281725$. Every later row of the gate-target table builds on it. The chain behind $T=540$ takes $686.6029$ as the prior of its first step and uses the paper's prefix inequalities as thresholds (§5). So the paper's bound is already inside our number.

The abstract's "about $810$ to about $415$" is the case $n=14$ (15 runners). The same two formulas at $n=17$ give $1320.11$ and $686.60$.

## 1. The paper's bound, stated exactly (from reading)

Convention: the paper's $LRC(k)$ has $k$ speeds and $k+1$ runners, threshold $1/(k+1)$. This is our $\mathrm{LRC}(k)$.

**Setting (paper, §3).** $n\ge2$; $v\in\mathbb Z^n_{>0}$ is primitive; *counterexample* means that every real $t$ has some $i$ with $\lVert tv_i\rVert<1/(n+1)$. $S=\sum v_i$, $x_i=v_i/S$, $u_i=v_i/\max v$, $q_i=1+2u_i-u_i^2$, and
$$F_n(x)^2=\prod_iq_i\cdot\sum_i\frac{x_i^2}{q_i},\qquad R_n(x)=\frac{n(\prod_ix_i)^{1/n}}{F_n(x)}.$$
$\Lambda=P\mathbb Z^n$ is the projection of $\mathbb Z^n$ to $v^\perp$, of rank $d=n-1$; $E=PQ^{1/2}B_2^n$; $t_i$ are the squared Gram–Schmidt lengths of a basis of $\Lambda$ in the norm of $E$.

**Lemma 3.3 (separated points; Giri–Kravitz).** Let $1\le q\le n$ and assume $LRC(m)$ for every $m\le n+1-q$. A rational subspace $V\subseteq\mathbb R^n$ of dimension $q$ on which no coordinate vanishes identically contains $s$ with $\lVert s_i\rVert\ge\frac1{n+2-q}$ for all $i$.

**Proposition 3.4 (prefix inequalities).** Assume $LRC(m)$ for all $m<n$ and let $v$ be a counterexample. For any basis of $\Lambda$ and every $r=1,\dots,d$,
$$t_1+\dots+t_r>B_r:=\Bigl(\frac{2r}{(n+1)(n+1-r)}\Bigr)^2.$$
The proof at level $r$ applies Lemma 3.3 with $q=r+1$, so level $r$ uses $LRC(m)$ for $m\le n-r$ only.

**Lemma 3.5 (KZ).** $\Lambda$ has a basis with $t_{i+1}\ge\frac34t_i$.

**Lemma 3.6 (product minimisation).** Put $B_0=0$, $c_i=B_i-B_{i-1}$. If $c_{i+1}/c_i>\frac43$ for $1\le i<d$, and $t_{i+1}\ge\frac34t_i$, $t_1+\dots+t_r\ge B_r$ for all $r\le d$, then $\prod t_i\ge\prod c_i$.

**Lemma 3.7 (shape).** $R_{13}<101/200$ and $R_{14}<1/2$ on the positive simplex. The paper proves no other case.

**Theorem 3.8 (flag bound).** Assume $LRC(m)$ for all $m<n$. Let $v\in\mathbb Z^n_{>0}$ be a primitive counterexample to $LRC(n)$, and suppose $c_{i+1}/c_i>4/3$ for $1\le i<n-1$. Put $K_n=\prod_{i=1}^{n-1}c_i$ and $A_n=K_n^{-1/2}$. Then $S\,F_n(x)\le A_n$. If moreover $R_n<r_n$ on the simplex, then
$$v_1\cdots v_n<\Bigl(\frac{A_nr_n}{n}\Bigr)^n.$$

**Lemma 3.10 (forced divisor; Rosenfeld).** $\operatorname{lcm}(2,\dots,n+1)$ divides $v_1\cdots v_n$ for every counterexample. No case of the conjecture is used.

**Corollary 3.11 (stated for $n=14$).** Let $\mathcal P$ be a set of primes $p>13$ each dividing $\prod v$ for every primitive counterexample with distinct coordinates. If $\sum_{p\in\mathcal P}\log p>401.9846$, then $LRC(14)$ holds. The reduction to distinct coordinates uses $LRC(13)$.

The paper's constants for $n=13,14$ are reproduced by our script (§3).

## 2. Normalization: the paper's threshold against our $T$ and $\ln D$

- **Paper.** Theorem 3.8 is an unconditional inequality $\ln\prod v<\Lambda_A(n):=n\ln(A_nr_n/n)$, given the lower cases. Its "logarithmic threshold" is $\Lambda_A$. The target for the gates is $\Lambda_A-\ln\operatorname{lcm}(2,\dots,n+1)$.
- **Ours.** $T$ is a number for which this holds (Theorem C‴): if $D$ and a set $P$ of primes $p>18$ divide $\prod v$ for every primitive counterexample, and $\sum_{p\in P}\ln p\ge T-\ln D$, then $\mathrm{LRC}(17)$ holds. $T=540$ is proved for the three divisors named in §10.6, among them $D=2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ with $\ln D=20.597885$.
- **Dictionary.** An unconditional bound $\ln\prod v<\Lambda$ is a valid $T$ for every forced divisor $D$ coprime to the gate primes: $D\prod_Pp$ divides $\prod v$, so $\ln D+\sum\ln p\le\ln\prod v<\Lambda$. Hence $T_A=\Lambda_A(17)$, to be compared with $540$, and $T_A-\ln D$, to be compared with $519.402115$.
- The converse does not hold. Our $T=540$ is gate-conditional: it is not a bound on $\ln\prod v$ (`silver-bound-reconstruction.md` §0).
- Silver's $540.69$ is $561.98-\ln D_2$ with his divisor. It is not used here.
- The paper asks for $\sum\log p>$ target and we ask for $\ge$. The difference plays no role at this distance.

## 3. The instance $n=17$ (computed, exact)

`allikvere17.py`; all logarithms are rational enclosures of width below $10^{-30}$.

**Hypotheses of Theorem 3.8 at $n=17$.**

- $LRC(m)$ for all $m\le16$. See §6 for which case enters where.
- Ratio hypothesis: $\min_{1\le i<16}c_{i+1}/c_i=948/625>4/3$. Holds.
- Shape bound: the paper has none for $n=17$. We use $R_{17}<951/2000$, proved in `bound.md` §3 by the $n$-general argument of `shape_lemma.py` (reviewed there; not re-proved here).

**Constants.**

- $K_{17}=12284840569/1891874009617192087541004654473009185161216000000$, equal to the value in `bound.md` §3.
- $A_{17}=1.2409701727\ldots\cdot10^{19}$.
- $\ln\prod v<17\ln\dfrac{A_{17}\cdot951/2000}{17}\in[686.602944,\,686.602945]$.

**Targets.**

| divisor | $\ln D$ | $\Lambda_A(17)-\ln D$ |
| --- | --- | --- |
| $\operatorname{lcm}(2,\dots,18)=12252240$ (Lemma 3.10) | $16.321219$ | $<670.281726$ |
| $2^7\cdot3^4\cdot5\cdot7\cdot11\cdot13\cdot17$ (ours) | $20.597885$ | $<666.005059$ |

Against ours: $686.602944-540=146.602944$, and the same difference between the targets with the common divisor.

**For comparison** (the two older bounds of the paper's Remark 3.9, at $n=17$): $17(16\ln153-\ln17)=1320.114$ from Malikiosis–Santos–Schymura, and $17\ln\bigl(18!\,17!/(2^{17}\cdot17)\bigr)=939.825$ from successive minima. The flag bound halves the first, as at $n=14$ ($810.07\to414.78$).

**Regression against the paper** (`test_regression_paper_n13_n14`): $K_{14}$ equals the printed fraction; the ratio minima are $1175/688$ and $847/513$; $14\ln(A_{14}/28)=414.77936455669981\ldots$; the $n=13$ bound is $341.0319906\ldots<341.031991$; $A_{14}=206083383792625.44\ldots$; the comparison columns $670.35$, $810.07$, $470.18$, $570.46$ of the paper's Table 1; $\operatorname{lcm}(2,\dots,15)=360360$. One cosmetic point: the paper prints $A_{13}=6362078580113.54\ldots$, and the value is $6362078580113.5367\ldots$, so those digits are rounded, not truncated. Nothing depends on it.

**Cross-check.** `flag_n.py` (written 2026-11, decimal logarithms to 50 digits) and `allikvere17.py` (written for this note, rational enclosures, no shared code) give the same $K_{17}$ and bounds that agree to $10^{-40}$ (`test_n17_matches_flag_n_and_is_far_above_540`).

## 4. The theorem cannot do better at $n=17$ (proved)

The only free input of Theorem 3.8 is $r_n$: the $B_r$, hence $K_n$, are fixed by the statement. Any admissible $r_{17}$ satisfies $r_{17}\ge\sup R_{17}\ge R_{17}(x^0)$ for every shape $x^0$. At $u^0=(1,t,\dots,t)$ with $t=632/10000$, the script encloses $\ln R_{17}(u^0)$ from $R_n^2=n^2/H(u)$, $H(u)=\sum_iu_i^2/q_i\cdot\prod_iq_i/u_i^{2/n}$ (the paper's formula in the proof of Lemma 3.7), and gets
$$17\ln\frac{A_{17}R_{17}(u^0)}{17}\ge686.600748.$$
So no shape lemma brings Theorem 3.8 below $686.6007$ at $n=17$; our $951/2000$ loses at most $0.0022$. This agrees with `bound.md` §3 (numeric maximum of $R_{17}$ $\approx0.475439$; the referee's scan of the family $(1,t,\dots,t)$ gives $0.4754386$ at $t\approx0.06322$).

Going lower needs stronger prefix thresholds, not a better evaluation of this theorem. That is what the later rows of our table do (Lemma H, the relation-rank bound, the scenario table, the shape cells, the shift lemma).

## 5. Can it be combined with the shift lemma? It already is

**(a) The flag bound is an input of Theorem C‴.** The label of `silver-bound-reconstruction.md` §6.3, which §10.6 inherits, lists "the flag framework of Approach 11 with the shape lemma $R_{17}<951/2000$ and Lemmas H and M". In detail:

- the prefix inequalities $T_j>B_j$ of Proposition 3.4 are the "known thresholds" of §2 there;
- identity (2.1), $(\prod v)^2=P(u)/(\prod t_i)^n$, is the paper's covolume formula (its Lemma 3.2);
- the certificate `d74_shift_540` starts from the plain flag bound $686.602945$ as prior and descends $620,615,\dots,565$ in steps of $5$, then $556,550,546,543,541,540$.

So $T=540$ is the paper's bound *plus* the later ingredients. There is nothing left of the paper's §3 to add.

**(b) A different prior would not help.** The first step, from $686.60$ to $620$, takes five to eight cells (§10.6, observations). What limits $T$ is the floor of the scenario table (about $532.3$, heuristic) and the cost of the last steps, not the prior. Replacing the prior by a smaller unconditional bound (for instance the relation-rank bound $651.20$) changed $T$ by $0.75$ at the stage of §6.3 and is not used at $T=540$.

**(c) The paper's own shift lemma is a special case of ours** (from reading; checked by hand). Its Lemma 4.6 ("few-exception shift", used in the level-15 modular computation, not in the bound): for 14 positive integers and a prime $d$, assuming $LRC(m)$ for $m\le12$: if $e\ge2$ of them are not divisible by $d$ and $e\lceil2d/15\rceil<d$, the tuple has a lonely time. This is Lemma SH (§10.1) with $C$ the set of speeds divisible by $d$: then $e_i=\gcd(v_i,d)=1$ and $d_i=d$ for $i\notin C$, and the hypothesis $\sum_{i\notin C}\lceil2gd_i\rceil/d_i<1$ reads $e\lceil2d/(n+1)\rceil<d$. Primality serves only to force $e_i=1$. The condition $e\ge2$ serves only to keep the case needed, $LRC(14-e)$, within the paper's hypothesis $m\le12$; Lemma SH asks for $\mathrm{LRC}(k')$, $k'\le k=n-e$, instead. Both proofs are the same count of bad shifts. Older notes here (`gates.md`, `problems/lonely-runner.md`, the sources of `silver-bound-reconstruction.md`) call this lemma "Lemma 3.12"; in the v2 source it is the sixth statement of §4. Lemma SH also allows composite $d$ and $\gcd(v_i,d)>1$, which is what Corollary 10.1 needs. So the paper has no shift ingredient beyond what §10 already uses.

**Conclusion.** No combination lowers $T$. The current target $519.402115$ stands.

## 6. Which cases of the conjecture each bound uses

$\mathrm{LRC}(15)$ and $\mathrm{LRC}(16)$ are computed but unrefereed (Allikvere's Zenodo record 10.5281/zenodo.23304361 and the 17-runner claim; see `cert15.md` and the status table). $\mathrm{LRC}(13)$ and $\mathrm{LRC}(14)$ are the results of arXiv:2609.02604 itself, also unrefereed.

| ingredient at $n=17$ | cases used |
| --- | --- |
| prefix inequality at level $r$, $t_1+\dots+t_r>B_r$ | $\mathrm{LRC}(m)$ for $m\le17-r$ |
| $r=1$ ($B_1=1/23409$) | all $m\le16$: needs $\mathrm{LRC}(16)$ and $\mathrm{LRC}(15)$ |
| $r=2$ ($B_2=1/5184$) | all $m\le15$: needs $\mathrm{LRC}(15)$, not $\mathrm{LRC}(16)$ |
| $r=3$ | $m\le14$ |
| $r=4$ | $m\le13$ |
| $r\ge5$ | $m\le12$ only |
| Lemmas 3.5, 3.6, the shape bound, the forced divisor | none |
| $K_{17}=\prod_{i\le16}c_i$, hence $686.602945$ and both targets of §3 | **all $m\le16$**: $c_1=B_1$ and $c_2=B_2-B_1$ are factors |
| reduction of the gate criterion to distinct speeds (Cor. 3.11 at $n=17$) | $\mathrm{LRC}(16)$ |
| our $T=540$ (Theorem C‴) | all $m\le16$; it uses $\mathrm{LRC}(15)$, $\mathrm{LRC}(16)$ also through Lemma SH (§10.2 there) |

Without $\mathrm{LRC}(16)$, or without $\mathrm{LRC}(15)$ and $\mathrm{LRC}(16)$, Theorem 3.8 has no instance at $n=17$: its hypothesis is $LRC(m)$ for all $m<n$, and Lemma 3.6 needs every prefix constraint. A version that drops the constraints $r=1$ (or $r=1,2$) would need its own minimisation lemma. It was not worked out. Simply dropping the constraint $r=1$ gives nothing at all (referee's remark): $t_1=\varepsilon$, $t_2=B_2-\varepsilon$, $t_i=c_i$ for $i\ge3$ is feasible and $\prod t_i\to0$. A substitute lower bound on $t_1$, from a weaker separated-point lemma, would be needed, and the result would be weaker than $686.60$.

## 7. Gates and cost

No target changes, so no remaining gate is removed and the saving in the cost model of `engine17b.md` §7 is $0$ CPU-h. With about $262.6$ of $\sum\ln p$ closed (the coordinator's figure; not re-added here), the amount still to close stays at about $519.402-262.6=256.8$.

## 8. Checks and review

- `python3 allikvere17.py` prints the numbers of §0 and §3 and "below T = 540: False". Run 2026-12-29, 0.2 s.
- `python3 -m pytest test_allikvere17.py -q`: 4 passed. Tests: the logarithm enclosures; the paper's $n=13,14$ constants; agreement with `flag_n.py` at $n=17$; the floor of §4. The table of §6 is from reading the proofs and is not machine-checked.
- **Referee (independent agent, 2026-12-29).** It did not edit the repository and used its own code (exact fractions, 70-digit decimal logarithms; nothing imported from `allikvere17.py` or `flag_n.py`).
  - *Found correct:* the statements and their numbers in §1, counted from the source; the convention ($n=14$ is fifteen runners); every number of §0, §3 and §4, with no digit differing ($K_{17}$, all 15 ratios, $686.6029444470$, both logarithms of the divisors, both targets, $1320.114$, $939.825$, the $n=13,14$ constants, the floor $686.6007488$); the logarithm enclosures (3012 rationals tested against 90-digit values; no float in the script; all printed values rounded outward); the algebra $R_n^2=n^2/H(u)$, also checked from the definition in $x$; the table of §6 against the proofs of Lemma 3.3 and Proposition 3.4; §5(a) against the certificate `d74_shift_540` (first step: prior $686.602945$, lower value $620$); the reduction of the paper's shift lemma to Lemma SH; the dictionary of §2. It searched the whole source and found no other product bound.
  - *Corrections made after its report:* a leftover placeholder and a wrong section reference in the header; "minimum" for "maximum" in §4; the chain in §5(a) written out; the hypotheses of the paper's shift lemma and the roles of $e\ge2$ and primality added in §5(c); "weaker" replaced by the sharper remark in §6 that dropping the constraint $r=1$ gives no bound; a tautological test removed and §8 reworded; "starts from" replaced by "builds on" in §0.
  - *Its side remark on `bound.md` §3:* the line "$\ln\prod v<686.602944$" there is a truncation; the value is $686.6029444\ldots$, so the safe statement is $<686.602945$. Not changed in this branch.
  - *Not checked by the referee:* the proof of $R_{17}<951/2000$ (only consistency with $R_{17}(u^0)$); the paper's proofs beyond the hypotheses traced above; the certificate for $T=540$ beyond its chain and prior; the figures $262.6$, $532.3$ and the cost model; the status of $\mathrm{LRC}(15)$, $\mathrm{LRC}(16)$; the cited external papers.

## 9. Routes not taken (kept)

- **A sharper shape lemma at $n=17$.** Worth at most $0.0022$ (§4). Not worth doing.
- **The paper's product minimisation with other thresholds.** Lemma 3.6 needs ratios above $4/3$. Our Lemma M (`bound.md` §2) already drops that hypothesis and was used with Lemma H to get $667.93$; this is superseded by the later rows.
- **Theorem 3.8 without the unrefereed cases.** Not available: without the constraint $r=1$ the minimisation is vacuous (§6).
- **Searching the paper for a second bound.** The paper has one product bound (Theorem 3.8). Its Remark 3.9 only compares it with two weaker ones. The stronger relation-rank bound is in the author's later Zenodo paper on sixteen runners, which is audited in `bound.md` §4 and extended to $n=17$ in `bound-rank4.md` to `bound-rank5-deep.md` (target $634.88$, superseded).

## Sources

- J. Allikvere, *Fourteen and fifteen lonely runners*, arXiv:2609.02604v2 (submitted 2 Sep 2026, revised 24 Sep 2026), unrefereed. TeX source read; §3 (statements 3.1–3.7, Theorem 3.8, Remark 3.9, Lemma 3.10, Corollary 3.11) and Lemma 4.6. Statement numbers are counted from the source (one shared counter per section); the PDF was not compiled.
- V. Giri, N. Kravitz; R. D. Malikiosis, F. Santos, M. Schymura; T. Sungkawichai, T. Trakulthongchai; M. Rosenfeld: as cited in the paper. Not read for this note.
- Ours: `bound.md` §2–§3, `silver-bound-reconstruction.md` §2, §6.3, §10, `forced-divisor17.md`, `forced-divisor17-odd.md`, `problems/lonely-runner.md` Approach 11.
