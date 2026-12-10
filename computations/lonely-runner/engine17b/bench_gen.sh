#!/bin/bash
# Timing slices for engine17.c against engine17b.c (one job at a time; exact node counts).
# usage: bench_gen.sh BINDIR > results/gen_slices.txt
# A slice is "p ENV": E17_PATH=... (a subtree) or E17_NSHARDS/E17_SHARD (a shard, depth 5).
set -u
HERE=$(cd "$(dirname "$0")" && pwd); LR=$(dirname "$HERE"); B=$1; mkdir -p "$B"
echo "# p slice | engine17: nodes rounds covers seconds | engine17b (default switches): nodes rounds covers seconds | node ratio, time ratio"
while read -r P SL; do
  H=$(( (P - 1) / 2 )); WF=$(( (H + 1 + 63) / 64 ))
  [ -x "$B/a$WF" ] || gcc -O3 -march=native -DWFIX=$WF -o "$B/a$WF" "$LR/engine17/engine17.c" -lm || exit 1
  [ -x "$B/b$WF" ] || gcc -O3 -march=native -DWFIX=$WF -o "$B/b$WF" "$HERE/engine17b.c" -lm || exit 1
  line="$P $SL |"
  for g in a b; do
    t0=$(date +%s.%N)
    out=$(env $SL E17_SHARD_DEPTH=5 E17_QUIET=1 "$B/$g$WF" 17 $P 2>&1 >/dev/null | sed -E 's/.* nodes ([0-9]+) .* rounds ([0-9]+) minimal_covers ([0-9]+).*/\1 \2 \3/')
    t1=$(date +%s.%N)
    line="$line $out $(printf '%.1f' "$(echo "$t1 - $t0" | bc)") |"
  done
  echo "$line" | awk -F'|' '{split($2,a," "); split($3,b," "); printf "%s| ratio nodes %.2f time %.2f%s\n", $0, a[1]/b[1], a[4]/b[4], (a[3]==b[3] ? "" : "  COVERS DIFFER")}'
done <<'SLICES'
251 E17_NSHARDS=4096 E17_SHARD=7
277 E17_NSHARDS=4096 E17_SHARD=100
359 E17_NSHARDS=4096 E17_SHARD=100
359 E17_NSHARDS=512 E17_SHARD=100
431 E17_PATH=3,3,3,3
503 E17_PATH=3,3,3,3
601 E17_PATH=5,5,5,5
601 E17_PATH=3,3,3,3
719 E17_PATH=5,5,5,5
719 E17_PATH=8,3,6
829 E17_PATH=5,5,5,5
SLICES
