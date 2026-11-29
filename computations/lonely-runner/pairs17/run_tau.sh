#!/bin/bash
# run_tau.sh BINDIR OUTDIR K N BUDGET NSH DEPTH LO HI [JOBS]
# Exhaustive search for a joint cover with at most BUDGET classes at modulus N
# (threshold 1/(K+1)), cut into NSH shards at prefix depth DEPTH; runs shards
# LO..HI, JOBS (default 2) at a time.  One JSON line per finished shard in
# OUTDIR/tau_K_N_bBUDGET.jsonl.  JF_SINGLE, JF_DUAL, JF_SB are passed on to
# jfast and recorded.  tau_joint(N) > BUDGET iff all NSH shards are
# present and every one has "leaves": 0  (check with tau_check.py).
B=$1; O=$2; K=$3; N=$4; BUD=$5; NSH=$6; D=$7; LO=$8; HI=$9; JOBS=${10:-2}
mkdir -p "$O"
F="$O/tau_${K}_${N}_b${BUD}.jsonl"
touch "$F"
export B K N BUD NSH D F
one() {
  i=$1
  grep -q "\"shard\": $i," "$F" && return 0
  s=$(date +%s)
  out=$(JF_MODE=tau JF_BUDGET=$BUD JF_NSH=$NSH JF_SHARD=$i JF_DEPTH=$D "$B/jfast" $K $N 2>&1) || { echo "shard $i failed" >&2; return 1; }
  echo "${out%\}}, \"seconds\": $(( $(date +%s) - s ))}" >> "$F"
}
export -f one
seq "$LO" "$HI" | xargs -P "$JOBS" -I{} bash -c 'one {}'
echo "done $LO..$HI: $(wc -l < "$F") of $NSH shards in $F"
