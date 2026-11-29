"""Near-Hadamard window enumeration of relation sections (exact).

Setting (bound-rank4.md section 1, bound-rank5.md): a counterexample whose
odd relation space O has rank r and support a has a greedy basis H (r x a
after deleting the zero columns) with ternary rows of supports exactly the
greedy profile s, and saturated Gram determinant g = det(H H^T) / iota^2 <=
det(H H^T) <= prod s_i (Hadamard).  To prove g <= g* at support a for a
profile with prod s > g*, it suffices to list every H with

    row i ternary of support s_i,  every column nonzero,  det(H H^T) > g*,

up to column permutations and column signs, and to apply the census tests
(rank, no line of support <= 2, signed Riesz not excluded, greedy profile
consistent) to each, recording g.

Orderly generation by column-class refinement: columns with equal prefixes
(entries in the rows placed so far) form a class; the next row chooses, for
each class, how many of its columns get -1, 0, +1.  A class whose prefix is
zero has a free column sign, so its nonzero entries are taken +1.  This
lists every H up to column permutations and signs (with repetitions under
row signs and permutations of equal-support rows, which are harmless).

Pruning (rigorous): Fischer's inequality for the positive semidefinite Gram
matrix, det(M) <= det(M_k) * prod_{i>k} M_ii, with M_k the leading k x k
block and M_ii = s_i.  A partial H with det(M_k) * prod_{i>k} s_i <= g* is
cut.  det is exact (Bareiss, integers).
"""
import os
import sys
from fractions import Fraction as Fr
from itertools import combinations, product
from math import gcd, prod

HERE = os.path.dirname(os.path.abspath(__file__))
BOUND = os.path.dirname(HERE)
for p in (BOUND, os.path.join(BOUND, "rank4")):
    sys.path.insert(0, p)
from rank_exclusion import section, types as all_types, canon  # noqa: E402
from relrank_n import delta_bounds  # noqa: E402
from crosscheck import rank  # noqa: E402


def bareiss(M):
    """Exact integer determinant (fraction-free elimination)."""
    A = [list(r) for r in M]
    n = len(A)
    if n == 0:
        return 1
    sign, prev = 1, 1
    for k in range(n - 1):
        if A[k][k] == 0:
            p = next((i for i in range(k + 1, n) if A[i][k] != 0), None)
            if p is None:
                return 0
            A[k], A[p] = A[p], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


def splits(c, zero_prefix):
    """(n_minus, n_zero, n_plus) with sum c."""
    if zero_prefix:
        for p in range(c + 1):
            yield (0, c - p, p)
    else:
        for m in range(c + 1):
            for p in range(c - m + 1):
                yield (m, c - m - p, p)


def class_rows(classes, s_k):
    """All refinements of the classes by a new row of support s_k; yields
    the new class list [(prefix, count)]."""
    cl = list(classes)
    out = []

    def rec(i, sup, acc):
        if sup > s_k:
            return
        if i == len(cl):
            if sup == s_k:
                out.append(list(acc))
            return
        pre, c = cl[i]
        zp = not any(pre)
        # remaining capacity check
        rest = sum(cc for _, cc in cl[i + 1:])
        for nm, nz, np_ in splits(c, zp):
            ns = sup + nm + np_
            if ns > s_k or ns + rest < s_k:
                continue
            add = []
            if nm:
                add.append((pre + (-1,), nm))
            if nz:
                add.append((pre + (0,), nz))
            if np_:
                add.append((pre + (1,), np_))
            rec(i + 1, ns, acc + add)

    rec(0, 0, [])
    return out


def gram(classes, k):
    return [[sum(c * pre[i] * pre[j] for pre, c in classes) for j in range(k)] for i in range(k)]


def enumerate_window(prof, a, gstar, stats=None):
    """Yield (classes, detHH^T) for every H in the window (see module doc)."""
    r = len(prof)
    stats = stats if stats is not None else {}
    stats.setdefault("nodes", 0)
    stats.setdefault("cut", 0)
    tail = [prod(prof[k:]) for k in range(r + 1)]

    def rec(k, classes):
        stats["nodes"] += 1
        if k == r:
            if any(not any(pre) for pre, _ in classes):
                return                      # a zero column: support < a
            d = bareiss(gram(classes, r))
            if d > gstar:
                yield classes, d
            return
        for nc in class_rows(classes, prof[k]):
            if k + 1 < r:
                d = bareiss(gram(nc, k + 1))
                if d * tail[k + 1] <= gstar:
                    stats["cut"] += 1
                    continue
            yield from rec(k + 1, nc)

    yield from rec(0, [((), a)])


# ------------------------------------------------------------------ census tests at a leaf
_TYPES = {}


def type_index(r):
    if r not in _TYPES:
        T = all_types(r)
        _TYPES[r] = (T, {t: i for i, t in enumerate(T)})
    return _TYPES[r]


def to_mv(classes, r):
    T, idx = type_index(r)
    mv = [0] * len(T)
    for pre, c in classes:
        mv[idx[canon(pre)]] += c
    return T, mv


