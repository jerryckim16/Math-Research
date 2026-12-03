"""Heights of the hard bases (closing level >= 9, i.e. F_{2,3}) at two gate primes.

A base b mod p has HEIGHT  min over units u of max_i |u b_i|  (centred residues);
the attaining sorted tuple of absolute values is its minimal integer pattern.
If the hard bases were reductions of a p-independent list of integer tuples,
the same patterns would occur at 251 and at 269.  This script measures that.

Usage: python3 hardheight.py P FILE.jsonl.gz [P2 FILE2.jsonl.gz]
"""
import gzip
import json
import sys

import numpy as np


def heights(p, B):
    """(best, arg): least max_i |u b_i| over units u, and a unit attaining it."""
    B = np.asarray(B, dtype=np.int64)
    best = np.full(len(B), p, dtype=np.int64)
    arg = np.zeros(len(B), dtype=np.int64)
    for x in range(1, (p - 1) // 2 + 1):
        y = (B * x) % p
        y = np.minimum(y, p - y).max(axis=1)
        m = y < best
        best[m] = y[m]
        arg[m] = x
    return best, arg


def patterns(p, path):
    bases = sorted({tuple(json.loads(l)["base"]) for l in gzip.open(path, "rt")})
    B = np.array(bases, dtype=np.int64)
    best, arg = heights(p, B)
    pats = {}
    for b, x in zip(B, arg):
        y = (b * x) % p
        pat = tuple(sorted(int(min(v, p - v)) for v in y))
        pats[pat] = pats.get(pat, 0) + 1
    return bases, best, pats


def main(argv):
    out = {}
    allp = []
    for i in range(1, len(argv), 2):
        p = int(argv[i])
        bases, best, pats = patterns(p, argv[i + 1])
        qs = np.percentile(best, [0, 1, 10, 50, 90, 100]).tolist()
        out[p] = {"bases": len(bases), "min_patterns": len(pats),
                  "height_min_p1_p10_p50_p90_max": qs,
                  "height_le_30": int((best <= 30).sum()),
                  "height_le_60": int((best <= 60).sum())}
        allp.append(set(pats))
    if len(allp) == 2:
        common = sorted(allp[0] & allp[1])
        out["common_patterns"] = [list(c) for c in common]
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv)
