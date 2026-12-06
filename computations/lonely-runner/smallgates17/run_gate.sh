#!/bin/bash
# Run the minimal-cover lifting tree for one gate in resumable parts.
# usage: run_gate.sh q jsplit jmax dir NP [i0 i1]
#   1. (once) roots -> level jsplit, written to dir/L<jsplit>.txt
#   2. parts i0..i1-1 of NP (default: all), 4 at a time (JOBS), each from level
#      jsplit to jmax; a part is done when dir/part<i>.done exists.
#   3. when all NP parts are done: dir/summary.txt with the per-level totals.
# Build first: gcc -O2 -o mclift mclift.c
set -e
here=$(cd "$(dirname "$0")" && pwd)
BIN=${BIN:-$here/mclift}
q=$1; js=$2; jmax=$3; dir=$4; NP=$5; i0=${6:-0}; i1=${7:-$NP}
JOBS=${JOBS:-4}
mkdir -p "$dir"
if [ ! -f "$dir/L$js.done" ]; then
  "$BIN" "$q" -1 "$js" "$js" > "$dir/L$js.txt" 2> "$dir/L$js.log"
  grep -q '^done$' "$dir/L$js.log" && touch "$dir/L$js.done"
fi
run_part() {
  local i=$1
  [ -f "$dir/part$i.done" ] && return 0
  local t0=$(date +%s)
  "$BIN" "$q" "$js" "$jmax" -1 "$i" "$NP" < "$dir/L$js.txt" > /dev/null 2> "$dir/part$i.log" \
    && grep -q '^done$' "$dir/part$i.log" \
    && echo "wall $(( $(date +%s) - t0 ))" >> "$dir/part$i.log" && touch "$dir/part$i.done"
}
for ((i=i0; i<i1; i++)); do
  run_part "$i" &
  while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n || true; done
done
wait
for ((i=0; i<NP; i++)); do [ -f "$dir/part$i.done" ] || { echo "part $i not done"; exit 0; }; done
python3 "$here/summarize.py" "$dir" "$js" "$NP" > "$dir/summary.txt"
cat "$dir/summary.txt"
