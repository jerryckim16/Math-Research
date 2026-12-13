# Lonely runner: the LRC(17) gate $p=419$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate419.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=419$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate397.md` (and through it `gate359.md`, `engine17b.md`: Lemmas A, A9, B, C of `engine17b.md`, the warm start of `engine17b.c`, Lemma S, Theorem 5 of `engine17.md`, `xcascq.c`). Results in `computations/lonely-runner/gate419/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-12 and 13 on 4 cores in resumable ranges of at most 48 shards (one range had 96, see §1). **No shard failed in the final record set. Every base closes.**

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $7{,}135{,}793$ |
| covers by size: 16 / 17 classes | $618$ / $7{,}135{,}175$ (none smaller) |
| level-one bases processed (with repeats) | $7{,}264{,}337$ |
| closing level: 2 / 3 / 9 / 18 | $7{,}263{,}458$ / $878$ / $0$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $1.8246\cdot10^{11}$ |
| time | $207{,}536$ s summed over shards $=57.6$ h (each shard about 440 to 460 s) |

**Result.** Every base $b\in I(17,419,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None is divisible by $419$. By Remark L (`midprimes17.md` §1), $419$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The one base closing at level 18 is the tight orbit $(1,2,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`). No base closes at level 9, so there is no `level9_closefam_bases.txt`.

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 419: $7{,}135{,}175+618$): ours are $7{,}135{,}175$ seventeen-class and $618$ sixteen-class orbits, **equal**. Agreement of counts with a separate implementation that we never ran, not a proof. Our level-one bases ($7{,}264{,}337$) are above Silver's replay samples (20,000/300 rows); his page gives no count of bases to compare.
- **Per-shard checks** (`shard_check_b.py`): all 512 pass; `failed.txt` is absent at the end; `times.txt` has 512 distinct lines.
- **Re-sum** of the totals from `shards.jsonl` with separate code (an inline script, not `summarize.py`): shards $0,\dots,511$ present, every record `ok`; per shard the closing histogram adds to the bases and the size counts to the cover count; totals (bases, covers, nodes, seconds, sample size, histogram, sizes) equal `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** 1% sample ($72{,}386$ bases): no sampled level-2 closure survived `cascade_verify` one step from level one, and `xcascq` with chains `2`, `3` closed the sampled level-2 and level-3 bases; the level-18 closure was re-run per base (1 per-base re-run, agreeing with `closefam`). **The other 99% of the level-2 and level-3 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`), not on `xcascq`.
- **Operational incident (kept, not hidden).** I started the second range while the 4-shard timing probe (shards 0 to 3) was still running on the same work directory. The two runs deleted each other's per-shard files, and the probe recorded `3 check_failed` and `0 recheck_failed` in `failed.txt` (spurious: caused by the overlap, not by a mathematical failure). I did not trust shards 0 and 3 from that overlap: I removed their lines from `times.txt`, deleted `failed.txt` (copy kept outside the repo), and reran shards 0 and 3 from scratch in the next range, alone. All 512 records come from complete, non-overlapping runs.
- **Not done at this gate:** no shard regenerated in a fresh work directory; no comparison with the old pipeline at this prime; the 99% level-2/3 closures not re-run with `xcascq`.
- **Binaries** (`results/binaries.txt`): sources `engine17b.c` and `closefam.c` with their SHA-256 (same as at 397); `xcascq` has the 397 hash; `cv` has a different hash from the 397 record (rebuilt on this host from the same source; not investigated).

## 2. Files

`computations/lonely-runner/gate419/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base, with trace), `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 419`, then `python3 -I gate251/summarize.py WORKDIR/p419 OUT`.
