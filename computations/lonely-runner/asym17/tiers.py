"""Tier split of the hard bases at a gate prime (enumfree17.md, section 5).

Tier 1: the base contains a cover by at most k-2 classes (so two entries are
free).  Tier 2: the rest.  Also prints the heights of the (k-2)-covers found
inside tier-1 bases: are the small covers reductions of small integer tuples?

Usage: python3 tiers.py P FILE.jsonl.gz
"""
import gzip
import json
import sys
from itertools import combinations

import numpy as np

from hardheight import heights


def cover_mask(v, p, k):
    h = (p - 1) // 2
    m = 0
    for a in range(1, h + 1):
        y = a * v % p
        if (k + 1) * min(y, p - y) < p:
            m |= 1 << (a - 1)
    return m


def tiers(p, bases, k=17):
    h = (p - 1) // 2
    full = (1 << h) - 1
    masks = {v: cover_mask(v, p, k) for v in range(1, h + 1)}
    t1, small = 0, set()
    for b in bases:
        ms = [masks[v] for v in b]
        hit = False
        for i, j in combinations(range(k), 2):
            u = 0
            for t in range(k):
                if t != i and t != j:
                    u |= ms[t]
            if u == full:
                hit = True
                small.add(tuple(sorted(set(b[t] for t in range(k) if t != i and t != j))))
        t1 += hit
    return t1, sorted(small)


if __name__ == "__main__":
    p = int(sys.argv[1])
    bases = sorted({tuple(json.loads(l)["base"]) for l in gzip.open(sys.argv[2], "rt")})
    t1, small = tiers(p, bases)
    full = [c for c in small if len(c) == 15]
    best, _ = heights(p, np.array(full)) if full else ([], None)
    print(json.dumps({"p": p, "hard_bases": len(bases), "tier1": t1, "tier2": len(bases) - t1,
                      "distinct_small_covers_inside": len(small),
                      "cover15_height_min_median_max": [int(min(best)), int(np.median(best)), int(max(best))] if len(best) else None}))
