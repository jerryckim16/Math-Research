#!/bin/bash
# Push the finished shards of a gate179 run to GitHub, so the run can be resumed elsewhere.
#
# Usage:  checkpoint.sh WORKDIR CLONE [EVERY_SECONDS]
#   WORKDIR  the run's work directory (holds pP/ with times.txt, shard_<i>.json, log<i>.json)
#   CLONE    a separate git clone checked out on claude/gate-179 (never the working tree in use)
#   EVERY_SECONDS  loop period (default 1200); 0 = one checkpoint and exit
#
# Copied into CLONE/computations/lonely-runner/gate179/run/:
#   nshards.txt, times.txt (only lines of shards whose record says ok), shard_<i>.json,
#   log<i>.json.gz (gzip -n, deterministic) -- for finished shards only, i.e. shards listed
#   in times.txt, which run_gate179.sh writes only after every check passed (&& marking).
# A shard is never copied twice: existing files are left alone.
set -u
WORK=$1; CLONE=$2; EVERY=${3:-1200}; P=${P:-179}
D=$WORK/p$P
R=$CLONE/computations/lonely-runner/gate179/run
once() {
  cd "$CLONE" || return 1
  git pull -q --rebase origin claude/gate-179 || { git rebase --abort 2>/dev/null; return 1; }
  mkdir -p "$R"
  cp "$D/nshards.txt" "$R/nshards.txt"
  : > "$R/times.txt.new"
  while read -r i secs; do
    [ -f "$D/shard_$i.json" ] || continue
    python3 -I -c "import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))['ok'] else 1)" "$D/shard_$i.json" || continue
    [ -f "$R/shard_$i.json" ] || cp "$D/shard_$i.json" "$R/shard_$i.json"
    if [ -f "$D/log$i.json" ] && [ ! -f "$R/log$i.json.gz" ]; then gzip -n -c "$D/log$i.json" > "$R/log$i.json.gz"; fi
    echo "$i $secs" >> "$R/times.txt.new"
  done < "$D/times.txt"
  sort -n "$R/times.txt.new" > "$R/times.txt"; rm -f "$R/times.txt.new"
  n=$(wc -l < "$R/times.txt")
  git add "$R"
  git diff --cached --quiet && return 0
  git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "gate179 checkpoint: $n of 1024 shards finished

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin HEAD:claude/gate-179
}
if [ "$EVERY" = 0 ]; then once; exit $?; fi
while :; do
  once || echo "$(date -u +%FT%TZ) checkpoint failed" >&2
  [ -f "$D/gen_done" ] && { once; exit 0; }
  sleep "$EVERY"
done
