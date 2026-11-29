# Lonely runner: the LRC(17) gate $p=269$ (18 runners), full run

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate269.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

Scope: the second full closure of an 18-runner gate, after $p=251$ (`gate251.md`). Every level-one base of $I(17,269,1)$ is enumerated, and the extended cascade is run on each one. The pipeline, the checks and the code are those of `gate251.md` §2, unchanged; only the prime differs. Code: `computations/lonely-runner/gate251/` (run with `P=269`); results in `computations/lonely-runner/gate269/results/`. Definitions follow `midprimes17.md` §1–2.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies listed in §1.

## 0. Result

Run 2026-11-28 20:50 to 2026-11-29 09:16 UTC (12.4 h wall on 4 cores, including one container restart, §2). **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-6 `covergen` shards) | 1024 of 1024, every per-shard check passed |
| minimal-cover orbits (orderly representatives) | $360{,}774{,}801$ |
| covers by size: 15 / 16 / 17 classes | $508$ / $734{,}021$ / $360{,}040{,}272$ (none smaller: $\tau_{17}(269)=15$) |
| level-one bases processed (with repeats) | $462{,}993{,}946$ |
| closing level: 2 / 3 / 9 / 18 / 36 | $450{,}140{,}479$ / $12{,}810{,}636$ / $42{,}830$ / $1$ / $0$ |
| bases not closed by 36 | **0** |
| CPU | $170{,}772$ s $=47.4$ CPU-h; $1.747\cdot10^{11}$ `covergen` nodes |

**Result.** Every base $b\in I(17,269,1)$ closes under the extended cascade at some level $L_b\in\{2,3,9,18\}$ (the cap was 36; no base needed it). None of these levels is divisible by $269$. By Remark L (`midprimes17.md` §1), $269$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

## 1. What the claim rests on

The same dependencies as `gate251.md` §1:

1. **Remark L and the extended cascade** (`midprimes17.md` §1–2).
2. **Lemma S** (`small-primes.md` §2). It needs LRC($m$) for $m\le15$, which is Allikvere's unrefereed 16-runner claim (Zenodo 10.5281/zenodo.23304361).
3. **Level-one completeness:** `covergen.c`'s search completeness (tested in `test_lonely.py`), Toner's Lemma B.1 (orderly-root rule; checked on data at $k=17$ for $p\le101$ and partly at $251$, see `gate251.md` §1.3), and the expansion argument. **There is no full independent orbit count at $p=269$**; §3 gives the heuristic ladder comparison.
4. **The cascade code `xcascq.c`**, with the independent re-check by `k17struct/cascade_verify.c`:
   - a 1% sample of all bases, $4{,}629{,}430$ bases: the batch check finds no level-2 survivor among the sampled bases closed at level 2;
   - the per-base chain $3,3,2,2$ on the sampled bases still open after $\times2$ and on all $42{,}831$ bases closing at level $\ge9$: $170{,}210$ re-runs, all closing at the same level as `xcascq`.
   - **The remaining level-2 and level-3 closures (99% of the bases) rest on `xcascq` alone.**

## 2. Run and checks

- **Per-shard checks** (`shard_check.py`, as in `gate251.md` §2): covers read equal `covergen`'s count; bases $=\sum_C\binom{h+16-|C|}{17-|C|}$ with $h=134$; each stage's input equals the previous stage's output; nothing open, capped or with a level-one witness; the histogram adds up; the re-checks pass. All 1024 shards pass.
- **Re-sum of the totals** from `shards.jsonl` with separate code: bases, histogram and the binomial identity all give $462{,}993{,}946$; covers $360{,}774{,}801$.
- **Reproducibility.** Shard 611 was regenerated from scratch in a new work directory, with fresh builds. See §2.1.
- **Container restart.** The container restarted once, during the range 648–775. A shard is marked finished (`times.txt`) only after all its checks pass, so the 737 shards marked at that point were kept; the shards in flight were re-run from scratch. `times.txt` had no malformed or duplicate lines.
- **Binaries.** All shards used the same builds (`results/binaries.txt`). `covergen.c` was built with `-DWFIX=3` (WFIX=2 at $p=251$). The pipeline code did not change during the run.

### 2.1 Shard 611 regenerated

Regenerated 2026-11-29 in a new work directory, with fresh builds (same binary hashes as production). Every field of the shard record except the wall time is identical: $169{,}526{,}221$ nodes, $258{,}527$ covers ($468$ of size 16, $258{,}059$ of size 17), $320{,}771$ bases, histogram $315{,}839$ / $4{,}931$ / $1$ at levels 2 / 3 / 9, and the same re-check counts. The `cascade_verify` re-check output is byte-identical, and the level-$\ge9$ log differs only in its timing field.

## 3. Heuristic comparison and the level-18 base

- **Ladder comparison (heuristic).** Every base orbit is processed at least once, so the $462{,}993{,}946$ bases processed must be at least the number of base orbits. The ladder estimate of that number (`midprimes17.md` §3.2) is $3.61\cdot10^{8}$. The run is consistent with it. This is a necessary condition only, not a count.
- **The level-18 base** is the tight orbit $(1,2,\dots,17)$: it retains 1 orbit at levels 3 and 9 and closes at 18, as at $p=251$.
- **Pilot.** Shards 0–7 were run first (all checks passed; 7,539,896 bases). They were heavier than average (361 CPU-s per shard against 167 overall).

Results in `gate269/results/`: `summary.json` (totals), `shards.jsonl` (one record per shard), `level_ge9_bases.jsonl.gz` (every base closing at level $\ge9$, with its trace), `binaries.txt`.

## 4. Reproduction

`LO=a HI=b NSH=1024 DEPTH=6 run_gate251.sh WORKDIR 269` over ranges (each under 2 h), then once without `LO`/`HI`, then `summarize.py WORKDIR/p269 OUT_DIR`.
