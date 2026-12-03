#!/bin/bash
# The unit orbits of minimal covers on <= S classes (default S = 16) at K = 17, prime P, with OUR generator
# (covergen.c, orderly rule, LRC_KMAX=S), canonicalised by OUR gate251/cover_canon.c (least image over all units,
# lexicographic on the sorted tuple) and sorted with LC_ALL=C sort -u.  The sha256 of that file is directly
# comparable with the "sha256 of the sorted orbit list" on Silver's census pages: on his 337 package our
# canonicalisation of his capped15 rows reproduces his sha256 byte for byte (see the note).
#
#   run_capped16.sh WORKDIR P [S]      -> WORKDIR/cap<S>_<P>.json  (counts by size, sha256, duplicates)
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
LR=$(cd "$HERE/../.." && pwd)
WORK=$1; P=$2; S=${3:-16}; K=17
H=$(( (P - 1) / 2 )); WF=$(( (H + 1 + 63) / 64 ))
B=$WORK/bin2; mkdir -p "$B"
[ -x "$B/cg$WF" ] || gcc -O2 -march=native -DWFIX=$WF -o "$B/cg$WF" "$LR/covergen.c" -lm || exit 2
[ -x "$B/cover_canon" ] || gcc -O2 -o "$B/cover_canon" "$LR/gate251/cover_canon.c" || exit 2
O=$WORK/cap${S}_$P; mkdir -p "$O"
s0=$(date +%s)
( set -o pipefail
  LRC_PRUNE=0 LRC_ORDERLY=1 LRC_IRR=2 LRC_ORDER=1 LRC_FINISH=1 LRC_KMAX=$S "$B/cg$WF" $K $P 2> "$O/cg.err" > "$O/covers.txt" ) || { echo "covergen failed"; exit 1; }
"$B/cover_canon" $P < "$O/covers.txt" 2> "$O/canon.err" | LC_ALL=C sort > "$O/canon_all.txt" || exit 1
LC_ALL=C sort -u "$O/canon_all.txt" > "$O/orbits.txt"
n=$(wc -l < "$O/covers.txt"); u=$(wc -l < "$O/orbits.txt")
sz=$(awk '{c[NF]++} END {for (s in c) printf "%s:%d ", s, c[s]}' "$O/orbits.txt")
sh=$(sha256sum "$O/orbits.txt" | cut -c1-64)
mc=$(sed -n 's/.*minimal_covers \([0-9]*\).*/\1/p' "$O/cg.err" | tail -1); nodes=$(sed -n 's/^nodes \([0-9]*\) .*/\1/p' "$O/cg.err" | tail -1)
printf '{"p": %d, "S": %d, "covers": %d, "covergen_minimal_covers": %s, "nodes": %s, "orbits": %d, "one_cover_per_orbit": %s, "sizes": "%s", "sha256": "%s", "seconds": %d}\n' \
  $P $S $n "${mc:-null}" "${nodes:-null}" $u $([ "$n" = "$u" ] && echo true || echo false) "$sz" "$sh" $(( $(date +%s) - s0 )) | tee "$WORK/cap${S}_$P.json"
rm -f "$O/canon_all.txt" "$O/covers.txt"
