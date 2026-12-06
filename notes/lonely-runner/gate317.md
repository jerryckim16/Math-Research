# Lonely runner: the LRC(17) gate $p=317$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate317.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Coordinator-checked (2026-12-06).** Written by a research agent. Shard records re-summed and one shard regenerated identically; see the last section. Not refereed independently; the method is that of gate 359.

Scope: a full closure of the 18-runner gate $p=317$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the differences and the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate317/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample and on every base closing above level 3).

## 0. Result

Run 2026-12-06 09:40 to 13:39 UTC on 4 cores, in three resumable pieces. **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $149{,}614{,}566$ |
| covers by size: 15 / 16 / 17 classes | $46$ / $117{,}868$ / $149{,}496{,}652$ (none smaller) |
| level-one bases processed (with repeats) | $168{,}697{,}602$ |
| closing level: 2 / 3 / 9 / 18 | $167{,}027{,}616$ / $1{,}669{,}102$ / $883$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $2.584\cdot10^{10}$ |
| time | $55{,}748$ s summed over shards $=15.5$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,317,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None of these levels is divisible by $317$. By Remark L (`midprimes17.md` §1), $317$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$. Unlike at $353$ and $359$, 883 bases close at level 9, as at $251$–$277$; they are listed with their traces in `results/level_ge9_bases.jsonl.gz`.

## 1. Checks

- **Reference for the orbit counts: partial.** The $117{,}914$ covers with at most 16 classes are the list whose SHA-256 was matched against Silver's page in `engine17.md` §5 (untrusted data; a second reference only). **The count of 17-class orbits, $149{,}496{,}652$, has no independent reference:** our audit of Silver's page for $317$ recorded only his row total ($195{,}146{,}039$ rows, with repeats; not comparable with our $168{,}697{,}602$ bases without his repeat convention). It rests on Theorem 5 and on the validation of the code elsewhere.
- **Per-shard checks** (`shard_check.py`, as at 359, with $h=158$): all 512 pass. `times.txt` has 512 lines, no duplicates; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code: all records `ok` with every check true; per shard the size counts add to the cover count and the bases equal the binomial identity; the totals equal `summary.json`. The level-$\ge9$ file has 884 lines: 883 at level 9, one at level 18.
- **Re-checks with `cascade_verify`:** 1% sample, $1{,}686{,}720$ bases, no level-2 survivor among the sampled bases closed at level 2; $17{,}803$ per-base re-runs of the chain $3,3,2,2$ (the sampled bases still open after $\times2$ and every base closing at level 9 or above), all closing at the same level. **The remaining level-2 and level-3 closures (99% of the bases) rest on `xcascq` alone.**
- **Shard 233 regenerated** in a new work directory with fresh builds (same host, same binary hashes): the record is identical in every field except wall time. This checks reproducibility, not independence of the build.

## 2. Cost against the estimate

`engine17/gate_cost.py` put the whole gate at $27$ CPU-h (heuristic); it took $15.5$.

## 3. Files

`computations/lonely-runner/gate317/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 317`, then `python3 -I gate251/summarize.py WORKDIR/p317 OUT`.

## Coordinator check (2026-12-06)

All 512 records in `shards.jsonl` were re-summed with separate code: every shard is present with `ok` and every check true, and the totals, closing-level histogram and orbit counts by size equal `summary.json`. Shard 388 was regenerated from scratch with `run_gate_e17.sh` (same engine source); its nodes, covers, bases, 1% sample and closing levels are identical to the committed record. This is a consistency check, not an independent implementation.
