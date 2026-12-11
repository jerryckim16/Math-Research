#!/bin/bash
# Full LRC(17) gate run at a prime P with the family-level closure filter:
#   engine17 (one cover per unit orbit, depth-DEPTH shards)
#     | closefam (exact levels 2, 3 and 9, per cover family; engine17b.md section 2-3)
#     | xcascq 3,3,2,2 (only the bases still open after level 9)
# This is engine17/run_gate_e17.sh with "expand | xcascq x2" and the level-3 step
# replaced by closefam.c.  The generator is engine17/engine17.c, UNCHANGED (GEN=a,
# the default), or engine17b/engine17b.c (GEN=b: the same search with another choice
# of weights; with DEPTH < 6 every shard has the same covers as with GEN=a).
# xcascq.c and cascade_verify.c are used unchanged.
#
# Independent re-check, at the sampling rate of the old pipeline (every EVERY-th base in
# expand.c's order, EVERY=100 by default; closefam writes exactly those bases, with its
# verdict):
#   - sampled bases closed at level 2, resp. 3: cascade_verify.c batch, one step from
#     level one (no survivor), and xcascq with chain "2", resp. "3" (none open);
#   - the other sampled bases (closed at 9, or passed on), every base that xcascq
#     closes at level >= 18, and
#     the first 100 level-9 closures of the shard and then every L9EVERY-th one (default 1: all of them,
#     as the old pipeline did; a gate with millions of level-9 closures needs
#     L9EVERY=100 or so to gain anything at level 9): per-base chain 3,3,2,2 with
#     cascade_verify.c and with xcascq; both must agree with each other and with
#     closefam's verdict (verify_sample_b.py).
# CFENV="CF_L9=0" switches closefam's level 9 off (then xcascq does it, as before).
# A shard counts as finished (listed in times.txt) only if every stage exits 0 and
# every check of shard_check_b.py passes.
#
# Usage:  [LO=a HI=b] [NSH=512] [DEPTH=5] [JOBS=4] [E17ENV="..."] [GEN=a|b] [L9EVERY=1 (0 needs L9ZERO_OK=1)] [EVERY=100] [CFENV="..."] run_gate_e17b.sh WORKDIR P
# GEN=b needs DEPTH < E17B_HDEPTH (default 6); CF_TEST_NOCOVERCHECK is refused in CFENV.
# Different GEN or E17ENV need different work directories.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
LR=$(dirname "$HERE"); G=$LR/gate251
WORK=$1; P=$2; K=${K:-17}
NSH=${NSH:-512}; DEPTH=${DEPTH:-5}; JOBS=${JOBS:-4}; E17ENV=${E17ENV:-}; GEN=${GEN:-a}; L9EVERY=${L9EVERY:-1}; CFENV=${CFENV:-}; EVERY=${EVERY:-100}
# re-check policy: L9EVERY=n>=1: the first 100 level-9 closures of the shard, then every n-th; L9EVERY=0 (no re-check
# beyond the 1% sample) only with L9ZERO_OK=1
if ! [[ "$L9EVERY" =~ ^[0-9]+$ ]]; then echo "L9EVERY must be a non-negative integer"; exit 1; fi
if [ "$L9EVERY" = 0 ] && [ "${L9ZERO_OK:-0}" != 1 ]; then echo "L9EVERY=0 re-checks no level-9 closure outside the 1% sample; set L9ZERO_OK=1 to allow it"; exit 1; fi
case " $CFENV " in *CF_TEST_NOCOVERCHECK*) echo "CF_TEST_NOCOVERCHECK is a test hook and is refused in CFENV"; exit 1 ;; esac
if [ "$GEN" = b ]; then
  HD=6; for t in $E17ENV; do case "$t" in E17B_HDEPTH=*) HD=${t#E17B_HDEPTH=} ;; esac; done
  if ! [[ "$HD" =~ ^[0-9]+$ ]] || [ "$DEPTH" -ge "$HD" ]; then echo "GEN=b needs DEPTH < E17B_HDEPTH (DEPTH=$DEPTH, E17B_HDEPTH=$HD): the shard prefixes must be the same as engine17.c's (engine17b.md section 4)"; exit 1; fi
fi
for v in $(compgen -e | grep -E '^(E17_|E17B_|CF_|XC_)'); do unset "$v"; done   # no inherited setting; only E17ENV applies
case "$GEN" in
  a) GSRC=$LR/engine17/engine17.c; TAG=E17 ;;
  b) GSRC=$HERE/engine17b.c; TAG=E17B ;;
  *) echo "GEN must be a (engine17.c) or b (engine17b.c)"; exit 1 ;;
