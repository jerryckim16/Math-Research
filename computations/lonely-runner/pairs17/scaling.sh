#!/bin/bash
# scaling.sh BINDIR [SAMPLES] -- Knuth estimates of the jfast level-one tree at
# k = 17 for the smallest pair moduli N = p q and for neighbouring primes.
# One JSON line per modulus (nodes, standard error).  jfast must be built with
# -DW=16 or more for N > 1023 (BINDIR/jfast16).
B=$1; S=${2:-200000}
for N in 251 433 437 439 547 551 557 587 589 593 661 667 673 701 703 709 713 719 851 853 893 899 907 1147 1151 1333 1327; do
  JF_MODE=knuth JF_SAMPLES=$S JF_SEED=1 "$B/jfast16" 17 $N | sed 's/, "leaves".*//; s/$/}/'
done
