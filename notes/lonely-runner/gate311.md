# Lonely runner: the LRC(17) gate $p=311$ (18 runners), full run with the `engine17b` pipeline

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate311.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=311$ with the new pipeline of `engine17b.md` (generator `engine17b.c` with `GEN=b`, then `closefam`, then `xcascq 3,3,2,2` on the bases still open after level 9). Setting, cascade and the meaning of "closes" are those of `gate359.md` (§1–2) and `gate383.md`; only the differences and the figures are given here. Code: `computations/lonely-runner/engine17b/run_gate_e17b.sh`; results in `computations/lonely-runner/gate311/results/`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only) **and, new at this gate, the dependencies of the pipeline `engine17b.md`: Lemmas A, A9, B, C** (§2–3 there: the level-2, 3 and 9 closure of a base is the unsatisfiability of a small constraint problem; whole cover families at level 2). That note is a draft (it was refereed and validated by a full reproduction of gate 251, but is not yet marked as reviewed on its own page), and Lemma A9 holds for $k\ge17$ only.

## 0. Result

Run with `GEN=b LO=a HI=b JOBS=4 run_gate_e17b.sh WORKDIR 311` on 4 cores in four resumable ranges (shards 0–7, 8–190, 191–350, 351–511), the work directory outside the repository; `NSH=512`, `DEPTH=5`, `EVERY=100`, default re-check policy `L9EVERY=1`, `E17ENV` and `CFENV` empty. No shard failed (`failed.txt` was never written). **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17b` shards) | 512 of 512, every per-shard check of `shard_check_b.py` passed |
| minimal-cover orbits | $818{,}720{,}778$ |
| covers by size: 15 / 16 / 17 classes | $134$ / $796{,}747$ / $817{,}923{,}897$ (none smaller) |
| level-one bases processed (with repeats) | $943{,}039{,}742$ |
| closing level: 2 / 3 / 9 / 18 | $934{,}843{,}230$ / $8{,}194{,}465$ / $2{,}046$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17b` nodes | $3.451\cdot10^{10}$ |
| time | $33{,}805$ s summed over shards $=9.4$ h (about the CPU-h) |

**Result.** Every base $b\in I(17,311,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None of these levels is divisible by $311$. By Remark L (`midprimes17.md` §1), $311$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$ (trace $3{:}\,78{,}268$, $9{:}\,44{,}104$, $18{:}\,0$ after 365 at the last step). The $2{,}046$ level-9 closures are made by `closefam` (Lemma A9), listed in `results/level_ge9_bases.jsonl.gz` together with the tight base (whose trace comes from `xcascq`'s log).

## 1. What differs from the earlier gates (engine17b)

- **Pipeline.** `engine17b.c` (sibling-start weights; each shard has the same covers as `engine17.c`) $\to$ `closefam` (exact levels 2, 3, 9 per cover family; bases closed at those levels are counted, not all materialised) $\to$ `xcascq 3,3,2,2` on the rest. The cascade programs `xcascq.c` and `cascade_verify.c` are unchanged.
- **Re-check policy.** `L9EVERY=1` (the default; `L9EVERY=0` was not used): every level-9 closure of `closefam` was re-run per base with `xcascq` and `cascade_verify` (all $2{,}046$ closures; $2{,}043$ per-base checks, a base repeated within a shard being checked once; no disagreement); the 1% sample (`EVERY=100`, $9{,}430{,}152$ bases) was re-checked as before: no level-2 survivor with `cascade_verify` one step from level one, and `xcascq` with chains "2" and "3" leaves no sampled base open. **The other 99% of the level-2 and level-3 closures rest on `closefam` alone.**
- **Dependencies.** In addition to those of `gate359.md`: Lemmas A, A9, B, C of `engine17b.md`.

## 2. Checks

- **Orbit counts.** $134+796{,}747=796{,}881$ orbits with at most 16 classes, the count recorded for $311$ in `engine17.md` §5 ($796{,}881$): equal. `silver-audit-gates.md` has no per-prime orbit counts for $311$ (its §5.1 table lists 347–389), so there is no second-implementation comparison at this gate.
- **Per-shard checks** (`shard_check_b.py`, $h=155$): all 512 pass. `times.txt` has 512 lines; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code (not `summarize.py`): shards $0,\dots,511$ all present, every `ok` and every check true; per shard the size counts add to the cover count and the closing histogram adds to the bases; the totals, histogram and size counts equal `summary.json`.
- **Not done:** no shard regenerated in a fresh work directory; no run with the old pipeline for comparison at this prime (the old pipeline was compared with the new one at $p=251$, `engine17b.md` §5a).
- **Binaries and sources:** `results/binaries.txt`. `xcascq` and `cv` have the hashes of earlier runs.

## 3. Cost against the estimate

Estimated $\approx17$ CPU-h (`engine17b.md` §7: level one 14 + cascade 2.7); it took $9.4$ CPU-h (about 75 s per shard, 4 jobs).

## 4. Files

`computations/lonely-runner/gate311/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz`, `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 311`, then `python3 -I gate251/summarize.py WORKDIR/p311 OUT` (its `level_ge9_bases.jsonl` lists only the bases `xcascq` closed at level $\ge9$; the level-9 closures of `closefam` are in each shard's `l9_i.txt.gz`).