esac
SRC="$(sha256sum "$GSRC" | cut -c1-64) $(sha256sum "$HERE/closefam.c" | cut -c1-64)"
mkdir -p "$WORK/bin" "$WORK/p$P"
H=$(( (P - 1) / 2 )); WF=$(( (H + 1 + 63) / 64 ))
B=$WORK/bin
E17=$B/gen${GEN}_${WF}_${SRC:0:16}
CF=$B/closefam_${SRC:65:16}
[ -x "$E17" ] || gcc -O3 -march=native -DWFIX=$WF -o "$E17" "$GSRC" -lm || exit 1
[ -x "$CF" ] || gcc -O3 -march=native -o "$CF" "$HERE/closefam.c" || exit 1
[ -x "$B/xcascq" ] || gcc -O2 -o "$B/xcascq" "$G/xcascq.c" || exit 1
[ -x "$B/cv" ] || gcc -O3 -march=native -o "$B/cv" "$LR/k17struct/cascade_verify.c" || exit 1
D=$WORK/p$P; cd "$D" || exit 1
if [ -f nshards.txt ] && [ "$(cat nshards.txt)" != "$NSH $DEPTH" ]; then echo "NSHARDS_CHANGED" > done; exit 1; fi
if [ -f e17env.txt ] && [ "$(cat e17env.txt)" != "$GEN $E17ENV | $CFENV | L9EVERY=$L9EVERY L9ZERO_OK=${L9ZERO_OK:-0} EVERY=$EVERY" ]; then echo "E17ENV_CHANGED (the shard contents depend on the generator settings)"; exit 1; fi
if [ -f source_sha256.txt ] && [ "$(cat source_sha256.txt)" != "$SRC" ]; then echo "SOURCE_CHANGED: this work directory was started with other sources ($(cat source_sha256.txt)); use a new work directory"; exit 1; fi
if [ ! -f source_sha256.txt ] && [ -s times.txt ]; then echo "work directory has finished shards but no source_sha256.txt; use a new work directory"; exit 1; fi
echo "$SRC" > source_sha256.txt
echo "$NSH $DEPTH" > nshards.txt; echo "$GEN $E17ENV | $CFENV | L9EVERY=$L9EVERY L9ZERO_OK=${L9ZERO_OK:-0} EVERY=$EVERY" > e17env.txt
touch times.txt
[ -f start ] || date -u +%s > start
export B K P NSH DEPTH G WF D E17ENV E17 CF HERE TAG L9EVERY CFENV EVERY
run_shard() {
  i=$1
  grep -q "^$i " times.txt && return 0
  s=$(date +%s)
  rm -f "log$i.json" "open3_$i.txt" "smp$i.txt" "l9_$i.txt" "l9_$i.txt.gz"
  ( set -o pipefail
    env $E17ENV E17_SHARD_DEPTH=$DEPTH E17_NSHARDS=$NSH E17_SHARD=$i "$E17" $K $P 2> "e17_$i.err" \
    | env $CFENV CF_SAMPLE="smp$i.txt" CF_EVERY=$EVERY CF_LOG9="l9_$i.txt" "$CF" $K $P 2> "cf$i.err" \
    | tee "open3_$i.txt" \
    | XC_QUIET=1 XC_LOG="log$i.json" XC_LOGMIN=9 "$B/xcascq" $K $P 3,3,2,2 > "open2_$i.txt" 2> "x2_$i.err" ) || { echo "$i pipeline_failed" >> failed.txt; return 1; }
  grep -q ' done$' "e17_$i.err" || { echo "$i generator_unfinished" >> failed.txt; return 1; }
  grep -q " quiet 0 path - shard $i/$NSH depth $DEPTH nodes " "e17_$i.err" || { echo "$i generator_settings (E17_PATH or E17_QUIET set, or wrong shard)" >> failed.txt; return 1; }
  sed -n "s/^$TAG .* nodes \([0-9]* leaves .* done\)\$/nodes \1/p" "e17_$i.err" > "cg$i.err"
  # re-check of the sampled bases closed at level 2 (resp. 3): cascade_verify batch and xcascq, one step from level one
  for L in 2 3; do
    sed -n "s/^$L //p" "smp$i.txt" > "s${L}_$i.txt"
    "$B/cv" $K $P 1 $L ng < "s${L}_$i.txt" 2> "cv${L}_$i.err" | wc -l > "cv${L}_$i.n"
    ps=("${PIPESTATUS[@]}")     # (a test command in between would overwrite PIPESTATUS)
    [ "${ps[0]}" = 0 ] && [ "${ps[1]}" = 0 ] || { echo "$i recheck_cv_failed" >> failed.txt; return 1; }
    XC_QUIET=1 "$B/xcascq" $K $P $L < "s${L}_$i.txt" > "s${L}open_$i.txt" 2> "xs${L}_$i.err" || { echo "$i recheck_failed" >> failed.txt; return 1; }
  done
  # re-check of the other sampled bases and of every base closing at level >= 9
  wc -l < "l9_$i.txt" > "l9_$i.n"; awk -v n="$L9EVERY" 'n > 0 && (NR <= 100 || (NR - 100) % n == 0)' "l9_$i.txt" > "l9s_$i.txt"     # the first 100, then every n-th; L9EVERY=0: none beyond the sample
  python3 -I "$HERE/verify_sample_b.py" "$B" $K $P "smp$i.txt" "log$i.json" "l9s_$i.txt" > "vb_$i.json" || { echo "$i verify_failed" >> failed.txt; return 1; }
  python3 -I "$HERE/shard_check_b.py" "$D" "$i" $(( $(date +%s) - s )) || { echo "$i check_failed" >> failed.txt; return 1; }
  rm -f "open3_$i.txt" "smp$i.txt" "s2_$i.txt" "s2open_$i.txt" "s3_$i.txt" "s3open_$i.txt" "l9s_$i.txt"; gzip -f "l9_$i.txt"
  echo "$i $(( $(date +%s) - s ))" >> times.txt
}
export -f run_shard
seq "${LO:-0}" "${HI:-$((NSH-1))}" | xargs -P "$JOBS" -I{} bash -c 'run_shard {}'
if [ -n "${LO:-}" ] || [ -n "${HI:-}" ]; then echo "RANGE ${LO:-0}-${HI:-end} done: $(wc -l < times.txt) of $NSH shards finished"; exit 0; fi
for i in $(seq 0 $((NSH-1))); do grep -q "^$i " times.txt || { echo "PARTIAL: shard $i not finished"; exit 0; }; done
date -u +%s > gen_done
echo ALL_SHARDS_DONE
