"""Exact check of continuous shifted covers (notes/lonely-runner/new-ideas17.md, §3.3).

A *shifted cover at threshold 1/n* is a finite list of runners (s, sigma),
s a positive integer and sigma a rational shift, such that for every real t

    min_i || s_i t + sigma_i ||  <  1/n .

With shifts in {0, 1/2} (U = unshifted speeds, H = half-shifted speeds) such
a cover gives, for every prime p > 2 max(U | H), a cover of the order-2 level-2
universe of ccount.c / tau2.c (types w = u and w = p - h in Z_{2p}, odd
times a/(2p)): at an odd time a the type p - h sits at a/2 - h a/(2p) =
1/2 - h t (mod 1), with t = a/(2p).

Exact method.  The close set of one runner is a union of open intervals with
rational endpoints.  [0, 1] is covered by open intervals iff the greedy walk
"from the current point x, jump to the largest right end b of an interval
(a, b) with a < x < b" passes 1.  If the walk stops, the stopping point is an
uncovered t (returned as a certificate).
"""
from fractions import Fraction as F
import sys


def intervals(s, shift, n):
    """Open intervals (a, b) of t in a neighbourhood of [0, 1] with ||s t + shift|| < 1/n."""
    out = []
    for j in range(-2, s + 3):
        a = (F(j) - F(1, n) - shift) / s
        b = (F(j) + F(1, n) - shift) / s
        if b > -1 and a < 2:
            out.append((a, b))
    return out


def first_gap(runners, n):
    """None if the runners cover [0, 1] (hence the circle); else an uncovered t in [0, 1]."""
    ivs = []
    for s, sh in runners:
        ivs += intervals(s, F(sh), n)
    x = F(0)
    while True:
        best = None
        for a, b in ivs:
            if a < x < b and (best is None or b > best):
                best = b
        if best is None:
            return x
        if best > 1:
            return None
        x = best


def runners_from(U, H):
    return [(u, F(0)) for u in U] + [(h, F(1, 2)) for h in H]


def dist(x):
    x = x - (x.numerator // x.denominator)
    return min(x, 1 - x)


def direct_check(runners, n, t):
    """Smallest distance at time t (exact)."""
    return min(dist(s * t + F(sh)) for s, sh in runners)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 18
    for U, H in [([1, 3, 5, 7, 12], [1, 2, 3, 4, 5, 7, 8]), ([1, 3, 5, 7], [1, 2, 3, 4, 5, 6, 7, 8])]:
        R = runners_from(U, H)
        g = first_gap(R, n)
        print("threshold 1/%d, U=%s, H=%s (%d runners): %s" % (n, U, H, len(R),
              "COVER" if g is None else "gap at t=%s (min dist %s)" % (g, direct_check(R, n, g))))
