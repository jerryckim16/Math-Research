#!/bin/bash
# Census-prime replays through our cascade (replay_orbits.sh), resumable (a tag whose WORKDIR/r_<tag>.json exists is skipped).
#   run_census_replays.sh WORKDIR INPUTS_DIR
# Inputs (prepared from his packages at 331-397 and from our own orbit lists at 173-251; see the note, section 5.2):
#   xs_<q>.txt     all rows of his C1 cross-check shard (sizes 16 and 17)        -> every row replayed
#   f1_<q>.txt     300 random 16-class orbits (f = 1 family, all h bases each)    -> replayed
#   f2_<q>.txt     15-class orbits (f = 2 family): all of his at 331-397, 20 random at 173-251 -> 3,000 random bases of their expansion
#   f3_<q>.txt     3-5 random 14-class orbits (f = 3 family), 173-211                          -> 2,000 random bases of their expansion
#   all16_<q>.txt  his <= 16-class orbits (331-397)                               -> covcheck only (WORKDIR/cc16_<q>.txt)
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=$1; IN=$2; B=$WORK/bin
for q in 397 379 367 337 331; do
  [ -s "$WORK/cc16_$q.txt" ] && continue
  "$B/covcheck" 17 $q < "$IN/all16_$q.txt" > "$WORK/cc16_$q.txt"
  echo "cc16 $q rc=$? $(cat "$WORK/cc16_$q.txt")"
done
for f in f3_173 f3_179 f3_197 f3_211 f2_173 f2_179 f2_197 f2_211 f2_251 f1_173 f1_179 f1_197 f1_211 f1_251 \
         xs_397 f1_397 f2_397 xs_379 f1_379 f2_379 xs_367 f1_367 f2_367 xs_337 f1_337 f2_337 f1_331 xs_331 f2_331; do
  q=${f#*_}
  [ -s "$IN/$f.txt" ] || continue
  [ -s "$WORK/r_$f.json" ] && continue
  case $f in f3_*) nb=2000 ;; f2_*) nb=3000 ;; *) nb= ;; esac
  BASES=$nb "$HERE/replay_orbits.sh" "$WORK" $q "$IN/$f.txt" $f > /dev/null
  rc=$?
  echo "$f rc=$rc $(python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); print("pass", d["pass"], "rows", d["rows"], "bases", d["bases"], "hist", d["closing_level_hist"])' "$WORK/r_$f.json")"
done
