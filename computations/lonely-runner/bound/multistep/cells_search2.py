"""Guided search for the covers behind a cell certificate (cells.py), for
certificates that use the shift lemma (section 10 of
notes/lonely-runner/silver-bound-reconstruction.md).

    python3 cells_search2.py NAME T D_NAME LOWER_1 LOWER_2 ... [--limit N] [--procs P]

writes cells_cert/NAME.json.gz with the chain  flag bound > LOWER_1 > ... > T
(T is appended if it is not the last value), "shift": true and "pieces": 12.

Everything here is floating point and nothing is trusted: `python3 cells.py
NAME` re-checks every leaf with exact and interval arithmetic.

What is different from cells_search.py.  With the shift lemma the cascade of
section 6 starts easily, and what is left is the *floor* of a cell: the
bound it gives when every class is excluded.  The floor is loose in a wide
cell because the product bound and the radii are worst at opposite ends of
the block intervals.  `pfloor` is a cheap lower estimate of the floor (the
binding scenario of section 4.3 only, the fastest sets only).  A split is
chosen among the mean splits of all blocks and the rank splits followed by a
mean split, by the smallest sum over the children of the excess of `pfloor`
over the target; cells.fev (the full floating-point closure) is only called
when `pfloor` is below the target.  When the floor is not the obstacle the
old rule cells.choose_split is used.
"""
import gzip
import json
import math
import multiprocessing as mp
import os
import sys
import time
from fractions import Fraction as Fr

import cells as C
import multistep as M

N, NF = C.N, C.NF
DIVISORS = {"lcm": M.LCM18, "d7": M.D7, "d74": M.D74}
_g = 1.0 / (N + 1)
THETAS = (0.0, 0.25, 0.5, 0.75, 1.0)
FINE = 12                       # pieces in the dynamic programme (cells.RCell, fine mode)
LAYERS = C.LAYER_COUNTS          # numbers of layers of Sigma tried on a leaf
TOP = 3                         # candidates re-ranked with the full closure
PROGRESS = 2000                 # print a line to stderr every so many nodes (0: never)
HOPE = 4.0                      # pfloor above the target by more than this: do not call fev


def _mid(a, b):
    """Split point of [a, b]: the midpoint in the metric of cells._tau."""
    fa, fb = float(a), float(b)
    lo, hi = fa, fb
    t = (C._tau(fa) + C._tau(fb)) / 2
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if C._tau(m) < t else (lo, m)
    return C._nice((lo + hi) / 2, a, b)


def pfloor(cell):
    """Cheap estimate (from below, up to rounding) of the bound that
    cells.fev gives in the cell when every class is excluded."""
    G = len(cell)
    gr = []
    for i, (s, a, b) in enumerate(cell):
        al, bu = C.neighbours(cell, i)
        gr.append((s, float(a), float(b), float(al), float(bu)))
    xa = [C._x(g[1]) for g in gr]
    xb = [C._x(g[2]) for g in gr]
    Shi = 0.5 + sum(g[0] * v for g, v in zip(gr, xb))
    Slo = 0.5 + sum(g[0] * v for g, v in zip(gr, xa))
    half = min(0.5 * (sum(g[0] * C._J(*g) for g in gr) - N * math.log(2 * Slo)), C._HALFG)
    # (Q, X) for the top r ranks, with every whole block at the same relative
    # position th of its mean interval (a lower estimate of the maximum over
    # the pieces of cells.fev)
    best = {}
    for th in THETAS:
        Qt, Xt = [0.0], [0.0]
        accQ = accX = 0.0
        for (s, a, b, al, bu), va, vb in zip(gr, xa, xb):
            qb, qal, xal, xbu = C._q(b), C._q(al), C._x(al), C._x(bu)
            for c in range(1, s):
                tl, tu = C.trange(s, va, vb, xal, xbu, c)
                if tu < tl:
                    tu = tl
                Qt.append(accQ + min(c * C._qx(tu / c), s * qb - (s - c) * qal))
                Xt.append(accX + tu)
            mu = va + th * (vb - va)
            accQ += s * min(C._qx(mu), qb)
            accX += s * mu
            Qt.append(accQ)
            Xt.append(accX)
        for j in range(1, N - 1):
            k = N - j + 1
            m = min(2, j)
            v = Qt[k] * min(m, 2 - Xt[k] / Shi) if k <= NF else 0.0
            v = max(v, (Qt[k - 1] + 2) * min(m, 2 - (Xt[k - 1] + 0.5) / Shi))
            if v > best.get(j, 0.0):
                best[j] = v
    Rs = {}
    for j in range(1, N - 1):
        v = min(best[j], C._psi_old_f(N - j + 1, 2, min(2, j)))
        Rs[j] = max(C._RA[j], (j * _g) / math.sqrt(v)) if v > 0 else C._RA[j]
    return half - N / 2 * C._lnK(Rs)


def candidates(cell):
    """Split candidates: lists of (tree builder, children)."""
    out = []
    for i, (s, a, b) in enumerate(cell):
        if b > a:
            th = _mid(a, b)
            hi, lo = C.split_mean(cell, i, th)
            out.append((("m", i, th), [hi, lo]))
        if s > 1:
            rc = C.split_rank(cell, i)
            for i2 in (i, i + 1):
                s2, a2, b2 = rc[i2]
                if b2 > a2:
                    th = _mid(a2, b2)
                    hi, lo = C.split_mean(rc, i2, th)
                    out.append((("rm", i, i2, th), [hi, lo]))
    return out


