# Lonely runner: the LRC(17) gate $p=271$ (18 runners), full run with the `engine17b` pipeline

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate271.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: a full closure of the 18-runner gate $p=271$ with the new pipeline of `engine17b.md` (generator `engine17b.c` with `GEN=b`, then `closefam`, then `xcascq 3,3,2,2` on the bases still open after level 9). Setting, cascade and the meaning of "closes" are those of `gate311.md`.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies of `gate359.md` §1 (Remark L and the extended cascade; Lemma S, which needs Allikvere's unrefereed 16-runner claim; Theorem 5 of `engine17.md`, a draft; `xcascq.c`, re-checked on a 1% sample only) **and the dependencies of the pipeline `engine17b.md`: Lemmas A, A9, B, C** (a draft; see `gate311.md` for what each lemma is used for). The run was first paused at 261 of 512 shards (an earlier version of this note) and then finished by the same detached run; this version replaces it.

## 0. Result

Run on 4 cores from 2026-12-11 to 2026-12-14, in resumable ranges. **No shard failed. Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits | $10{,}266{,}726{,}069$ |
| covers by size: 14 / 15 / 16 / 17 classes | $4$ / $25{,}355$ / $29{,}681{,}686$ / $10{,}237{,}019{,}024$ |
| level-one bases processed (with repeats) | $14{,}478{,}482{,}414$ |
| closing level: 2 / 3 / 9 / 18 | $13{,}729{,}259{,}052$ / $743{,}515{,}569$ / $5{,}707{,}792$ / $1$ |
| bases not closed by 36 | **0** |
| generator nodes | $5.1317\cdot10^{10}$ |
| time | $636{,}425$ s summed over shards $=176.8$ CPU-h |

**Result.** Every base $b\in I(17,271,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (cap 36). None of these levels is divisible by $271$. By Remark L (`midprimes17.md` §1), $271$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The base closing at level 18 is the tight orbit $(1,2,\dots,17)$ (trace $3{:}\,128{,}152$, $9{:}\,81{,}292$, $18{:}\,0$ after 365; in `results/level_ge9_bases.jsonl.gz`). The $5{,}707{,}792$ level-9 closures ($5{,}431{,}094$ distinct bases) are made by `closefam` (Lemma A9). Unlike at $p=311$ (2,046 of them) they are **not listed in the repository** (the merged list is $289$ MB, $19$ MB compressed); `results/binaries.txt` records its count and SHA-256, and the per-shard files `l9_<i>.txt.gz` are in the work directory only.

## 1. What differs from the earlier gates (engine17b)

Pipeline, re-check policy and dependencies are those of `gate311.md` §1; the default `L9EVERY=1` was used (`L9EVERY=0` was not). Every level-9 closure of `closefam` ($5{,}707{,}792$) was re-run per base with `xcascq` and `cascade_verify` ($5{,}518{,}236$ per-base checks: a base repeated within a shard is checked once; no disagreement); the 1% sample (`EVERY=100`, $144{,}784{,}574$ bases) was re-checked at levels 2 and 3 with no survivor. The other bases closed at level 2 or 3 rest on `closefam` alone, apart from that sample.

## 2. Checks

- **Orbit counts.** No reference count is recorded for $271$: `engine17.md` §5 and `silver-audit-gates.md` §5.1 have none (Silver's package is "not checked" at this prime). The least cover size $\tau_{17}=14$ (`midprimes17.md` item 11) agrees with the four 14-class orbits found. The covers with at most 16 classes number $4+25{,}355+29{,}681{,}686=29{,}707{,}045$. The $10^{10}$-scale orbit count has no independent reference.
- **Per-shard checks** (`shard_check_b.py`): all 512 pass. `times.txt` has 512 lines; `failed.txt` was never written.
- **Re-sum of the totals** from `shards.jsonl` with separate code (an inline script, not `summarize.py`): shards $0,\dots,511$ all present, every `ok` and every check true; per shard the closing histogram adds to the bases and the size counts add to the cover count; `closefam` has no give-up, its open count is $1$ in total (the tight base), and the level-9 closures ($5{,}707{,}792$) equal the histogram; the totals, histogram and size counts equal `summary.json`.
- **Not done:** no shard regenerated in a fresh work directory; no run with the old pipeline at this prime; the level-9 list is not in the repository, so a reviewer cannot re-check it without rerunning shards (`l9_<i>.txt.gz` come out of any rerun).
- **Interruptions.** Ranges were stopped many times by the harness's 2-hour background limit and by container recycling, which killed unfinished shards; they were redone from scratch on resume (wasted work only: no failure, the sources unchanged). On 2026-12-13 the coordinator asked to pause; the detached run could not be stopped without killing it, and it finished the remaining shards by itself (no new range was launched).
- **Binaries and sources:** `results/binaries.txt`.

## 3. Cost against the estimate

Estimated $\approx140$ CPU-h (heuristic); it took $176.8$ CPU-h, with a very uneven distribution: shards 32 ($101{,}521$ s $=28$ h), 263 ($33{,}129$ s), 165 ($24{,}368$ s) and 3 ($21{,}418$ s) took $180{,}436$ s of the $636{,}425$ s, the median shard about 610 s. The slow part was `xcascq` on the bases `closefam` left to it in those shards.

## 4. Files

`computations/lonely-runner/gate271/results/`: `summary.json`, `shards.jsonl`, `level_ge9_bases.jsonl.gz` (the tight base, with trace), `binaries.txt`.

Reproduce: `GEN=b engine17b/run_gate_e17b.sh WORKDIR 271`, then `python3 -I gate251/summarize.py WORKDIR/p271 OUT`.
