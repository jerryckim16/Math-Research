"""Prime gates q | prod v (q = 31, 53, 71) by one exact SAT instance mod M = q 2^J.

Independent check for the audit of D. H. Silver's small-prime trees
(Zenodo 10.5281/zenodo.24641893; certificates 10.5281/zenodo.24662550).
None of Silver's code or certificates is used.

Setting.  K = 17, N = 18.  v is a primitive counterexample to LRC(17), and
LRC(m) holds for m < 17.  Suppose q does not divide any v_i.  Put X = v mod M.

Survivor mod M (for the gate q): a multiset X of K residues mod M with
  (W)  X is witness-free on the grid (1/M)Z (as in forced_cover.py);
  (Vq) q divides no x in X;
  (P)  no prime of M divides every x;
  (S)  the weighted-shift condition of forced_cover.py for every d | M, d >= 2;
  (T)  for no divisor Q of M with Q >= 336 is X a tight lift mod Q, i.e. there
       is no unit b mod Q with {+-x_i mod Q} = {+-b i : i = 1..K} as multisets
       of classes (Silver's IsTightLift: x_i = b eps_i sigma(i) mod Q).

Lemma.  If there is no survivor mod M then q | prod v.
Proof.  (W), (P), (S) as in forced_cover.py; (Vq) is the assumption.  (T):
if v is a tight lift mod Q with Q >= 336, then H(17, Q) (computed in this
directory: exact per-Q scan for 336 <= Q <= 1620, interval model for
Q >= 1621) and the tight-orbit corollary (Silver's Corollary 4, re-derived in
notes/lonely-runner/silver-audit-divisor.md) give v a lonely time.  QED

Encoding.  Everything is invariant under x -> -x coordinatewise, so we work
with classes c in {0, ..., M/2} (c ~ -c).  One Boolean per class (in the
cover C), one clause per time class T, the gcd-profile selectors of
forced_sat.py.  A model gives a cover C and a profile; it is completed to a
full multiset X and checked directly.  If every completion is a tight lift
(only possible when |C| = K, since otherwise the free slots can be varied;
we check this exhaustively for the slots), the clause "not all of C" is added
and the solver is called again (counterexample-guided blocking; a tight cover
has K distinct classes, so there are at most phi(Q)/2 of them per Q).
UNSAT means no survivor mod M.
"""

from __future__ import annotations

import sys
from math import gcd

import numpy as np

from forced_cover import divisors, survivor_check
from forced_sat import surviving_profiles

K = 17
QT = 336  # tight threshold: H(17, Q) for all Q >= 336


def kill_matrix(M: int, K1: int = K + 1):
    """kill[c] = boolean array over time classes T in 0..M//2."""
    cls = np.arange(M // 2 + 1, dtype=np.int64)
    out = []
    for c in range(M // 2 + 1):
        r = (cls * c) % M
        s = np.minimum(r, M - r)
        out.append(K1 * s < M)
    return np.array(out)


def is_tight(X, Q: int) -> bool:
    target = sorted(range(1, K + 1))
    fx = [x % Q for x in X]
    for binv in range(1, Q):
        if gcd(binv, Q) != 1:
            continue
        ys = sorted(min((binv * x) % Q, Q - (binv * x) % Q) for x in fx)
        if ys == target:
            return True
    return False


def tight_any(X, M: int) -> int | None:
    for Q in divisors(M):
        if Q >= QT and is_tight(X, Q):
            return Q
    return None


def gate_sat(q: int, J: int, max_rounds: int = 100000, verbose: bool = False):
    """Return ('UNSAT', rounds) or ('SAT', X)."""
    from pysat.card import ITotalizer
    from pysat.solvers import Cadical153

    M = q * 2 ** J
    H = M // 2
    G = surviving_profiles(K, M, q, 1)
    km = kill_matrix(M)
    y = lambda c: c + 1
    allowed = [c for c in range(H + 1) if c % q != 0]
    clauses = []
    for T in range(1, H + 1):  # T = 0 is never a witness
        cl = [y(c) for c in allowed if km[c, T]]
        clauses.append(cl)
    for c in range(H + 1):
        if c % q == 0:
            clauses.append([-y(c)])
    top = H + 1
    types = {}
    for c in allowed:
        types.setdefault(gcd(c, M), []).append(y(c))
    tots = {}
    for g, lits in types.items():
        t = ITotalizer(lits=lits, ubound=min(K + 1, len(lits)), top_id=top)
        top = t.top_id
        clauses.extend(t.cnf.clauses)
        tots[g] = t
    sel = []
    for n in G:
        top += 1
        sel.append(top)
        cnt = {}
        for g in n:
            cnt[g] = cnt.get(g, 0) + 1
        for g, t in tots.items():
            b = cnt.get(g, 0)
            if b < len(t.rhs):
                clauses.append([-top, -t.rhs[b]])
    clauses.append(sel)
    rounds = 0
    with Cadical153(bootstrap_with=clauses) as S:
        while rounds < max_rounds:
            rounds += 1
            if not S.solve():
                return ("UNSAT", rounds - 1, len(G))
            model = set(l for l in S.get_model() if l > 0)
            C = [c for c in range(H + 1) if y(c) in model]
            n = next(G[i] for i, s in enumerate(sel) if s in model)
            need = list(n)
            for c in C:
                need.remove(gcd(c, M))
            # try completions: residues of the missing types
            pools = [[c for c in allowed if gcd(c, M) == g] for g in need]
            X = _nontight_completion(C, pools, M)
            if X is not None:
                chk = survivor_check(X, K, M, q, 1)
                assert all(chk.values()), chk
                assert tight_any(X, M) is None
                return ("SAT", sorted(X), len(G))
            if verbose:
                print("  blocking tight cover", C, flush=True)
            S.add_clause([-y(c) for c in C])
    raise RuntimeError("round limit")


def _nontight_completion(C, pools, M):
    """A completion of C by one element of each pool that is not a tight lift;
    None if every completion is tight (exhaustive)."""
    import itertools

    if not pools:
        return None if tight_any(C, M) else list(C)
    # a tight lift has K classes {b i}; try few candidates first, then all
    for combo in itertools.product(*pools):
        X = list(C) + list(combo)
        if tight_any(X, M) is None:
            return X
    return None


def main(argv):
    import argparse
    import time

    ap = argparse.ArgumentParser()
    ap.add_argument("--q", type=int, required=True)
    ap.add_argument("--J", type=int, nargs="+", required=True)
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args(argv)
    for J in a.J:
        t0 = time.time()
        res = gate_sat(a.q, J, verbose=a.v)
        print(f"q={a.q} M={a.q}*2^{J}={a.q * 2 ** J}: {res[0]} "
              f"({'blocked tight covers ' + str(res[1]) if res[0] == 'UNSAT' else 'survivor ' + str(res[1])}; "
              f"profiles {res[2]}; {time.time() - t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
