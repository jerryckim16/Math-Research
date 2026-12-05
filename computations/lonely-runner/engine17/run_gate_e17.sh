#!/bin/bash
# Full LRC(17) gate run at a prime P with engine17.c as the level-one generator:
#   engine17 (one cover per unit orbit, depth-DEPTH shards) | expand | xcascq x2 | xcascq 3,3,2,2
# plus the 1% batch re-check with k17struct/cascade_verify.c.  This is
# gate251/run_gate251.sh with the generator replaced; expand, xcascq, the
# re-checks and gate251/shard_check.py are used unchanged.  The generator's
# stderr line "E17 ... nodes N ... minimal_covers C ..." is rewritten to start
# with "nodes N", the form shard_check.py reads.  A shard counts as finished
# (listed in times.txt) only if every stage exits 0 and every check passes.
#
# Usage:  [LO=a HI=b] [NSH=512] [DEPTH=5] [JOBS=4] [E17ENV="E17_WIT=4"] run_gate_e17.sh WORKDIR P
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
LR=$(dirname "$HERE"); G=$LR/gate251
WORK=$1; P=$2; K=${K:-17}
NSH=${NSH:-512}; DEPTH=${DEPTH:-5}; JOBS=${JOBS:-4}; E17ENV=${E17ENV:-}
for v in $(compgen -e | grep '^E17_'); do unset "$v"; done      # no inherited engine setting; only E17ENV applies
SRC=$(sha256sum "$HERE/engine17.c" | cut -c1-64)
mkdir -p "$WORK/bin" "$WORK/p$P"
H=$(( (P - 1) / 2 )); WF=$(( (H + 1 + 63) / 64 ))
B=$WORK/bin
E17=$B/e17_${WF}_${SRC:0:16}
[ -x "$E17" ] || gcc -O3 -march=native -DWFIX=$WF -o "$E17" "$HERE/engine17.c" -lm || exit 1
[ -x "$B/expand" ] || gcc -O2 -o "$B/expand" "$G/expand.c" || exit 1
[ -x "$B/xcascq" ] || gcc -O2 -o "$B/xcascq" "$G/xcascq.c" || exit 1
[ -x "$B/cv" ] || gcc -O3 -march=native -o "$B/cv" "$LR/k17struct/cascade_verify.c" || exit 1
D=$WORK/p$P; cd "$D" || exit 1
if [ -f nshards.txt ] && [ "$(cat nshards.txt)" != "$NSH $DEPTH" ]; then echo "NSHARDS_CHANGED" > done; exit 1; fi
if [ -f e17env.txt ] && [ "$(cat e17env.txt)" != "$E17ENV" ]; then echo "E17ENV_CHANGED (the shard contents depend on the weight settings)"; exit 1; fi
if [ -f engine_sha256.txt ] && [ "$(cat engine_sha256.txt)" != "$SRC" ]; then echo "ENGINE_SOURCE_CHANGED: this work directory was started with engine17.c $(cat engine_sha256.txt), now $SRC; use a new work directory"; exit 1; fi
if [ ! -f engine_sha256.txt ] && [ -s times.txt ]; then echo "work directory has finished shards but no engine_sha256.txt; use a new work directory"; exit 1; fi
echo "$SRC" > engine_sha256.txt
echo "$NSH $DEPTH" > nshards.txt; echo "$E17ENV" > e17env.txt
touch times.txt
[ -f start ] || date -u +%s > start
export B K P NSH DEPTH G WF D E17ENV E17
run_shard() {
  i=$1
  grep -q "^$i " times.txt && return 0
  s=$(date +%s)
  rm -f "log$i.json" "open1_$i.txt" "smp$i.txt"
  ( set -o pipefail
    env $E17ENV E17_SHARD_DEPTH=$DEPTH E17_NSHARDS=$NSH E17_SHARD=$i "$E17" $K $P 2> "e17_$i.err" \
    | EX_SAMPLE="smp$i.txt" EX_EVERY=100 "$B/expand" $K $P 2> "ex$i.err" \
    | XC_QUIET=1 "$B/xcascq" $K $P 2 2> "x1_$i.err" \
    | tee "open1_$i.txt" \
    | XC_QUIET=1 XC_LOG="log$i.json" XC_LOGMIN=9 "$B/xcascq" $K $P 3,3,2,2 > "open2_$i.txt" 2> "x2_$i.err" ) || { echo "$i pipeline_failed" >> failed.txt; return 1; }
  grep -q ' done$' "e17_$i.err" || { echo "$i generator_unfinished" >> failed.txt; return 1; }
  grep -q " quiet 0 path - shard $i/$NSH depth $DEPTH nodes " "e17_$i.err" || { echo "$i generator_settings (E17_PATH or E17_QUIET set, or wrong shard)" >> failed.txt; return 1; }
  sed -n 's/^E17 .* nodes \([0-9]* leaves .* done\)$/nodes \1/p' "e17_$i.err" > "cg$i.err"
  LC_ALL=C sort -u "open1_$i.txt" > "o1s_$i.txt"
  LC_ALL=C sort -u "smp$i.txt" > "smps_$i.txt"
  LC_ALL=C comm -23 "smps_$i.txt" "o1s_$i.txt" | "$B/cv" $K $P 1 2 ng 2> "cv2_$i.err" | wc -l > "cv2_$i.n" || return 1
  { LC_ALL=C comm -12 "smps_$i.txt" "o1s_$i.txt"
    [ -f "log$i.json" ] && python3 -I -c "import json,sys; [print(' '.join(map(str, json.loads(l)['base']))) for l in open(sys.argv[1])]" "log$i.json"
  } | LC_ALL=C sort -u > "vb_$i.txt"
  python3 -I "$G/verify_bases.py" "$B" $K $P < "vb_$i.txt" > "vb_$i.json" || { echo "$i verify_failed" >> failed.txt; return 1; }
  python3 -I "$G/shard_check.py" "$D" "$i" $(( $(date +%s) - s )) || { echo "$i check_failed" >> failed.txt; return 1; }
  rm -f "open1_$i.txt" "o1s_$i.txt" "smp$i.txt" "smps_$i.txt"
  echo "$i $(( $(date +%s) - s ))" >> times.txt
}
export -f run_shard
seq "${LO:-0}" "${HI:-$((NSH-1))}" | xargs -P "$JOBS" -I{} bash -c 'run_shard {}'
if [ -n "${LO:-}" ] || [ -n "${HI:-}" ]; then echo "RANGE ${LO:-0}-${HI:-end} done: $(wc -l < times.txt) of $NSH shards finished"; exit 0; fi
for i in $(seq 0 $((NSH-1))); do grep -q "^$i " times.txt || { echo "PARTIAL: shard $i not finished"; exit 0; }; done
date -u +%s > gen_done
echo ALL_SHARDS_DONE
