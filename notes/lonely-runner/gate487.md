# Lonely runner: the LRC(17) gate $p=487$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate487.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, not reviewed.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=487$ with `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline, method, per-shard checks and dependencies are those of `gate467.md` (and through it `gate449.md`, `gate463.md`, `engine17b.md`). Results in `computations/lonely-runner/gate487/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation** under those dependencies.

## 0. Result

Run 2026-12-17 to 2026-12-20 on 4 cores in resumable ranges (a 4-shard probe, then about 12 shards each). **Three container restarts** stopped a running range each time; every range was re-run and resumed from `times.txt` (interrupted shards are regenerated from scratch by the script). No process was killed by us. **No shard of the 512 failed.** Every base closes.

One incident, recorded as it happened: the helper script that launched each range used `HI = first unfinished shard + 11`, so the last range ran past shard 511 and started the non-existent shards 512 to 522. They wrote 11 `pipeline_failed` lines to `failed.txt` and some stray files. These are not part of the gate; the lines and files were moved out of the work directory before `summarize.py` was run, and the 512 real shards had no failure line.

| item | value |
| --- | --- |
| shards (depth 5) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $719{,}476$ |
| covers by size: 16 / 17 classes | $40$ / $719{,}436$ (none smaller) |
| level-one bases processed (with repeats) | $729{,}156$ |
| closing level: 2 / 3 / 9 / 18 | $729{,}134$ / $20$ / $1$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $5.6732\cdot10^{11}$ |
| time | $848{,}893$ s summed over shard records $=235.8$ CPU-h (each shard 1,324 to 2,184 s, 4 shards at once) |

**Result.** Every base $b\in I(17,487,1)$ closes under the extended cascade at level 2, 3, 9 or 18 (cap 36). None is divisible by $487$. By Remark L (`midprimes17.md` §1), $487$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17). The base closing at level 18 is the tight orbit $(1,\dots,17)$; its trace is in `results/level_ge9_bases.jsonl.gz`, and it passes through level 9 (it is the only base that file lists). The one other base closed at level 9 was re-run per base by `xcascq` and `cascade_verify` under `L9EVERY=1` (`l9_closures` 1; two per-base re-runs in total over the gate) and agrees.

## 1. Checks

- **Orbit counts against Silver's recorded counts** (`silver-audit-gates.md` §5.1, row 487): his orbits $719{,}436+40$, level-one bases $729{,}156$, closing levels 2: $729{,}134$; 3: $20$; 9: $1$; 18: $1$. Ours: $719{,}436$ seventeen-class and $40$ sixteen-class orbits, $729{,}156$ bases, the same histogram: **all equal his**. Agreement with a separate implementation that we never ran, not a proof.
- **Per-shard checks** (`shard_check_b.py`): all 512 records `ok` with every check true; shards $0,\dots,511$ each present once; `times.txt` has 512 distinct lines.
- **Re-sum** of bases, covers, `closed_hist` and `covers_by_size` from `shards.jsonl` with separate code (an inline script, not `summarize.py`) equals `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** 1% sample ($7{,}044$ bases): no sampled level-2 closure survived `cascade_verify`; `xcascq` chain `2` (resp. `3`) closed the sampled level-2 (resp. 3) bases; the levels 9 and 18 closures were re-run per base with both programs, agreeing with `closefam`. **The other 99% of the level-2 and level-3 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`).
- **Not done:** no shard regenerated in a fresh work directory; no comparison with the old pipeline at this prime. The sum of record seconds ($848{,}893$) differs by 14 s from the sum of `times.txt` ($848{,}907$) because the latter includes the check step.
- **Binaries** (`results/binaries.txt`): same sources and same `xcascq` and `cv` hashes as the 467 run.

## 2. Files

`computations/lonely-runner/gate487/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 487`, then `python3 -I gate251/summarize.py WORKDIR/p487 OUT`.
