"""Lemma M (notes/lonely-runner/enumfree17.md, section 2): the slice form of
retention, as an independent Python check of xcasc at one lift step.

A level-l lift of the base b is a residue vector e in Z_l^k.  By Lemma M it is
retained (extended-improper) iff
  (i)  for every grid time (a, s) in Z_p x (Z_l minus 0) some coordinate i has
       || a b_i / p + s e_i / l || < 1/(k+1)       (slice s = 0 is the base itself), and
  (ii) neither the gcd clause nor Lemma S at a divisor d >= 2 of l settles e.
"""
from math import gcd


def fold(x, p):
    x %= p
    return min(x, p - x)


def covers(base, k, p):
    h = (p - 1) // 2
    return all(any((k + 1) * fold(a * v, p) < p for v in base) for a in range(1, h + 1))


def settled(e, k, l):
    n = len(e)
    for i in range(n):
        g = l
        for j in range(n):
            if j != i:
                g = gcd(g, e[j])
        if g > 1:
            return True
    for d in range(2, l + 1):
        if l % d:
            continue
        E = [x for x in e if x % d]
        cost = sum(gcd(x, d) * -(-2 * d // ((k + 1) * gcd(x, d))) for x in E)
        if len(E) >= 2 and cost < d:
            return True
    return False


def slice_masks(base, k, p, l):
    """masks[i][e]: bitmask of the folded nonzero-slice times blocked by coordinate i with residue e."""
    lp = l * p
    els = []
    for s in range(1, l):
        for a in range(p):
            a2, s2 = (-a) % p, (-s) % l
            if (s2, a2) < (s, a):
                continue
            els.append((a, s))
    masks = []
    for v in base:
        row = []
        for e in range(l):
            m = 0
            for idx, (a, s) in enumerate(els):
                x = (l * a * v + p * s * e) % lp
                if (k + 1) * min(x, lp - x) < lp:
                    m |= 1 << idx
            row.append(m)
        masks.append(row)
    return masks, (1 << len(els)) - 1


def has_retained_lift(base, k, p, l):
    """True iff some e in Z_l^k satisfies (i) and (ii) of Lemma M (base assumed covering)."""
    base = sorted(base)
    n = len(base)
    masks, full = slice_masks(base, k, p, l)
    suf = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        u = 0
        for m in masks[i]:
            u |= m
        suf[i] = suf[i + 1] | u
    e = [0] * n

    def rec(i, cur):
        if cur | suf[i] != full:
            return False
        if i == n:
            return not settled(e, k, l)
        lo = e[i - 1] if i > 0 and base[i] == base[i - 1] else 0   # equal classes: non-decreasing residues
        for r in range(lo, l):
            e[i] = r
            if rec(i + 1, cur | masks[i][r]):
                return True
        return False

    return rec(0, 0)
