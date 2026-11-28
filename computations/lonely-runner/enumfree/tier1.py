"""Tier 1 at p = 251 without level one (notes/lonely-runner/enumfree17.md, section 5.1).

Input: the leaves of `TMAX=15 jointcov 17 251 1 F` (every set of at most 15
classes, containing class 1, that covers [1, h]).  Steps:

1. reduce the covers to unit orbits (results/p251_cover15_orbits.txt);
2. expand each orbit representative C by two classes x <= y (all of [1, h]);
   every base containing a 15-cover is, up to units, one of these;
3. test each expansion for a retained 3-lift with lift1 (Lemma M), using
   JOBS processes; by Proposition T these are exactly the tier-1 bases of
   F_{2,3}(251);
4. reduce to orbits and compare with the bases of the production file
   gate251/results/level_ge9_bases.jsonl.gz that contain a 15-cover.

Usage: python3 tier1.py COVERS_FILE [LIFT1_BINARY] [JOBS]
"""
import gzip
import itertools
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from expand_leaves import canon, read_leaves  # noqa: E402

P, H, K = 251, 125, 17


def nmask(v):
    m = 0
    for a in range(1, H + 1):
        x = a * v % P
        if 18 * min(x, P - x) < P:
            m |= 1 << (a - 1)
    return m


NM = {v: nmask(v) for v in range(1, H + 1)}
FULL = (1 << H) - 1


def has15(b):
    s = sorted(set(b))
    for c in itertools.combinations(s, 15):
        m = 0
        for v in c:
            m |= NM[v]
        if m == FULL:
            return True
    return False


def main():
    covfile = sys.argv[1]
    lift1 = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "build", "lift1")
    jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    leaves = read_leaves(covfile)
    assert all(r == 2 and len(c) == 15 for r, c in leaves)
    orbits = sorted(set(canon(c, P) for _, c in leaves))
    with open(os.path.join(HERE, "results", "p251_cover15_orbits.txt"), "w") as f:
        for c in orbits:
            f.write(" ".join(map(str, c)) + "\n")
    t0 = time.time()
    chunks = [orbits[i::jobs] for i in range(jobs)]
    outs = []
    tmpdir = os.environ.get("TIER1_TMP", "/tmp")
    files = []
    for i, ch in enumerate(chunks):
        fn = os.path.join(tmpdir, "tier1_in%d.txt" % i)
        with open(fn, "w") as f:
            for c in ch:
                for x, y in itertools.combinations_with_replacement(range(1, H + 1), 2):
                    f.write(" ".join(map(str, sorted(list(c) + [x, y]))) + "\n")
        files.append(fn)
    procs = [subprocess.Popen("nice %s %d %d 3 < %s" % (lift1, K, P, fn), shell=True, stdout=subprocess.PIPE, text=True) for fn in files]
    for pr in procs:
        outs.append(pr.communicate()[0].split())
    nbases = 0
    found = set()
    for fn, o in zip(files, outs):
        with open(fn) as f:
            lines = f.readlines()
        assert len(lines) == len(o)
        nbases += len(lines)
        for line, bit in zip(lines, o):
            if bit == "1":
                found.add(canon(list(map(int, line.split())), P))
        os.remove(fn)
    secs = time.time() - t0
    prod = set()
    for line in gzip.open(os.path.join(HERE, "..", "gate251", "results", "level_ge9_bases.jsonl.gz"), "rt"):
        b = json.loads(line)["base"]
        if has15(b):
            prod.add(canon(b, P))
    rec = {"cover15_orbits": len(orbits), "cover15_leaves": len(leaves), "expanded_bases": nbases,
           "tier1_orbits_found": len(found), "tier1_orbits_production": len(prod),
           "equal": found == prod, "found_minus_prod": len(found - prod), "prod_minus_found": len(prod - found),
           "lift1_wall_seconds": round(secs)}
    print(json.dumps(rec))
    with open(os.path.join(HERE, "results", "p251_tier1.txt"), "w") as f:
        f.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main()
