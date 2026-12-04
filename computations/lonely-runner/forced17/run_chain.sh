#!/bin/bash
# Run the lifting tree along a chain of primes.
# usage: run_chain.sh p E dir q1 q2 ...   (starts from the root at M = 1)
#        START=M run_chain.sh ...          (resume from dir/M<M>)
# Each step runs NP (default 4) parts in parallel and merges with sort -u.
# A step counts only if every part exits 0 and writes its summary line.
set -e
here=$(cd "$(dirname "$0")" && pwd)
p=$1; E=$2; dir=$3; shift 3
NP=${NP:-4}
mkdir -p "$dir"
M=${START:-1}
[ "$M" = 1 ] && echo "0" > "$dir/M1"
for q in "$@"; do
  N=$((M*q))
  t0=$(date +%s)
  pids=()
  for ((i=0; i<NP; i++)); do
    "$here/lift3" "$p" "$E" "$M" "$q" "$i" "$NP" < "$dir/M$M" > "$dir/M$N.part$i" 2> "$dir/M$N.log$i" &
    pids+=($!)
  done
  for pid in "${pids[@]}"; do
    if ! wait "$pid"; then echo "FAILED: a part of step M=$M -> $N did not exit cleanly"; exit 1; fi
  done
  for ((i=0; i<NP; i++)); do
    grep -q "^lift3 p=$p E=$E M=$M->$N part $i/$NP" "$dir/M$N.log$i" || { echo "FAILED: no summary for part $i"; exit 1; }
  done
  cat "$dir"/M$N.part* | sort -u > "$dir/M$N.tmp"
  mv "$dir/M$N.tmp" "$dir/M$N"
  rm -f "$dir"/M$N.part*
  dfs=$(cat "$dir"/M$N.log* | sed -n 's/.*dfs \([0-9]*\) .*/\1/p' | awk '{s+=$1} END {print s}')
  echo "M=$N nodes=$(wc -l < "$dir/M$N") dfs=$dfs wall=$(( $(date +%s) - t0 ))s"
  M=$N
  if [ ! -s "$dir/M$N" ]; then echo "EMPTY at M=$N"; break; fi
done
