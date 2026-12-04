"""Reference (slow, independent) implementation of one lifting step.

Written separately from lift3.c, with a different enumeration: for each
parent node, all minimal item sets S are enumerated by a plain recursion
that branches on the smallest uncovered new time and deduplicates item sets
with a Python set (no forbidden-candidate bookkeeping, no candidate-count
heuristics); the budget test uses an explicit maximum-weight matching by
brute force over item -> parent assignments; the canonical form is the
minimum over *all* units mod L (no shortcut).  Used to cross-check lift3.c
on small levels.  Semantics: see lift3.c and notes/lonely-runner/forced-divisor17.md.
"""
from __future__ import annotations

import sys
from functools import lru_cache
from itertools import permutations
from math import gcd

K = 17


def cls(x, m):
    x %= m
    return min(x, m - x)


def vp_cap(x, p, cap):
    if x == 0:
        return cap
    e = 0
    while e < cap and x % p == 0:
        x //= p
        e += 1
    return e


def vpm(m, p):
    e = 0
    while m % p == 0:
        m //= p
        e += 1
    return e


def val(x, m, p, E):
    return min(vp_cap(x % m, p, vpm(m, p)), E)


def times(M):
    out = []
    for D in range(2, M + 1):
        if M % D:
            continue
        for s in range(1, D // 2 + 1):
            if gcd(s, D) == 1:
                out.append((s, D))
    return out


def kills(x, m, s, D):
    if m % D:
        return False
    r = (x * s) % D
    return 18 * min(r, D - r) < D


def lcm(a, b):
    return a // gcd(a, b) * b


def best_matching(S, parents, p, E):
    """max (count, weight) matching items->parents; brute force over injections."""
    best = (0, 0)
    n = len(parents)
    # dynamic programming over items with bitmask of used parents
    @lru_cache(maxsize=None)
    def go(j, used):
        if j == len(S):
            return (0, 0)
        res = go(j + 1, used)
        for i, (x, m) in enumerate(parents):
            if not (used >> i) & 1 and cls(S[j], m) == x:
                c, w = go(j + 1, used | (1 << i))
                cand = (c + 1, w + val(x, m, p, E))
                # we need max count and max weight separately: keep lexicographic on (count, weight)
                res = max(res, cand)
        return res
    # max count and max weight may come from different matchings; compute both
    c_best = go(0, 0)[0]

    @lru_cache(maxsize=None)
    def gw(j, used):
        if j == len(S):
            return 0
        res = gw(j + 1, used)
        for i, (x, m) in enumerate(parents):
            if not (used >> i) & 1 and cls(S[j], m) == x:
                res = max(res, gw(j + 1, used | (1 << i)) + val(x, m, p, E))
        return res
    return c_best, gw(0, 0)


def reduce_node(elems, p, E, M):
    """Lower precisions to private-time lcm (keeping the valuation), drop
    valuation-0 elements without private times.  Same rule as lift3.c, in
    the same deterministic order (precision desc, then x)."""
    el = sorted(elems, key=lambda e: (-e[1], e[0]))
    T = times(M)
    def cover_count(el):
        cnt = {}
        for (x, m) in el:
            if m == 0:
                continue
            for (s, D) in T:
                if kills(x, m, s, D):
                    cnt[(s, D)] = cnt.get((s, D), 0) + 1
        return cnt
    changed = True
    el = [list(e) for e in el]
    while changed:
        changed = False
        for e in el:
            x, m = e
            if m == 0:
                continue
            cnt = cover_count(el)
            vm = vpm(m, p)
            v = vp_cap(x % m, p, vm)
            keep = p ** min(v + 1, vm)
            need = keep
            priv = [(s, D) for (s, D) in T if kills(x, m, s, D) and cnt[(s, D)] == 1]
            for (s, D) in priv:
                need = lcm(need, D)
            if not priv and v == 0:
                e[1] = 0
                changed = True
                continue
            if need < m:
                e[0], e[1] = cls(x, need), need
                changed = True
    return [tuple(e) for e in el if e[1]]


def canon(el):
    L = 1
    for (_, m) in el:
        L = lcm(L, m)
    best = None
    for u in range(1, L // 2 + 1 if L > 2 else 2):
        if gcd(u, L) != 1:
            continue
        t = sorted(((m, cls(u * x, m)) for (x, m) in el))
        t = tuple((x, m) for (m, x) in t)
        if best is None or t < best:
            best = t
    return best


def children(parent, p, E, M0, q):
    M = M0 * q
    T = times(M)
    new = [(s, D) for (s, D) in T if M0 % D]
    H = M // 2
    killers = {t: [y for y in range(H + 1) if kills(y, M, *t)] for t in new}
    pv = sum(val(x, m, p, E) for (x, m) in parent)
    found = set()
    seen = set()

    def ok_budget(S):
        vs = sum(val(y, M, p, E) for y in S)
        c, w = best_matching(tuple(S), tuple(parent), p, E)
        return len(S) + len(parent) - c <= K and vs + pv - w < E

    def private_ok(S):
        for y in S:
            if not any(kills(y, M, *t) and all(not kills(z, M, *t) for z in S if z != y) for t in new):
                return False
        return True

    def rec(S):
        key = frozenset(S)
        if key in seen:
            return
        seen.add(key)
        if not private_ok(S) or not ok_budget(S):
            return
        unc = [t for t in new if not any(kills(y, M, *t) for y in S)]
        if not unc:
            found.add(key)
            return
        t = unc[0]
        for y in killers[t]:
            if y not in S:
                rec(S | {y})

    rec(frozenset())
    out = set()
    for S in found:
        rest = [(x, m) for (x, m) in parent if not any(cls(y, m) == x for y in S)]
        el = rest + [(y, M) for y in S]
        out.add(canon(reduce_node(el, p, E, M)))
    return out


def read_nodes(path):
    out = []
    with open(path) as f:
        for line in f:
            t = list(map(int, line.split()))
            if not t:
                continue
            n = t[0]
            out.append(tuple((t[1 + 2 * i], t[2 + 2 * i]) for i in range(n)))
    return out


def main(argv):
    p, E, M0, q = map(int, argv[:4])
    parents = read_nodes(argv[4])
    allc = set()
    for par in parents:
        allc |= children(list(par), p, E, M0, q)
    for c in sorted(allc):
        print(len(c), " ".join(f"{x} {m}" for (x, m) in c))


def recanon_file(path):
    """Full-orbit canonical forms of the nodes in a file (for comparisons)."""
    return {canon(list(n)) for n in read_nodes(path)}


def compare_main(argv):
    a, b = recanon_file(argv[0]), recanon_file(argv[1])
    print(f"{len(a)} vs {len(b)} orbits; equal: {a == b}; "
          f"only first: {len(a - b)}; only second: {len(b - a)}")
    return a == b


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        sys.exit(0 if compare_main(sys.argv[2:]) else 1)
    main(sys.argv[1:])
