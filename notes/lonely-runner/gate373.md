# Lonely runner: the LRC(17) gate $p=373$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate373.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=373$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the differences and the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate373/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only).

## 0. Result

Run 2026-12-10 14:18 to 18:50 UTC on 4 cores, in three resumable ranges (shards 0–199, 200–399, 400–511). **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $21{,}265{,}544$ |
| covers by size: 16 / 17 classes | $3{,}130$ / $21{,}262{,}414$ (none smaller) |
| level-one bases processed (with repeats) | $21{,}844{,}594$ |
| closing level: 2 / 3 / 18 | $21{,}839{,}711$ / $4{,}882$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $7.529\cdot10^{10}$ |
| time | $64{,}417$ s summed over shards $=17.9$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,373,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None of these levels is divisible by $373$. By Remark L (`midprimes17.md` §1), $373$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The only base closing above level 3 is the tight orbit $(1,2,\dots,17)$, at level 18 (trace $3\to9\to18$ with $87{,}022$, $37{,}777$, $365$ retained classes; the file `level_ge9_bases.jsonl.gz` has the record of this one base).

## 1. Checks

- **Orbit counts against a second implementation.** The counts by size, $3{,}130$ and $21{,}262{,}414$, are those recorded for Silver's page for $373$ in `silver-audit-gates.md` (§5.1: $21{,}262{,}414+3{,}130$; untrusted data, a separate implementation that we never ran: agreement of two counts, not a proof).
- **Per-shard checks** (`shard_check.py`, as at 359, with $h=186$): all 512 pass. `times.txt` has 512 lines, no duplicates; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code (not `summarize.py`): all 512 records present and `ok` with every check true; per shard the size counts add to the cover count and the bases equal both $\sum_C\binom{h+16-\lvert C\rvert}{17-\lvert C\rvert}$ and the sum of the closing histogram; the totals above come out the same and match `summary.json`.
- **Re-checks with `cascade_verify`:** 1% sample, $218{,}197$ bases, no level-2 survivor among the sampled bases closed at level 2; 54 per-base re-runs of the chain $3,3,2,2$, all closing at the same level. **The other 99% of the level-2 and level-3 closures rest on `xcascq` alone.**
- **Shard 233 regenerated** in a new work directory with fresh builds (same host): the record is identical in every field except wall time ($115$ s against $113$ s). This checks reproducibility, not independence of the build.
- **Binaries.** The engine source is that of the earlier runs (`2d7f6a82…a7f595`). `expand` and `xcascq` have the hashes of the 359 run; the `-march=native` builds of `engine17` and `cascade_verify` have different hashes from those of the earlier runs (a different host), see `results/binaries.txt`. We did not compare outputs with the earlier hosts' builds.
- **Restarts.** The agent session was suspended by a usage limit while the last range ran; the background job itself finished, and every shard is listed in `times.txt` only after all its checks passed. The container was later restarted; the work directory (outside the repository) survived.

## 2. Cost against the estimate

`engine17/gate_cost.py` put the whole gate at $40$ CPU-h (heuristic); it took $17.9$.

## 3. Files

`computations/lonely-runner/gate373/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base with its trace), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 373`, then `python3 -I gate251/summarize.py WORKDIR/p373 OUT`.
