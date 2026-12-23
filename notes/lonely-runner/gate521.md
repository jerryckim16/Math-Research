# Lonely runner: the LRC(17) gate $p=521$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate521.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, not reviewed.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=521$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate479.md` (and through it `gate449.md`, `gate433.md`, `gate359.md`, `engine17b.md`). Results in `computations/lonely-runner/gate521/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-21 to 2026-12-23 (UTC) on 4 cores in resumable ranges (32, 24, then 16 shards each, and a final 8). The harness stopped two ranges at its 2 h background limit (0–31 and 100–123), and container restarts interrupted two others (52–75 and 312–327). Each was re-run and resumed from `times.txt` (the script regenerates an interrupted shard from scratch). **No shard failed, and no `failed.txt` was written. Every base closes.**

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $3{,}319$ |
| covers by size: 17 classes | $3{,}319$ (none smaller) |
| level-one bases processed (with repeats) | $3{,}319$ |
| closing level: 2 / 3 / 9 / 18 | $3{,}318$ / $0$ / $0$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $3.0149\cdot10^{11}$ |
| time | $620{,}131$ s summed over shards $=172.3$ CPU-h (each shard 840 to 1,486 s) |

**Result.** Every base $b\in I(17,521,1)$ closes under the extended cascade at some level $L_b\in\{2,18\}$ (cap 36). None is divisible by $521$. By Remark L (`midprimes17.md` §1), $521$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The base closing at level 18 is the tight orbit $(1,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`). No base closes at level 9.

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 521): his orbits $3{,}319+0$, level-one bases $3{,}319$, closing levels 2: $3{,}318$; 18: $1$. Ours: $3{,}319$ seventeen-class and $0$ sixteen-class orbits, $3{,}319$ bases, the same histogram: **all equal his**. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 records `ok` with every check true; shards $0,\dots,511$ each present once; no `failed.txt`; `times.txt` has 512 distinct lines.
- **Re-sum** of bases, covers, nodes, seconds, `closed_hist` and `covers_by_size` from `shards.jsonl` with separate code (an inline script, not `summarize.py`) equals `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** The 1% sample has $4$ of the $3{,}319$ bases (every 100th base per shard, so only shards with 100 or more bases contribute); all $4$ are level-2 closures and `cascade_verify` and `xcascq` agree. **All other level-2 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`). The level-18 closure was re-run per base with `cascade_verify` and `xcascq` (agreeing with `closefam`).
- **Not done:** no shard regenerated in a fresh work directory; no comparison with the old pipeline at this prime.
- **Binaries** (`results/binaries.txt`): same sources and same `xcascq` and `cv` hashes as the 449, 463, 467 and 479 runs.

## 2. Files

`computations/lonely-runner/gate521/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 521`, then `python3 -I gate251/summarize.py WORKDIR/p521 OUT`.
