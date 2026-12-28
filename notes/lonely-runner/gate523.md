# Lonely runner: the LRC(17) gate $p=523$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate523.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, not reviewed.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=523$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate479.md` (and through it `gate449.md`, `gate433.md`, `gate359.md`, `engine17b.md`). Results in `computations/lonely-runner/gate523/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-23 to 2026-12-28 (UTC) on 4 cores. The first background range was stopped at the harness's 2 h limit (shards 0–3 finished, the rest regenerated). The remaining shards ran under a detached driver, which five container restarts killed; each time it was relaunched and resumed from `times.txt` (an interrupted shard is regenerated from scratch). **No shard failed, and no `failed.txt` was written. Every base closes.**

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $59{,}841$ |
| covers by size: 16 / 17 classes | $3$ / $59{,}838$ |
| level-one bases processed (with repeats) | $60{,}621$ |
| closing level: 2 / 3 / 9 / 18 | $60{,}610$ / $10$ / $0$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $7.5976\cdot10^{11}$ |
| time | $1{,}628{,}664$ s summed over finished shards $=452.4$ CPU-h (each shard 2,427 to 4,663 s); work lost to interruptions is not counted |

**Result.** Every base $b\in I(17,523,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None is divisible by $523$. By Remark L (`midprimes17.md` §1), $523$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The base closing at level 18 is the tight orbit $(1,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`). No base closes at level 9.

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 523): his orbits $59{,}838+3$, level-one bases $60{,}621$, closing levels 2: $60{,}610$; 3: $10$; 18: $1$. Ours: $59{,}838$ seventeen-class and $3$ sixteen-class orbits, $60{,}621$ bases, the same histogram: **all equal his**. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 records `ok` with every check true; shards $0,\dots,511$ each present once; `times.txt` has 512 distinct lines.
- **Re-sum** of bases, covers, nodes, seconds, `closed_hist` and `covers_by_size` from `shards.jsonl` with separate code (an inline script, not `summarize.py`) equals `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** The 1% sample has $325$ bases, all level-2 closures; `cascade_verify` and `xcascq` agree on all. **All other level-2 closures and all $10$ level-3 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`). The level-18 closure was re-run per base with `cascade_verify` and `xcascq` (agreeing with `closefam`).
- **Not done:** no shard regenerated in a fresh work directory; no comparison with the old pipeline at this prime.
- **Binaries** (`results/binaries.txt`): same source hashes as the 521 run; the `xcascq` and `cv` binary hashes differ (rebuilt in a later container).

## 2. Files

`computations/lonely-runner/gate523/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 523`, then `python3 -I gate251/summarize.py WORKDIR/p523 OUT`.
