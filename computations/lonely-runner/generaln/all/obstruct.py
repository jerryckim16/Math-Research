"""Obstructions for arguments that use only times with small denominators
(general-n-window.md, §4).

A *Q-transversal* for (n, M) is a set V of n positive integers with
max V = M that meets the bad set B(a/q) of every time a/q with q <= Q
(threshold 1/(n+1)).  If one exists, no argument that only uses times with
denominator <= Q (Lemma A, Lemma B with any moduli N in (M, 2n+2], Lemma P,
Lemma C, Lemma F with those times) can prove that every n-set with max M is
lonely.  A transversal is a finite object: `verify_transversal` re-checks it
from the definition of the bad sets, with no shared code with the search
(scipy's MILP, used only to find candidates).

Usage:
    python3 obstruct.py find n M Q        # search a Q-transversal, print it
    python3 obstruct.py scan n_lo n_hi    # for each n: smallest M in [n+2, 2n]
                                          # with a (2n+2)-transversal
"""
import sys
from math import gcd

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix

import fraccert as fc


def verify_transversal(n, M, Q, V):
    """Exact check, from the definition: V has n distinct positive integers,
    max V = M, and for every q <= Q and every a coprime to q some v in V has
    ||v a/q|| < 1/(n+1)."""
    V = sorted(set(V))
    if len(V) != n or V[-1] != M or V[0] < 1:
        return False
    K = n + 1
    for q in range(1, Q + 1):
        for a in range(0, q):
            if gcd(a, q) != 1:
                continue
            hit = False
            for v in V:
                r = (v * a) % q
                if K * min(r, q - r) < q:
                    hit = True
                    break
            if not hit:
                return False
    return True


def find(n, M, Q, time_limit=120):
    sets, empty = fc.family(n, M, Q)
    if empty is not None:
        return None
    F = list(sets)
    rows, cols = [], []
    for i, B in enumerate(F):
        for x in B:
            rows.append(i)
            cols.append(x - 1)
    A = csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(F), M - 1))
    cons = [LinearConstraint(A, lb=np.ones(len(F)), ub=np.inf),
            LinearConstraint(np.ones((1, M - 1)), lb=n - 1, ub=n - 1)]
    r = milp(np.zeros(M - 1), constraints=cons, integrality=np.ones(M - 1),
             bounds=Bounds(0, 1), options={"time_limit": time_limit})
    if r.status != 0 or r.x is None:
        return "none" if r.status == 2 else None
    W = [i + 1 for i in range(M - 1) if r.x[i] > 0.5]
    return W + [M]


def main(argv):
    if argv[1] == "find":
        n, M, Q = map(int, argv[2:5])
        V = find(n, M, Q)
        ok = isinstance(V, list) and verify_transversal(n, M, Q, V)
        print("n=%d M=%d Q=%d transversal=%s verified=%s" % (n, M, Q, V, ok))
    elif argv[1] == "scan":
        lo, hi = int(argv[2]), int(argv[3])
        for n in range(lo, hi + 1):
            Q = 2 * n + 2
            first, unknown = None, []
            for M in range(n + 2, 2 * n + 1):
                V = find(n, M, Q)
                if isinstance(V, list):
                    assert verify_transversal(n, M, Q, V)
                    first = (M, V)
                    break
                if V is None:
                    unknown.append(M)
            unk = " (MILP undecided at M=%s)" % unknown if unknown else ""
            if first:
                print("%d minM=%d deficiency=%d%s V=%s" % (n, first[0], 2 * n - first[0], unk, first[1]), flush=True)
            else:
                print("%d none in [n+2, 2n]%s" % (n, unk), flush=True)


if __name__ == "__main__":
    main(sys.argv)
