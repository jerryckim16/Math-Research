"""Exact census of F_q(k, p): the level-one base orbits with a retained q-lift.

notes/lonely-runner/level5.md, section 3.

Pipeline (all of level one is enumerated; this is for small k only):
  covergen (orderly: one minimal cover per unit orbit)  ->  expand (cover plus
  k - |C| arbitrary classes)  ->  qlift k p q  ->  unit-orbit canonical forms.

Usage: python3 census.py k q p [p ...]      one JSON line per prime
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)
BUILD = os.path.join(HERE, "build")
ENV = dict(os.environ, LRC_PRUNE="0", LRC_ORDERLY="1", LRC_IRR="2", LRC_ORDER="1", LRC_FINISH="1")


def build():
    os.makedirs(BUILD, exist_ok=True)
    for src, out, libs in ((os.path.join(HERE, "qlift.c"), "qlift", []),
                           (os.path.join(LR, "covergen.c"), "covergen", ["-lm"]),
                           (os.path.join(LR, "gate251", "expand.c"), "expand", [])):
        exe = os.path.join(BUILD, out)
        if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
            subprocess.run(["cc", "-O3", "-march=native", "-o", exe, src] + libs, check=True)


def fold(x, p):
    x %= p
    return min(x, p - x)


def canon(base, p):
    best = None
    for u in range(1, (p - 1) // 2 + 1):
        c = tuple(sorted(fold(u * x, p) for x in base))
        if best is None or c < best:
            best = c
    return best


def level_one(k, p):
    """All level-one bases (sorted multisets, with repeats across covers), as text lines."""
    cov = subprocess.run([os.path.join(BUILD, "covergen"), str(k), str(p)], env=ENV,
                         capture_output=True, text=True, check=True).stdout
    return subprocess.run([os.path.join(BUILD, "expand"), str(k), str(p)], input=cov,
                          capture_output=True, text=True, check=True).stdout


def qlift(k, p, q, text, exe="qlift"):
    """Returns a list of (base, lift or None) for the bases in text."""
    out = subprocess.run([os.path.join(BUILD, exe), str(k), str(p), str(q)], input=text,
                         capture_output=True, text=True, check=True).stdout.splitlines()
    bases = [tuple(sorted(fold(int(x), p) for x in ln.split())) for ln in text.splitlines() if ln.strip()]
    res = [ln for ln in out if not ln.startswith("#")]
    assert len(res) == len(bases)
    return [(b, (tuple(map(int, r.split()[1:])) if r[0] == "1" else None)) for b, r in zip(bases, res)]


def census(k, q, p):
    text = level_one(k, p)
    res = qlift(k, p, q, text)
    orbits = {}
    for b, e in res:
        if e is not None:
            orbits.setdefault(canon(b, p), (b, e))
    return {"k": k, "q": q, "p": p, "bases_with_repeats": len(res),
            "orbits": sorted(orbits), "example_lift": {" ".join(map(str, c)): [list(v[0]), list(v[1])] for c, v in sorted(orbits.items())}}


if __name__ == "__main__":
    build()
    k, q = int(sys.argv[1]), int(sys.argv[2])
    for p in map(int, sys.argv[3:]):
        r = census(k, q, p)
        print(json.dumps(r), flush=True)
