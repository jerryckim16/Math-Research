"""Fractional hitting certificates (Lemma F of notes/lonely-runner/general-n-window.md).

Setting.  n >= 1, a threshold 1/K (K = n+1 for the conjecture), and a
candidate maximum M.  For a time t = a/q the *bad set* is
    B(a/q) = {x in [1, M] : ||x a / q|| < 1/K}.
A set V of speeds with max V = M and no witness meets every B(t).

Lemma F.  Let y_t >= 0 be weights on finitely many times t with M not in
B(t).  Put c_x = sum_{t : x in B(t)} y_t and
    beta = sum_t y_t - sum_{x < M} max(0, c_x - 1).
If beta > n - 1, then every set of n positive integers with maximum M has
a witness at threshold 1/K.

This module generates bad sets quickly from residues, solves the LP
relaxation with scipy's HiGHS (used only as an oracle: its output is
turned into an exact rational certificate, which check_frac.py re-checks
from the definition with no shared code), and writes certificates.

Families of denominators q (all a coprime to q):
    'A'   2 <= q <= n+1          (B = multiples of q: Lemma A)
    'mid' n+1 < q <= M
    'B'   M < q <= 2n+2          (B = {s, q-s}: Lemma B)
    'hi'  2n+2 < q <= Q

Usage:
    python3 fraccert.py lp n M Q            # LP value for the families up to Q
    python3 fraccert.py cert n M Q out.txt  # write a certificate if LP > n-1
    python3 fraccert.py tree n M Q out.txt  # branch and bound, Lemma F' tree
"""
import sys
from fractions import Fraction
from math import gcd

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix


