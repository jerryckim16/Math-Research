# Lonely runner: the LRC(17) gate $p=421$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate421.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Coordinator run (2026-12-12).** Run and written up by the coordinator. Totals re-summed with separate code; the orbit counts by size, including the 17-class count, equal Silver's page counts. Not refereed independently; the method is that of gate 359.

Scope: a full closure of the 18-runner gate $p=421$ with the level-one generator `engine17.c`. Method, pipeline, checks and dependencies are exactly those of `gate359.md` (§1–2 there); only the figures are given here. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate421/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only).

## 0. Result

Run 2026-12-11 to 2026-12-12 on 4 cores, in many resumable ranges of at most 2 h. **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $4{,}342{,}249$ |
| covers by size: 16 / 17 classes | $364$ / $4{,}341{,}885$ (none smaller) |
| level-one bases processed (with repeats) | $4{,}418{,}325$ |
| closing level: 2 / 3 / 18 | $4{,}417{,}769$ / $555$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $2.437\cdot10^{11}$ |
| time | $301{,}692$ s summed over shards $=83.8$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,421,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None of these levels is divisible by $421$. By Remark L (`midprimes17.md` §1), $421$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The only base closing above level 3 is the tight orbit $(1,2,\dots,17)$, at level 18.

## 1. Checks

- **Orbit counts against a second implementation.** The counts by size, $364$ and $4{,}341{,}885$, equal those on Silver's page for $421$ (`silver-audit-gates.md` §5.1; untrusted data, a separate implementation that we never ran: agreement of two counts, not a proof).
- **Per-shard checks** (`shard_check.py`): all 512 pass.
- **Re-sum of the totals** from `shards.jsonl` with separate code: all 512 shards present, all records `ok` with every check true; per shard the size counts add to the cover count; the closing-level histogram adds to the bases; totals, histogram and size counts equal `summary.json`.
- **Re-checks with `cascade_verify`:** 1% sample, $43{,}917$ bases, no level-2 survivor among the sampled bases closed at level 2; 6 per-base re-runs of the chain $3,3,2,2$, all agreeing. **The other 99% of the level-2 and level-3 closures rest on `xcascq` alone.**
- **Binaries:** one set for the whole run (`results/binaries.txt`).

## 2. Run record

- Background commands are limited to 2 h; the run was resumed from `times.txt` in ranges of at most 40 shards. A shard counts as finished only if every stage and check passed (`run_gate_e17.sh`). `failed.txt` was never written.
- The container restarted several times during the run (once killing a detached run before any shard of it finished); unfinished shards were run again from the start.

## 3. Cost against the estimate

No per-gate estimate was recorded for 421 (the published list stops at 409: 55 CPU-h); it took $83.8$, the most expensive gate so far. The level-one generator dominates at this size.

## 4. Files

`computations/lonely-runner/gate421/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base with its trace), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 421`, then `python3 -I gate251/summarize.py WORKDIR/p421 OUT`.
