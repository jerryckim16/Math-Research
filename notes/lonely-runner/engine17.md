# Lonely runner: a faster level-one generator for the prime-gate sieve (`engine17`)

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/engine17.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: the level-one step of the prime-gate sieve for $\mathrm{LRC}(17)$ (18 runners). Closing a gate prime $p$ needs every minimal cover with at most $17$ classes, up to units (the set $I(17,p,1)$; `gate251.md`, `midprimes17.md` §1). Our generator `covergen.c` was the slowest part of every gate so far at large $p$. This note states and proves the pruning rules of a new generator, `computations/lonely-runner/engine17/engine17.c`, and records its validation and speed. `covergen.c` is unchanged.

Labels follow `README.md`: *proved*, *computed*, *heuristic*, *failed*.

**Sources.** D. H. Silver's preprint (Zenodo 10.5281/zenodo.24641893, v1.0.1, record 24662550, unrefereed; `literature.md` §1.1) describes an engine "sbdd4" with a *weighted gain bound* and orbit pruning by *translate nogoods*. We downloaded the paper and the source tarball (SHA-256 `e64fb9ea…e862f7` and `10b9bdfe…54e49b5`, both as published in the record's `SHA256SUMS.txt`). The tarball holds the paper source, the Lean files and three verifier scripts; **the engine's C++ source is not in it**. We read the paper's appendix "Search-engine soundness and gain pruning (T3)" and the statements in `lean/LRC17/LonelyRunner/Search.lean` and `lean/LRC16/TranslateNogood.lean`. Nothing of his was executed or copied. What we took:

- the weighted bounds (B) and (E) of §3 are his Proposition (a), restated and re-proved here;
- the idea that a closed selection is a nogood for all its unit translates (his `TranslateNogood.lean`, rule `translate`) is the starting point of §4;
- the depth-1 case of §4 is Toner's Lemma B.1 (Zenodo 10.5281/zenodo.23552885), already in `covergen.c`.

The choice of weights (§3.3), the depth-$D$ canonical form with its exact leaf test (§4.1–4.2) and the unit propagation of the nogoods (§4.3) are our own design; we do not know how his engine chooses weights or stores nogoods.

## 0. Summary

SUMMARY_PLACEHOLDER

## 1. Setting

Fix $k$ (here $17$), a prime $p>k+1$ and $h=(p-1)/2$. Folded classes and folded times are $1,\dots,h$. Class $x$ covers time $t$ iff $(k+1)\,d_p(tx)<p$, where $d_p(y)=\min(y \bmod p,\ p-(y\bmod p))$. Write $A_x$ for the set of times covered by $x$. The relation is symmetric in $x$ and $t$, and $\lvert A_x\rvert=m:=\lfloor (p-1)/(k+1)\rfloor$ for every $x$.

