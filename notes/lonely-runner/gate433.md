# Lonely runner: the LRC(17) gate $p=433$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate433.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=433$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate397.md` (and through it `gate359.md`, `engine17b.md`: Lemmas A, A9, B, C, the warm start of `engine17b.c`, Lemma S, Theorem 5 of `engine17.md`, `xcascq.c`). Results in `computations/lonely-runner/gate433/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-13 and 14 on 4 cores in resumable ranges of 32 shards (each about 1.6 h). **No shard failed. Every base closes.**

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $40{,}727{,}725$ |
| covers by size: 16 / 17 classes | $4{,}696$ / $40{,}723{,}029$ (none smaller) |
| level-one bases processed (with repeats) | $41{,}737{,}365$ |
| closing level: 2 / 3 / 9 / 18 | $41{,}728{,}426$ / $8{,}937$ / $1$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $3.2099\cdot10^{11}$ |
| time | $352{,}565$ s summed over shards $=97.9$ h (each shard about 690 to 740 s) |

**Result.** Every base $b\in I(17,433,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None is divisible by $433$. By Remark L (`midprimes17.md` §1), $433$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The base closing at level 18 is the tight orbit $(1,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`); the base closing at level 9 is the near-tight tuple $(1,\dots,15,17,32)$, in shard 502 (`results/level9_closefam_bases.txt`).

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 433: his stated orbits $40{,}723{,}029+4{,}696$; our own count there is "not counted", his replay was a 20,000/300-row sample only): ours are $40{,}723{,}029$ seventeen-class and $4{,}696$ sixteen-class orbits, **equal to his stated counts**. This is the first complete count of ours at this prime. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 pass; no `failed.txt`; `times.txt` has 512 distinct lines.
- **Re-sum** of the totals from `shards.jsonl` with separate code (an inline script, not `summarize.py`): shards $0,\dots,511$ present, every record `ok`; per shard the histogram adds to the bases and the size counts to the cover count; totals (bases, covers, nodes, seconds, sample size, histogram, sizes) equal `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** 1% sample ($417{,}112$ bases): no sampled level-2 closure survived `cascade_verify`, `xcascq` chains `2`, `3` closed the sampled level-2 and level-3 bases; the level-9 and level-18 closures were each re-run per base with `cascade_verify` and `xcascq` (2 re-runs, both agreeing with `closefam`). **The other 99% of the level-2 and level-3 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`).
- **Not done:** no shard regenerated in a fresh work directory; no comparison with the old pipeline at this prime.
- **Binaries** (`results/binaries.txt`): same sources as at 397 and 419; `cv` has the hash recorded at 419 (not the 397 one; rebuilt, not investigated).

## 2. Files

`computations/lonely-runner/gate433/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `level9_closefam_bases.txt`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 433`, then `python3 -I gate251/summarize.py WORKDIR/p433 OUT`.
