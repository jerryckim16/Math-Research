"""Independent check of the tight-orbit threshold Q0(17) = 336 (interval model).

Audit of D. H. Silver, Zenodo 10.5281/zenodo.24641893 (Tight.lean, Theorem 2
`interval_model`, and the hypothesis HypTightH).  None of Silver's code is used.

Notation.  K speeds, N = K + 1.  For Q >= 1 and m in Z^K put
x(m)_i = i + Q m_i (i = 1..K).  For d | N, m is *witness-free at level d* if
for every T in Z some i has ||T x(m)_i / (dQ)|| < 1/N.  This depends only on
m mod d.  m is *diagonal mod d* if m_i = j i (mod d) for some j.

H(K, Q): for every prime l | N, with d = l^{v_l(N)}, every m witness-free at
level d is diagonal mod d.

Interval model (re-derived here; equal to Silver's Theorem 2).  Let J = (a, b)
be an open interval containing no point of (1/(N i)) Z for i = 1..K, with
b - a > 1/Q0, and A_i = floor(N tau i) on J.  Let Q >= Q0 and s in Z/d.  The
points T/(dQ) with T = s (mod d) have spacing 1/Q < b - a, so one of them,
tau, lies in J.  Then T x_i/(dQ) = tau i + s m_i/d + (integer), and
N (tau i + s m_i / d) lies in the open unit interval (B_i, B_i + 1) with
B_i = A_i + s (N/d) m_i.  If B_i mod N is neither 0 nor N - 1, that open
interval lies in [N z + 1, N z + N - 1] for some z, so ||T x_i/(dQ)|| >= 1/N.
Hence: if for some (J, s) no i has (A_i + s (N/d) m_i) mod N in {0, N-1},
then t = T/(dQ) is a witness and m is not witness-free, for every Q >= Q0.
We call such m *refuted*.  If every non-diagonal m mod d is refuted, H(K, Q)
holds for every Q >= Q0 (prime power d of each prime l | N).

This module computes the intervals exactly (Fractions), and enumerates the
unrefuted m mod d by two independent methods: a SAT encoding (pysat) with
blocking clauses, and a direct depth-first search with forward checking.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from math import floor


def breakpoint_intervals(K: int, Q0: int):
    """Maximal open intervals in (0, 1) free of points k/(N i), length > 1/Q0.

    Returns list of (a, b, A) with A = (A_1, ..., A_K)."""
    N = K + 1
    pts = sorted({Fraction(k, N * i) for i in range(1, K + 1) for k in range(N * i + 1)})
    out = []
    thr = Fraction(1, Q0)
    for a, b in zip(pts, pts[1:]):
        if b - a > thr:
            mid = (a + b) / 2
            A = tuple(floor(N * mid * i) for i in range(1, K + 1))
            out.append((a, b, A))
    return out


def bad_sets(K: int, d: int, Q0: int):
    """For every (J, s): the list over i of the sets of mu in Z/d that are 'bad'.

    m is refuted by (J, s) iff m_i is not in bad[i] for every i."""
    N = K + 1
    assert N % d == 0
    Mq = N // d
    clauses = []
    for (a, b, A) in breakpoint_intervals(K, Q0):
        for s in range(d):
            bad = []
            for i in range(K):
                bad.append(frozenset(mu for mu in range(d)
                                     if (A[i] + s * Mq * mu) % N in (0, N - 1)))
            clauses.append(((a, b, s), bad))
    return clauses


def diagonal(K: int, d: int):
    return {tuple((j * i) % d for i in range(1, K + 1)) for j in range(d)}


def unrefuted_dfs(K: int, d: int, Q0: int, limit: int = 10**6):
    """All m in (Z/d)^K that no (J, s) refutes, by clause branching.

    A clause (J, s) is satisfied (m not refuted by it) iff some i has
    m_i in bad[i].  Search state: a domain dom[i] subset of Z/d per coordinate.
    Pick an unsatisfied clause with the fewest live literals (i, mu) with
    mu in bad[i] & dom[i]; branch on each literal in turn, fixing m_i = mu and
    removing the earlier literals from the domains (so the branches are
    disjoint and together exhaustive).  When every clause is satisfied by a
    fixed coordinate, all completions within the domains are solutions."""
    cl = [bad for (_, bad) in bad_sets(K, d, Q0)]
    sols = []

    def satisfied(c, dom):
        return any(len(dom[i]) == 1 and next(iter(dom[i])) in cl[c][i] for i in range(K))

    def rec(dom):
        if len(sols) > limit:
            return
        best = None
        for c in range(len(cl)):
            if satisfied(c, dom):
                continue
            lits = [(i, mu) for i in range(K) for mu in sorted(cl[c][i] & dom[i])]
            if best is None or len(lits) < len(best):
                best = lits
                if len(lits) <= 1:
                    break
        if best is None:
            import itertools
            for m in itertools.product(*[sorted(x) for x in dom]):
                sols.append(tuple(m))
            return
        dom = [set(x) for x in dom]
        for (i, mu) in best:
            if mu not in dom[i]:
                continue
            child = [set(x) for x in dom]
            child[i] = {mu}
            rec(child)
            dom[i].discard(mu)
            if not dom[i]:
                break

    rec([set(range(d)) for _ in range(K)])
    return sols


def unrefuted_sat(K: int, d: int, Q0: int, limit: int = 10**5):
    """Same set by SAT: one-hot m_i, one clause per (J, s); enumerate models."""
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Cadical153

    var = lambda i, mu: i * d + mu + 1
    top = K * d
    cls = []
    for i in range(K):
        enc = CardEnc.equals([var(i, mu) for mu in range(d)], 1, top_id=top,
                             encoding=EncType.pairwise)
        cls.extend(enc.clauses)
    for (_, bad) in bad_sets(K, d, Q0):
        cls.append([var(i, mu) for i in range(K) for mu in bad[i]])
    sols = []
    with Cadical153(bootstrap_with=cls) as S:
        while S.solve() and len(sols) < limit:
            model = set(l for l in S.get_model() if l > 0)
            m = tuple(next(mu for mu in range(d) if var(i, mu) in model) for i in range(K))
            sols.append(m)
            S.add_clause([-var(i, m[i]) for i in range(K)])
    return sols


def witness_free_bruteforce(K: int, Q: int, d: int, m) -> bool:
    """Direct definition: no T in [0, dQ) with ||T x_i/(dQ)|| >= 1/N for all i."""
    N = K + 1
    G = d * Q
    x = [i + Q * m[i - 1] for i in range(1, K + 1)]
    for T in range(G):
        good = True
        for xi in x:
            r = (T * xi) % G
            if N * min(r, G - r) < G:
                good = False
                break
        if good:
            return False
    return True


def main(argv):
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--K", type=int, default=17)
    ap.add_argument("--Q0", type=int, default=336)
    ap.add_argument("--d", type=int, nargs="+", default=[2, 9])
    a = ap.parse_args(argv)
    ivs = breakpoint_intervals(a.K, a.Q0)
    print(f"K={a.K}, Q0={a.Q0}: {len(ivs)} breakpoint-free intervals of length > 1/{a.Q0}")
    for (lo, hi, A) in ivs:
        print(f"  ({lo}, {hi}) length {hi-lo} = 1/{1/(hi-lo)}")
    allok = True
    for d in a.d:
        s1 = sorted(unrefuted_sat(a.K, d, a.Q0))
        print(f"d={d}: SAT done, {len(s1)} unrefuted", flush=True)
        s2 = sorted(set(unrefuted_dfs(a.K, d, a.Q0)))
        diag = diagonal(a.K, d)
        nd = [m for m in s1 if m not in diag]
        print(f"d={d}: unrefuted (SAT) {len(s1)}, (DFS) {len(s2)}, agree={s1 == s2}, "
              f"non-diagonal {len(nd)}")
        for m in nd[:5]:
            print("   non-diagonal unrefuted:", m)
        allok &= (s1 == s2) and not nd
    print("H(K,Q) for all Q >= Q0 established by the interval model:", allok)
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


# ---------------------------------------------------------------------------
# Exact witness-free sets for one fixed Q (no interval model).

def grid_clauses(K: int, Q: int, d: int):
    """Clause per grid point T in [0, dQ): bad[i] = {mu : ||T (i + Q mu)/(dQ)|| < 1/N}.

    m is witness-free at level d over Q iff every clause has some i with
    m_i in bad[i] (all grid points T/(dQ) are bad for some speed)."""
    N = K + 1
    G = d * Q
    out = []
    for T in range(G):
        bad = []
        for i in range(1, K + 1):
            b = set()
            for mu in range(d):
                r = (T * (i + Q * mu)) % G
                if N * min(r, G - r) < G:
                    b.add(mu)
            bad.append(frozenset(b))
        out.append(bad)
    return out


def witness_free_set_sat(K: int, Q: int, d: int, limit: int = 10**5):
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Cadical153

    var = lambda i, mu: i * d + mu + 1
    cls = []
    for i in range(K):
        cls.extend(CardEnc.equals([var(i, mu) for mu in range(d)], 1, top_id=K * d,
                                  encoding=EncType.pairwise).clauses)
    seen = set()
    for bad in grid_clauses(K, Q, d):
        c = tuple(sorted(var(i, mu) for i in range(K) for mu in bad[i]))
        if c not in seen:
            seen.add(c)
            cls.append(list(c))
    sols = []
    with Cadical153(bootstrap_with=cls) as S:
        while S.solve() and len(sols) < limit:
            model = set(l for l in S.get_model() if l > 0)
            m = tuple(next(mu for mu in range(d) if var(i, mu) in model) for i in range(K))
            sols.append(m)
            S.add_clause([-var(i, m[i]) for i in range(K)])
    return sols


def nondiagonal_unrefuted_exists(K: int, d: int, Q0: int):
    """SAT: is there a non-diagonal m mod d that no interval (J, s) refutes?

    Returns an example or None (UNSAT)."""
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Cadical153

    var = lambda i, mu: i * d + mu + 1
    cls = []
    for i in range(K):
        cls.extend(CardEnc.equals([var(i, mu) for mu in range(d)], 1, top_id=K * d,
                                  encoding=EncType.pairwise).clauses)
    for (_, bad) in bad_sets(K, d, Q0):
        cls.append([var(i, mu) for i in range(K) for mu in bad[i]])
    for m in diagonal(K, d):
        cls.append([-var(i, m[i]) for i in range(K)])
    with Cadical153(bootstrap_with=cls) as S:
        if S.solve():
            model = set(l for l in S.get_model() if l > 0)
            return tuple(next(mu for mu in range(d) if var(i, mu) in model) for i in range(K))
    return None


def witness_free_set_brute(K: int, Q: int, d: int):
    """Second, SAT-free method: all m in (Z/d)^K witness-free over Q, by numpy.

    For each grid point T, the set of m killed at T (some i with m_i bad) is
    built as a boolean array over all d^K vectors; the witness-free set is the
    intersection over T.  Feasible for d^K up to a few million."""
    import numpy as np

    N = K + 1
    G = d * Q
    n = d ** K
    idx = np.arange(n, dtype=np.int64)
    digits = [(idx // d ** i) % d for i in range(K)]  # m_{i+1} = digit i
    alive = np.ones(n, dtype=bool)
    for T in range(G):
        killed = np.zeros(n, dtype=bool)
        for i in range(K):
            badmu = [mu for mu in range(d)
                     if N * min((T * (i + 1 + Q * mu)) % G, G - (T * (i + 1 + Q * mu)) % G) < G]
            if len(badmu) == d:
                killed[:] = True
                break
            for mu in badmu:
                killed |= digits[i] == mu
        alive &= killed
        if not alive.any():
            break
    return [tuple(int(digits[i][j]) for i in range(K)) for j in np.flatnonzero(alive)]
