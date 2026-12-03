#!/bin/bash
# Replay one of Silver's clean-prime level-one lists through OUR code (data only; none of his code is run).
#
#   [SAMPLE=n] [SAMPLE16=m] [SEED=s] replay_clean.sh WORKDIR EVIDENCE_DIR q
#
#  1. covers.txt.xz is read out of evidence/clean/k17_<q>.tgz (tar, data only) into WORKDIR/c<q>/;
#  2. covcheck (ours): every row is a minimal cover at K = 17, classes distinct and in range;
#  3. cover_canon (ours, gate251/cover_canon.c) | sort -u: the unit orbits; their number by size is
#     compared with the "K-row orbits" / "(K-1)-row orbits" that his gatek2 summary states;
#  4. the orbits (all of them, or SAMPLE random 17-class and SAMPLE16 random 16-class ones) go through OUR production pipeline of gate251:
#     expand (all bases containing the cover) | xcascq chain 2 | xcascq chain 3,3,2,2;
#     the XCSUM lines give the bases, the closing-level histogram, open and capped bases.
# Writes WORKDIR/c<q>/result.json.  Exit 0 iff steps 2-4 pass and no base is open or capped.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
LR=$(cd "$HERE/../.." && pwd)
WORK=$1; EV=$2; q=$3; K=17
B=$WORK/bin; mkdir -p "$B" "$WORK/c$q"
[ -x "$B/covcheck" ] || gcc -O2 -o "$B/covcheck" "$HERE/covcheck.c" || exit 2
[ -x "$B/cover_canon" ] || gcc -O2 -o "$B/cover_canon" "$LR/gate251/cover_canon.c" || exit 2
[ -x "$B/expand" ] || gcc -O2 -o "$B/expand" "$LR/gate251/expand.c" || exit 2
[ -x "$B/xcascq" ] || gcc -O2 -o "$B/xcascq" "$LR/gate251/xcascq.c" || exit 2
D=$WORK/c$q; cd "$D" || exit 2
tar xzf "$EV/clean/k17_$q.tgz" -O "$q/covers.txt.xz" > covers.txt.xz || exit 2
tar xzf "$EV/clean/k17_$q.tgz" -O "$q/gate/summary.txt" > gate_summary.txt || exit 2
xz -dc covers.txt.xz | "$B/covcheck" $K $q > covcheck.txt; cc=$?
s17=$(sed -n 's/.*K-row orbits=\([0-9]*\).*/\1/p' gate_summary.txt); s16=$(sed -n 's/.*(K-1)-row orbits=\([0-9]*\).*/\1/p' gate_summary.txt)
pick() {  # pick N FILE: all lines, or N random ones (fixed seed)
  if [ -n "$1" ]; then shuf -n "$1" --random-source=<(yes "${SEED:-1}") "$2"; else cat "$2"; fi; }
if [ "${NOORBIT:-0}" = 1 ]; then
  # large lists: no orbit count; the sample is drawn from his rows directly (rows may repeat an orbit)
  o17=-1; o16=-1; oo=0
  xz -dc covers.txt.xz | awk 'NF==17' | shuf -n "${SAMPLE:?NOORBIT needs SAMPLE}" --random-source=<(yes "${SEED:-1}") > o17.txt
  xz -dc covers.txt.xz | awk 'NF!=17' > o16.txt
else
  xz -dc covers.txt.xz | "$B/cover_canon" $q 2> canon.err | LC_ALL=C sort -u > orbits.txt || exit 2
  o17=$(awk 'NF==17' orbits.txt | wc -l); o16=$(awk 'NF==16' orbits.txt | wc -l); oo=$(awk 'NF<16' orbits.txt | wc -l)
  awk 'NF==17' orbits.txt > o17.txt; awk 'NF!=17' orbits.txt > o16.txt
fi
LABEL="${SAMPLE:-all}/${SAMPLE16:-all}"; [ "${NOORBIT:-0}" = 1 ] && { LABEL="rows:$LABEL"; SAMPLE=""; }   # o17.txt is already the sample
{ pick "${SAMPLE:-}" o17.txt; pick "${SAMPLE16:-}" o16.txt; } > input.txt
nin=$(wc -l < input.txt)
( set -o pipefail
  "$B/expand" $K $q < input.txt 2> ex.err \
  | XC_QUIET=1 "$B/xcascq" $K $q 2 2> x1.err \
  | XC_QUIET=1 XC_LOG="$D/log_ge9.jsonl" XC_LOGMIN=9 "$B/xcascq" $K $q 3,3,2,2 > open2.txt 2> x2.err ); prc=$?
x1=$(grep XCSUM x1.err); x2=$(grep XCSUM x2.err); ex=$(grep EXPAND ex.err)
python3 -I - "$q" "$cc" "$prc" "$o17" "$o16" "$oo" "${s17:-}" "${s16:-}" "$nin" "$LABEL" "$(cat covcheck.txt)" "$ex" "$x1" "$x2" "$(wc -l < open2.txt)" > result.json <<'PY'
import json, sys
a = sys.argv[1:]
def xs(l):
    f = l.split(); d = {f[i]: int(f[i + 1]) for i in range(1, 9, 2)}
    d["hist"] = {t.split(":")[0]: int(t.split(":")[1]) for t in f[f.index("hist") + 1:]} if "hist" in f else {}
    return d
x1, x2 = xs(a[12]), xs(a[13])
ex = a[11].split()
bases = int(ex[ex.index("bases") + 1])
hist = {"2": x1["bases"] - x1["open"]}
for k_, v in x2["hist"].items(): hist[k_] = hist.get(k_, 0) + v
r = dict(q=int(a[0]), covcheck=a[10], covcheck_rc=int(a[1]), pipeline_rc=int(a[2]), our_orbits17=int(a[3]), our_orbits16=int(a[4]), our_orbits_lt16=int(a[5]),
         his_orbits17=int(a[6] or -1), his_orbits16=int(a[7] or -1), orbits_replayed=int(a[8]), sample=a[9], bases=bases,
         x2_bases=x1["bases"], x2_open=x1["open"], x3_bases=x2["bases"], x3_open=x2["open"], capped=x1["capped"] + x2["capped"],
         lvl1_witness=x1["lvl1_witness"], closing_level_hist=hist, open_after_all=int(a[14]))
r["orbits_match"] = None if r["our_orbits17"] < 0 else (r["our_orbits17"], r["our_orbits16"], r["our_orbits_lt16"]) == (r["his_orbits17"], r["his_orbits16"], 0)
r["pass"] = r["covcheck_rc"] == 0 and r["pipeline_rc"] == 0 and r["orbits_match"] is not False and r["x2_bases"] == bases and r["x3_bases"] == r["x2_open"] \
    and r["x3_open"] == 0 and r["open_after_all"] == 0 and r["capped"] == 0 and r["lvl1_witness"] == 0 and sum(hist.values()) == bases
print(json.dumps(r, sort_keys=True))
PY
cat result.json
grep -q '"pass": true' result.json
