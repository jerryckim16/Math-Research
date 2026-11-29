"""Level 5 on the sampled level-one bases of midp17 (notes/lonely-runner/level5.md, section 6).

For each prime p, read midp17/results/<PREFIX>_p<p>.jsonl.gz (random level-one
orbits from the ladder sampler, with their closing level along a chain) and
test the bases for a retained 5-lift with qlift.  Prints one JSON line per
prime, with the counts split by the closing level recorded in the file.

Usage: python3 samples.py p [p ...]
Env:   PREFIX=big2 (default; 5,000 orbits per prime, chain "2") or ad3322
       (600 orbits, chain 3,3,2,2); SKIP=3 drops the bases that closed at
       level 3 (no retained 3-lift); CAP=n tests at most n bases per prime.
"""
import collections
import gzip
import json
import os
import sys
import time

import census

HERE = os.path.dirname(os.path.abspath(__file__))
MID = os.path.join(os.path.dirname(HERE), "midp17", "results")


def covers(base, p, k=17):
    h = (p - 1) // 2
    return all(any((k + 1) * min(a * v % p, p - a * v % p) < p for v in base) for a in range(1, h + 1))


def has_cover_of_size(base, p, s, k=17):
    """True iff some s coordinates of the base cover (exact, by DFS on the uncovered time)."""
    h = (p - 1) // 2
    cls = sorted(set(base))
    masks = []
    for v in cls:
        m = 0
        for a in range(1, h + 1):
            if (k + 1) * min(a * v % p, p - a * v % p) < p:
                m |= 1 << a
        masks.append(m)
    full = sum(1 << a for a in range(1, h + 1))

    def rec(cur, left):
        if cur == full:
            return True
        if left == 0:
            return False
        a = ((full & ~cur) & -(full & ~cur)).bit_length() - 1
        return any(rec(cur | m, left - 1) for m in masks if m >> a & 1)

    return rec(0, s)


def run(p):
    prefix = os.environ.get("PREFIX", "big2")
    recs = [json.loads(x) for x in gzip.open(os.path.join(MID, f"{prefix}_p{p}.jsonl.gz"), "rt")]
    recs = [r for r in recs if not r.get("lvl1_witness")]
    skip = os.environ.get("SKIP", "")
    late = [r for r in recs if str(r.get("empty_at")) != skip]
    cap = int(os.environ.get("CAP", "0"))
    if cap:
        late = late[:cap]
    t0 = time.time()
    res = census.qlift(17, p, 5, "".join(" ".join(map(str, r["base"])) + "\n" for r in late))
    sec = time.time() - t0
    by = collections.Counter()
    pos = collections.Counter()
    pos12 = 0
    for r, (b, e) in zip(late, res):
        lv = str(r.get("empty_at"))
        by[lv] += 1
        if e is not None:
            pos[lv] += 1
            pos12 += has_cover_of_size(b, p, 12)
    return {"p": p, "file": prefix, "sampled": len(recs), "tested": len(late), "tested_by_closing_level": dict(by),
            "with_retained_5_lift_by_closing_level": dict(pos), "of_those_containing_a_12_cover": pos12,
            "qlift_seconds": round(sec, 1),
            "recorded_cascade_seconds_of_tested": round(sum(r.get("sec", 0) for r in late), 1)}


if __name__ == "__main__":
    census.build()
    for p in map(int, sys.argv[1:]):
        print(json.dumps(run(p)), flush=True)
