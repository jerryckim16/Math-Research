"""Independent checker for Lemma F certificates (general-n-window.md).

Shares no code with fraccert.py.  A certificate file has a header line
"n M" and then lines "q a y_num y_den" (one time a/q with weight y > 0).
The check, all in exact integers and Fractions:
  * every q >= 1, y > 0;
  * the bad set B(a/q) = {x in [1,M] : ||x a/q|| < 1/(n+1)} is computed
    from the definition (x a mod q, for every x), and must not contain M;
  * beta = sum y - sum_{x<M} max(0, c_x - 1) with c_x = sum_{x in B} y;
  * accept iff beta > n - 1.
Optional K (threshold 1/K) for negative controls.

Lemma F' trees (branch on x in V / x not in V, a Lemma F bound at every
leaf, with the fixed-in set I and fixed-out set O) are checked by
check_tree: every leaf needs beta > n - 1 - |I|, computed on the bad sets
that miss I and M, with the elements of O deleted.

Usage: python3 check_frac.py cert.txt [K]
"""
import sys
from fractions import Fraction


def dist_lt(x, a, q, K):
    """||x a/q|| < 1/K, exactly."""
    r = (x * a) % q
    return K * min(r, q - r) < q


def check(lines, K=None):
    """Returns (ok, n, M, beta)."""
    rows = [l.split() for l in lines if l.strip() and not l.startswith("#")]
    n, M = int(rows[0][0]), int(rows[0][1])
    if K is None:
        K = n + 1
    if not (n >= 1 and M >= 2):
        return False, n, M, None
    cover = [Fraction(0)] * (M + 1)
    total = Fraction(0)
    for r in rows[1:]:
        q, a, yn, yd = (int(v) for v in r)
        y = Fraction(yn, yd)
        if q < 1 or y <= 0:
            return False, n, M, None
        if dist_lt(M, a, q, K):
            return False, n, M, None
        total += y
        for x in range(1, M):
            if dist_lt(x, a, q, K):
                cover[x] += y
    b = total - sum(max(Fraction(0), c - 1) for c in cover[1:M])
    return b > n - 1, n, M, b


def bad_def(M, a, q, K):
    return [x for x in range(1, M + 1) if dist_lt(x, a, q, K)]


def check_tree(lines, K=None):
    """Check a Lemma F' tree (see fraccert.write_tree).  Returns (ok, n, M, leaves)."""
    rows = [l.split() for l in lines if l.strip() and not l.startswith("#")]
    n, M = int(rows[0][0]), int(rows[0][1])
    if K is None:
        K = n + 1
    nodes = {}
    i = 1
    while i < len(rows):
        r = rows[i]
        if r[0] != "N":
            return False, n, M, 0
        I = frozenset() if r[1] == "-" else frozenset(int(v) for v in r[1].split(","))
        O = frozenset() if r[2] == "-" else frozenset(int(v) for v in r[2].split(","))
        kind = r[3]
        if kind == "branch":
            data = int(r[4]); i += 1
        elif kind == "empty":
            data = (int(r[4]), int(r[5])); i += 1
        elif kind == "leaf":
            k = int(r[4])
            data = [tuple(int(v) for v in rows[i + 1 + j]) for j in range(k)]
            i += 1 + k
        else:
            return False, n, M, 0
        if (I, O) in nodes:
            return False, n, M, 0
        nodes[(I, O)] = (kind, data)
    leaves = 0
    stack = [(frozenset(), frozenset())]
    while stack:
        I, O = stack.pop()
        if (I, O) not in nodes:
            return False, n, M, leaves
        kind, data = nodes[(I, O)]
        if kind == "branch":
            x = data
            if not (1 <= x < M) or x in I or x in O:
                return False, n, M, leaves
            stack.append((I | {x}, O))
            stack.append((I, O | {x}))
            continue
        leaves += 1
        if kind == "empty":
            q, a = data
            B = bad_def(M, a, q, K)
            if M in B or I.intersection(B) or [x for x in B if x not in O]:
                return False, n, M, leaves
            continue
        cover = {}
        total = Fraction(0)
        for (q, a, yn, yd) in data:
            y = Fraction(yn, yd)
            if q < 1 or y <= 0:
                return False, n, M, leaves
            B = bad_def(M, a, q, K)
            if M in B or I.intersection(B):
                return False, n, M, leaves
            total += y
            for x in B:
                if x not in O:
                    cover[x] = cover.get(x, 0) + y
        b = total - sum(max(Fraction(0), c - 1) for c in cover.values())
        if not b > n - 1 - len(I):
            return False, n, M, leaves
    return True, n, M, leaves


if __name__ == "__main__":
    K = int(sys.argv[2]) if len(sys.argv) > 2 else None
    lines = open(sys.argv[1]).read().splitlines()
    if any(l.startswith("N ") for l in lines):
        ok, n, M, leaves = check_tree(lines, K)
        print("tree n=%d M=%d leaves=%d: %s" % (n, M, leaves, "ACCEPT" if ok else "REJECT"))
        sys.exit(0 if ok else 1)
    ok, n, M, b = check(lines, K)
    print("n=%d M=%d beta=%s (%.6f) need > %d: %s" % (n, M, b, float(b) if b is not None else -1, n - 1, "ACCEPT" if ok else "REJECT"))
    sys.exit(0 if ok else 1)
