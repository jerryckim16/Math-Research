# Lonely runner: the LRC(17) gate $p=359$ (18 runners), full run with `engine17`

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate359.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: the fourth full closure of an 18-runner gate, after $p=251$, $269$, $277$ (`gate251.md`, `gate269.md`, `gate277.md`), and the first with the new level-one generator `engine17.c` (`engine17.md`). Every level-one base of $I(17,359,1)$ is enumerated, and the extended cascade is run on each one. The pipeline after the generator (`expand`, `xcascq`, the re-checks with `cascade_verify`, `shard_check.py`, `summarize.py`) is that of `gate251.md` §2, unchanged. Code: `computations/lonely-runner/engine17/run_gate_e17.sh`; results in `computations/lonely-runner/gate359/results/`. Definitions follow `midprimes17.md` §1–2.

Labels follow `README.md`. The result is a **certificate-checked computation**, given the dependencies listed in §1.


**Coordinator review (2026-12-06).** Totals re-summed independently from `shards.jsonl` (all 512 shards ok; bases equal the binomial formula, $11{,}140{,}078$), and shard 400 regenerated in a new work directory with every record field identical except wall time. This is agreement between two runs of the same code, not an independent recount.

## 0. Result

Run 2026-12-05 23:41 to 2026-12-06 04:06 UTC (4.4 h wall on 4 cores, with one stop at the 2 h background limit and one container restart; 3.35 h summed shard wall time per core). **Every base closes.**

| item | value |
| --- | --- |
| shards (depth-5 `engine17` shards) | 512 of 512, every per-shard check passed |
| minimal-cover orbits (one canonical representative each) | $10{,}584{,}006$ |
| covers by size: 16 / 17 classes | $3{,}124$ / $10{,}580{,}882$ (none smaller) |
| level-one bases processed (with repeats) | $11{,}140{,}078$ |
| closing level: 2 / 3 / 18 | $11{,}130{,}037$ / $10{,}040$ / $1$ |
| bases not closed by 36 | **0** |
| `engine17` nodes | $3.356\cdot10^{10}$ |
| time | $48{,}288$ s summed over shards $=13.4$ h (each shard's wall time with 4 shards running at once, so about the CPU-h) |

**Result.** Every base $b\in I(17,359,1)$ closes under the extended cascade at some level $L_b\in\{2,3,18\}$ (the cap was 36). None of these levels is divisible by $359$. By Remark L (`midprimes17.md` §1), $359$ divides $v_1\cdots v_{17}$ for every counterexample to LRC(17).

The only base closing above level 3 is the tight orbit $(1,2,\dots,17)$, at level 18 (trace $3\to9\to18$ with $86{,}164$, $33{,}862$, $365$ retained classes), as at the earlier gates. Unlike at $251$–$277$, no base closes at level 9.

## 1. What the claim rests on

1. **Remark L and the extended cascade** (`midprimes17.md` §1–2).
2. **Lemma S** (`small-primes.md` §2). It needs LRC($m$) for $m\le15$, which is Allikvere's unrefereed 16-runner claim (Zenodo 10.5281/zenodo.23304361).
3. **Level-one completeness with the new generator.** `engine17.c` prints exactly one cover from each unit orbit of minimal covers with at most 17 classes (`engine17.md`, Theorem 5: proved in the note, not formally verified; the note is still a draft under review). The code was compared with `covergen.c` in full at $(17,173)$ and five smaller cases (`engine17.md` §5). **At $p=359$ itself the orbit count has an independent reference:** the counts by size, $3{,}124$ and $10{,}580{,}882$, are the ones on Silver's certificate page for $359$ (`silver/gates/results/summary.json`, `orbits16`, `orbits17`; his engine is a separate implementation that we never ran, and his data are untrusted, so this is agreement of two counts, not a proof). The expansion argument is that of `gate251.md`.
4. **The cascade code `xcascq.c`**, with the independent re-check by `k17struct/cascade_verify.c`:
   - a 1% sample of all bases, $111{,}140$ bases: the batch check finds no level-2 survivor among the sampled bases closed at level 2;
   - the per-base chain $3,3,2,2$ on the sampled bases still open after $\times2$ and on the tight base: 78 re-runs, all closing at the same level as `xcascq`;
   - **the remaining level-2 and level-3 closures (99% of the bases) rest on `xcascq` alone.**

## 2. Run and checks

- **Per-shard checks** (`shard_check.py`): covers read equal the generator's count; bases $=\sum_C\binom{h+16-\lvert C\rvert}{17-\lvert C\rvert}$ with $h=179$; each stage's input equals the previous stage's output; nothing open, capped or with a level-one witness; the histogram adds up; the re-checks pass. All 512 shards pass. `run_gate_e17.sh` also requires each shard's generator line to show the right shard, no `E17_PATH` and no `E17_QUIET`, and clears inherited `E17_*` variables.
- **Re-sum of the totals** from `shards.jsonl` with separate code (not `summarize.py`): all 512 records present and `ok` with every check true; per shard the size counts add to the cover count and the bases equal both the binomial identity and the sum of the histogram; the totals above come out the same and match `summary.json`.
- **Two generator builds.** A first run of this gate with the validated build of `engine17.c` (SHA-256 `4c44807c…`) was stopped after 242 shards when the review of the generator asked for changes in `main` (settings printed and range-checked). The gate was then run again from scratch with the revised source (`2d7f6a82…`), and only that run is reported. The 242 shard records of the first run are identical to the second run's in every field except wall time.
- **Shard 233 regenerated** in a new work directory with fresh builds after the run: every field of the record except wall time (94 s against 88 s) is identical. Same host, and the binaries have the same hashes (`results/binaries.txt`), so this checks reproducibility of the run, not independence of the build.
- **Tight base** re-verified with `verify_bases.py` (level 18, agrees).
- **Restarts.** A shard is listed in `times.txt` only after all its checks pass; interrupted shards were re-run from scratch. `times.txt` has 512 lines and no duplicates; `failed.txt` was never written. The work directory records the engine source hash and the run refuses to resume after a source change.

## 3. Cost against the estimate

`engine17.md` §6 estimated $3.1\cdot10^{10}$ nodes and $12.2$ CPU-h for level one at $359$; the run had $3.356\cdot10^{10}$ nodes and $13.4$ h for the whole pipeline. The Knuth estimate of the `covergen.c` tree is $1.8\cdot10^{12}$ nodes, about $300$ CPU-h (heuristic; not run).

## 4. Files

`computations/lonely-runner/gate359/results/`: `summary.json`, `shards.jsonl` (one record per shard), `level_ge9_bases.jsonl.gz` (the tight base with its trace), `binaries.txt`.

Reproduce: `engine17/run_gate_e17.sh WORKDIR 359` (resumable; `LO=a HI=b` for a range), then `python3 -I gate251/summarize.py WORKDIR/p359 OUT`.
