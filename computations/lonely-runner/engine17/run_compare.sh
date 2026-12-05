#!/bin/bash
# Compare engine17.c with covergen.c (LRC_ORDERLY) on a full level-one run:
# both print one cover per unit orbit; every shard's output goes through
# covhash (orbit-canonical fingerprint, order independent) and the covers with
# at most CANON classes are kept in canonical form.  Resumable: a shard is done
# when its .fp file exists (written by rename).  Combine with combine_fp.py.
#
# Usage: [JOBS=4] [NSH=64] [CANON=16] [ENGINES="old new"] [E17ENV="E17_WIT=4"] run_compare.sh WORKDIR K P
set -u
HERE=$(cd "$(dirname "$0")" && pwd); LR=$(dirname "$HERE")
WORK=$1; K=$2; P=$3
SD=${E17_SD:-3}
for v in $(compgen -e | grep '^E17_'); do unset "$v"; done      # no inherited engine setting; only E17ENV applies
SRC=$(sha256sum "$HERE/engine17.c" | cut -c1-64)
NSH=${NSH:-64}; JOBS=${JOBS:-4}; CANON=${CANON:-16}; ENGINES=${ENGINES:-"old new"}; E17ENV=${E17ENV:-}
KMAX=${KMAX:-$K}
H=$(( (P - 1) / 2 )); WF=$(( (H + 1 + 63) / 64 ))
B=$WORK/bin; D=$WORK/k${K}p${P}m${KMAX}; mkdir -p "$B" "$D"
[ -x "$B/cg$WF" ] || gcc -O2 -march=native -DWFIX=$WF -o "$B/cg$WF" "$LR/covergen.c" -lm || exit 1
E17=$B/e17_${WF}_${SRC:0:16}
[ -x "$E17" ] || gcc -O3 -march=native -DWFIX=$WF -o "$E17" "$HERE/engine17.c" -lm || exit 1
if [ -f "$D/engine_sha256.txt" ] && [ "$(cat "$D/engine_sha256.txt")" != "$SRC" ]; then echo "ENGINE_SOURCE_CHANGED in $D; use a new work directory or ENGINES=old"; exit 1; fi
echo "$SRC" > "$D/engine_sha256.txt"
[ -x "$B/covhash" ] || gcc -O2 -o "$B/covhash" "$HERE/covhash.c" || exit 1
export B D K P NSH WF CANON E17ENV KMAX E17 SD
run_one() {
  eng=$1; i=$2; out=$D/$eng.$i
  [ -f "$out.fp" ] && return 0
  s=$(date +%s)
  ( set -o pipefail
    if [ "$eng" = old ]; then
      LRC_KMAX=$KMAX LRC_PRUNE=0 LRC_ORDERLY=1 LRC_IRR=2 LRC_ORDER=1 LRC_FINISH=1 LRC_SHARD_DEPTH=2 LRC_NSHARDS=$NSH LRC_SHARD=$i "$B/cg$WF" $K $P 2> "$out.err"
    else
      env $E17ENV E17_KMAX=$KMAX E17_SHARD_DEPTH=$SD E17_NSHARDS=$NSH E17_SHARD=$i "$E17" $K $P 2> "$out.err"
    fi | "$B/covhash" $P canon $CANON 2> "$out.fp.tmp" | LC_ALL=C sort > "$out.canon.tmp" ) || { echo "$eng $i FAILED" >> "$D/failed.txt"; return 1; }
  echo "seconds $(( $(date +%s) - s ))" >> "$out.fp.tmp"
  mv "$out.canon.tmp" "$out.canon"; mv "$out.fp.tmp" "$out.fp"
}
export -f run_one
for eng in $ENGINES; do seq 0 $((NSH - 1)) | xargs -P "$JOBS" -I{} bash -c "run_one $eng {}"; done
echo "RUN_COMPARE finished pass: $(ls "$D" | grep -c '\.fp$') fp files"
