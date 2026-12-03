#!/bin/bash
# Level-one minimal-cover orbit census at one prime with OUR generator (covergen.c, orderly rule),
# for the comparison with Silver's census certificates (notes/lonely-runner/silver-audit-gates.md).
#
#   [LO=a HI=b] [NSH=256] [DEPTH=6] [JOBS=2] run_level1.sh WORKDIR P [K]
#
# Per shard i: covergen (same flags as the gate251 production run) | awk, which
#   - counts the covers by size (number of classes),
#   - writes the covers with <= K-1 classes to small_<i>.txt (kept: exact orbit-set comparison),
#   - prints SIZES and the line count.
# A shard is finished (listed in times.txt) only if covergen exits 0 and its minimal_covers count
# equals the lines counted.  Resumable: finished shards are skipped.  Each LO..HI range should be
# sized to stay under 2 h.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
LR=$(cd "$HERE/../.." && pwd)
WORK=$1; P=$2; K=${3:-17}
NSH=${NSH:-256}; DEPTH=${DEPTH:-6}; JOBS=${JOBS:-2}
H=$(( (P - 1) / 2 )); WF=$(( (H + 1 + 63) / 64 ))
mkdir -p "$WORK/bin" "$WORK/p$P"
B=$WORK/bin
[ -x "$B/cg$WF" ] || gcc -O2 -march=native -DWFIX=$WF -o "$B/cg$WF" "$LR/covergen.c" -lm || exit 1
D=$WORK/p$P; cd "$D" || exit 1
if [ -f nshards.txt ] && [ "$(cat nshards.txt)" != "$NSH $DEPTH $K" ]; then echo "NSHARDS_CHANGED"; exit 1; fi
echo "$NSH $DEPTH $K" > nshards.txt
touch times.txt
sha256sum "$B/cg$WF" "$LR/covergen.c" > binaries.txt
export B K P NSH DEPTH WF D
run_shard() {
  i=$1
  grep -q "^$i " times.txt && return 0
  s=$(date +%s)
  rm -f "small_$i.txt" "cnt_$i.txt"
  ( set -o pipefail
    LRC_PRUNE=0 LRC_ORDERLY=1 LRC_IRR=2 LRC_ORDER=1 LRC_FINISH=1 LRC_SHARD_DEPTH=$DEPTH LRC_NSHARDS=$NSH LRC_SHARD=$i \
      "$B/cg$WF" $K $P 2> "cg$i.err" \
    | awk -v K=$K -v out="small_$i.txt" '{ c[NF]++; n++; if (NF < K) print > out } END { printf "LINES %d SIZES", n; for (s = 1; s <= K; s++) if (c[s]) printf " %d:%d", s, c[s]; printf "\n" }' > "cnt_$i.txt"
  ) || { echo "$i pipeline_failed" >> failed.txt; return 1; }
  touch "small_$i.txt"
  m=$(sed -n 's/.*minimal_covers \([0-9]*\).*/\1/p' "cg$i.err" | tail -1)
  l=$(sed -n 's/^LINES \([0-9]*\) .*/\1/p' "cnt_$i.txt")
  [ -n "$m" ] && [ "$m" = "$l" ] || { echo "$i count_mismatch $m $l" >> failed.txt; return 1; }
  echo "$i $(( $(date +%s) - s ))" >> times.txt
}
export -f run_shard
seq "${LO:-0}" "${HI:-$((NSH-1))}" | xargs -P "$JOBS" -I{} bash -c 'run_shard {}'
echo "RANGE ${LO:-0}-${HI:-end}: $(wc -l < times.txt) of $NSH shards finished"
