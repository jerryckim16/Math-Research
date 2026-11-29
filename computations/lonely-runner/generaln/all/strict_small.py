"""Strict versus non-strict near the top of the window (general-n-window.md, §5).

For small n and every n-set V of positive integers with max V = M, M in
[n+1, 2n+2], compute ML(V) exactly (lonely.max_loneliness) and count
  * counterexamples: ML < 1/(n+1)   (none expected: the conjecture is known here),
  * tight sets:      ML = 1/(n+1),
by M.  Usage: python3 strict_small.py n_max
"""
import os
import sys
from fractions import Fraction
from itertools import combinations

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from lonely import max_loneliness  # noqa: E402


def table(n):
    out = {}
    d = Fraction(1, n + 1)
    for M in range(n + 1, 2 * n + 3):
        bad = tight = tot = 0
        ex = None
        for r in combinations(range(1, M), n - 1):
            V = list(r) + [M]
            ml = max_loneliness(V)
            ml = ml[0] if isinstance(ml, tuple) else ml
            tot += 1
            if ml < d:
                bad += 1
            elif ml == d:
                tight += 1
                if ex is None:
                    ex = V
        out[M] = (tot, bad, tight, ex)
    return out


if __name__ == "__main__":
    for n in range(2, int(sys.argv[1]) + 1):
        for M, (tot, bad, tight, ex) in table(n).items():
            print("n=%d M=%d (2n%+d) sets=%d counterexamples=%d tight=%d example=%s" % (n, M, M - 2 * n, tot, bad, tight, ex))
