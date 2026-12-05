#!/bin/bash
# pass2_worker.sh -- run pending parts of the second pass until about 75 min
# have passed (background jobs are killed after 2 h).  Several workers may run
# at once; a part is claimed by a lock directory.  Before starting a new batch
# of workers (none running), remove stale locks:  rm -rf results/pass2.lock.*
# Parts: case C in 4, case A in 48, case B in 96 (see NPARTS below).
# A part is complete when results/pass2_<case>.part<i>.ok exists; its
# per-subtree lines are in results/pass2_<case>.part<i>.done (resumable).
cd "$(dirname "$0")"
mkdir -p results
t0=$(date +%s)
for spec in "C 4" "A 48" "B 96"; do
  set -- $spec; c=$1; np=$2
  for ((i = 0; i < np; i++)); do
    [ $(( $(date +%s) - t0 )) -gt 4500 ] && exit 0
    f=results/pass2_$c.part$i
    [ -f $f.ok ] && continue
    mkdir results/pass2.lock.$c.$i 2>/dev/null || continue
    if ./pass2_run $c $i $np $f.done > $f.sum.tmp; then mv $f.sum.tmp $f.sum; touch $f.ok; fi
    rmdir results/pass2.lock.$c.$i
  done
done
echo "pass2_worker: nothing left to start"
