"""Search for the covers behind a cell certificate (cells.py).

    python3 cells_search.py NAME T D_NAME [STEP] [LIMIT] [PROCS] [shift]

writes cells_cert/NAME.json.gz: a chain of lower values from the plain flag
bound down to T, and for every step a cover tree found by the
floating-point closure.  Nothing here is trusted: `python3 cells.py NAME`
re-checks every leaf rigorously.  Steps are independent of each other (step
i only uses lower_{i-1} as its prior), so they are searched in parallel; a
step whose search exceeds LIMIT nodes is cut into two.
"""
import multiprocessing as mp
import sys
import time
from fractions import Fraction as Fr

import cells as C
import multistep as M

DIVISORS = {"lcm": M.LCM18, "d7": M.D7, "d74": M.D74}


def _one(args):
    T, D, prior, lower, limit, shift = args
    t = time.time()
    cnt = [0]
    try:
        tree = C.search(float(T), D, float(prior), float(lower), limit=limit, count=cnt,
                        shift=shift)
    except C.Limit:
        return (prior, lower, None, cnt[0], time.time() - t)
    return (prior, lower, tree, cnt[0], time.time() - t)


def run(name, T, D, step=Fr(5), limit=40000, procs=4, min_step=Fr(1, 8), shift=False):
    T = Fr(T)
    vals = [M.PRIOR_FLAG]
    while vals[-1] - step > T:
        vals.append(Fr(int(vals[-1] - step)))          # integers after the first step
    vals.append(T)
    todo = [(vals[i], vals[i + 1]) for i in range(len(vals) - 1)]
    done = {}
    with mp.Pool(procs) as pool:
        while todo:
            res = list(pool.imap_unordered(_one, [(T, D, p, l, limit, shift) for p, l in todo]))
            todo = []
            for prior, lower, tree, cnt, dt in res:
                if tree is None:
                    if prior - lower <= min_step:
                        print(f"STALL: {float(prior):.4f} -> {float(lower):.4f} ({cnt} nodes)",
                              flush=True)
                        return False
                    mid = (prior + lower) / 2
                    todo += [(prior, mid), (mid, lower)]
                    print(f"  split {float(prior):.4f} -> {float(lower):.4f}", flush=True)
                else:
                    done[prior] = (lower, tree)
                    print(f"  {float(prior):.4f} -> {float(lower):.4f}: "
                          f"{len(C.leaves(tree))} cells, {cnt} nodes, {dt:.0f} s", flush=True)
    steps, cur = [], M.PRIOR_FLAG
    while cur != T:
        lower, tree = done[cur]
        steps.append({"prior": str(cur), "lower": str(lower), "tree": tree})
        cur = lower
    cert = {"T": str(T), "D": str(D), "steps": steps}
    if shift:
        cert["shift"] = True
    C.save_cert(name, cert)
    print("saved", C.cert_path(name), "cells:", sum(len(C.leaves(s["tree"])) for s in steps))
    return True


if __name__ == "__main__":
    a = sys.argv[1:]
    run(a[0], Fr(a[1]), DIVISORS[a[2]], Fr(a[3]) if len(a) > 3 else Fr(5),
        int(a[4]) if len(a) > 4 else 40000, int(a[5]) if len(a) > 5 else 4,
        shift=len(a) > 6 and a[6] == "shift")
