# Lonely runner: the LRC(17) gate $p=499$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate499.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, not reviewed.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=499$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate467.md` (and through it `gate449.md`, `gate463.md`, `engine17b.md`). Results in `computations/lonely-runner/gate499/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-22 to 2026-12-24 on 4 cores in resumable ranges (a 4-shard probe, then ranges of 12 shards). **One container restart** stopped a running range; it was re-run and resumed from `times.txt` (interrupted shards are regenerated from scratch by the script). No process was killed by us, and no `failed.txt` was written. **No shard of the 512 failed.** Every base closes.

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $21{,}730$ |
| covers by size: 16 / 17 classes | $3$ / $21{,}727$ (none smaller) |
| level-one bases processed (with repeats) | $22{,}474$ |
| closing level: 2 / 18 | $22{,}473$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $2.7024\cdot10^{11}$ |
| time | $567{,}141$ s summed over shard records $=157.5$ CPU-h (each shard 904 to 1,411 s, 4 shards at once) |

**Result.** Every base $b\in I(17,499,1)$ closes under the extended cascade at level 2 or 18 (cap 36). None is divisible by $499$. By Remark L (`midprimes17.md` §1), $499$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The base closing at level 18 is the tight orbit $(1,\dots,17)$; its trace is in `results/level_ge9_bases.jsonl.gz` (it passes through level 9, and is the only base that file lists). It was re-run per base by `xcascq` and `cascade_verify` (one per-base re-run in total) and agrees.

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 499): his orbits $21{,}727+3$, level-one bases $22{,}474$, closing levels 2: $22{,}473$; 18: $1$. Ours: $21{,}727$ seventeen-class and $3$ sixteen-class orbits, $22{,}474$ bases, the same histogram: **all equal his**. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 records `ok` with every check true; shards $0,\dots,511$ each present once; `times.txt` has 512 lines.
- **Re-sum** of bases, covers, `closed_hist` and `covers_by_size` from `shards.jsonl` with separate code (an inline script, not `summarize.py`) equals `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** 1% sample ($50$ bases): no sampled level-2 closure survived `cascade_verify`; `xcascq` chain `2` closed the sampled level-2 bases; the level 18 closure was re-run per base with both programs, agreeing with `closefam`. **Almost all of the level-2 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`): the sample is small at this prime.
- **Not done:** no shard regenerated in a fresh work directory; no comparison with the old pipeline at this prime. The sum of record seconds ($567{,}141$) differs from the sum of `times.txt` ($567{,}159$) because the latter includes the check step.
- **Binaries** (`results/binaries.txt`): same sources and same `xcascq` and `cv` hashes as the 467, 487 and 491 runs.

## 2. Files

`computations/lonely-runner/gate499/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 499`, then `python3 -I gate251/summarize.py WORKDIR/p499 OUT`.
