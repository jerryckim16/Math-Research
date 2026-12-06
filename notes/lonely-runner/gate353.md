# Lonely runner: the LRC(17) gate $p=353$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate353.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Coordinator-checked (2026-12-06).** Written by a research agent. Shard records re-summed and one shard regenerated identically; see the last section. Not refereed independently; the method is that of gate 359.

Scope: a full closure of the 18-runner gate $p=353$, the second run with the level-one generator `engine17.c` after $p=359$. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the differences and the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate353/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only).

## 0. Result

Run 2026-12-06 05:38 to 09:40 UTC on 4 cores, in three resumable pieces (one stop at the 2 h background limit). **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $19{,}540{,}540$ |
| covers by size: 16 / 17 classes | $3{,}422$ / $19{,}537{,}118$ (none smaller) |
| level-one bases processed (with repeats) | $20{,}139{,}390$ |
| closing level: 2 / 3 / 18 | $20{,}130{,}886$ / $8{,}503$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $4.808\cdot10^{10}$ |
| time | $57{,}400$ s summed over shards $=15.9$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,353,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None of these levels is divisible by $353$. By Remark L (`midprimes17.md` §1), $353$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The only base closing above level 3 is the tight orbit $(1,2,\dots,17)$, at level 18.

## 1. Checks

- **Orbit counts against a second implementation.** The counts by size, $3{,}422$ and $19{,}537{,}118$, are those on Silver's certificate page for $353$ (`silver-audit-gates.md`; untrusted data, a separate implementation that we never ran: agreement of two counts, not a proof).
- **Per-shard checks** (`shard_check.py`, as at 359, with $h=176$): all 512 pass. `times.txt` has 512 lines, no duplicates; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code: all records `ok` with every check true; per shard the size counts add to the cover count and the bases equal the binomial identity; the totals equal `summary.json`.
- **Re-checks with `cascade_verify`:** 1% sample, $201{,}146$ bases, no level-2 survivor among the sampled bases closed at level 2; 77 per-base re-runs of the chain $3,3,2,2$, all closing at the same level. **The other 99% of the level-2 and level-3 closures rest on `xcascq` alone.**
- **Shard 233 regenerated** in a new work directory with fresh builds (same host, same binary hashes): the record is identical in every field except wall time. This checks reproducibility, not independence of the build.
- **Binaries** are those of the 359 run (same hashes, `results/binaries.txt`).

## 2. Cost against the estimate

`engine17/gate_cost.py` put the whole gate at $24$ CPU-h (heuristic); it took $15.9$.

## 3. Files

`computations/lonely-runner/gate353/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base with its trace), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 353`, then `python3 -I gate251/summarize.py WORKDIR/p353 OUT`.

## Coordinator check (2026-12-06)

All 512 records in `shards.jsonl` were re-summed with separate code: every shard is present with `ok` and every check true, and the totals, closing-level histogram and orbit counts by size equal `summary.json`. Shard 207 was regenerated from scratch with `run_gate_e17.sh` (same engine source); its nodes, covers, bases, 1% sample and closing levels are identical to the committed record. This is a consistency check, not an independent implementation.
