"""Independent checks on lifting-tree node lists (plain Python, exact).

* node_valid(C, p, E, M): C covers every time s/D, D | M, and has val < E.
* survivor_from_node(C, p, E, M): a concrete multiset of 17 residues mod M
  extending C, checked directly against (W) and (V) -- so every stored node
  is witnessed by a genuine survivor mod M (negative-control direction).
* captured(X, nodes, p, M): some node, times some unit, injects into the
  multiset X (each element a reduction of its coordinate, up to sign) --
  the completeness direction, tested on survivors found by other means.
* witness_free(X, M), valsum(X, p, E, M): direct brute force on the 1/M grid.
"""
from __future__ import annotations

import sys
from math import gcd

K = 17


def cls(x, m):
    x %= m
    return min(x, m - x)


def vp(x, p):
    if x == 0:
        return 10 ** 9
    e = 0
    while x % p == 0:
        x //= p
        e += 1
    return e


def witness_free(X, M):
    """no T in Z/M with 18 |T x mod M|_sym >= M for all x in X"""
    for T in range(M):
        if all(18 * min((T * x) % M, M - (T * x) % M) >= M for x in X):
            return False
    return True


def valsum(X, p, E, M):
    return sum(min(vp(x % M, p) if x % M else vp(M, p), E) for x in X)


def times(M):
    return [(s, D) for D in range(2, M + 1) if M % D == 0
            for s in range(1, D // 2 + 1) if gcd(s, D) == 1]


def kills(x, m, s, D):
    if m % D:
        return False
    r = (x * s) % D
    return 18 * min(r, D - r) < D


def node_val(C, p, E):
    return sum(min(vp(x % m, p) if x % m else vp(m, p), vp(m, p), E) for (x, m) in C)


def node_valid(C, p, E, M):
    if len(C) > K or node_val(C, p, E) >= E:
        return False
    if any(M % m for (_, m) in C):
        return False
    return all(any(kills(x, m, s, D) for (x, m) in C) for (s, D) in times(M))


def survivor_from_node(C, p, E, M):
    X = []
    for (x, m) in C:
        # a lift mod M of x mod m with the smallest p-adic valuation
        best = None
        for k in range(M // m):
            y = (x + k * m) % M
            v = vp(y, p) if y else vp(M, p)
            if best is None or v < best[0]:
                best = (v, y)
        X.append(best[1])
    X += [1] * (K - len(X))
    assert witness_free(X, M), (C, X)
    assert valsum(X, p, E, M) < E, (C, X)
    return X


def read_nodes(path):
    out = []
    with open(path) as f:
        for line in f:
            t = list(map(int, line.split()))
            if t:
                out.append(tuple((t[1 + 2 * i], t[2 + 2 * i]) for i in range(t[0])))
    return out


def _inject(C, X):
    """bipartite matching: each element (x mod m) to a distinct coordinate y with y = +-x mod m"""
    adj = [[j for j, y in enumerate(X) if cls(y, m) == x] for (x, m) in C]
    match = [-1] * len(X)

    def aug(i, seen):
        for j in adj[i]:
            if j not in seen:
                seen.add(j)
                if match[j] < 0 or aug(match[j], seen):
                    match[j] = i
                    return True
        return False
    return all(aug(i, set()) for i in range(len(C)))


def captured(X, nodes, p, M):
    units = [u for u in range(1, M) if gcd(u, M) == 1]
    for C in nodes:
        for u in units:
            uC = [(cls(u * x, m), m) for (x, m) in C]
            if _inject(uC, X):
                return C
    return None


if __name__ == "__main__":
    p, E, M = map(int, sys.argv[1:4])
    nodes = read_nodes(sys.argv[4])
    bad = [C for C in nodes if not node_valid(C, p, E, M)]
    for C in nodes:
        survivor_from_node(C, p, E, M)
    print(f"{len(nodes)} nodes, {len(bad)} invalid; every node extends to a checked survivor mod {M}")
