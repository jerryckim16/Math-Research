"""Survivor existence mod M as an integer feasibility problem (exploration tool).

Same survivor notion as forced_cover.py: a multiset of K residues mod M that is
witness-free (W) and passes (V), (P), (S).  Every condition is linear in the
multiplicities y_x (x in Z/M):

  sum_x y_x = K,  y_x in {0..K}
  (W) for every T:   sum_{x kills T} y_x >= 1
  (V) sum_x min(v_p(gcd(x,M)), E) y_x <= E - 1
  (P) for every prime l | M:  sum_{l does not divide x} y_x >= 1
  (S) for every d | M, d >= 2:  sum_{d does not divide x} cost_d(x) y_x >= d

(S) as written also forces X_d to be non-empty.  Infeasible means no survivor,
hence p^E | prod v for every primitive counterexample (assuming LRC(m), m<K).

The MILP solver (HiGHS through scipy) works in floating point, so its verdicts
are used to *locate* the closing modulus.  Feasible answers are re-verified
exactly (the multiset is checked by forced_cover.survivor_check); infeasible
answers are confirmed by the exact SAT encoding in forced_sat.py.
"""

from __future__ import annotations

import sys
from math import gcd

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

from forced_cover import ceil_div, divisors, prime_factors, survivor_check, vp_cap


def build(K: int, M: int, p: int, E: int, use_shift: bool = True):
    K1 = K + 1
    rows, lo, hi = [], [], []
    A = lil_matrix((M + 1 + 1 + 8 + len(divisors(M)), M))
    r = 0
    # (W)
    for T in range(M):
        for x in range(M):
            rr = (T * x) % M
            if K1 * min(rr, M - rr) < M:
                A[r, x] = 1
        lo.append(1); hi.append(np.inf); r += 1
    # sum = K
    for x in range(M):
        A[r, x] = 1
    lo.append(K); hi.append(K); r += 1
    # (V)
    for x in range(M):
        v = vp_cap(gcd(x, M), p, E) if x else vp_cap(M, p, E)
        if v:
            A[r, x] = v
    lo.append(-np.inf); hi.append(E - 1); r += 1
    # (P)
    for l in prime_factors(M):
        for x in range(M):
            if x % l:
                A[r, x] = 1
        lo.append(1); hi.append(np.inf); r += 1
    # (S)
    if use_shift:
        for d in divisors(M):
            if d < 2:
                continue
            for x in range(M):
                if x % d:
                    g = gcd(x, d)
                    A[r, x] = g * ceil_div(2 * d, K1 * g)
            lo.append(d); hi.append(np.inf); r += 1
    A = A[:r].tocsr()
    return A, np.array(lo, float), np.array(hi, float)


def solve(K: int, M: int, p: int, E: int, use_shift: bool = True, time_limit=600):
    A, lo, hi = build(K, M, p, E, use_shift)
    res = milp(c=np.zeros(M), constraints=LinearConstraint(A, lo, hi),
               integrality=np.ones(M), bounds=Bounds(0, K),
               options={"time_limit": time_limit, "presolve": True})
    if res.status == 0:
        y = np.round(res.x).astype(int)
        X = [x for x in range(M) for _ in range(y[x])]
        chk = survivor_check(X, K, M, p, E)
        return "feasible", X, chk
    if res.status == 2:
        return "infeasible", None, None
    return f"status{res.status}:{res.message}", None, None


def main(argv):
    import argparse
    import time

    ap = argparse.ArgumentParser()
    ap.add_argument("--K", type=int, default=17)
    ap.add_argument("--p", type=int, required=True)
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--M", type=int, nargs="+", required=True)
    ap.add_argument("--no-shift", action="store_true")
    ap.add_argument("--time-limit", type=float, default=600)
    a = ap.parse_args(argv)
    for M in a.M:
        t0 = time.time()
        st, X, chk = solve(a.K, M, a.p, a.E, not a.no_shift, a.time_limit)
        print(f"M={M}: {st} ({time.time()-t0:.1f}s)" +
              (f" survivor={X} exact_check={chk}" if X else ""), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
