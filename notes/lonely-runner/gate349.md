# Lonely runner: the LRC(17) gate $p=349$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate349.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Coordinator-checked (2026-12-11).** Written by a research agent. The coordinator re-summed all 512 shard records with separate code (totals, closing-level histogram and orbit counts by size equal `summary.json`) and compared the orbit counts by size with Silver's page counts in `silver-audit-gates.md` §5.1: equal, including the 17-class count. Not refereed independently; the method is that of gate 359.

Scope: a full closure of the 18-runner gate $p=349$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the differences and the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate349/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only).

## 0. Result

Run 2026-12-10 14:18 to 18:33 UTC on 4 cores, in three resumable pieces (shards 0–199, 200–399, 400–511). No shard failed. **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $76{,}588{,}190$ |
| covers by size: 16 / 17 classes | $17{,}479$ / $76{,}570{,}711$ (none smaller) |
| level-one bases processed (with repeats) | $79{,}612{,}057$ |
| closing level: 2 / 3 / 9 / 18 | $79{,}569{,}842$ / $42{,}213$ / $1$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $6.716\cdot10^{10}$ |
| time | $60{,}122$ s summed over shards $=16.7$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,349,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None of these levels is divisible by $349$. By Remark L (`midprimes17.md` §1), $349$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$. The single base closing at level 9 is the near-tight tuple $(1,\dots,15,17,32)$ (trace $3{:}\,63{,}226$ survivors, empty at 9). Both are in `results/level_ge9_bases.jsonl.gz` with their traces.

## 1. Checks

- **Orbit counts against a second implementation.** The counts by size, $17{,}479$ and $76{,}570{,}711$, are those recorded for $349$ in `silver-audit-gates.md` (§5.1: "his orbits", $76{,}570{,}711+17{,}479$; untrusted data, a separate implementation that we never ran: agreement of two counts, not a proof).
- **Per-shard checks** (`shard_check.py`, as at 359, with $h=174$): all 512 pass. `times.txt` has 512 distinct lines; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code: shards $0,\dots,511$ all present, every check true in every record; per shard the size counts add to the cover count and the closing histogram adds to the bases; the totals equal `summary.json`.
- **Re-checks with `cascade_verify`:** 1% sample, $795{,}870$ bases, no level-2 survivor among the sampled bases closed at level 2; $416$ per-base re-runs of the chain $3,3,2,2$, all closing at the same level. **The other 99% of the level-2 and level-3 closures rest on `xcascq` alone.**
- **Shard 233 regenerated** in a new work directory with fresh builds (same host): the record is identical in every field except wall time. This checks reproducibility, not independence of the build.
- **Binaries** (`results/binaries.txt`): `expand` and `xcascq` have the hashes of the 359/353/317 runs; `e17_3` and `cv` (built with `-march=native`) have different hashes, since this run was on a different host. The source of `engine17.c` is the same (SHA-256 in the file).

## 2. Cost against the estimate

The heuristic estimate was about $34$ CPU-h; it took $16.7$.

## 3. Files

`computations/lonely-runner/gate349/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base and the level-9 base, with traces), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 349`, then `python3 -I gate251/summarize.py WORKDIR/p349 OUT`.