def leaf_test(classes, prof, n=17, rej=2):
    """Census tests (as rank4/crosscheck.check) for the H given by classes.
    Returns (admitted, info)."""
    r = len(prof)
    T, mv = to_mv(classes, r)
    present = [k for k in range(len(T)) if mv[k]]
    if rank([T[k] for k in present]) < r:
        return False, "rank"
    lines = section(T, mv)
    if any(s <= rej for s in lines.values()):
        return False, "short"
    D = delta_bounds(n)
    Sfun = lambda d: sum(((d + s) / Fr(2 ** (s - 1))) * (1 if s % 2 else -1) for s in lines.values())
    if not any(Sfun(d) >= d for d in D):
        return False, "riesz"
    odd = sorted((s, key) for key, s in lines.items() if s % 2)
    chosen, seq = [], []
    for s, key in odd:
        if rank(chosen + [key]) > len(chosen):
            chosen.append(key)
            seq.append(s)
    if tuple(seq) != tuple(prof):
        return False, "greedy"
    G = [[sum(mv[k] * T[k][i] * T[k][j] for k in present) for j in range(r)] for i in range(r)]
    raw = bareiss(G)
    idx = 0
    for J in combinations(present, r):
        idx = gcd(idx, abs(bareiss([list(T[k]) for k in J])))
    assert raw % (idx * idx) == 0
    return True, {"a": sum(mv), "g": raw // (idx * idx), "idx": idx, "raw": raw, "mv": mv}


def window_census(prof, a, gstar, n=17):
    stats = {}
    leaves, adm, reasons = 0, [], {}
    for classes, d in enumerate_window(prof, a, gstar, stats):
        leaves += 1
        ok, info = leaf_test(classes, prof, n)
        if ok:
            adm.append(info)
        else:
            reasons[info] = reasons.get(info, 0) + 1
    return {"leaves": leaves, "admitted": adm, "rejected": reasons, **stats}


if __name__ == "__main__":
    import time
    a, gstar = int(sys.argv[1]), int(sys.argv[2])
    prof = tuple(int(x) for x in sys.argv[3:])
    t0 = time.time()
    res = window_census(prof, a, gstar)
    gs = sorted({x["g"] for x in res["admitted"]})
    print(f"prof={prof} a={a} g*={gstar} leaves={res['leaves']} nodes={res['nodes']} cut={res['cut']} "
          f"rejected={res['rejected']} admitted={len(res['admitted'])} g_admitted={gs} "
          f"max_g={max(gs) if gs else None} time={time.time() - t0:.1f}s")


# ------------------------------------------------------------------ fast leaf test (numpy, exact integers)
def _adjugate(A):
    """Integer adjugate and determinant of a small integer matrix (exact)."""
    n = len(A)
    d = bareiss(A)
    adj = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            minor = [row[:j] + row[j + 1:] for k, row in enumerate(A) if k != i]
            adj[j][i] = (-1) ** (i + j) * bareiss(minor)
    return adj, d


_XS = {}


def _xs(r):
    import numpy as np
    if r not in _XS:
        xs = [x for x in product((-1, 0, 1), repeat=r) if any(x)]
        _XS[r] = np.array(xs, dtype=np.int64).T          # r x (3^r - 1)
    return _XS[r]


def section_fast(classes, r):
    """Same lines as rank_exclusion.section (keyed differently): returns the
    list of supports of the projective ternary lines, or None if rank < r.
    Exact: lambda = adj(A) x / det A with A an invertible set of r present
    column types; a line is accepted iff every present type gives a value in
    {-det, 0, det}."""
    import numpy as np
    cols = [canon(pre) for pre, _ in classes]
    mult = np.array([c for _, c in classes], dtype=np.int64)
    basis = None
    for J in combinations(range(len(cols)), r):
        if bareiss([list(cols[k]) for k in J]) != 0:
            basis = J
            break
    if basis is None:
        return None
    adj, d = _adjugate([list(cols[k]) for k in basis])
    Cm = np.array(cols, dtype=np.int64)                          # p x r
    vals = Cm @ np.array(adj, dtype=np.int64) @ _xs(r)           # p x (3^r-1), = d * (T_k . lambda)
    ok = np.all((vals == 0) | (vals == d) | (vals == -d), axis=0)
    sup = ((vals != 0) * mult[:, None]).sum(axis=0)
    # each projective line appears twice (x and -x)
    return sorted(int(s) for s in sup[ok])[::2] if False else _halve(sup[ok], vals[:, ok])


def _halve(sup, vals):
    seen, out = set(), []
    for j in range(vals.shape[1]):
        col = tuple(int(v) for v in vals[:, j])
        neg = tuple(-v for v in col)
        if neg in seen:
            continue
        seen.add(col)
        out.append(int(sup[j]))
    return out


def no_short_kernel(classes, r):
    """Cheap necessary test: (exact) the row space contains e_i or e_i +- e_j
    for two columns of the SAME class trivially?  Columns in one class are
    equal, so e_i - e_j (support 2) is in the row-space annihilator... no:
    equal columns i, j give e_i - e_j orthogonal to every row, i.e. NOT a
    relation.  So no shortcut here; kept for documentation."""
    return True


def leaf_test_fast(classes, prof, n=17, rej=2):
    """Same decisions as leaf_test (tested against it)."""
    r = len(prof)
    sups = section_fast(classes, r)
    if sups is None:
        return False, "rank"
    if any(s <= rej for s in sups):
        return False, "short"
    D = delta_bounds(n)
    A = sum((1 if s % 2 else -1) * 2 ** (n - s) for s in sups)
    B = sum((1 if s % 2 else -1) * s * 2 ** (n - s) for s in sups)
    # S_O 2^(n-1) = A delta + B; not excluded iff A d + B >= d 2^(n-1) at some endpoint
    if not any(A * d + B >= d * 2 ** (n - 1) for d in D):
        return False, "riesz"
    return leaf_test(classes, prof, n, rej)          # full exact test for survivors
