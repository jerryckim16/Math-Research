#!/bin/bash
# run_batch.sh -- start 4 queue workers on the second-pass jobs followed by the
# 3^5 jobs and wait for them.  Run only when no worker is running (it clears
# stale locks).  Each batch ends after QUEUE_SECONDS plus the running jobs.
cd "$(dirname "$0")"
rm -rf results/lock.* results/pass2.lock.*
cat jobs_pass2.txt jobs_e5.txt > results/jobs_all.tmp
for w in 1 2 3 4; do QUEUE_SECONDS=${QUEUE_SECONDS:-5400} ./queue_worker.sh results/jobs_all.tmp & sleep 1; done
wait
ls results | grep -c '\.ok$'