def bad_set(K, M, q, s):
    """B(a/q) for a with a*s = 1 mod q, computed from residues: x is bad iff
    x*a mod q = +-k with K k < q, i.e. x = +-k s mod q."""
    ks = [k for k in range(0, q // 2 + 1) if K * k < q]
    res = set()
    for k in ks:
        res.add(k * s % q)
        res.add((-k * s) % q)
    out = []
    for r in res:
        start = r if r > 0 else q
        out.extend(range(start, M + 1, q))
    return tuple(sorted(out))


def times(n, M, Q, fams=("A", "mid", "B", "hi"), K=None):
    """Yield (q, a, s) with s = a^{-1} mod q, a in [1, q/2].  When K >= q
    only residue 0 is bad, the bad set depends only on q, and one a is used."""
    if K is None:
        K = n + 1
    rng = []
    if "A" in fams:
        rng += range(2, n + 2)
    if "mid" in fams:
        rng += range(n + 2, M + 1)
    if "B" in fams:
        rng += range(max(M + 1, n + 2), 2 * n + 3)
    if "hi" in fams:
        rng += range(2 * n + 3, Q + 1)
    for q in rng:
        if K >= q:                      # only residue 0 is bad
            yield q, 1, 1
            continue
        for a in range(1, q // 2 + 1):
            if gcd(a, q) == 1:
                yield q, a, pow(a, -1, q)


def family(n, M, Q, fams=("A", "mid", "B", "hi"), K=None):
    """dict bad set -> one time (q, a) producing it; sets containing M dropped.
    Returns (sets, empty) where empty is a time with empty bad set, if any."""
    if K is None:
        K = n + 1
    seen = {}
    for q, a, s in times(n, M, Q, fams, K):
        B = bad_set(K, M, q, s)
        if M in B:
            continue
        if not B:
            return {(): (q, a)}, (q, a)
        if B not in seen:
            seen[B] = (q, a)
    return seen, None


def solve_lp(M, sets):
    F = list(sets)
    rows, cols = [], []
    for i, B in enumerate(F):
        for x in B:
            rows.append(i)
            cols.append(x - 1)
    A = csr_matrix((-np.ones(len(rows)), (rows, cols)), shape=(len(F), M - 1))
    r = linprog(np.ones(M - 1), A_ub=A, b_ub=-np.ones(len(F)), bounds=(0, 1),
                method="highs")
    if r.status != 0:
        return None, None, F
    return r.fun, -r.ineqlin.marginals, F


def beta(M, weighted):
    """Exact value of Lemma F's beta for [(B, y)] with y Fractions."""
    c = {}
    tot = Fraction(0)
    for B, y in weighted:
        tot += y
        for x in B:
            c[x] = c.get(x, 0) + y
    return tot - sum(max(Fraction(0), v - 1) for v in c.values())


def certificate(n, M, Q, fams=("A", "mid", "B", "hi"), den=720720, K=None):
    """Return (lp_value, beta, entries) with entries [(q, a, Fraction y)];
    beta is exact.  entries is None if the LP gives nothing."""
    sets, empty = family(n, M, Q, fams, K)
    if empty is not None:
        q, a = empty
        return float("inf"), Fraction(n), [(q, a, Fraction(n))]
    val, duals, F = solve_lp(M, sets)
    if val is None:
        return None, None, None
    weighted, entries = [], []
    for B, yf in zip(F, duals):
        if yf > 1e-9:
            y = Fraction(round(yf * den), den)
            if y > 0:
                weighted.append((B, y))
                q, a = sets[B]
                entries.append((q, a, y))
    return val, beta(M, weighted), entries


def write_cert(path, n, M, entries):
    with open(path, "w") as f:
        f.write("# Lemma F certificate: n M, then lines q a y_num y_den\n")
        f.write("%d %d\n" % (n, M))
        for q, a, y in entries:
            f.write("%d %d %d %d\n" % (q, a, y.numerator, y.denominator))


# ------------------------------------------------ branch and bound (Lemma F')
def _node_lp(M, sets_items, I, O):
    """LP for node (I, O): returns ('empty', time) | ('lp', val, duals, F, x)."""
    red = {}
    for B, qa in sets_items:
        if I.intersection(B):
            continue
        R = tuple(x for x in B if x not in O)
        if not R:
            return ("empty", qa)
        if R not in red:
            red[R] = qa
    F = list(red)
    if not F:
        return ("lp", 0.0, [], F, red, None)
    rows, cols = [], []
    for i, R in enumerate(F):
        for x in R:
            rows.append(i)
            cols.append(x - 1)
    A = csr_matrix((-np.ones(len(rows)), (rows, cols)), shape=(len(F), M - 1))
    ub = [0.0 if (x in O or x in I) else 1.0 for x in range(1, M)]
    r = linprog(np.ones(M - 1), A_ub=A, b_ub=-np.ones(len(F)),
                bounds=list(zip([0.0] * (M - 1), ub)), method="highs")
    if r.status != 0:
        return ("lp", None, None, F, red, None)
    frac = [(abs(r.x[i] - 0.5), i + 1) for i in range(M - 1) if 1e-6 < r.x[i] < 1 - 1e-6]
    xb = min(frac)[1] if frac else None
    return ("lp", r.fun, -r.ineqlin.marginals, F, red, xb)


def bnb(n, M, Q, fams=("A", "mid", "B", "hi"), max_nodes=200, den=720720, K=None):
    """Branch and bound with Lemma F leaves.  Returns (ok, tree) where tree
    is a list of nodes (I, O, kind, data): kind 'branch' with data x, 'empty'
    with data (q, a), or 'leaf' with data [(q, a, y)]."""
    sets, empty = family(n, M, Q, fams, K)
    if empty is not None:
        return True, [((), (), "empty", empty)]
    items = list(sets.items())
    tree = []
    stack = [(frozenset(), frozenset())]
    while stack:
        if len(tree) >= max_nodes:
            return False, tree
        I, O = stack.pop()
        res = _node_lp(M, items, I, O)
        if res[0] == "empty":
            tree.append((tuple(sorted(I)), tuple(sorted(O)), "empty", res[1]))
            continue
        _, val, duals, F, red, xb = res
        need = n - 1 - len(I)
        if val is not None:
            weighted, entries = [], []
            for R, yf in zip(F, duals):
                if yf > 1e-9:
                    y = Fraction(round(yf * den), den)
                    if y > 0:
                        weighted.append((R, y))
                        q, a = red[R]
                        entries.append((q, a, y))
            if beta(M, weighted) > need:
                tree.append((tuple(sorted(I)), tuple(sorted(O)), "leaf", entries))
                continue
        if xb is None:
            return False, tree           # integral LP that does not close: give up
        tree.append((tuple(sorted(I)), tuple(sorted(O)), "branch", xb))
        stack.append((I, O | {xb}))
        stack.append((I | {xb}, O))
    return True, tree


def write_tree(path, n, M, tree):
    with open(path, "w") as f:
        f.write("# Lemma F' certificate tree: header 'n M'; node lines\n")
        f.write("# N <I comma list or -> <O comma list or -> branch x | empty q a | leaf k, then k lines q a yn yd\n")
        f.write("%d %d\n" % (n, M))
        for I, O, kind, data in tree:
            Is = ",".join(map(str, I)) or "-"
            Os = ",".join(map(str, O)) or "-"
            if kind == "branch":
                f.write("N %s %s branch %d\n" % (Is, Os, data))
            elif kind == "empty":
                f.write("N %s %s empty %d %d\n" % (Is, Os, data[0], data[1]))
            else:
                f.write("N %s %s leaf %d\n" % (Is, Os, len(data)))
                for q, a, y in data:
                    f.write("%d %d %d %d\n" % (q, a, y.numerator, y.denominator))


def main(argv):
    if len(argv) >= 5 and argv[1] == "lp":
        n, M, Q = map(int, argv[2:5])
        for fams in (("A", "B"), ("A", "mid", "B"), ("A", "mid", "B", "hi")):
            sets, empty = family(n, M, Q, fams)
            v = float("inf") if empty else solve_lp(M, sets)[0]
            print(n, M, Q, "+".join(fams), "sets=%d" % len(sets), "LP=%s" % v, "need > %d" % (n - 1))
        return
    if len(argv) >= 6 and argv[1] == "cert":
        n, M, Q = map(int, argv[2:5])
        val, b, entries = certificate(n, M, Q)
        print("n=%d M=%d Q=%d LP=%s beta=%s (%.6f) need > %d" % (n, M, Q, val, b, float(b) if b is not None else -1, n - 1))
        if b is not None and b > n - 1:
            write_cert(argv[5], n, M, entries)
            print("written", argv[5], "entries", len(entries))
        return
    if len(argv) >= 6 and argv[1] == "tree":
        n, M, Q = map(int, argv[2:5])
        ok, tree = bnb(n, M, Q)
        print("n=%d M=%d Q=%d bnb %s nodes=%d" % (n, M, Q, "CLOSED" if ok else "OPEN", len(tree)))
        if ok:
            write_tree(argv[5], n, M, tree)
        return
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
