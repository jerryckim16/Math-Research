# Lonely runner: the LRC(17) gate $p=431$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate431.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=431$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate397.md` (and through it `gate359.md`, `engine17b.md`: Lemmas A, A9, B, C, the warm start of `engine17b.c`, Lemma S, Theorem 5 of `engine17.md`, `xcascq.c`). Results in `computations/lonely-runner/gate431/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-13 on 4 cores in resumable ranges of 128 shards. **No shard failed. Every base closes.**

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $157{,}862$ |
| covers by size: 16 / 17 classes | $7$ / $157{,}855$ (none smaller) |
| level-one bases processed (with repeats) | $159{,}360$ |
| closing level: 2 / 3 / 9 / 18 | $159{,}354$ / $5$ / $0$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $7.3764\cdot10^{10}$ |
| time | $86{,}470$ s summed over shards $=24.0$ h (each shard about 170 s) |

**Result.** Every base $b\in I(17,431,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None is divisible by $431$. By Remark L (`midprimes17.md` §1), $431$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The one base closing at level 18 is the tight orbit $(1,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`); none closes at level 9.

## 1. Checks

- **Orbit counts and bases against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 431: $157{,}855+7$ orbits, $159{,}360$ bases, closing levels 2: $159{,}354$, 3: $5$, 18: $1$): ours are $157{,}855$ seventeen-class and $7$ sixteen-class orbits, $159{,}360$ bases, and the same closing histogram: **all equal**. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 pass; no `failed.txt`; `times.txt` has 512 distinct lines.
- **Re-sum** of the totals from `shards.jsonl` with separate code (an inline script, not `summarize.py`): shards $0,\dots,511$ present, every record `ok`; per shard the histogram adds to the bases and the size counts to the cover count; totals equal `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** 1% sample ($1{,}341$ bases): no sampled level-2 closure survived `cascade_verify`, `xcascq` chains `2`, `3` closed the sampled level-2 and level-3 bases; the level-18 closure was re-run per base (1 re-run, agreeing). **The other 99% of the level-2 and level-3 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`).
- **Not done:** no shard regenerated in a fresh work directory; no comparison with the old pipeline at this prime.
- **Binaries** (`results/binaries.txt`): same sources as at 397 and 419; `cv` has the hash recorded at 419 (not the 397 one; rebuilt, not investigated).

## 2. Files

`computations/lonely-runner/gate431/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 431`, then `python3 -I gate251/summarize.py WORKDIR/p431 OUT`.
