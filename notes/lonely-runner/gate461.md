# Lonely runner: the LRC(17) gate $p=461$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate461.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, not reviewed.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=461$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate433.md` (and through it `gate397.md`, `gate359.md`, `engine17b.md`: Lemmas A, A9, B, C, the warm start of `engine17b.c`, Lemma S, Theorem 5 of `engine17.md`, `xcascq.c`). Results in `computations/lonely-runner/gate461/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-16 and 17 on 4 cores in resumable ranges of 32 shards (a 4-shard probe first; each shard about 670 s). **No shard failed. Every base closes.**

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $1{,}132{,}613$ |
| covers by size: 16 / 17 classes | $86$ / $1{,}132{,}527$ (none smaller) |
| level-one bases processed (with repeats) | $1{,}152{,}307$ |
| closing level: 2 / 3 / 9 / 18 | $1{,}152{,}226$ / $80$ / $0$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $2.2204\cdot10^{11}$ |
| time | $337{,}563$ s summed over shards $=93.8$ CPU-h |

**Result.** Every base $b\in I(17,461,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None is divisible by $461$. By Remark L (`midprimes17.md` §1), $461$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The base closing at level 18 is the tight orbit $(1,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`). No base closes at level 9, so there is no `level9_closefam_bases.txt`.

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 461): his orbits $1{,}132{,}527+86$, level-one bases $1{,}152{,}307$, closing levels 2: $1{,}152{,}226$; 3: $80$; 18: $1$. Ours: $1{,}132{,}527$ seventeen-class and $86$ sixteen-class orbits, $1{,}152{,}307$ bases, the same histogram: **all equal his**. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 records `ok` with every check true; shards $0,\dots,511$ each present once; no `failed.txt`; `times.txt` has 512 distinct lines.
- **Re-sum** of bases, covers, `closed_hist` and `covers_by_size` from `shards.jsonl` with separate code (an inline script, not `summarize.py`) equals `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** 1% sample ($11{,}265$ bases): no sampled level-2 closure survived `cascade_verify`, `xcascq` chains `2`, `3` closed the sampled level-2 and level-3 bases; the level-18 closure was re-run per base with `cascade_verify` and `xcascq` (1 re-run, agreeing with `closefam`). **The other 99% of the level-2 and level-3 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`).
- **Interruptions.** The container restarted once during the run and killed the chunk then running (shards 132–163). One further chunk (196–227) was stopped by the harness's 30-minute default limit for background commands, again not by hand. In both cases no `failed.txt` line and no `pipeline_failed` line was written; shards not yet in `times.txt` were re-run from scratch by the resumable script. A finished shard's record is written only after every stage passes, so no partial shard enters the totals.
- **Not done:** no shard regenerated in a fresh work directory; no comparison with the old pipeline at this prime.
- **Binaries** (`results/binaries.txt`): same sources as at 433.

## 2. Files

`computations/lonely-runner/gate461/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 461`, then `python3 -I gate251/summarize.py WORKDIR/p461 OUT`.
