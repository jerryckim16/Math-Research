#!/bin/bash
# Resumable single lifting step, split into NP parts run a few at a time.
# usage: run_parts.sh p E M q dir NP i0 i1    runs parts i0..i1-1 of NP in parallel
#        run_parts.sh merge p E M q dir NP    merges once all NP parts are done
# PROG=lift3 (default; files dir/M<M>) or PROG=ref_lift (files dir/R<M>).
# A part counts as done only if its .done marker exists (written after the
# program exits 0 with its summary line); finished parts are skipped on a rerun.
set -e
here=$(cd "$(dirname "$0")" && pwd)
PROG=${PROG:-lift3}
if [ "$PROG" = lift3 ]; then X=M; else X=R; fi
if [ "$1" = merge ]; then
  shift; p=$1; E=$2; M=$3; q=$4; dir=$5; NP=$6; N=$((M*q))
  for ((i=0; i<NP; i++)); do
    [ -f "$dir/$X$N.done$i" ] || { echo "part $i missing"; exit 1; }
  done
  cat "$dir"/$X$N.part* | LC_ALL=C sort -u > "$dir/$X$N.tmp"
  mv "$dir/$X$N.tmp" "$dir/$X$N"
  echo "M=$N nodes=$(wc -l < "$dir/$X$N")"
  exit 0
fi
p=$1; E=$2; M=$3; q=$4; dir=$5; NP=$6; i0=$7; i1=$8; N=$((M*q))
pids=(); idx=()
for ((i=i0; i<i1; i++)); do
  [ -f "$dir/$X$N.done$i" ] && continue
  ( t0=$(date +%s)
    "$here/$PROG" "$p" "$E" "$M" "$q" "$i" "$NP" < "$dir/$X$M" > "$dir/$X$N.part$i" 2> "$dir/$X$N.log$i" \
    && grep -q "^$PROG p=$p E=$E M=$M->$N part $i/$NP" "$dir/$X$N.log$i" \
    && echo "wall $(( $(date +%s) - t0 ))" >> "$dir/$X$N.log$i" && touch "$dir/$X$N.done$i" ) &
  pids+=($!); idx+=($i)
done
for k in "${!pids[@]}"; do
  wait "${pids[$k]}" || echo "part ${idx[$k]} FAILED"
done
echo "parts $i0..$((i1-1)) of $NP finished at $(date -u +%H:%M:%S)"
