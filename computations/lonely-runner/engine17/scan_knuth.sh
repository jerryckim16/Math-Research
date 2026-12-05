#!/bin/bash
# Knuth estimates of the engine17 tree (and optionally of covergen's orderly tree)
# for a list of primes, k = 17.  Appends "p est_nodes stderr probes" lines to OUT;
# primes already present are skipped (resumable).
# Usage: [PROBES=3000] [OLD=1] [E17ENV="..."] scan_knuth.sh BIN_DIR OUT p1 p2 ...
#   BIN_DIR/e17 = engine17 (generic build), BIN_DIR/cg = covergen (generic build)
set -u
B=$1; OUT=$2; shift 2
PROBES=${PROBES:-3000}; K=${K:-17}
touch "$OUT"
for p in "$@"; do
  grep -q "^$p " "$OUT" && continue
  if [ -n "${OLD:-}" ]; then
    l=$(LRC_PRUNE=0 LRC_ORDERLY=1 LRC_IRR=2 LRC_ORDER=1 LRC_FINISH=1 "$B/cg" $K $p -1 $PROBES 1 2000000 2>&1)
    est=$(echo "$l" | sed -n 's/^knuth_estimate_nodes \([^ ]*\) stderr \([^ ]*\) .*/\1 \2/p')
    rate=$(echo "$l" | sed -n 's/.*nodes_per_sec \([^ ]*\).*/\1/p')
    echo "$p $est $PROBES $rate" >> "$OUT"
  else
    l=$(env ${E17ENV:-} "$B/e17" $K $p $PROBES 1 2>&1)
    echo "$p $(echo "$l" | sed -n 's/^E17 knuth_estimate_nodes \([^ ]*\) stderr \([^ ]*\) .*/\1 \2/p') $PROBES" >> "$OUT"
  fi
done
