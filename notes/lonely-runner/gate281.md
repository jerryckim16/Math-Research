# Lonely runner: the LRC(17) gate $p=281$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate281.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=281$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the differences and the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate281/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample and on every base closing above level 3).

## 0. Result

Run 2026-12-10 to 2026-12-12 on 4 cores, in resumable pieces (one stop, when the container restarted; the shards in flight were redone from scratch). **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $591{,}926{,}182$ |
| covers by size: 14 / 15 / 16 / 17 classes | $1$ / $95$ / $576{,}954$ / $591{,}349{,}132$ (none smaller) |
| level-one bases processed (with repeats) | $673{,}527{,}522$ |
| closing level: 2 / 3 / 9 / 18 | $666{,}942{,}939$ / $6{,}114{,}932$ / $469{,}650$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $1.4025\cdot10^{10}$ |
| time | $112{,}561$ s summed over shard wall times $=31.3$ h (see §2) |

**Result.** Every base $b\in I(17,281,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None of these levels is divisible by $281$. By Remark L (`midprimes17.md` §1), $281$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$. As at $251$–$277$ and $317$, bases close at level 9: here $469{,}650$ of them, listed with their traces in `results/level_ge9_bases.jsonl.gz`. They are very unevenly spread: shard 103 alone holds about $4.7\cdot10^5$ of them (almost all) and took about $4.5$ h for the cascade plus several more hours for its per-base re-check, against under 25 minutes for every other shard.

## 1. Checks

- **Orbit counts: no independent reference.** The repo records no count of Silver's for $281$ (`silver-audit-gates.md` lists $281$ as "ledger and page only"), so nothing was compared, and Silver's page was not downloaded or run. The counts rest on Theorem 5 and on the validation of the code elsewhere. The least cover size, 14, equals the $\tau_{17}(281)=14$ recorded in `silver-audit-gates.md`.
- **Per-shard checks** (`shard_check.py`, as at 359, with $h=140$): all 512 pass. `times.txt` has 512 lines, no duplicates; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code (a new script, not `summarize.py`): all 512 records present, `ok`, every check true; per shard the size counts add to the cover count, the bases equal the binomial identity with $h=140$ and the sum of the closing histogram, and no level-2 survivor was recorded; the totals, histogram and size counts equal `summary.json`. The level-$\ge9$ file holds $469{,}651$ bases: $469{,}650$ at level 9, one at level 18.
- **Re-checks with `cascade_verify`:** 1% sample, $6{,}735{,}010$ bases, no level-2 survivor among the sampled bases closed at level 2; $530{,}858$ per-base re-runs of the chain $3,3,2,2$ (the sampled bases still open after $\times2$ and every base closing at level 9 or above), all closing at the same level. **The remaining level-2 and level-3 closures (99% of the bases) rest on `xcascq` alone.**
- **Not done:** no shard was regenerated in a second work directory, so reproducibility is untested here (the 8 shards in flight at the container restart were redone, but their first attempts were never completed, so they give no comparison).

## 2. Cost against the estimate

`engine17/gate_cost.py` put the whole gate at $59$ CPU-h (heuristic); the shard wall times sum to $31.3$ h. Two caveats: the figure is wall time per shard, not measured CPU time, and during the last hours the cores were shared with the run for $313$, which only slows shards. The estimate was therefore about twice the figure; the heavy shard 103 (the level-9 concentration above) was not what drove the total.

## 3. Files

`computations/lonely-runner/gate281/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base and the level-9 bases, with traces), `binaries.txt` (same binaries as at 353 and 359).

Reproduce: `engine17/run_gate_e17.sh WORKDIR 281`, then `python3 -I gate251/summarize.py WORKDIR/p281 OUT`.
