# Lonely runner: the LRC(17) gate $p=337$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate337.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Coordinator run (2026-12-10).** Run and written up by the coordinator. Totals re-summed with separate code; the orbit counts with at most 16 classes equal Silver's census counts. Not refereed independently; the method is that of gate 359.

Scope: a full closure of the 18-runner gate $p=337$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate337/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only).

## 0. Result

Run 2026-12-10, about 14:17 to 18:15 UTC on 4 cores, in three resumable ranges (shards 0–199, 200–399, 400–511). **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $135{,}989{,}778$ |
| covers by size: 15 / 16 / 17 classes | $4$ / $66{,}988$ / $135{,}922{,}786$ (none smaller) |
| level-one bases processed (with repeats) | $147{,}233{,}554$ |
| closing level: 2 / 3 / 9 / 18 | $146{,}738{,}179$ / $495{,}345$ / $29$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $3.965\cdot10^{10}$ |
| time | $56{,}818$ s summed over shards $=15.8$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,337,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None of these levels is divisible by $337$. By Remark L (`midprimes17.md` §1), $337$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The tight orbit $(1,2,\dots,17)$ closes at level 18; the other 29 bases above level 3 close at level 9 (all listed with traces in `level_ge9_bases.jsonl.gz`).

## 1. Checks

- **Orbit counts against a second implementation.** The counts with 15 and 16 classes, $4$ and $66{,}988$, equal Silver's census-b lists at 337 (`silver-audit-gates.md` §5: 66,988 sixteen-class rows, four 15-class orbits; untrusted data, a separate implementation that we never ran; agreement of counts, not a proof). They also add to the $66{,}992$ covers with at most 16 classes in `engine17.md` §5. The $135{,}922{,}786$ seventeen-class orbits have no independent reference: 337 is a census prime, and Silver's package has only one 17-class shard there.
- **Per-shard checks** (`shard_check.py`): all 512 pass; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code: all 512 shards present, all records `ok` with every check true; per shard the size counts add to the cover count; the closing-level histogram adds to the bases; totals, histogram and size counts equal `summary.json`.
- **Re-checks with `cascade_verify`:** 1% sample, $1{,}472{,}089$ bases, no level-2 survivor among the sampled bases closed at level 2; $5{,}040$ per-base re-runs of the chain $3,3,2,2$, all agreeing. **The other 99% of the level-2 and level-3 closures rest on `xcascq` alone.**
- **Binaries:** `results/binaries.txt`. `expand` and `xcascq` are byte-identical to the 353/359 builds; `e17_3` and `cv` are the same sources built with `-march=native` on a different host.

## 2. Cost against the estimate

`engine17/gate_cost.py` put the whole gate at $32$ CPU-h (heuristic); it took $15.8$.

## 3. Files

`computations/lonely-runner/gate337/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 337`, then `python3 -I gate251/summarize.py WORKDIR/p337 OUT`.
