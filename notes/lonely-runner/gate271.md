# Lonely runner: the LRC(17) gate $p=271$ (18 runners), `engine17b` run, PAUSED

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/gate271.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress. Paused, not closed.** This page is written by a research agent and has not yet been reviewed by the coordinator. The gate $p=271$ is **not** closed: 261 of 512 shards are finished and no claim about $p=271$ follows from them. Treat all claims as unreviewed until this notice is removed.

Scope: a record of a partial run of the 18-runner gate $p=271$ with the pipeline of `engine17b.md` (`engine17b.c` with `GEN=b`, then `closefam`, then `xcascq 3,3,2,2` on the bases still open), default re-check policy (`L9EVERY=1`). Setting, pipeline, re-check policy and dependencies are those of `gate311.md`; nothing was changed in the code. The run was paused on the coordinator's instruction; nothing was killed.

Labels follow `README.md`. Everything below is **unreviewed partial computation**; it proves nothing about $p=271$.

## 0. State

Run 2026-12-11 to 2026-12-13 on 4 cores (`JOBS=4`, 512 depth-5 shards), in resumable ranges. No shard failed (no `failed.txt`). Several ranges were stopped by the harness time limit or by container recycling; the in-flight shards of those ranges were redone on resume (wasted work, no failures).

| item | value |
| --- | --- |
| shards finished | 261 of 512, every per-shard check passed |
| shards not finished, below the highest finished | 32, 165 (in the third stage, `xcascq`, since about 09:00 UTC on 2026-12-13) |
| shards in flight at the pause | 263 (`xcascq` since about 10:26 UTC), 264 (just started) |
| shards not started | 265–511 |
| minimal-cover orbits in the finished shards | $5{,}525{,}521{,}354$ |
| covers by size 14 / 15 / 16 / 17 classes | $1$ / $14{,}078$ / $16{,}117{,}060$ / $5{,}509{,}390{,}215$ |
| level-one bases (with repeats) | $7{,}814{,}848{,}575$ |
| closing level 2 / 3 / 9 / 18 | $7{,}404{,}344{,}092$ / $407{,}814{,}226$ / $2{,}690{,}256$ / $1$ |
| bases open in the finished shards | none |
| `engine17b` nodes | $2.7246\cdot10^{10}$ |
| seconds summed over finished shards | $170{,}112$ s $=47.3$ CPU-h |

The files are `gate271/partial/shards.jsonl` (the 261 per-shard records), `times.txt` (per-shard seconds as logged) and `summary_partial.json` (totals above and the list of unfinished shards). The finished shards are 0–262 except 32 and 165; they are not a random sample, so the totals do not extrapolate.

## 1. Cost: estimate against observation

The cost model estimated about 140 CPU-h for $p=271$ (heuristic, extrapolated from the larger gates). Observed so far: $47.3$ CPU-h for the 261 finished shards, plus the unfinished work. The finished shards' time is dominated by a few: shard 3 took $21{,}418$ s ($5.9$ h), then 17 ($4{,}772$ s), 4 ($4{,}659$ s), 207 ($4{,}333$ s). Many closures at level 9 ($2{,}690{,}256$ bases against $2{,}046$ at $p=311$) feed the re-check, which re-runs every level-9 closure with `xcascq` and `cascade_verify`.

The slow part now is `xcascq 17 271 3,3,2,2`. At the pause, three such processes had been running for about 4 h (shard 32 or 165, since about 09:00 UTC on 2026-12-13), 5.5 h (the other of 32 and 165) and under 1 h (shard 263, since 10:26 UTC), with no output yet; the earlier shards had needed 7–26 min. The per-shard wall time is therefore not bounded by the earlier range, and the 140 CPU-h estimate is at best a lower bound for the work left. The total cannot be stated from these data.

Observed progress was also limited by the harness: the run advanced only while this session was active, and each container recycle cost the in-flight shards.

## 2. What was not done

No summary of all 512 shards, no `level_ge9_bases` file, no re-sum with separate code and no comparison with `engine17.md` §5 were produced, because the run is incomplete. To finish: resume with `GEN=b JOBS=4 ./run_gate_e17b.sh WORKDIR 271` (the script resumes from `times.txt`); expect the heavy shards 32, 165, 263 and neighbours to need many CPU-hours each.

Files: `computations/lonely-runner/gate271/partial/`.
