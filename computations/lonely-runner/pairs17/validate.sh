#!/bin/bash
# validate.sh BINDIR -- jfast against brute force (bf) and ideas17/jcover.c.
# One line per (k, N): bf total/orbits/minsupp | jfast orbits/multisets | jcover orbits | OK/FAIL.
# The orbit LISTS of jfast and jcover are compared after sorting (same canonical form).
B=$1
fail=0
for kn in "7 11" "7 13" "7 17" "7 19" "7 35" "7 55" "7 77" "8 55" "8 77" "8 91" "9 55" "9 65" "9 77" "10 13" "10 17" "10 77" "10 91" "7 143" "8 143"; do
  set -- $kn
  bf=$("$B/bf" $1 $2)
  bt=$(echo "$bf" | sed 's/.*"total": \([0-9]*\).*/\1/'); bo=$(echo "$bf" | sed 's/.*"orbits": \([0-9]*\).*/\1/'); bm=$(echo "$bf" | sed 's/.*"minsupp": \(-*[0-9]*\).*/\1/')
  "$B/jfast" $1 $2 2> "$B/jf.err" | LC_ALL=C sort > "$B/jf.out"
  jo=$(sed 's/.*"orbits": \([0-9]*\).*/\1/' "$B/jf.err"); jm=$(sed 's/.*"multisets": \([0-9]*\).*/\1/' "$B/jf.err")
  "$B/jcover" $1 $2 2> /dev/null | LC_ALL=C sort > "$B/jc.out"
  jc=$(wc -l < "$B/jc.out")
  # tau: the least support budget with a DFS leaf must equal bf's minsupp
  tau=-1
  for s in $(seq 1 $1); do
    lv=$(JF_MODE=tau JF_BUDGET=$s "$B/jfast" $1 $2 2>&1 | sed 's/.*"leaves": \([0-9]*\).*/\1/')
    if [ "$lv" != "0" ]; then tau=$s; break; fi
  done
  st=OK
  [ "$bt" = "$jm" ] && [ "$tau" = "$bm" ] && [ "$bo" = "$jo" ] && [ "$jo" = "$jc" ] && cmp -s "$B/jf.out" "$B/jc.out" || { st=FAIL; fail=1; }
  echo "k=$1 N=$2 bf total=$bt orbits=$bo minsupp=$bm | jfast orbits=$jo multisets=$jm tau=$tau | jcover orbits=$jc | $st"
done
exit $fail