def search(T, D, prior, lower, limit=20000, margin=0.02, cell=C.ROOT, count=None, slack=0.5,
           top=TOP, progress=None):
    """Cover tree in the format of cells.leaves."""
    bon, cap = C.bonus_f(D), C.cap_f()
    count = count if count is not None else [0]
    L = lower - margin
    seen = {}
    nleaf = [0]

    def look(c):
        """(bound without layers, floor) of a cell, cached."""
        if c not in seen:
            if len(seen) > 4000:
                seen.clear()
            info = {}
            B = C.fev(c, T, bon, prior, L, dcap=cap, fine=FINE, info=info)
            seen[c] = (B, info.get("floor", B))
        return seen[c]

    def closes(c, B):
        if B < L:
            return True
        return C.fev_layers(c, T, bon, prior, L, dcap=cap, fine=FINE, counts=LAYERS,
                            give_up=5.0, info={"B": B}) is not None

    def rec(c):
        count[0] += 1
        if count[0] > limit:
            raise C.Limit()
        if progress and count[0] % progress == 0:
            print(f"    [{lower:g}] nodes {count[0]}, leaves {nleaf[0]}", file=sys.stderr, flush=True)
        pf = pfloor(c)
        floor = pf
        if pf < L + HOPE:                      # otherwise not even layers can close it
            B, floor = look(c)
            if closes(c, B):
                nleaf[0] += 1
                return ["L"]
            if floor < L - slack:              # the floor is not the obstacle
                sp = C.choose_split(c)
                if sp is None:
                    raise C.Limit()
                if sp[0] == "r":
                    return ["r", sp[1], rec(C.split_rank(c, sp[1]))]
                hi, lo = C.split_mean(c, sp[1], sp[2])
                return ["m", sp[1], str(sp[2]), None if hi is None else rec(hi),
                        None if lo is None else rec(lo)]
        ranked = []
        for desc, ch in candidates(c):
            vals = [pfloor(x) for x in ch if x is not None]
            ranked.append(((sum(max(0.0, v - L) for v in vals), sum(vals)), desc, ch))
        if not ranked:
            raise C.Limit()
        ranked.sort(key=lambda t: t[0])
        best = ranked[0]
        if top > 1 and pf < L + HOPE:
            # re-rank the best few by the bounds of the full closure
            cur = None
            for sc, desc, ch in ranked[:top]:
                val = 0.0
                for x in ch:
                    if x is not None:
                        Bx, fx = look(x)
                        val += 0.0 if Bx < L else max(0.02, max(Bx, fx) - L)
                if cur is None or val < cur:
                    cur, best = val, (sc, desc, ch)
                if val == 0.0:
                    break
        _, desc, (hi, lo) = best
        node = ["m", desc[-2], str(desc[-1]), None if hi is None else rec(hi),
                None if lo is None else rec(lo)]
        return node if desc[0] == "m" else ["r", desc[1], node]

    old = sys.getrecursionlimit()
    sys.setrecursionlimit(100000)
    try:
        return rec(cell)
    finally:
        sys.setrecursionlimit(old)


# ------------------------------------------------------------------ driver
def _one(args):
    T, D, prior, lower, limit, cache = args
    f = None
    if cache:
        f = os.path.join(cache, "T%s_%s_%s.json.gz" % tuple(
            str(v).replace("/", "d") for v in (T, prior, lower)))
        if os.path.exists(f):
            with gzip.open(f, "rt") as h:
                return (prior, lower, json.load(h), 0, 0.0)
    t = time.time()
    cnt = [0]
    try:
        tree = search(float(T), D, float(prior), float(lower), limit=limit, count=cnt,
                      progress=PROGRESS)
    except C.Limit:
        return (prior, lower, None, cnt[0], time.time() - t)
    if f:
        with gzip.open(f, "wt") as h:
            json.dump(tree, h, separators=(",", ":"))
    return (prior, lower, tree, cnt[0], time.time() - t)


def run(name, T, D, lowers, limit=200000, procs=4, cache=None):
    T = Fr(T)
    vals = [M.PRIOR_FLAG] + [Fr(x) for x in lowers]
    if vals[-1] != T:
        vals.append(T)
    assert all(vals[i] > vals[i + 1] for i in range(len(vals) - 1))
    if cache:
        os.makedirs(cache, exist_ok=True)
    jobs = [(T, D, vals[i], vals[i + 1], limit, cache) for i in range(len(vals) - 1)]
    done = {}
    with mp.Pool(procs) as pool:
        for prior, lower, tree, cnt, dt in pool.imap_unordered(_one, jobs[::-1]):
            if tree is None:
                print(f"  {float(prior):.4f} -> {float(lower):.4f}: no cover within "
                      f"{cnt} nodes ({dt:.0f} s)", flush=True)
            else:
                done[prior] = (lower, tree)
                print(f"  {float(prior):.4f} -> {float(lower):.4f}: "
                      f"{len(C.leaves(tree))} cells, {cnt} nodes, {dt:.0f} s", flush=True)
    if len(done) < len(jobs):
        return False
    steps, cur = [], M.PRIOR_FLAG
    while cur != T:
        lower, tree = done[cur]
        steps.append({"prior": str(cur), "lower": str(lower), "tree": tree})
        cur = lower
    C.save_cert(name, {"T": str(T), "D": str(D), "shift": True, "pieces": FINE,
                       "layers": max(LAYERS) if LAYERS else 0, "steps": steps})
    print("saved", C.cert_path(name), "cells:", sum(len(C.leaves(s["tree"])) for s in steps))
    return True


if __name__ == "__main__":
    a = sys.argv[1:]
    opts = {"--limit": 200000, "--procs": 4, "--cache": None}
    for o in list(opts):
        if o in a:
            i = a.index(o)
            opts[o] = a[i + 1] if o == "--cache" else int(a[i + 1])
            del a[i:i + 2]
    run(a[0], Fr(a[1]), DIVISORS[a[2]], a[3:], opts["--limit"], opts["--procs"], opts["--cache"])
