# Lonely runner: the LRC(17) gate $p=409$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate409.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=409$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the differences and the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate409/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only).

## 0. Result

Run 2026-12-11 15:24 to 2026-12-12 01:15 UTC on 4 cores, in three resumable ranges (shards 0–199, 200–399, 400–511). **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $3{,}100{,}579$ |
| covers by size: 16 / 17 classes | $301$ / $3{,}100{,}278$ (none smaller) |
| level-one bases processed (with repeats) | $3{,}161{,}682$ |
| closing level: 2 / 3 / 18 | $3{,}161{,}377$ / $304$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $1.314\cdot10^{11}$ |
| time | $141{,}248$ s summed over shards $=39.2$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,409,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None of these levels is divisible by $409$. By Remark L (`midprimes17.md` §1), $409$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The only base closing above level 3 is the tight orbit $(1,2,\dots,17)$, at level 18 (trace $3\to9\to18$ with $82{,}558$, $37{,}714$, $365$ retained classes; recorded in `level_ge9_bases.jsonl.gz`).

## 1. Checks

- **Orbit counts against a second implementation.** The counts by size, $301$ and $3{,}100{,}278$, are those recorded for Silver's page for $409$ in `silver-audit-gates.md` (§5.1: $3{,}100{,}278+301$; there our own canonicalisation of his rows gave the same counts; his data are untrusted and his engine is a separate implementation that we never ran: agreement of counts, not a proof).
- **Per-shard checks** (`shard_check.py`, as at 359, with $h=204$): all 512 pass. `times.txt` has 512 lines, no duplicates; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code (not `summarize.py`): all 512 records present and `ok` with every check true; per shard the size counts add to the cover count and the bases equal both $\sum_C\binom{h+16-\lvert C\rvert}{17-\lvert C\rvert}$ and the sum of the closing histogram; the totals above come out the same and match `summary.json`.
- **Re-checks with `cascade_verify`:** 1% sample, $31{,}364$ bases, no level-2 survivor among the sampled bases closed at level 2; only 3 per-base re-runs of the chain $3,3,2,2$ (there are few bases still open after level 2 at this prime), all closing at the same level. **The other 99% of the level-2 and level-3 closures rest on `xcascq` alone.**
- **Shard 233 regenerated** in a new work directory with fresh builds (same host): the record is identical in every field except wall time ($285$ s against $261$ s). This checks reproducibility, not independence of the build.
- **Width.** At $p=409$ the residue sets take 4 machine words (`-DWFIX=4`, as in the $(14,389)$ comparison of `engine17.md` §5); the earlier gates 353–373 used 3.
- **Binaries.** Same engine source as the earlier runs (`2d7f6a82…a7f595`); see `results/binaries.txt`.
- **Restarts.** No restart or failure during this run (the container had been restarted just before it started); ranges were started by hand and each finished before the next.

## 2. Not done: the full $k=17$ old-vs-new comparison at a prime $\ge383$

`engine17.md` §5 lists a full $k=17$ comparison of `engine17.c` with `covergen.c` at a prime $\ge383$ as missing. We did **not** run it: its own estimate is about $1{,}000$ CPU-h or more for the old generator at such a prime, far beyond the cost of this gate ($39$ CPU-h), so it is not cheap. Evidence for the generator at this prime is the agreement of the orbit counts by size with Silver's page (above), as at the other gates.

## 3. Cost against the estimate

`engine17/gate_cost.py` put the whole gate at $55$ CPU-h (heuristic); it took $39.2$.

## 4. Files

`computations/lonely-runner/gate409/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base with its trace), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 409`, then `python3 -I gate251/summarize.py WORKDIR/p409 OUT`.
