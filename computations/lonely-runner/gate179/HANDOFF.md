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

## Status at handoff

Pilot: shards 64, 192, 320, 448, 576, 704, 832, 960 (`SHARDS=` mode), run on
8 threads. Shard times were 492–1108 s for the first three, and every check passed.
The full run started right after the pilot (`~/work179/launch_full.sh` on the PC).
The estimate is 30–40 h wall time on the PC, about 340 core-hours.
