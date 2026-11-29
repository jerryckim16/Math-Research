"""The neighbourhood of the tight orbit: every base that shares at least k - r
classes with (1, ..., k), for small r, tested for retained lifts.

notes/lonely-runner/level5.md, section 5.5.  Exact; no level one is enumerated.

For a prime p, the bases "(1..k) with r classes replaced by arbitrary classes
of [1, h]" are listed directly (cover test with bitmasks), then tested with
qlift at level 5; the ones with a retained 5-lift are also tested at levels 2
and 3.

Usage: python3 neighbours.py k r p [p ...]        one JSON line per prime
"""
import itertools
import json
import sys
import time

import census


def neighbours(k, p, r):
    """Sorted list of the distinct bases with at least k - r classes among 1..k (as a sub-multiset)."""
    h = (p - 1) // 2
    cov = [0] * (h + 1)
    for c in range(1, h + 1):
        m = 0
        for a in range(1, h + 1):
            y = a * c % p
            if (k + 1) * min(y, p - y) < p:
                m |= 1 << a
        cov[c] = m
    full = sum(1 << a for a in range(1, h + 1))
    out = set()

    def complete(rest, U, left):
        # all ways to add `left` classes that cover U (first class: a coverer of the lowest uncovered time)
        if left == 1:
            for d in range(1, h + 1):
                if U & ~cov[d] == 0:
                    out.add(tuple(sorted(rest + [d])))
            return
        if U == 0:
            first = range(1, h + 1)
        else:
            a = (U & -U).bit_length() - 1
            first = [c for c in range(1, h + 1) if cov[c] >> a & 1]
        for c in first:
            complete(rest + [c], U & ~cov[c], left - 1)

    for drop in itertools.combinations(range(1, k + 1), r):
        rest = [x for x in range(1, k + 1) if x not in drop]
        U = full
        for x in rest:
            U &= ~cov[x]
        complete(rest, U, r)
    return sorted(out)


def run(k, r, p):
    t0 = time.time()
    bases = neighbours(k, p, r)
    text = "".join(" ".join(map(str, b)) + "\n" for b in bases)
    res5 = census.qlift(k, p, 5, text)
    pos = [b for b, e in res5 if e is not None]
    rec = {"k": k, "r": r, "p": p, "bases": len(bases), "with_5_lift": [list(b) for b in pos]}
    if pos:
        text = "".join(" ".join(map(str, b)) + "\n" for b in pos)
        r2 = census.qlift(k, p, 2, text)
        r3 = census.qlift(k, p, 3, text)
        rec["with_2_3_5_lifts"] = [list(b) for (b, e2), (_, e3) in zip(r2, r3) if e2 is not None and e3 is not None]
    else:
        rec["with_2_3_5_lifts"] = []
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


if __name__ == "__main__":
    census.build()
    k, r = int(sys.argv[1]), int(sys.argv[2])
    for p in map(int, sys.argv[3:]):
        print(json.dumps(run(k, r, p)), flush=True)
