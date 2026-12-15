# Lonely runner: the LRC(17) gate $p=439$ (18 runners), full run with the `engine17b` pipeline

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate439.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=439$ with the pipeline of `engine17b.md` (generator `engine17b.c` with `GEN=b`, then `closefam`, then `xcascq 3,3,2,2` on the bases still open after level 9). Setting, cascade and the meaning of "closes" are those of `gate311.md`; pipeline and re-check policy are as there (§1).

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only) **and the dependencies of the pipeline `engine17b.md`: Lemmas A, A9, B, C** (a draft).

## 0. Result

One detached run on 4 cores, 2026-12-13 15:04 to 2026-12-15 07:48 UTC. **No shard failed. Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $8{,}364{,}218$ |
| covers by size: 16 / 17 classes | $612$ / $8{,}363{,}606$ (none smaller) |
| level-one bases processed (with repeats) | $8{,}497{,}634$ |
| closing level: 2 / 3 / 9 / 18 | $8{,}496{,}941$ / $692$ / $0$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $2.429\cdot10^{11}$ |
| time | $590{,}668$ s summed over shards $=164.1$ CPU-h |

**Result.** Every base $b\in I(17,439,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (cap 36). None of these levels is divisible by $439$. By Remark L (`midprimes17.md` §1), $439$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$ (trace $3{:}\,64{,}498$, $9{:}\,27{,}247$, $18{:}\,0$ after 365; in `results/level_ge9_bases.jsonl.gz`). No base closes at level 9.

## 1. What differs from the earlier gates (engine17b)

As in `gate311.md` §1: the default `L9EVERY=1` was used; there is no level-9 closure of `closefam`, so the only per-base re-check was of the tight base (`recheck_per_base` $=1$); the 1% sample (`EVERY=100`, $84{,}728$ bases) was re-checked at levels 2 and 3 with no survivor. The other bases closed at level 2 or 3 rest on `closefam` alone, apart from that sample.

## 2. Checks

- **Orbit counts against a second implementation.** The $8{,}363{,}606$ seventeen-class and $612$ sixteen-class orbits equal Silver's stated counts and our canonicalisation of his rows (`silver-audit-gates.md` §5.1: $8{,}363{,}606+612$; his data is untrusted, a separate implementation that we never ran, so this is agreement of counts, not a proof). Here the count is complete for both classes.
- **Per-shard checks** (`shard_check_b.py`): all 512 pass. `times.txt` has 512 lines; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code (an inline script, not `summarize.py`): shards $0,\dots,511$ all present, every `ok` and every check true; per shard the closing histogram adds to the bases and the size counts add to the cover count; `closefam` has no give-up and its open count is $1$ in total (the tight base); the totals, histogram and size counts equal `summary.json`.
- **Not done:** no shard regenerated in a fresh work directory; no run with the old pipeline at this prime.
- **Interruptions.** Container restarts killed the shards in flight twice; they were redone from scratch on resume (no failure, the sources unchanged). For part of the time the run shared the 4 cores with the $p=271$ run, so the per-shard seconds (median $1{,}064$ s, range $549$–$1{,}965$ s) overstate the CPU time.
- **Binaries and sources:** `results/binaries.txt`.

## 3. Cost

The cost model has no estimate for $439$ in `engine17b.md`; the run took $164.1$ CPU-h, nearly all in the generator ($2.4\cdot10^{11}$ nodes for only $8.4\cdot10^6$ orbits).

## 4. Files

`computations/lonely-runner/gate439/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base, with trace), `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 439`, then `python3 -I gate251/summarize.py WORKDIR/p439 OUT`.
