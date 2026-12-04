"""Slot encoding of "a 17-vector mod p^A with no lonely time on the 1/p^A grid
and small p-adic valuation" as CNF; used for an independent (SAT + LRAT)
re-check of the lifting tree's closing claims.

Semantics.  Coordinates X_0..X_16 are residues mod p^A, written in base-p
digits.  For every reduced time s/p^c (1 <= c <= A, p !| s, 1 <= s <= p^c/2)
some X_j must kill it: 18 * |X_j s mod p^c|_sym < p^c.  Valuation:
sum_j min(v_p(X_j mod p^A), E) <= E - 1 (with v_p(0 mod p^A) = A).  A *cube*
fixes the low digits of the first n slots to a node (x_j mod p^b_j) of the
lifting tree (WLOG with sign +, since negating one coordinate changes
nothing).  If the CNF of a cube is unsatisfiable, no vector with no lonely
time on the 1/p^A grid and valuation sum < E extends that node.

Variables (all documented in the CNF header comments "c var ..."):
  digit literals  D[j][k][r]  (p = 2: one variable per (j,k), r=1 is the
                   literal, r=0 its negation; p = 3: one-hot triples)
  value literals  Z[c][j][r]  for residues r mod p^c that kill some level-c
                   time; Z -> digits of r, and digits of r -> Z
  divisibility    T[j][k]     (k = 1..min(E, A)): digits 0..k-1 zero -> T
  counter         a sequential counter enforcing sum_{j,k} T[j][k] <= E - 1
"""
from __future__ import annotations

import sys
from math import gcd

K = 17


class CNF:
    def __init__(self):
        self.nv = 0
        self.clauses = []
        self.comments = []

    def var(self, name=None):
        self.nv += 1
        if name is not None:
            self.comments.append(f"c var {self.nv} {name}")
        return self.nv

    def add(self, cl):
        self.clauses.append(list(cl))

    def write(self, path):
        with open(path, "w") as f:
            for c in self.comments:
                f.write(c + "\n")
            f.write(f"p cnf {self.nv} {len(self.clauses)}\n")
            for cl in self.clauses:
                f.write(" ".join(map(str, cl)) + " 0\n")


def digits(r, p, n):
    out = []
    for _ in range(n):
        out.append(r % p)
        r //= p
    return out


def kills(r, s, D):
    t = (r * s) % D
    return 18 * min(t, D - t) < D


def build(p, E, A, cube=(), lex_free=False):
    """cube: list of (x, b) meaning slot j = x mod p^b (low digits fixed)."""
    F = CNF()
    PA = p ** A
    # digit literals
    D = [[None] * A for _ in range(K)]
    for j in range(K):
        for k in range(A):
            if p == 2:
                v = F.var(f"bit slot={j} pos={k}")
                D[j][k] = {0: -v, 1: v}
            else:
                vs = [F.var(f"digit slot={j} pos={k} val={r}") for r in range(p)]
                F.add(vs)                                   # at least one
                for a in range(p):
                    for b in range(a + 1, p):
                        F.add([-vs[a], -vs[b]])             # at most one
                D[j][k] = {r: vs[r] for r in range(p)}

    def neq(j, k, r):
        """literal meaning digit (j,k) != r"""
        if p == 2:
            return -D[j][k][r]
        return -D[j][k][r]

    # value literals per level and time clauses
    for c in range(1, A + 1):
        Pc = p ** c
        times = [s for s in range(1, Pc // 2 + 1) if s % p]
        useful = sorted({r for r in range(Pc) for s in times if kills(r, s, Pc)})
        Z = {}
        for j in range(K):
            for r in useful:
                z = F.var(f"value level={c} slot={j} res={r}")
                Z[(j, r)] = z
                dg = digits(r, p, c)
                for k in range(c):
                    F.add([-z, D[j][k][dg[k]]])
                F.add([z] + [neq(j, k, dg[k]) for k in range(c)])
        for s in times:
            F.add([Z[(j, r)] for j in range(K) for r in useful if kills(r, s, Pc)])
    # divisibility flags and valuation counter
    kmax = min(E, A)
    T = []
    for j in range(K):
        for k in range(1, kmax + 1):
            t = F.var(f"div slot={j} pow={k}")
            # digits 0..k-1 all zero -> t
            F.add([neq(j, i, 0) for i in range(k)] + [t])
            T.append(t)
    seq_counter_atmost(F, T, E - 1)
    # cube
    for j, (x, b) in enumerate(cube):
        dg = digits(x % (p ** b), p, b)
        for k in range(b):
            F.add([D[j][k][dg[k]]])
    F.comments.insert(0, f"c slot-cnf p={p} E={E} A={A} cube={list(cube)}")
    return F


def seq_counter_atmost(F, xs, k):
    """Sinz sequential counter: at most k of xs true.  s[i][l] = 'at least l+1
    of xs[0..i] true' (only the -> direction is needed)."""
    n = len(xs)
    if k >= n:
        return
    if k == 0:
        for x in xs:
            F.add([-x])
        return
    s = [[F.var(f"cnt i={i} l={l}") for l in range(k)] for i in range(n)]
    F.add([-xs[0], s[0][0]])
    for l in range(1, k):
        F.add([-s[0][l]])
    for i in range(1, n):
        F.add([-xs[i], s[i][0]])
        F.add([-s[i - 1][0], s[i][0]])
        for l in range(1, k):
            F.add([-xs[i], -s[i - 1][l - 1], s[i][l]])
            F.add([-s[i - 1][l], s[i][l]])
        F.add([-xs[i], -s[i - 1][k - 1]])


def read_cube(line, p):
    """node line 'n x1 m1 ...' (m_i powers of p) -> [(x_i, b_i)]"""
    t = list(map(int, line.split()))
    out = []
    for i in range(t[0]):
        x, m = t[1 + 2 * i], t[2 + 2 * i]
        b = 0
        while m > 1:
            assert m % p == 0
            m //= p
            b += 1
        out.append((x, b))
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("p", type=int)
    ap.add_argument("E", type=int)
    ap.add_argument("A", type=int)
    ap.add_argument("out")
    ap.add_argument("--cube", default="")
    a = ap.parse_args()
    cube = read_cube(a.cube, a.p) if a.cube else []
    build(a.p, a.E, a.A, cube).write(a.out)
