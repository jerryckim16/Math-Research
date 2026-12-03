# gate179 handoff: how to resume the p = 179 run elsewhere

The full LRC(17) gate run at $p=179$ was started on the owner's PC (2026-11-29,
Ryzen 7 7800X3D, 14 threads, WSL2). The PC may be switched off at night. While
it runs, `checkpoint.sh` pushes every finished shard to this branch
(`claude/gate-179`, PR #113, a **draft: do not merge**) every 20 minutes.

## What is in `run/`

- `nshards.txt`: `1024 6` (shards, `covergen` shard depth). It must never change.
- `times.txt`: `shard seconds`, one line per finished shard. A shard is listed only if
  every pipeline stage exited 0 and every check in `shard_check.py` passed
  (&& marking in `run_gate179.sh`).
- `shard_<i>.json`: the per-shard record (counts, histogram, checks, all `true`).
- `log<i>.json.gz`: the bases of shard $i$ closing at level $\ge9$, with traces
  (`gzip -n`).

Shards not in `times.txt` are unfinished. The driver reruns them from scratch, so a
half-done shard needs no cleanup.

## Resume (cloud or any Linux machine)

**Only one machine may run at a time.** Check with the owner that the PC run is
stopped first. Two machines writing the same shards would make duplicate
checkpoint commits, though it would not corrupt the totals: `summarize.py` keys
records by shard.

```bash
git clone -b claude/gate-179 https://github.com/jerryckim16/Math-Research.git repo
cd repo/computations/lonely-runner/gate179
W=$HOME/work179; mkdir -p $W/p179
cp run/nshards.txt run/times.txt run/shard_*.json $W/p179/
for f in run/log*.json.gz; do gunzip -c "$f" > $W/p179/$(basename "$f" .gz); done
# run the rest in ranges (each range is one task; the driver skips finished shards):
LO=0 HI=255 JOBS=$(nproc) bash run_gate179.sh $W 179      # then 256-511, 512-767, 768-1023
# keep checkpointing from a second clone on the same branch:
git clone -b claude/gate-179 https://github.com/jerryckim16/Math-Research.git $W/ckpt
nohup bash checkpoint.sh $W $W/ckpt 1200 > $W/ckpt.log 2>&1 &
```

When all 1024 shards are in `times.txt`:

```bash
bash run_gate179.sh $W 179          # prints ALL_SHARDS_DONE and writes gen_done
python3 -I ../gate251/summarize.py $W/p179 results
gzip -n results/level_ge9_bases.jsonl
```

Then write `notes/lonely-runner/gate179.md` along the lines of `gate251.md`
(result, dependencies, pipeline and checks, negative controls, reproduction).
Push it, and update the PR description. Keep the PR a draft and do not merge it:
the owner asked for that.

## Binaries

`run_gate179.sh` builds the binaries from the sources in this branch. There are
four: `covergen.c` (`-DWFIX=2` for $p=179$), `gate251/expand.c`,
`gate251/xcascq.c` and `k17struct/cascade_verify.c`, all with `-march=native`
where the script says so. Changing machines changes only the build, not the
code. Record `sha256sum` of the four sources in `results/binaries.txt`.

## Status at handoff (2026-11-29, run stopped by the owner)

**The full run was never started.** Only the pilot ran, then the owner stopped it.

- **Pilot:** 8 shards (`SHARDS="64 192 320 448 576 704 832 960"`, 8 threads, on 8
  physical cores with SMT). One extra single-threaded job ran at the same time for
  the first 30 min.
- **Finished, every check passed (`run/`):** 5 shards.

  | shard | s | minimal covers | bases | closed at 2 / 3 / 9 | per-base re-checks |
  | --- | --- | --- | --- | --- | --- |
  | 64 | 1819 | 383,746 | 774,246 | 624,535 / 148,751 / 960 | 2,460 |
  | 320 | 492 | 121,566 | 213,878 | 174,127 / 39,627 / 124 | 526 |
  | 576 | 1108 | 202,644 | 376,444 | 303,590 / 72,631 / 223 | 936 |
  | 832 | 1091 | 248,521 | 485,505 | 389,823 / 94,766 / 916 | 1,880 |
  | 960 | 1447 | 373,607 | 726,355 | 591,211 / 134,162 / 982 | 2,276 |

- **Killed by the stop:** shards 192, 448 and 704, at about 30 min each. The
  driver's `failed.txt` on the PC lists them as `pipeline_failed`, which comes from
  the kill, not from a check. They are not in `times.txt`, so they rerun from scratch.
- **Not run:** the other 1016 shards.
- **Cost (heuristic).** The mean of the 5 finished shards is 1191 s. The 3 killed
  ones had run longer than 1650 s each, so the true pilot mean is probably about
  1300–1500 s. That gives about $1024\times1400\text{ s}\approx400$ core-hours.
  The prior from `midprimes17.md` §3 was 234 CPU-h (cascade 230 plus level one 4),
  so the pilot runs about $1.7\times$ over it. On the PC (8 cores, 14 threads,
  about 10 core-equivalents) that is about 35–42 h of wall time. A cloud machine
  with $N$ physical cores needs about $400/N$ h.
- **The Knuth probe gave no usable estimate.** Its output was cut to the last 5
  lines, which dropped the estimate line. Rerun it (`covergen 17 179 PROBES SEED
  NODECAP` with the production `LRC_*` flags) and keep its stderr if a
  level-one estimate is wanted.
