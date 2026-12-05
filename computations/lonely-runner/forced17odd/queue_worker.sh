#!/bin/bash
# queue_worker.sh JOBFILE -- run pending jobs of JOBFILE (lines "NAME|shell
# command", run from this directory) until about 75 min have passed; background
# jobs are killed after 2 h, and every job here is resumable.  Several workers
# may run at once: a job is claimed by the lock directory results/lock.NAME and
# is complete when results/NAME.ok exists.  Before starting a new batch of
# workers (none running), remove stale locks:  rm -rf results/lock.*
cd "$(dirname "$0")"
mkdir -p results
t0=$(date +%s)
while IFS='|' read -r name cmd; do
  [ -z "$name" ] && continue
  [ $(( $(date +%s) - t0 )) -gt ${QUEUE_SECONDS:-4500} ] && exit 0
  [ -f results/$name.ok ] && continue
  old=$(echo "$name" | sed -n 's/^pass2_\(.\)\.part\([0-9]*\)$/results\/pass2.lock.\1.\2/p')   # locks of pass2_worker.sh
  [ -n "$old" ] && [ -d "$old" ] && continue
  mkdir results/lock.$name 2>/dev/null || continue
  if bash -c "$cmd"; then touch results/$name.ok; fi
  rmdir results/lock.$name
done < "$1"
echo "queue_worker: nothing left to start"