A *cover* is a set of classes whose $A_x$ cover $\{1,\dots,h\}$; it is *minimal* if no class can be dropped. A unit $u\in\{1,\dots,h\}$ acts on classes by $x\mapsto \mathrm{fold}(ux)$, and $A_{ux}=u^{-1}A_x$, so units map minimal covers to minimal covers. Fix a size limit $K\le k$ (the program's `E17_KMAX`, default $k$).

**Goal.** Print exactly one member of every unit orbit of minimal covers with at most $K$ classes.

Every orbit has a member containing the class $1$ (apply $s^{-1}$ for any $s$ in the cover). Let $\mathcal M$ be the set of minimal covers $C$ with $1\in C$ and $\lvert C\rvert\le K$. The members of the orbit of $C\in\mathcal M$ that lie in $\mathcal M$ are the *translates* $s^{-1}C$, $s\in C$.

## 2. The search scheme (proved)

A *node* is a triple $\nu=(S,R,U)$: $S$ the selected classes (a sequence $L_0=1,L_1,\dots$), $R$ the allowed classes ($R\cap S=\emptyset$), $U$ the times not covered by $S$, and $s=K-\lvert S\rvert$ the free slots. Put
$$E(\nu)=\{C\in\mathcal M:\ S\subseteq C,\ C\setminus S\subseteq R\}.$$
The root is $(\{1\},\ \{2,\dots,h\},\ \{1,\dots,h\}\setminus A_1)$, with $E(\mathrm{root})=\mathcal M$.

At a node the program does the following, in this order.

1. If $U=\emptyset$: $S$ is a cover; it is a *leaf*. Stop.
2. If $s=0$: stop.
3. Apply cuts and deletions (§3). A *cut* stops the node; it is allowed only if $E(\nu)=\emptyset$. A *deletion* removes a class $x$ from $R$; it is allowed only if no $C\in E(\nu)$ contains $x$.
4. Choose a time $u\in U$ (the one with the fewest coverers in $R$; ties to the least $u$). Its coverers in $R$, in a fixed order (unit gain $\lvert A_x\cap U\rvert$ descending, then class ascending), are the *candidates* $x_1,\dots,x_n$.
5. Child $j$ is $\nu_j=(S\cup\{x_j\},\ R\setminus\{x_1,\dots,x_j\},\ U\setminus A_{x_j})$.

**Lemma 1 (scheme).** With allowed cuts and deletions only, $E(\nu)$ is the disjoint union of the $E(\nu_j)$, and if $U=\emptyset$ then $E(\nu)\subseteq\{S\}$. Hence every $C\in\mathcal M$ is the selection of exactly one leaf, reached along a unique path $\pi(C)$ from the root.

*Proof.* Let $C\in E(\nu)$ with $U\ne\emptyset$. The node is not cut, and after the deletions still $C\setminus S\subseteq R$. Some class of $C$ covers $u$; it is not in $S$ (as $u\in U$), so it is a candidate. Let $j$ be least with $x_j\in C$. Then $C\in E(\nu_j)$, because $x_1,\dots,x_{j-1}\notin C$; and $C\notin E(\nu_i)$ for $i<j$ (it lacks $x_i$) or $i>j$ (it contains the excluded $x_j$). Conversely $E(\nu_j)\subseteq E(\nu)$. If $U=\emptyset$ then $S$ is a cover contained in $C$, so $C=S$ by minimality. Since $\lvert S\rvert$ grows by one per level and $\lvert C\rvert\le K$, the path ends at a leaf with selection $C$ before the slots run out. $\square$

This is the argument in the header of `covergen.c` and Silver's Proposition (b). The remark he calls F5 applies here too: the branched class is removed from $R$ in its own child, so $R\cap S=\emptyset$ always.

**Finish.** With two free slots, after the child $x_j$ the last class must cover all of $U\setminus A_{x_j}$; the program lists the classes of the child's $R$ that do (the intersection of the coverer sets of those times) instead of creating nodes. With one free slot at a node the same is done directly. This lists exactly the leaves below, so Lemma 1 is unaffected (as `LRC_FINISH` in `covergen.c`).

**Leaf filter.** A leaf is printed iff it is minimal and canonical (§4.2).

## 3. Weighted gain bounds (proved; Silver's bounds (B) and (E))

### 3.1 Statement

Let $\nu=(S,R,U)$ be a node with $s\ge1$ free slots, and let $w:U\to\mathbb Z_{\ge0}$ be any weights. Put
$$w(U)=\sum_{t\in U}w(t),\qquad g_w(x)=\sum_{t\in U\cap A_x}w(t),$$
and let $\mathrm{Top}_r(R)$ be the sum of the $r$ largest values of $g_w$ over $R$ (all of them if $\lvert R\rvert<r$; $\mathrm{Top}_0=0$).

**Lemma 2.** Let $C\in E(\nu)$.

- **(B)** $w(U)\le\mathrm{Top}_s(R)$.
- **(E)** Every $x\in C\setminus S$ has $g_w(x)+\mathrm{Top}_{s-1}(R)\ge w(U)$.

*Proof.* Let $Y=C\setminus S$. Then $Y\subseteq R$, $\lvert Y\rvert\le s$, and $U\subseteq\bigcup_{y\in Y}A_y$ because $C$ covers and $S$ does not cover $U$. Each $t\in U$ is counted at least once on the right of
$$w(U)\le\sum_{y\in Y}g_w(y),$$
and a sum of at most $s$ values of $g_w$ over distinct classes of $R$ is at most $\mathrm{Top}_s(R)$. This is (B). For (E), split off $x$: $w(U)\le g_w(x)+\sum_{y\in Y\setminus\{x\}}g_w(y)\le g_w(x)+\mathrm{Top}_{s-1}(R)$, since $\lvert Y\setminus\{x\}\rvert\le s-1$. $\square$

**Consequences used by the program.**

- *Cut.* If $\mathrm{Top}_s(R)<w(U)$ then $E(\nu)=\emptyset$.
- *Deletion.* If the cut does not apply, every $x\in R$ with $g_w(x)<w(U)-\mathrm{Top}_{s-1}(R)$ is deleted from $R$. (Such an $x$ is not among the $s$ largest: the $s$-th largest gain is $\mathrm{Top}_s-\mathrm{Top}_{s-1}\ge w(U)-\mathrm{Top}_{s-1}$. So one pass with a single threshold deletes them all and leaves $\mathrm{Top}_s$, $\mathrm{Top}_{s-1}$ unchanged.)
- *No coverer.* If after deletions some $t\in U$ has no coverer in $R$, then $E(\nu)=\emptyset$.

Both rules hold for **every** choice of $w$, at every node, and may be applied repeatedly with different weights: after a deletion the node $(S,R',U)$ has the same $E$. The proof uses no property of the weights except $w\ge0$ and exact integer arithmetic (the program uses 32-bit integers for $w$ and $g_w$ and 64-bit sums; weights are capped, see §3.3). With $w\equiv1$ this is the sharper gain bound and the child cutoff of `covergen.c` (`LRC_IRR=2`, `LRC_ORDER=1`).

### 3.2 What the best weights are (remark)

For fixed $\nu$ the cut applies for some $w$ iff the linear program "$0\le z_x\le1$ for $x\in R$, $\sum_x z_x\le s$, $\sum_{x:t\in A_x}z_x\ge1$ for $t\in U$" is infeasible: $\mathrm{Top}_s$ is the support function of $\{0\le z\le1,\ \sum z\le s\}$, and LP duality (Farkas) gives the equivalence. So the weighted bound is exactly the fractional-cover relaxation with a cardinality constraint, and $w$ plays the role of Lagrange multipliers. We do not use this equivalence in any proof; it only says what a good $w$ looks like.

### 3.3 The weights used (design; any choice is sound)

Each node carries weights $w$ on its uncovered times and the gains $g_w(x)$ for all classes.

- **Root.** $w\equiv32$ on $U$. Weights are 8-bit integers in $[0,254]$.
- **Child.** The child of $x_j$ inherits the parent's final weights, with the newly covered times set to $0$; the gains are updated by subtracting those weights from the gains of the classes covering them.
- **Round.** Let $Y$ be the $s$ classes of largest gain (ties to the smaller class) and $c(t)$ the number of classes of $Y$ covering $t$. Then $w(t)\leftarrow w(t)+\lfloor w(t)/2^{a}\rfloor+1$ if $c(t)=0$, and $w(t)\leftarrow w(t)-\lfloor w(t)/2^{b}\rfloor$ if $c(t)\ge2$ (defaults $a=3$, $b=4$). After a round, (B) and (E) are applied again.
- **Schedule.** `E17_WIT` rounds at every node with $s\ge$ `E17_WMINS`, and `E17_WTOP` rounds at nodes with at most `E17_DTOP` selected classes (defaults 4, 3, 30, 4).
- **Cap.** A weight that would exceed $254$ is set to $254$, and at the end of that round all weights are halved (rounded up) and the gains recomputed. Any such change is just another choice of integer weights, so Lemma 2 still applies. The program refuses to start unless $254\,m<2^{16}$ ($m$ the number of times a class covers; $m\le56$ for $k=17$, $p\le1021$), so the gains fit 16 bits; sums are 64-bit.

The round is a multiplicative-weights step for the linear program of §3.2: $Y$ is the best reply to $w$, and $1-c(t)$ is a supergradient of $w(U)-\mathrm{Top}_s$. Why inherit: the multipliers of a child are close to those of its parent, so a few rounds per node behave like many rounds along the path. Two things we measured (§6, §8): with the weights fixed at $w\equiv1$ the engine is the unit bound; and rounds applied only "when the node is close to the cut" make the tree **larger** than no rounds at all, because the inherited weights go stale.

The node function is deterministic: weights, deletions, the branching time and the candidate list depend only on the path. §4 needs this.

## 4. Orbit reduction: a depth-$D$ canonical form with nogood propagation (proved)

Fix a depth $D\ge0$ (`E17_D`). The idea, in Silver's words, is that a finished subtree is a *nogood* for all its unit translates. We turn it into a canonical form so that **exactly one** member of each orbit is printed and so that the test at a leaf is exact.

### 4.1 Definition

The rules of this section are grouped in *levels* $0,1,\dots,D-1$. The level-$j$ rule only acts at nodes with at least $j+2$ selected classes (it needs $L_{j+1}$). So a node with $j+1$ selected classes (a *depth-$j$ node*) is processed with the rules of levels $<j$ only. Let $\mathcal T^{(j)}$ be the search tree in which only the levels $<j$ are switched on ($\mathcal T^{(0)}$ has no orbit rule and is the tree of §2). The real tree is $\mathcal T^{(D)}$, and **the depth-$j$ nodes of $\mathcal T^{(D)}$ and of $\mathcal T^{(j)}$ on a common path are the same nodes**, with the same candidate lists, because the node function is deterministic and uses only what is switched on at that depth.

Define sets $\mathcal M=\mathcal K_0\supseteq\mathcal K_1\supseteq\dots\supseteq\mathcal K_D$ and indices $\rho_1,\dots,\rho_D$ by induction on $j$. Suppose $\mathcal K_j$ is defined and (claim $\mathrm A_j$) every $C\in\mathcal K_j$ with $\lvert C\rvert\ge j+2$ reaches, in $\mathcal T^{(j)}$, a depth-$j$ node $\nu_j(C)$ with $C\in E(\nu_j(C))$ in the sense of §2 (selection contained in $C$, the rest of $C$ allowed). $C$ is not a leaf there, so it contains a candidate of that node; let $\rho_{j+1}(C)$ be the least index of a candidate of $\nu_j(C)$ lying in $C$. Then
$$\mathcal K_{j+1}=\{C\in\mathcal K_j:\ \rho_{j+1}(C)\le\rho_{j+1}(C')\ \text{for every translate } C'\in\mathcal K_j \text{ of } C\}.$$
(Covers with $\lvert C\rvert<j+2$ have no $\rho_{j+1}$; for them $\mathcal K_{j+1}$ adds no condition.)

**Lemma 3.** (i) Translates $C,C'\in\mathcal K_j$ of each other have the same path down to depth $j$, so $\nu_j(C)=\nu_j(C')$ and the comparison of $\rho_{j+1}$ is a comparison of positions in one list. (ii) Every orbit meets every $\mathcal K_j$.

*Proof.* (i) By induction: both are in $\mathcal K_{i}$ for $i\le j$ and each is minimal there among translates in $\mathcal K_{i-1}$, so $\rho_i(C)=\rho_i(C')$ for $i\le j$; equal indices at the same node select the same class. (ii) $\mathcal K_{j+1}$ keeps the members of $\mathcal K_j$ in the orbit with the least $\rho_{j+1}$, a non-empty set. $\square$

**Canonical.** $C\in\mathcal M$ is *canonical* if $C\in\mathcal K_{D'}$ with $D'=\min(D,\lvert C\rvert-1)$, and its sorted tuple is lexicographically least among its translates in $\mathcal K_{D'}$. Sorted tuples of distinct sets differ, so **each orbit has exactly one canonical member.** For $D=1$ this is the orderly-root rule of `covergen.c` (Toner's Lemma B.1). For $D=0$ it is "least sorted tuple among the translates".

### 4.2 The nogoods and the rules (proved)

Along the current path let $P_j=\{L_0,\dots,L_j\}$ and let $B_j$ be the set of candidates before $L_{j+1}$ in the list of the depth-$j$ node ($0\le j<D$, defined once $L_{j+1}$ is chosen).

**Lemma 4 (nogood).** Let $C\in\mathcal M$ lie below the current path prefix $L_0,\dots,L_{j+1}$ in $\mathcal T^{(j+1)}$ (that is, $C\in E$ of that node), $0\le j<D$. If for some unit $g$
$$g\cdot(P_j\cup\{b\})\subseteq C\quad\text{for some } b\in B_j,$$
then $C\notin\mathcal K_{j+1}$; in particular $C$ is not canonical.

*Proof.* Suppose $C\in\mathcal K_{j+1}$. Put $C'=g^{-1}C$; it contains $P_j\cup\{b\}$, in particular $1=L_0$, so $C'\in\mathcal M$ is a translate of $C$. We show by induction on $l\le j$ that $C'\in\mathcal K_l$ and that $C'$ and $C$ share the path down to depth $l$. For $l=0$ this is clear. Let it hold for $l<j$. By $\mathrm A_l$, $C'\in E(\nu_l)$ at the common node $\nu_l=\nu_l(C)$. The class $L_{l+1}\in C'$ is a candidate of $\nu_l$, so $\rho_{l+1}(C')\le\mathrm{index}(L_{l+1})=\rho_{l+1}(C)$. As $C\in\mathcal K_{l+1}$ and $C'\in\mathcal K_l$, also $\rho_{l+1}(C)\le\rho_{l+1}(C')$. So they are equal, $C'\in\mathcal K_{l+1}$ (the minimum is attained), and the next class on the path of $C'$ is $L_{l+1}$. At $l=j$: $C'\in\mathcal K_j$ lies in $E(\nu_j)$ and contains the candidate $b$, so $\rho_{j+1}(C')\le\mathrm{index}(b)<\mathrm{index}(L_{j+1})=\rho_{j+1}(C)$, contradicting $C\in\mathcal K_{j+1}$. $\square$

The level-$j$ rule may therefore do any of the following at a node below $L_0,\dots,L_{j+1}$, with selection $T$:

- **(N1) conflict:** if $g\cdot(P_j\cup\{b\})\subseteq T$ for some unit $g$ and $b\in B_j$, skip the node;
- **(N2) unit propagation:** if all elements of $g\cdot(P_j\cup\{b\})$ but one, say $y$, are in $T$, delete $y$ from $R$.

Both remove only covers outside $\mathcal K_{j+1}$, by Lemma 4 (for (N2): a cover containing $T\cup\{y\}$ contains the nogood). They never remove a member of $\mathcal K_{j+1}$, hence never a member of $\mathcal K_i$ for $i>j$.

**Proof of the claims $\mathrm A_j$** (induction on $j$). $\mathcal T^{(j)}$ uses the cuts and deletions of §3, valid for all of $E(\nu)$, and the rules of levels $i<j$, which remove no member of $\mathcal K_{i+1}\supseteq\mathcal K_j$. So Lemma 1, applied to the members of $\mathcal K_j$ only, shows that each $C\in\mathcal K_j$ follows a path in $\mathcal T^{(j)}$ to its leaf; in particular it reaches depth $j$ if $\lvert C\rvert\ge j+2$. The rules of level $i$ use the claims $\mathrm A_l$, $l\le i<j$, only. $\square$

**Theorem 5 (completeness and uniqueness).** For every $D\ge0$ and every choice of weights, the program prints exactly the canonical members of $\mathcal M$: one cover from each unit orbit of minimal covers with at most $K$ classes, and no cover twice.

*Proof.* *Every canonical cover is printed.* Let $C$ be canonical and $D'=\min(D,\lvert C\rvert-1)$, so $C\in\mathcal K_{D'}$. The cuts and deletions of §3 never remove $C$ from $E(\nu)$ (Lemma 2). A rule of level $j<D'$ removes no member of $\mathcal K_{j+1}\supseteq\mathcal K_{D'}$ (Lemma 4). A rule of level $j\ge D'$ exists only if $D'<D$, that is $D'=\lvert C\rvert-1$; it acts on selections with at least $j+2\ge\lvert C\rvert+1$ classes, and no node on the path of $C$ has that many. So $C\in E(\nu)$ for every node on its path, and by the argument of Lemma 1 the path ends at a leaf with selection $C$. The leaf filter accepts it: it is minimal, and the canonical test is exact (§4.3).

*Nothing else is printed, and nothing twice.* A printed leaf passed the exact test, so it is canonical and minimal. Two different leaves have different selections (Lemma 1: the sets $E(\nu_j)$ of the children of a node are disjoint, with or without extra cuts). Each orbit has exactly one canonical member (§4.1). $\square$

**What the proof does not use.** It does not need the rules (N1), (N2) to be applied exhaustively: they are optional strengthenings, and the exact leaf test decides. It does need the node function to be deterministic, and the lists of the depth-$j$ nodes to be computed with the levels $<j$ only; both hold by construction (the level-$j$ data $B_j$ exist only after $L_{j+1}$ is chosen).

**Relation to Silver's F6** ("orbit pruning must be separated from sibling exclusion"). The danger is to prune a selection as a translate of a "closed" one whose subtree was itself thinned by a rule that depends on the search order. Here the question is settled by the definition: canonical is defined through the trees $\mathcal T^{(j)}$, level by level, and Lemma 4 is proved against that definition, not against "what the search has already visited".

### 4.3 How the program applies (N1), (N2) and the leaf test

Notation: `L[0..d]` the selection, `idx[j][c]` the position of class $c$ in the candidate list of the depth-$j$ node of the current path (none: $\infty$), `pidx[j]` the position of $L_{j+1}$. So $B_j=\{c:\ \texttt{idx}[j][c]<\texttt{pidx}[j]\}$. A unit $g$ with $g\cdot P_j\subseteq T$ lies in $T$ (as $g=g\cdot L_0$).

- **(N1), `orderly_add`.** For every $s\in T$ the program keeps the *match level* $\mathrm{ml}(s)$, the largest $j\le\min(D-1,\lvert T\rvert-1)$ with $s\cdot P_j\subseteq T$. When a class $c$ is appended it updates the match levels and tests, for every $s\in T$ and every level $j\le\mathrm{ml}(s)$ whose $B_j$ is defined, whether some $t\in T$ has $t/s\in B_j$. Only pairs $(s,t)$ that are new, or levels that became available, are tested. If a test succeeds, $s\cdot(P_j\cup\{t/s\})\subseteq T$ and the child is skipped. This detects every nogood of the levels $<D$ contained in $T$.
- **(N2) at level 0, `forb[]`.** The level-0 nogoods are the pairs $\{g,\ gb\}$, $b\in B_0$. When the root child is chosen, the table $\mathrm{forb}[s]=\{x:\ x/s\in B_0\ \text{or}\ s/x\in B_0\}$ is built for all classes $s$; when $c$ is selected, $\mathrm{forb}[c]$ is removed from the child's $R$.
- **(N2) at levels $j\ge1$, `nogood_eval`.** For a unit $g$ the mask `pm[g]` records which of $g L_0,\dots,g L_{D-1}$ are selected. If all of $g\cdot P_j$ is selected, the classes $g\cdot B_j$ are deleted (or the child is skipped if one of them is selected). If exactly one element of $g\cdot P_j$ is missing and some $g b$, $b\in B_j$, is selected, the missing element is deleted. When $c$ is appended this is evaluated for the units $g=c/L_i$ ($i\le j$) and $g=c/b$ ($b\in B_j$), which are the only units whose level-$j$ nogoods contain $c$; when level $j$ has just become available ($\lvert T\rvert=j+2$) it is evaluated for all units of the form $t/L_i$ and $t/b$, $t\in T$.
- **Exact leaf test, `canonical`.** For each $s\in C$ let $C'=s^{-1}C$ and walk $j=0,1,\dots,D'-1$: let $r$ be the least `idx[j]` over $C'$. If $r<\texttt{pidx}[j]$, reject $C$. If $r>\texttt{pidx}[j]$, go to the next $s$. If equal, continue. If all $D'$ levels tie, compare the sorted tuples and reject $C$ if that of $C'$ is smaller.

**Lemma 6 (the leaf test is exact).** A leaf $C$ is rejected iff it is not canonical.

*Proof.* Say $C'$ *beats* $C$ if the walk rejects at $C'$. A tie at levels $0,\dots,j-1$ means $L_1,\dots,L_j\in C'$ (the class with a given position is unique). *If $C'$ beats $C$ at level $j<D'$,* then $C'\supseteq P_j\cup\{b\}$ with $b\in B_j$, so $C$ contains the nogood $s\cdot(P_j\cup\{b\})$ and $C\notin\mathcal K_{j+1}$ by Lemma 4. *If $C'$ beats $C$ on the tuples,* all $D'$ levels tie; if $C\in\mathcal K_{D'}$ then the induction in the proof of Lemma 4 shows $C'\in\mathcal K_{D'}$, with a smaller tuple; so $C$ is not canonical in either case. *Conversely,* let no translate beat $C$. Suppose $C\in\mathcal K_j$, $j<D'$, but $C\notin\mathcal K_{j+1}$: some translate $C'\in\mathcal K_j$ has $\rho_{j+1}(C')<\rho_{j+1}(C)$. By Lemma 3 (i) it shares the path of $C$ down to depth $j$, so the walk ties at the levels below $j$ and finds $r=\rho_{j+1}(C')<\texttt{pidx}[j]$: $C'$ beats $C$, a contradiction. So $C\in\mathcal K_{D'}$. Its translates in $\mathcal K_{D'}$ tie at all levels (Lemma 3 (i)) and none has a smaller tuple, so $C$ is canonical. $\square$

**Lists exist where the test needs them.** The level-$j$ list is that of a node with $j+1$ selected classes. The program requires $D\le K-2$, so such a node has at least two free slots and is an ordinary node; only the last class of a cover with $K$ classes comes from the finish, and no level refers to its position.

## 5. Validation (computed)

VALIDATION_PLACEHOLDER

## 6. Speed (computed; Knuth figures heuristic)

SPEED_PLACEHOLDER

## 7. Cost model for the gate set (heuristic)

COST_PLACEHOLDER

## 8. Failed or limited routes (kept)

All of these were measured on the fixed slice "root child 3, then children 3, 3, 3" at $k=17$, $p=401$ (no cover in it; $9.36\cdot10^{6}$ nodes with unit weights), unless another slice is named. Node counts are exact; the output set never changed.

- **Weights recomputed at every node** (first prototype: start from $1/\text{degree}$, two to six large rounds, gains recomputed from the adjacency lists). $30$–$50\%$ fewer nodes at $p=251$ but two to three times slower per node: a net loss. The inherited weights of §3.3 replaced it.
- **Rounds only when the node is close to the cut** (skip the round if $\mathrm{Top}_s-w(U)>w(U)/8$, etc.). The tree got **larger than with no rounds at all**: $1.7$–$4.2\cdot10^{7}$ nodes against $9.4\cdot10^{6}$ (no rounds) and $1.4\cdot10^{6}$ (four rounds at every node). Skipped rounds leave stale weights to the whole subtree.
- **Raising weights only** (no decrease on times hit twice): $5.8\cdot10^{6}$ nodes against $3.4\cdot10^{6}$ with both, one round per node.
- **Large steps** ($\times1.5$ and $\times0.75$). They oscillate: 100 rounds at the shallow nodes gave $1.1\cdot10^{6}$ nodes, 30 rounds $0.48\cdot10^{6}$. Steps $1/8$ and $1/16$ are the default.
- **The linear-programming limit is not reached.** 40 rounds per node with steps $1/16$, $1/32$ give $2.4\cdot10^{5}$ nodes, 100 rounds with $1/32$, $1/64$ give $1.8\cdot10^{5}$, against $7.6\cdot10^{5}$ for the default 4 rounds. The extra rounds cost more time than they save. A better dual solver could gain up to about $4\times$ in nodes here; not done.
- **Orbit levels beyond the second.** At $p=251$ (unit weights, Knuth estimates): $D=1$ gives $5.3\cdot10^{10}$ nodes, $D=2$ gives $2.2\cdot10^{10}$, and $D=3,4,6,12$ give $2.1$–$2.2\cdot10^{10}$. At small $k$ deeper levels help more ($(14,89)$: $1.55$, $0.66$, $0.44$, $0.39$, $0.37\cdot10^{6}$ nodes for $D=1,2,3,4,6$). The default is $D=2$.
- **Scatter of gain updates restricted to allowed classes by bit loops:** slower than the plain loop over the adjacency list ($5.4$ s against $3.9$ s).
- **Vector scan on the first data layout** (32-bit gains updated one class at a time): no gain, because the vector loads waited on the scattered stores. The current layout (8-bit weights, 16-bit gains, one masked vector add per changed time) is $2.5\times$ faster on this slice ($3.56$ s to $1.37$ s) with the same $761{,}692$ nodes in both the vector and the scalar build.
- **No comparison with Silver's engine itself.** Its source is not in the Zenodo tarball. His factor of 21–63 fewer nodes is relative to his own earlier engine and says nothing about `covergen.c`.
- **The cascade, not level one, is most of a mid-range gate** (§7). At $p=277$ the old generator took about $27\%$ of the 319 CPU-h; a faster generator alone gives at most $1.4\times$ there.

## 9. Files and reproduction

`computations/lonely-runner/engine17/`:

| file | what |
| --- | --- |
| `engine17.c` | the generator (header: usage and environment) |
| `covhash.c` | order-independent orbit fingerprint of a cover list; canonical forms |
| `run_compare.sh`, `combine_fp.py` | full comparison of `engine17.c` with `covergen.c` in resumable shards |
| `run_gate_e17.sh` | the gate pipeline of `gate251/run_gate251.sh` with the generator replaced |
| `scan_knuth.sh`, `gate_cost.py`, `make_bases.py` | tree-size scans and the cost model of §7 |
| `test_engine17.py` | 12 tests (about 6 min) |
| `results/` | scans, timings, comparison records |

Build: `gcc -O3 -march=native [-DWFIX=n] -o engine17 engine17.c -lm`, with $n=\lceil((p-1)/2+1)/64\rceil$ for a fixed-width build. The vector paths need AVX-512BW; without it the scalar paths are compiled and give the same tree.
