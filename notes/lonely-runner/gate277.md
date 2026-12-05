# Lonely runner: the LRC(17) gate $p=277$ (18 runners), full run

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate277.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

Scope: the third full closure of an 18-runner gate, after $p=251$ (`gate251.md`) and $p=269$ (`gate269.md`). Every level-one base of $I(17,277,1)$ is enumerated, and the extended cascade is run on each one. The pipeline, the checks and the code are those of `gate251.md` §2, unchanged; only the prime differs. Code: `computations/lonely-runner/gate251/` (run with `P=277`); results in `computations/lonely-runner/gate277/results/`. Definitions follow `midprimes17.md` §1–2.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies listed in §1.

## 0. Result

Run 2026-11-30 22:23 to 2026-12-05 01:05 UTC (98 h wall on 4 cores, including four container restarts, §2). **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-6 `covergen` shards) | 1024 of 1024, every per-shard check passed |
| minimal-cover orbits (orderly representatives) | $3{,}001{,}370{,}271$ |
| covers by size: 15 / 16 / 17 classes | $3{,}157$ / $6{,}260{,}799$ / $2{,}995{,}106{,}315$ (none smaller observed) |
| level-one bases processed (with repeats) | $3{,}889{,}375{,}364$ |
| closing level: 2 / 3 / 9 / 18 / 36 | $3{,}778{,}909{,}611$ / $110{,}267{,}797$ / $197{,}955$ / $1$ / $0$ |
| bases not closed by 36 | **0** |
| `covergen` nodes | $6.502\cdot10^{11}$ |
| time | $1{,}147{,}913$ s summed over shards $=318.9$ h (each shard's wall time, measured with 4 shards running at once on 4 cores, so about the CPU-h) |

**Result.** Every base $b\in I(17,277,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (the cap was 36; no base needed it). None of these levels is divisible by $277$. By Remark L (`midprimes17.md` §1), $277$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

This gate is about $6.7$ times the size of $p=269$ ($3.0\cdot10^9$ against $3.6\cdot10^8$ orbits).

## 1. What the claim rests on

The same dependencies as `gate251.md` §1:

1. **Remark L and the extended cascade** (`midprimes17.md` §1–2).
2. **Lemma S** (`small-primes.md` §2). It needs LRC($m$) for $m\le15$, which is Allikvere's unrefereed 16-runner claim (Zenodo 10.5281/zenodo.23304361).
3. **Level-one completeness:** `covergen.c`'s search completeness (tested in `test_lonely.py`), Toner's Lemma B.1 (orderly-root rule; checked on data at $k=17$ for $p\le101$ and partly at $251$, see `gate251.md` §1.3), and the expansion argument. **There is no full independent orbit count at $p=277$**, and the ladder comparison of `gate269.md` §3 was not repeated here.
4. **The cascade code `xcascq.c`**, with the independent re-check by `k17struct/cascade_verify.c`:
   - a 1% sample of all bases, $38{,}893{,}238$ bases: the batch check finds no level-2 survivor among the sampled bases closed at level 2;
   - the per-base chain $3,3,2,2$ on the sampled bases still open after $\times2$ and on all $197{,}956$ bases closing at level $\ge9$: $1{,}296{,}773$ re-runs, all closing at the same level as `xcascq`.
   - **The remaining level-2 and level-3 closures (99% of the bases) rest on `xcascq` alone.**

## 2. Run and checks

- **Per-shard checks** (`shard_check.py`, as in `gate251.md` §2): covers read equal `covergen`'s count; bases $=\sum_C\binom{h+16-|C|}{17-|C|}$ with $h=138$; each stage's input equals the previous stage's output; nothing open, capped or with a level-one witness; the histogram adds up; the re-checks pass. All 1024 shards pass.
- **Re-sum of the totals** from `shards.jsonl` with separate code (a new script, not `summarize.py`): all 1024 records present and `ok` with every check true; per shard the cover-size counts add to the cover count and the bases equal both the binomial identity with $h=138$ and the sum of the histogram; the totals above come out the same, and match `summary.json`. The level-$\ge9$ file holds $197{,}956$ bases: $197{,}955$ at level 9 and one at level 18, the tight orbit $(1,2,\dots,17)$, as at $p=251$ and $269$.
- **Reproducibility.** Shard 233 (the lightest shard) was regenerated from scratch in a new work directory, with fresh builds. See §2.1.
- **Background-task limits and restarts.** Ranges of 11–12 shards were run as background tasks. A shard is marked finished (`times.txt`) only after all its checks pass, so interrupted shards were simply re-run from scratch. Four container restarts (during the ranges 16–27, 179–189, 452–462 and 749–759) and a few time-limit stops (shards 0, 6, 7 of the pilot; 42 twice; 124; 376) each lost only the shards in flight. Shards 42, 88 and 376 are the heaviest (about 7000 s each, about 6 times the mean of 1121 s). `times.txt` has 1024 lines and no duplicates; `failed.txt` was never written.
- **Binaries.** `expand` and `xcascq` have the same hashes as at $p=269$. Hashes of the production `covergen` build (WFIX=3) and `cascade_verify` are also identical to $p=269$ (`results/binaries.txt`). The pipeline code did not change during the run.

### 2.1 Shard 233 regenerated

Regenerated 2026-12-05 in a new work directory, with fresh builds, after the production run. Every field of the shard record except the wall time (275 s against 250 s) is identical: nodes, covers by size, bases, histogram, stage-2 count, the re-check counts and all checks. The level-$\ge9$-and-open verification output (`vb_233.json`) and the `cascade_verify` batch count are byte-identical, and the level-$\ge9$ log differs only in its timing field.

**Caveat on the builds.** The regeneration ran on a different host after a container restart. `expand` and `xcascq` (built with `-O2`) have the same hashes as in production. `covergen` and `cascade_verify` are built with `-march=native`, and their hashes differ from the production binaries (`cg3` `c16b3d2c…` against `1daa574f…`; `cv` `1d94f2af…` against `4e8a9e84…`), so the regeneration is agreement of output between two compiles of the same source, not of identical binaries.

### 2.2 Coordinator review (2026-12-05)

A second, separate check by the coordinating session, before merge:

- **Re-sum.** The totals in `summary.json` were re-summed from `shards.jsonl` with separate code. They agree: $3{,}001{,}370{,}271$ orbits (sizes 15, 16, 17: $3157$, $6{,}260{,}799$, $2{,}995{,}106{,}315$), $3{,}889{,}375{,}364$ bases, closing levels 2, 3, 9, 18: $3{,}778{,}909{,}611$, $110{,}267{,}797$, $197{,}955$, $1$. All 1024 shard records have `ok` true.
- **Bases.** `verify_bases.py` on 30 random level-9 bases from `level_ge9_bases.jsonl.gz` plus the tight base (level 18): 31 of 31 agree.
- **Shard 612 regenerated.** Run in a new work directory with fresh builds (`cv` `1d94f2af…`, `expand` and `xcascq` with the production hashes). Every field of the shard record except wall time (386 s against 679 s) is identical. All 15 level-$\ge9$ bases of the regenerated shard appear in the stored log with the same trace and closing level.

This is agreement between two runs of the same code. It is not an independent recount of the orbits at 277.

## 3. Pilot

Shards 0–7 were run first (4 jobs). The 30-minute background limit stopped that task after 5 shards (1–5) had finished; wall times 834–1807 s, mean about 1240 s. The estimate of 353 CPU-h from this was too high: the final total is 319 h (shard 0 was already among the heaviest, at 3872 s).

Results in `gate277/results/`: `summary.json` (totals), `shards.jsonl` (one record per shard), `level_ge9_bases.jsonl.gz` (every base closing at level $\ge9$, with its trace), `binaries.txt`.

## 4. Reproduction

`LO=a HI=b NSH=1024 DEPTH=6 run_gate251.sh WORKDIR 277` over ranges (each under 2 h), then once without `LO`/`HI`, then `summarize.py WORKDIR/p277 OUT_DIR`.
