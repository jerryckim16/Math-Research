#!/bin/bash
# crosscheck.sh MODE E FIX SUBTREE...   independent checks of single subtrees of
# the run "digits 3 E 6 FIX" (split at level 3).  Needs ./digits, ./ref_digits
# and ../forced17/csp.c compiled as ./csp_f17.
#
# MODE=ref  second implementation: from the level-27 node, ref_digits computes
#           the level-81 nodes (look), the level-243 nodes (look) and the
#           level-729 nodes (cover only); the three counts are compared with
#           digits run without residual symmetry (DIG_STAB=0, DIG_NOLOOKLEVEL=6).
# MODE=csp  third code path: every level-243 node of the subtree, as found by
#           digits (with residual symmetry, as in the full run), is given to
#           the direct CSP of forced17 with target 729; the fixed coordinate
#           has precision 729, the others 243.  Expected: none feasible.
# Output: one line per subtree.
set -e
cd "$(dirname "$0")"
mode=$1; E=$2; FIX=$3; shift 3
N=$(DIG_PRINT=0 DIG_MAXLEVEL=3 ./digits_chk 3 $E 6 $FIX | sed -n 's/.* L3=\([0-9]*\) .*/\1/p')
T=$(mktemp -d)
for i in "$@"; do
  if [ "$mode" = ref ]; then
    DIG_STAB=0 DIG_NOLOOKLEVEL=6 DIG_PRINTSPLIT=1 DIG_PRINT=0 DIG_SPLIT=3 DIG_NPARTS=$N DIG_PART=$i ./digits_chk 3 $E 7 $FIX > $T/d.txt
    grep "^SPLIT $i:" $T/d.txt | cut -d: -f2 > $T/n3
    dig=$(tail -1 $T/d.txt | sed -n 's/.* L4=\([0-9]*\) L5=\([0-9]*\) .*cover-only L6=\([0-9]*\).*/\1 \2 \3/p')
    ./ref_digits 3 $E 3 7 1 $FIX < $T/n3 2>/dev/null | sort -u > $T/n4
    ./ref_digits 3 $E 4 7 1 $FIX < $T/n4 2>/dev/null | sort -u > $T/n5
    r6=$(./ref_digits 3 $E 5 7 0 $FIX < $T/n5 2>/dev/null | sort -u | wc -l)
    ref="$(wc -l < $T/n4) $(wc -l < $T/n5) $r6"
    [ "$dig" = "$ref" ] && st=AGREE || st=DIFFER
    echo "ref E=$E fix=$FIX subtree $i: digits L4 L5 cover6 = $dig; ref_digits = $ref; $st"
  else
    DIG_MAXLEVEL=5 DIG_PRINT=1000000000 DIG_SPLIT=3 DIG_NPARTS=$N DIG_PART=$i ./digits_chk 3 $E 6 $FIX | grep "^NODE 5:" | cut -d: -f2 \
      | awk -v f=$FIX '{printf "17 %d 729", f; for (j = 2; j <= 17; j++) printf " %d 243", $j; printf "\n"}' > $T/c5
    nf=$(./csp_f17 3 $E 243 729 < $T/c5 2>/dev/null | grep -c "^FEAS" || true)
    echo "csp E=$E fix=$FIX subtree $i: level-243 nodes $(wc -l < $T/c5), feasible at 729: $nf"
  fi
done
rm -rf $T
