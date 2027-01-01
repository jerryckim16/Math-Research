# Lonely runner: the LRC(17) gate $p=593$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate593.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, not reviewed.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=593$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate479.md` (and through it `gate449.md`, `gate433.md`, `gate359.md`, `engine17b.md`). Results in `computations/lonely-runner/gate593/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-29 to 2027-01-01 (UTC, container clock) on 4 cores, about 87 h wall, all 512 shards from one detached driver with no restart. **No shard failed, and no `failed.txt` was written. Every base closes.**

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $55$ |
| covers by size: 17 classes | $55$ (none smaller) |
| level-one bases processed (with repeats) | $55$ |
| closing level: 2 / 3 / 9 / 18 | $54$ / $0$ / $0$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $7.0188\cdot10^{11}$ |
| time | $1{,}249{,}734$ s summed over shards $=347.1$ CPU-h (each shard 1,888 to 2,801 s) |

**Result.** Every base $b\in I(17,593,1)$ closes under the extended cascade at some level $L_b\in\{2,18\}$ (cap 36). None is divisible by $593$. By Remark L (`midprimes17.md` §1), $593$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The base closing at level 18 is the tight orbit $(1,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`).

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 593): his orbits $55+0$, level-one bases $55$, closing levels 2: $54$; 18: $1$. Ours: $55$ seventeen-class and $0$ sixteen-class orbits, $55$ bases, the same histogram: **all equal his**. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 records `ok` with every check true; shards $0,\dots,511$ each present once; no `failed.txt`; `times.txt` has 512 distinct shards.
- **Re-sum** of bases, covers, nodes, seconds, `closed_hist` and `covers_by_size` from `shards.jsonl` with separate code (an inline script, not `summarize.py`) equals `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** The 1% sample is **empty** (every 100th base per shard, and no shard has 100 bases), so **all $54$ level-2 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`). The level-18 closure was re-run per base with `cascade_verify` and `xcascq` (agreeing with `closefam`).
- **Not done:** no shard regenerated in a fresh work directory on purpose; no comparison with the old pipeline at this prime.

## 2. Files

`computations/lonely-runner/gate593/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 593`, then `python3 -I gate251/summarize.py WORKDIR/p593 OUT`.
