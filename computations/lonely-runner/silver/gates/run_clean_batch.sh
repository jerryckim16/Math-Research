#!/bin/bash
# Replay Silver's clean-prime lists through our code (replay_clean.sh), resumable: a prime whose
# WORKDIR/c<q>/result.json exists is skipped.  Modes (chosen from his row counts, see the note):
#   rows <= 1,600,000          : every orbit replayed (full replay of the gate, given his level one);
#   1.6M < rows <= 10,000,000  : orbit count checked; 20,000 random 17-class orbits + 300 random 16-class orbits;
#   rows > 10,000,000          : no orbit count (NOORBIT); 20,000 random 17-class rows + 300 random 16-class rows.
# covcheck runs on every row in all modes.
#   run_clean_batch.sh WORKDIR EVIDENCE_DIR q1 q2 ...
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=$1; EV=$2; shift 2
for q in "$@"; do
  [ -s "$WORK/c$q/result.json" ] && continue
  rows=$(tar xzf "$EV/clean/k17_$q.tgz" -O "$q/covers.txt.ok" | sed -n 's/^rows //p')
  if [ "$rows" -le 1600000 ]; then env -u SAMPLE -u SAMPLE16 "$HERE/replay_clean.sh" "$WORK" "$EV" $q > /dev/null
  elif [ "$rows" -le 10000000 ]; then SAMPLE=20000 SAMPLE16=300 "$HERE/replay_clean.sh" "$WORK" "$EV" $q > /dev/null
  else NOORBIT=1 SAMPLE=20000 SAMPLE16=300 "$HERE/replay_clean.sh" "$WORK" "$EV" $q > /dev/null; fi
  echo "$q rows=$rows rc=$? $(python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); print("pass", d["pass"], "bases", d["bases"], "hist", d["closing_level_hist"])' "$WORK/c$q/result.json")"
  rm -f "$WORK/c$q/covers.txt.xz"
done
