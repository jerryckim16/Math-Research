# Lonely runner: the LRC(17) gate $p=389$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate389.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Coordinator run (2026-12-11).** Run and written up by the coordinator. Totals re-summed with separate code; the orbit counts by size, including the 17-class count, equal Silver's page counts. Not refereed independently; the method is that of gate 359.

Scope: a full closure of the 18-runner gate $p=389$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate389/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only).

## 0. Result

Run 2026-12-10 18:17 UTC to 2026-12-11 on 4 cores, in several resumable ranges. **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $23{,}533{,}394$ |
| covers by size: 16 / 17 classes | $3{,}986$ / $23{,}529{,}408$ (none smaller) |
| level-one bases processed (with repeats) | $24{,}302{,}692$ |
| closing level: 2 / 3 / 18 | $24{,}293{,}852$ / $8{,}839$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $1.230\cdot10^{11}$ |
| time | $138{,}206$ s summed over shards $=38.4$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,389,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None of these levels is divisible by $389$. By Remark L (`midprimes17.md` §1), $389$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The only base closing above level 3 is the tight orbit $(1,2,\dots,17)$, at level 18.

## 1. Checks

- **Orbit counts against a second implementation.** The counts by size, $3{,}986$ and $23{,}529{,}408$, equal those on Silver's page for $389$ (`silver-audit-gates.md` §5.1; untrusted data, a separate implementation that we never ran: agreement of two counts, not a proof).
- **Per-shard checks** (`shard_check.py`): all 512 pass.
- **Re-sum of the totals** from `shards.jsonl` with separate code: all 512 shards present, all records `ok` with every check true; per shard the size counts add to the cover count; the closing-level histogram adds to the bases; totals, histogram and size counts equal `summary.json`.
- **Re-checks with `cascade_verify`:** 1% sample, $242{,}777$ bases, no level-2 survivor among the sampled bases closed at level 2; 80 per-base re-runs of the chain $3,3,2,2$, all agreeing. **The other 99% of the level-2 and level-3 closures rest on `xcascq` alone.**
- **Binaries:** one set for the whole run (`results/binaries.txt`).

## 2. Run record

- Background commands are limited to 2 h; the run was resumed from `times.txt` in ranges. A shard counts as finished only if every stage and check passed (`run_gate_e17.sh`).
- **Operator interruption.** Once the coordinator stopped a mis-launched range by killing its processes; the interrupted shards 285–292 were written to `failed.txt` as `pipeline_failed`. None of them had finished; the file was set aside (`killed_by_operator_285-292.txt`, not committed) and the eight shards were run again from the start and passed. A container restart later interrupted a range in the same way (no failure written); the unfinished shards were again run from the start.

## 3. Cost against the estimate

The cost model had about 40 CPU-h for gates of this size (heuristic); it took $38.4$.

## 4. Files

`computations/lonely-runner/gate389/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base with its trace), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 389`, then `python3 -I gate251/summarize.py WORKDIR/p389 OUT`.
