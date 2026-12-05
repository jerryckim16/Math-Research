#!/bin/sh
# run_part.sh TAG PART NPARTS SPLIT p E A [fixed...]   (extra DIG_* variables pass through)
# One resumable part of a digits run; logs to results/TAG.partPART.done and .out
cd "$(dirname "$0")"
TAG=$1; PART=$2; NP=$3; SPLIT=$4; shift 4
mkdir -p results
DIG_SPLIT=$SPLIT DIG_PART=$PART DIG_NPARTS=$NP DIG_DONE=results/$TAG.part$PART.done ./digits_run "$@" > results/$TAG.part$PART.out.tmp \
  && mv results/$TAG.part$PART.out.tmp results/$TAG.part$PART.out
