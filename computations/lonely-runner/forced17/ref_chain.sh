#!/bin/bash
# Independent re-run of a chain with ref_lift (see ref_lift.c), from the root.
# usage: ref_chain.sh p E dir q1 q2 ...   (env START=M resumes from dir/R<M>; NP parts, default 4)
# Files: dir/R<M> = reference node list at M (full-orbit canonical form, sorted).
set -e
here=$(cd "$(dirname "$0")" && pwd)
p=$1; E=$2; dir=$3; shift 3
NP=${NP:-4}
mkdir -p "$dir"
M=${START:-1}
[ "$M" = 1 ] && echo "0" > "$dir/R1"
for q in "$@"; do
  N=$((M*q)); t0=$(date +%s); pids=()
  for ((i=0; i<NP; i++)); do
    "$here/ref_lift" "$p" "$E" "$M" "$q" "$i" "$NP" < "$dir/R$M" > "$dir/R$N.part$i" 2> "$dir/R$N.log$i" &
    pids+=($!)
  done
  for pid in "${pids[@]}"; do wait "$pid" || { echo "FAILED at $M -> $N"; exit 1; }; done
  for ((i=0; i<NP; i++)); do
    grep -q "^ref_lift p=$p E=$E M=$M->$N part $i/$NP" "$dir/R$N.log$i" || { echo "FAILED: no summary for part $i"; exit 1; }
  done
  cat "$dir"/R$N.part* | LC_ALL=C sort -u > "$dir/R$N"
  rm -f "$dir"/R$N.part*
  echo "M=$N nodes=$(wc -l < "$dir/R$N") wall=$(( $(date +%s) - t0 ))s"
  M=$N
  if [ ! -s "$dir/R$N" ]; then echo "EMPTY at M=$N"; break; fi
done
