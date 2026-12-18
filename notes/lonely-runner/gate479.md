# Lonely runner: the LRC(17) gate $p=479$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate479.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, not reviewed.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=479$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate449.md`, `gate463.md` and `gate467.md` (and through them `gate433.md`, `gate397.md`, `gate359.md`, `engine17b.md`). Results in `computations/lonely-runner/gate479/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-17 to 2026-12-18 on 4 cores in resumable ranges (a 4-shard probe, then 28 shards each). Two container restarts interrupted ranges (shards 228–255 after 244 shards were finished, and 452–479 after 464); each range was re-run and resumed from `times.txt` (the script regenerates an interrupted shard from scratch). **No shard failed, and no `failed.txt` was written. Every base closes.**

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $175{,}279$ |
| covers by size: 16 / 17 classes | $25$ / $175{,}254$ (none smaller) |
| level-one bases processed (with repeats) | $181{,}229$ |
| closing level: 2 / 3 / 9 / 18 | $181{,}154$ / $74$ / $0$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $2.4330\cdot10^{11}$ |
| time | $362{,}117$ s summed over shards $=100.6$ CPU-h (each shard about 700 to 850 s) |

**Result.** Every base $b\in I(17,479,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None is divisible by $479$. By Remark L (`midprimes17.md` §1), $479$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The base closing at level 18 is the tight orbit $(1,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`). No base closes at level 9.

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 479): his orbits $175{,}254+25$, level-one bases $181{,}229$, closing levels 2: $181{,}154$; 3: $74$; 18: $1$. Ours: $175{,}254$ seventeen-class and $25$ sixteen-class orbits, $181{,}229$ bases, the same histogram: **all equal his**. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 records `ok` with every check true; shards $0,\dots,511$ each present once; no `failed.txt`; `times.txt` has 512 distinct lines.
- **Re-sum** of bases, covers, `closed_hist` and `covers_by_size` from `shards.jsonl` with separate code (an inline script, not `summarize.py`) equals `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** 1% sample ($1{,}556$ bases): no sampled level-2 closure survived `cascade_verify`, `xcascq` chains `2`, `3` closed the sampled level-2 and level-3 bases; the level-18 closure was re-run per base with `cascade_verify` and `xcascq` (1 re-run, agreeing with `closefam`). **The other 99% of the level-2 and level-3 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`).
- **Not done:** no shard regenerated in a fresh work directory; no comparison with the old pipeline at this prime.
- **Binaries** (`results/binaries.txt`): same sources and same `xcascq` and `cv` hashes as the 449, 463 and 467 runs.

## 2. Files

`computations/lonely-runner/gate479/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 479`, then `python3 -I gate251/summarize.py WORKDIR/p479 OUT`.
