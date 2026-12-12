# Lonely runner: the LRC(17) gate $p=313$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate313.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=313$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the differences and the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate313/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample and on every base closing above level 3).

## 0. Result

Run 2026-12-11 to 2026-12-12 on 4 cores (3 for part of the time, sharing the machine with the run for $281$), in resumable pieces: the container restarted three times and the shards in flight were redone from scratch each time. **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $413{,}811{,}868$ |
| covers by size: 15 / 16 / 17 classes | $28$ / $272{,}203$ / $413{,}539{,}637$ (none smaller) |
| level-one bases processed (with repeats) | $456{,}346{,}193$ |
| closing level: 2 / 3 / 9 / 18 | $454{,}282{,}596$ / $2{,}063{,}396$ / $200$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $3.7126\cdot10^{10}$ |
| time | $53{,}970$ s summed over shard wall times $=15.0$ h (see §2) |

**Result.** Every base $b\in I(17,313,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None of these levels is divisible by $313$. By Remark L (`midprimes17.md` §1), $313$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$. $200$ bases close at level 9, listed with their traces in `results/level_ge9_bases.jsonl.gz`.

## 1. Checks

- **Orbit counts: no independent reference.** The repo records no count of Silver's for $313$ (`silver-audit-gates.md` lists $313$ as "ledger and page only"), so nothing was compared, and Silver's page was not downloaded or run. The counts rest on Theorem 5 and on the validation of the code elsewhere.
- **Per-shard checks** (`shard_check.py`, as at 359, with $h=156$): all 512 pass. `times.txt` has 512 lines, no duplicates; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code (a new script, not `summarize.py`): all 512 records present, `ok`, every check true; per shard the size counts add to the cover count, the bases equal the binomial identity with $h=156$ and the sum of the closing histogram, and no level-2 survivor was recorded; the totals, histogram and size counts equal `summary.json`. The level-$\ge9$ file holds $201$ bases: $200$ at level 9, one at level 18.
- **Re-checks with `cascade_verify`:** 1% sample, $4{,}563{,}211$ bases, no level-2 survivor among the sampled bases closed at level 2; $20{,}986$ per-base re-runs of the chain $3,3,2,2$ (the sampled bases still open after $\times2$ and every base closing at level 9 or above), all closing at the same level. **The remaining level-2 and level-3 closures (99% of the bases) rest on `xcascq` alone.**
- **Binaries:** `expand` and `xcascq` are those of gates 359, 353 and 281; `e17_3` and `cv` have different hashes (`results/binaries.txt`), being rebuilt with `-march=native` on a host after a container restart from the same sources. Shards run before and after the restarts therefore used the same sources but not necessarily the same compiled `e17_3`.
- **Not done:** no shard was regenerated in a second work directory, so reproducibility is untested here (the shards redone after each restart were never completed the first time, so they give no comparison).

## 2. Cost against the estimate

`engine17/gate_cost.py` put the whole gate at $68$ CPU-h (heuristic); the shard wall times sum to $15.0$ h, about a quarter. The figure is wall time per shard, not measured CPU time, and some of it was with the cores shared with the run for $281$, which only slows shards.

## 3. Files

`computations/lonely-runner/gate313/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base and the level-9 bases, with traces), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 313`, then `python3 -I gate251/summarize.py WORKDIR/p313 OUT`.
