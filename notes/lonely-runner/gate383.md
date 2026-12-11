# Lonely runner: the LRC(17) gate $p=383$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate383.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Coordinator-checked (2026-12-11).** Written by a research agent. The coordinator re-summed all 512 shard records with separate code (totals, closing-level histogram and orbit counts by size equal `summary.json`) and compared the orbit counts by size with Silver's page counts in `silver-audit-gates.md` §5.1: equal, including the 17-class count. Not refereed independently; the method is that of gate 359.

Scope: a full closure of the 18-runner gate $p=383$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the differences and the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate383/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only).

## 0. Result

Run on 4 cores in nine resumable ranges (shards 0–39, 40–99, 100–159, 160–219, 220–279, 280–339, 340–399, 400–459, 460–511), each well inside the 2 h background limit; no chunk was interrupted. No shard failed. **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $101{,}222{,}219$ |
| covers by size: 16 / 17 classes | $21{,}093$ / $101{,}201{,}126$ (none smaller) |
| level-one bases processed (with repeats) | $105{,}229{,}889$ |
| closing level: 2 / 3 / 18 | $105{,}168{,}335$ / $61{,}553$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $1.862\cdot10^{11}$ |
| time | $192{,}586$ s summed over shards $=53.5$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,383,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None of these levels is divisible by $383$. By Remark L (`midprimes17.md` §1), $383$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$; its trace is in `results/level_ge9_bases.jsonl.gz`. Unlike $p=347,349$, no base closes at level 9: the near-tight tuple $(1,\dots,15,17,32)$ closes at level 2 or 3 here.

## 1. Checks

- **Orbit counts against a second implementation.** The counts by size, $21{,}093$ and $101{,}201{,}126$, are those recorded for $383$ in `silver-audit-gates.md` (§5.1: "his orbits", $101{,}201{,}126+21{,}093$; untrusted data, a separate implementation that we never ran: agreement of two counts, not a proof).
- **Per-shard checks** (`shard_check.py`, as at 359, with $h=191$): all 512 pass. `times.txt` has 512 distinct lines; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code: shards $0,\dots,511$ all present, every check true in every record; per shard the size counts add to the cover count and the closing histogram adds to the bases; the totals equal `summary.json`.
- **Re-checks with `cascade_verify`:** 1% sample, $1{,}052{,}035$ bases, no level-2 survivor among the sampled bases closed at level 2; $622$ per-base re-runs of the chain $3,3,2,2$, all closing at the same level. **The other 99% of the level-2 and level-3 closures rest on `xcascq` alone.**
- **Not done at this gate:** no shard was regenerated in a fresh work directory (done at 349 and 347).
- **Binaries** (`results/binaries.txt`): `expand` and `xcascq` have the hashes of the earlier runs; `e17_3` and `cv` (built with `-march=native`) differ, since the host differs. The source of `engine17.c` is the same (SHA-256 in the file).

## 2. Files

`computations/lonely-runner/gate383/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base, with trace), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 383`, then `python3 -I gate251/summarize.py WORKDIR/p383 OUT`.
