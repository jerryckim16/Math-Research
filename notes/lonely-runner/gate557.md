# Lonely runner: the LRC(17) gate $p=557$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate557.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, not reviewed.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=557$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate479.md` (and through it `gate449.md`, `gate433.md`, `gate359.md`, `engine17b.md`). Results in `computations/lonely-runner/gate557/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-24 to 2026-12-27 (UTC) on 4 cores, all 512 shards from one detached driver. Two container restarts (at 328 and at 468 finished shards) killed the driver; it was relaunched and resumed from `times.txt` (the script regenerates an interrupted shard from scratch). **No shard failed, and no `failed.txt` was written. Every base closes.**

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $1{,}747$ |
| covers by size: 17 classes | $1{,}747$ (none smaller) |
| level-one bases processed (with repeats) | $1{,}747$ |
| closing level: 2 / 3 / 9 / 18 | $1{,}745$ / $1$ / $0$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $5.1153\cdot10^{11}$ |
| time | $1{,}044{,}457$ s summed over shards $=290.1$ CPU-h (each shard about 1,640 to 2,570 s) |

**Result.** Every base $b\in I(17,557,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None is divisible by $557$. By Remark L (`midprimes17.md` §1), $557$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The base closing at level 18 is the tight orbit $(1,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`). No base closes at level 9.

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 557): his orbits $1{,}747+0$, level-one bases $1{,}747$, closing levels 2: $1{,}745$; 3: $1$; 18: $1$. Ours: $1{,}747$ seventeen-class and $0$ sixteen-class orbits, $1{,}747$ bases, the same histogram: **all equal his**. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 records `ok` with every check true; shards $0,\dots,511$ each present once; no `failed.txt`; `times.txt` has 512 distinct lines.
- **Re-sum** of bases, covers, nodes, seconds, `closed_hist` and `covers_by_size` from `shards.jsonl` with separate code (an inline script, not `summarize.py`) equals `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** The 1% sample is **empty** (every 100th base per shard, and no shard has 100 bases), so **all level-2 closures and the one level-3 closure rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`). The level-18 closure was re-run per base with `cascade_verify` and `xcascq` (agreeing with `closefam`).
- **Not done:** no shard regenerated in a fresh work directory on purpose; no comparison with the old pipeline at this prime.
- **Binaries** (`results/binaries.txt`): same source hashes as the 521 run; the `xcascq` and `cv` binary hashes differ from it (the gcc package here is 13.3.0-6ubuntu2~24.04.2, there ~24.04.1; `xcascq.c` and `cascade_verify.c` are unchanged).

## 2. Files

`computations/lonely-runner/gate557/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 557`, then `python3 -I gate251/summarize.py WORKDIR/p557 OUT`.
