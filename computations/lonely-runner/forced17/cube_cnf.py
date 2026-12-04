"""Class-set CNF for "some survivor mod M = p^A extends the node C" (relaxed).

Variables y_r for classes r in [0, M/2] (r stands for {r, -r}): "some
coordinate of v is = +-r mod M".  Clauses (each is implied by the existence
of a vector v with no lonely time on the 1/M grid, sum_i min(v_p(v_i), E) < E,
into whose coordinates the elements of C inject):
  (W) for every reduced time s/D, D | M: OR of y_r over classes r killing it;
  (C) for every element (x mod m) of C: OR of y_r over classes r = +-x mod m;
  (K) at most 17 of the y_r are true (sequential counter);
  (V) sum_r min(v_p(r mod M), E) * y_r <= E - 1 (sequential counter over
      val-weighted copies).
These are necessary conditions only (the injection of C is relaxed to (C)),
so UNSAT is a sound certificate that no survivor mod M extends C, and hence
(with the node list being complete) that none exists at all.
"""
from __future__ import annotations

import sys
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


def seq_atmost(clauses, nv, xs, k):
    """Sinz sequential counter, at most k of xs true; returns new nv."""
    n = len(xs)
    if k >= n:
        return nv
    if k == 0:
        for x in xs:
            clauses.append([-x])
        return nv
    s = []
    for i in range(n):
        s.append(list(range(nv + 1, nv + k + 1)))
        nv += k
    clauses.append([-xs[0], s[0][0]])
    for l in range(1, k):
        clauses.append([-s[0][l]])
    for i in range(1, n):
        clauses.append([-xs[i], s[i][0]])
        clauses.append([-s[i - 1][0], s[i][0]])
        for l in range(1, k):
            clauses.append([-xs[i], -s[i - 1][l - 1], s[i][l]])
            clauses.append([-s[i - 1][l], s[i][l]])
        clauses.append([-xs[i], -s[i - 1][k - 1]])
    return nv


def build(p, E, M, cube):
    H = M // 2
    y = lambda r: r + 1
    nv = H + 1
    clauses = []
    vpM = vp_cap(0, p, 10 ** 6) if False else None
    A = 0
    t = M
    while t % p == 0:
        t //= p
        A += 1
    val = [min(vp_cap(r, p, A), E) for r in range(H + 1)]
    for D in range(2, M + 1):
        if M % D:
            continue
        for s in range(1, D // 2 + 1):
            if gcd(s, D) != 1:
                continue
            cl = []
            for r in range(H + 1):
                w = (r * s) % D
                if 18 * min(w, D - w) < D:
                    cl.append(y(r))
            clauses.append(cl)
    for (x, m) in cube:
        clauses.append([y(r) for r in range(H + 1) if cls(r, m) == x])
    for r in range(H + 1):
        if val[r] >= E:
            clauses.append([-y(r)])
    nv = seq_atmost(clauses, nv, [y(r) for r in range(H + 1)], K)
    wl = [y(r) for r in range(H + 1) for _ in range(val[r])]
    nv = seq_atmost(clauses, nv, wl, E - 1)
    return nv, clauses


def write(path, nv, clauses, header=""):
    with open(path, "w") as f:
        if header:
            f.write(f"c {header}\n")
        f.write(f"p cnf {nv} {len(clauses)}\n")
        for cl in clauses:
            f.write(" ".join(map(str, cl)) + " 0\n")


def parse_node(line):
    t = list(map(int, line.split()))
    return [(t[1 + 2 * i], t[2 + 2 * i]) for i in range(t[0])]


if __name__ == "__main__":
    p, E, M = map(int, sys.argv[1:4])
    out = sys.argv[4]
    cube = parse_node(sys.argv[5]) if len(sys.argv) > 5 else []
    nv, cl = build(p, E, M, cube)
    write(out, nv, cl, f"cube-cnf p={p} E={E} M={M} cube={cube}")
