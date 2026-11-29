"""Low-height census: the bases with all classes in [1, H], and their retained lifts.

notes/lonely-runner/level5.md, section 5.  No level one is enumerated.

  lowheight k p H   ->  covering sets T of at most k classes of [1, H]
  expansion         ->  every k-multiset "T plus k - |T| classes of [1, H]", repeats removed
  qlift             ->  filter by a retained lift at each level of LEVELS, in order

Usage: python3 lowheight.py k p H [levels, default 5]      e.g.  ... 17 251 60 2,3,5
Prints one JSON line: counts after each level and the surviving bases.
"""
import itertools
import json
import os
import subprocess
import sys
import time

import census

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = census.BUILD


def build():
    census.build()
    exe = os.path.join(BUILD, "lowheight")
    src = os.path.join(HERE, "lowheight.c")
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        subprocess.run(["cc", "-O3", "-march=native", "-o", exe, src], check=True)


def low_bases(k, p, H, exe="lowheight"):
    """(sorted list of the distinct bases with classes in [1, H], number of leaves, nodes)."""
    r = subprocess.run([os.path.join(BUILD, exe), str(k), str(p), str(H)], capture_output=True, text=True, check=True)
    H = min(H, (p - 1) // 2)
    out = set()
    leaves = 0
    for ln in r.stdout.splitlines():
        T = tuple(map(int, ln.split()))
        leaves += 1
        for extra in itertools.combinations_with_replacement(range(1, H + 1), k - len(T)):
            out.add(tuple(sorted(T + extra)))
    nodes = int(r.stderr.split("nodes")[1].split()[0])
    return sorted(out), leaves, nodes


def run(k, p, H, levels):
    t0 = time.time()
    bases, leaves, nodes = low_bases(k, p, H)
    rec = {"k": k, "p": p, "H": H, "levels": levels, "nodes": nodes, "leaves": leaves, "bases": len(bases), "after": []}
    cur = bases
    for q in levels:
        res = census.qlift(k, p, q, "".join(" ".join(map(str, b)) + "\n" for b in cur)) if cur else []
        cur = [b for b, e in res if e is not None]
        rec["after"].append(len(cur))
    rec["survivors"] = cur[:200]
    rec["survivor_orbits"] = sorted({census.canon(b, p) for b in cur})[:200]
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


if __name__ == "__main__":
    build()
    k, p, H = map(int, sys.argv[1:4])
    levels = [int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "5").split(",")]
    print(json.dumps(run(k, p, H, levels)), flush=True)
