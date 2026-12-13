# Lonely runner: the LRC(17) gate $p=331$ (18 runners), full run with `engine17b`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate331.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=331$ with the new pipeline `computations/lonely-runner/engine17b/run_gate_e17b.sh` (`GEN=b`, default re-check policy `L9EVERY=1`). Pipeline: `engine17b` generator (one minimal cover per unit orbit, depth-5 shards) $\to$ `closefam` (exact levels 2, 3, 9 per cover family) $\to$ `xcascq` ($3,3,2,2$) on the bases still open. Method, checks and per-shard conditions are those of `gate383.md` and `gate359.md`; this page gives the differences and the figures. Results in `computations/lonely-runner/gate331/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`) and, new here, the dependencies of `engine17b.md`: **Lemmas A, A9, B, C of `engine17b.md`** (the correctness of `closefam` as a replacement for the `expand | xcascq` levels 2, 3 and 9) and the warm start / weights of `engine17b.c` (§4 there). `engine17b.md` was refereed (2026-12-10) and validated by a full reproduction of gate 251; it is still marked draft.

## 0. Result

Run 2026-12-13 and 14 on 4 cores in resumable ranges of at most 48 shards (about 45 minutes each). **No shard failed. Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $759{,}240{,}817$ |
| covers by size: 15 / 16 / 17 classes | $81$ / $538{,}717$ / $758{,}702{,}019$ (none smaller) |
| level-one bases processed (with repeats) | $848{,}699{,}619$ |
| closing level: 2 / 3 / 9 / 18 | $843{,}606{,}593$ / $5{,}092{,}206$ / $819$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $4.944\cdot10^{10}$ |
| time | $56{,}836$ s summed over shards $=15.8$ h (the shards took 85 to 158 s each) |

**Result.** Every base $b\in I(17,331,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None of these levels is divisible by $331$. By Remark L (`midprimes17.md` §1), $331$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$ (trace in `results/level_ge9_bases.jsonl.gz`). The $819$ bases closing at level 9 (815 distinct within their shards; 70 shards) are closefam's own level-9 closures; they are listed in `results/level9_closefam_bases.txt` (the `xcascq` log does not contain them).

## 1. Checks

- **Orbit counts against a second implementation, for the 15 and 16 classes.** $81$ and $538{,}717$ equal Silver's census lists at 331 (`silver-audit-gates.md`: eighty-one 15-class orbits, 94,140 sixteen-class rows; untrusted data, a separate implementation that we never ran: agreement of counts, not a proof). **The $758{,}702{,}019$ seventeen-class orbits have no independent reference**: 331 is a census prime and Silver gave only a one-shard sample of the 17-class rows.
- **Per-shard checks** (`shard_check_b.py`): all 512 pass. `failed.txt` was never written; `times.txt` has 512 lines.
- **Re-sum of the totals** from `shards.jsonl` with separate code (an inline script, not `summarize.py`): shards $0,\dots,511$ present, every record `ok` with all checks true; per shard the closing histogram adds to the bases, the size counts add to the cover count, `closefam` has no give-up and its open count equals the bases passed to `xcascq`; the totals (bases, covers, nodes, seconds, sample size, re-check count, histogram, sizes) equal `summary.json`.
- **Re-checks (policy `L9EVERY=1`).** 1% sample: $8{,}486{,}757$ bases, with no survivor in the level-2 and level-3 batch re-checks; every level-9 and level-18 closure was re-run per base with `cascade_verify` and `xcascq` (816 per-base re-runs = 815 distinct level-9 bases + the tight base, all agreeing with `closefam`; the re-check runs over the distinct bases of each shard, and shards 12, 290 and 397 have 1, 2 and 1 repeated level-9 bases, so all 819 closures are covered). **The other 99% of the level-2 and level-3 closures rest on `closefam` alone** (Lemmas A, B, C of `engine17b.md`), not on `xcascq`.
- **Not done at this gate:** no shard was regenerated in a fresh work directory; no comparison with the old pipeline (`expand | xcascq`) at this prime.
- **Interruptions.** The background job that chained the ranges was stopped once by the 2-hour background limit; when restarted, it skipped the finished shards and redid the unfinished ones from scratch, so the 512 records come from complete runs. The source hashes were the same throughout (`source_sha256.txt`).
- **Binaries** (`results/binaries.txt`): sources `engine17b.c` and `closefam.c` with their SHA-256; `xcascq` and `cv` have the hashes of the 383 run.

## 2. Files

`computations/lonely-runner/gate331/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base, with trace), `level9_closefam_bases.txt`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 331`, then `python3 -I gate251/summarize.py WORKDIR/p331 OUT`.
