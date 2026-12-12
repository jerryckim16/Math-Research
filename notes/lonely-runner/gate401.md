# Lonely runner: the LRC(17) gate $p=401$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate401.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=401$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the differences and the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate401/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only).

## 0. Result

Run on 4 cores in resumable ranges. Two ranges did not finish: one hit the background time limit and was stopped by the harness (after 48 shards), and a later one was lost to a container restart. Both were resumed from `times.txt`; the interrupted shards were rerun from scratch by the resume rule, and no `failed.txt` line was ever written. No shard failed. **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $39{,}610{,}840$ |
| covers by size: 16 / 17 classes | $5{,}811$ / $39{,}605{,}029$ (none smaller) |
| level-one bases processed (with repeats) | $40{,}767{,}229$ |
| closing level: 2 / 3 / 9 / 18 | $40{,}752{,}244$ / $14{,}983$ / $1$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $2.301\cdot10^{11}$ |
| time | $253{,}381$ s summed over shards $=70.4$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,401,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None of these levels is divisible by $401$. By Remark L (`midprimes17.md` §1), $401$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$. The single base closing at level 9 is the near-tight tuple $(1,\dots,15,17,32)$ (trace $3{:}\,50{,}602$ survivors, empty at 9). Both are in `results/level_ge9_bases.jsonl.gz` with their traces.

## 1. Checks

- **Orbit counts against a second implementation.** The counts by size, $5{,}811$ and $39{,}605{,}029$, are those recorded for $401$ in `silver-audit-gates.md` (§5.1: "his orbits", $39{,}605{,}029+5{,}811$; untrusted data, a separate implementation that we never ran: agreement of two counts, not a proof).
- **Per-shard checks** (`shard_check.py`, as at 359, with $h=200$): all 512 pass. `times.txt` has 512 distinct lines; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code: shards $0,\dots,511$ all present, every check true in every record; per shard the size counts add to the cover count and the closing histogram adds to the bases; the totals equal `summary.json`.
- **Re-checks with `cascade_verify`:** 1% sample, $407{,}411$ bases, no level-2 survivor among the sampled bases closed at level 2; $131$ per-base re-runs of the chain $3,3,2,2$, all closing at the same level. **The other 99% of the level-2 and level-3 closures rest on `xcascq` alone.**
- **Not done at this gate:** no shard was regenerated in a fresh work directory (done at 349 and 347).
- **Binaries** (`results/binaries.txt`): the source of `engine17.c` is the same as at 349/347/383 (SHA-256 in the file); `e17_4` is a separate build because $401$ needs four words.

## 2. Files

`computations/lonely-runner/gate401/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base and the level-9 base, with traces), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 401`, then `python3 -I gate251/summarize.py WORKDIR/p401 OUT`.
