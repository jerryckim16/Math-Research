"""Tier 1 at p = 251 without level one (notes/lonely-runner/enumfree17.md, section 5.1).

Input: the leaves of `TMAX=15 jointcov 17 251 1 F` (every set of at most 15
classes, containing class 1, that covers [1, h]).

  python3 tier1.py run COVERS PREFIX [JOBS] [SKIP_ORBITS_FILE]
      1. reduce the covers to unit orbits (minus those in SKIP_ORBITS_FILE);
      2. expand each orbit representative C by two classes x <= y in [1, h];
         every base containing a 15-cover is, up to units, one of these;
      3. test each expansion for a retained 3-lift with lift1 (Lemma M);
         by Proposition T these are exactly the tier-1 bases of F_{2,3}(251);
      writes PREFIX.orbits (cover orbits done), PREFIX.found (base orbits
      with a retained 3-lift), PREFIX.json (counts, time).
  python3 tier1.py compare PREFIX [PREFIX ...]
      4. compare the union with the bases of the production file
         gate251/results/level_ge9_bases.jsonl.gz that contain a 15-cover
         whose orbit was processed; writes results/p251_tier1.txt and
         results/p251_cover15_orbits.txt.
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
LIFT1 = os.environ.get("LIFT1", os.path.join(HERE, "build", "lift1"))
TMP = os.environ.get("TIER1_TMP", "/tmp")


def nmask(v):
    m = 0
    for a in range(1, H + 1):
        x = a * v % P
        if 18 * min(x, P - x) < P:
            m |= 1 << (a - 1)
    return m


NM = {v: nmask(v) for v in range(1, H + 1)}
FULL = (1 << H) - 1


def covers15(b):
    """All 15-subsets of the support of b that cover [1, h]."""
    out = []
    for c in itertools.combinations(sorted(set(b)), 15):
        m = 0
        for v in c:
            m |= NM[v]
        if m == FULL:
            out.append(c)
    return out


def run(covfile, prefix, jobs, skipfile):
    leaves = read_leaves(covfile)
    assert all(r == 2 and len(c) == 15 for r, c in leaves)
    skip = set()
    if skipfile:
        skip = set(tuple(map(int, l.split())) for l in open(skipfile) if l.strip())
    orbits = sorted(set(canon(c, P) for _, c in leaves) - skip)
    t0 = time.time()
    files = []
    for i in range(jobs):
        fn = os.path.join(TMP, "tier1_%s_%d.txt" % (os.path.basename(prefix), i))
        with open(fn, "w") as f:
            for c in orbits[i::jobs]:
                for x, y in itertools.combinations_with_replacement(range(1, H + 1), 2):
                    f.write(" ".join(map(str, sorted(list(c) + [x, y]))) + "\n")
        files.append(fn)
    procs = [subprocess.Popen("nice %s %d %d 3 < %s" % (LIFT1, K, P, fn), shell=True, stdout=subprocess.PIPE, text=True)
             for fn in files]
    outs = [pr.communicate()[0].split() for pr in procs]
    secs = time.time() - t0
    nb, found = 0, set()
    for fn, o in zip(files, outs):
        lines = open(fn).readlines()
        assert len(lines) == len(o)
        nb += len(lines)
        for line, bit in zip(lines, o):
            if bit == "1":
                found.add(canon(list(map(int, line.split())), P))
        os.remove(fn)
    with open(prefix + ".orbits", "w") as f:
        for c in orbits:
            f.write(" ".join(map(str, c)) + "\n")
    with open(prefix + ".found", "w") as f:
        for c in sorted(found):
            f.write(" ".join(map(str, c)) + "\n")
    rec = {"cover_orbits": len(orbits), "expanded_bases": nb, "found_orbits": len(found), "lift1_wall_s": round(secs)}
    json.dump(rec, open(prefix + ".json", "w"))
    print(json.dumps(rec))


def compare(prefixes):
    done, found, nb, secs = set(), set(), 0, 0
    for pr in prefixes:
        done |= set(tuple(map(int, l.split())) for l in open(pr + ".orbits") if l.strip())
        found |= set(tuple(map(int, l.split())) for l in open(pr + ".found") if l.strip())
        r = json.load(open(pr + ".json"))
        nb += r["expanded_bases"]
        secs += r["lift1_wall_s"]
    prod, prod_all = set(), set()
    for line in gzip.open(os.path.join(HERE, "..", "gate251", "results", "level_ge9_bases.jsonl.gz"), "rt"):
        b = json.loads(line)["base"]
        cs = covers15(b)
        if cs:
            o = canon(b, P)
            prod_all.add(o)
            if any(canon(c, P) in done for c in cs):
                prod.add(o)
    rec = {"cover15_orbits_processed": len(done), "expanded_bases": nb, "lift1_wall_s": secs,
           "tier1_orbits_found": len(found), "tier1_orbits_production_restricted": len(prod),
           "tier1_orbits_production_all": len(prod_all), "equal": found == prod,
           "found_minus_prod": len(found - prod), "prod_minus_found": len(prod - found)}
    print(json.dumps(rec))
    with open(os.path.join(HERE, "results", "p251_tier1.txt"), "w") as f:
        f.write(json.dumps(rec) + "\n")
    with open(os.path.join(HERE, "results", "p251_cover15_orbits.txt"), "w") as f:
        for c in sorted(done):
            f.write(" ".join(map(str, c)) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 2,
            sys.argv[5] if len(sys.argv) > 5 else None)
    else:
        compare(sys.argv[2:])
