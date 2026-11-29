"""Lonely intervals of an integer tuple, and the primes at which it gives a
base with a witness-free q-lift (Proposition A of notes/lonely-runner/level5.md).

  lonely_intervals(v)  -> the maximal closed intervals [alpha, beta] of
                          L(v) = {t in [0,1] : ||t v_i|| >= 1/(k+1) for all i},
                          as exact Fractions (single points have alpha = beta)
  misses_grid(iv, N)   -> True iff no interval contains a point of (1/N) Z
  primes_for(v, q, pmax) -> (primes p at which v mod p is a base,
                             those at which v mod q is also a witness-free q-lift)

Usage: python3 nearlonely.py q pmax v_1 ... v_k
"""
import sys
from fractions import Fraction
from math import ceil, floor


def lonely_intervals(v):
    k = len(v)
    d = Fraction(1, k + 1)
    cur = [(Fraction(0), Fraction(1))]
    for x in sorted(set(abs(y) for y in v)):
        # runner x is lonely on [n/x + d/x, (n+1)/x - d/x], n = 0 .. x-1
        allowed = [(Fraction(n) / x + d / x, Fraction(n + 1) / x - d / x) for n in range(x)]
        nxt = []
        j = 0
        for a, b in cur:
            while j < len(allowed) and allowed[j][1] < a:
                j += 1
            i = j
            while i < len(allowed) and allowed[i][0] <= b:
                lo, hi = max(a, allowed[i][0]), min(b, allowed[i][1])
                if lo <= hi:
                    nxt.append((lo, hi))
                i += 1
        cur = nxt
    return cur


def misses_grid(iv, N):
    return all(ceil(a * N) > floor(b * N) for a, b in iv)


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def primes_for(v, q, pmax):
    k = len(v)
    iv = lonely_intervals(v)
    base = [p for p in range(k + 2, pmax + 1) if is_prime(p) and all(x % p for x in v) and misses_grid(iv, p)]
    lift = [p for p in base if p != q and misses_grid(iv, q * p)]
    return base, lift


if __name__ == "__main__":
    q, pmax = int(sys.argv[1]), int(sys.argv[2])
    v = list(map(int, sys.argv[3:]))
    iv = lonely_intervals(v)
    longest = max(b - a for a, b in iv)
    print("intervals:", len(iv), " longest:", longest, "=", float(longest), " total:", float(sum(b - a for a, b in iv)))
    base, lift = primes_for(v, q, pmax)
    print("primes p <= %d at which v mod p is a base: %s" % (pmax, base))
    print("... and v mod %d is a witness-free lift: %s" % (q, lift))
