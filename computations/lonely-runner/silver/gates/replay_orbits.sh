#!/bin/bash
# Run a list of minimal covers (one per line) through OUR level-one -> cascade pipeline of gate251, at K = 17:
#   covcheck (ours: every row is a minimal cover) ; expand (every base containing the cover) | xcascq 2 | xcascq 3,3,2,2
#
#   [BASES=n] [SEED=s] replay_orbits.sh WORKDIR P COVERS_FILE TAG     -> WORKDIR/r_<TAG>.json ; exit 0 iff it passes
# BASES=n: only n random bases (fixed seed) of the expanded list go through the cascade (for the f >= 2 families at small
# primes, whose bases carry repeated classes and close only at level 9 or later).
# "passes": every row is a minimal cover, the pipeline exits 0, the stage counts chain up, and no base is open,
# capped or has a level-one witness.  Used on rows taken from Silver's packages (data only).
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
LR=$(cd "$HERE/../.." && pwd)
WORK=$1; P=$2; IN=$3; TAG=$4; K=17
B=$WORK/bin; mkdir -p "$B"
[ -x "$B/covcheck" ] || gcc -O2 -o "$B/covcheck" "$HERE/covcheck.c" || exit 2
[ -x "$B/expand" ] || gcc -O2 -o "$B/expand" "$LR/gate251/expand.c" || exit 2
[ -x "$B/xcascq" ] || gcc -O2 -o "$B/xcascq" "$LR/gate251/xcascq.c" || exit 2
D=$WORK/r_$TAG; mkdir -p "$D"
"$B/covcheck" $K $P < "$IN" > "$D/covcheck.txt"; cc=$?
( set -o pipefail
  "$B/expand" $K $P < "$IN" 2> "$D/ex.err" \
  | if [ -n "${BASES:-}" ]; then shuf -n "$BASES" --random-source=<(yes "${SEED:-1}"); else cat; fi \
  | XC_QUIET=1 "$B/xcascq" $K $P 2 2> "$D/x1.err" \
  | XC_QUIET=1 XC_LOG="$D/log_ge9.jsonl" XC_LOGMIN=9 "$B/xcascq" $K $P 3,3,2,2 > "$D/open2.txt" 2> "$D/x2.err" ); prc=$?
python3 -I - "$P" "$TAG" "$cc" "$prc" "$(cat "$D/covcheck.txt")" "$(grep EXPAND "$D/ex.err")" "$(grep XCSUM "$D/x1.err")" "$(grep XCSUM "$D/x2.err")" "$(wc -l < "$D/open2.txt")" "$(wc -l < "$IN")" "${BASES:-}" > "$WORK/r_$TAG.json" <<'PY'
import json, sys
a = sys.argv[1:]
def xs(l):
    f = l.split(); d = {f[i]: int(f[i + 1]) for i in range(1, 9, 2)}
    d["hist"] = {t.split(":")[0]: int(t.split(":")[1]) for t in f[f.index("hist") + 1:]} if "hist" in f else {}
    return d
x1, x2 = xs(a[6]), xs(a[7]); ex = a[5].split()
bases_all = int(ex[ex.index("bases") + 1])
bases = min(bases_all, int(a[10])) if a[10] else bases_all     # bases sent through the cascade
hist = {"2": x1["bases"] - x1["open"]}
for k_, v in x2["hist"].items(): hist[k_] = hist.get(k_, 0) + v
r = dict(p=int(a[0]), tag=a[1], rows=int(a[9]), covcheck=a[4], bases=bases, bases_expanded=bases_all, sample_bases=a[10] or "all", x2_open=x1["open"], open=x2["open"], capped=x1["capped"] + x2["capped"],
         lvl1_witness=x1["lvl1_witness"], closing_level_hist=hist)
r["pass"] = (a[2] == "0" and a[3] == "0" and x1["bases"] == bases and x2["bases"] == x1["open"] and x2["open"] == 0 and int(a[8]) == 0
             and r["capped"] == 0 and r["lvl1_witness"] == 0 and sum(hist.values()) == bases)
print(json.dumps(r, sort_keys=True))
PY
cat "$WORK/r_$TAG.json"
grep -q '"pass": true' "$WORK/r_$TAG.json"
