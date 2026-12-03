"""Non-tight integer tuples that are level-one bases at large primes.

An integer k-tuple v with ML(v) > 1/(k+1) is a base of I(k,p,1) exactly when
no point of (1/p)Z lies in its lonely set L(v) (level5/nearlonely.py,
Proposition A of level5.md).  This script scans the one-entry modifications

    v(r, x) = ([k] \\ {r}) + {x},     1 <= r <= k,  k < x <= XMAX,

and reports, for each, the primes p in (k+1, PMAX] at which v mod p is a base.
Pairs with v mod p in the unit orbit of (1..k) are left out (e.g. x = +-r mod p).
Every such (v, p) with v not tight proves that p is NOT rigid for k (level one
at p is larger than the tight instances): an exact, enumeration-free lower
bound for the rigidity threshold P_one(k).

A prime p >= 1/l, l the longest lonely interval, always has a grid point in
that interval.  So if PMAX >= 1/l for every non-tight tuple of the scan, the
list of base primes is complete for all primes, not only up to PMAX.

Usage: python3 nearbase.py K XMAX PMAX        -> JSON on stdout
       python3 nearbase.py two K MMAX PMAX    (two-entry modifications by multiples)
"""
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "level5"))
from nearlonely import is_prime, lonely_intervals, misses_grid  # noqa: E402


def in_tight_orbit(v, p):
    """True iff v mod p is a unit multiple of (1, ..., k) up to signs and order."""
    k = len(v)
    target = list(range(1, k + 1))
    inv = pow(v[0], -1, p)
    for j in range(1, k + 1):
        lam = j * inv % p                      # lam * v[0] = j
        if sorted(min(lam * x % p, p - lam * x % p) for x in v) == target:
            return True
    return False


def scan(k, xmax, pmax):
    primes = [p for p in range(k + 2, pmax + 1) if is_prime(p)]
    d = Fraction(1, k + 1)
    rows, byp, shortest = [], {}, None
    for r in range(1, k + 1):
        for x in range(k + 1, xmax + 1):
            v = [i for i in range(1, k + 1) if i != r] + [x]
            iv = lonely_intervals(v)
            if not iv:
                continue                      # no lonely time at all: would be a counterexample
            longest = max(b - a for a, b in iv)
            if longest == 0:
                continue                      # tight (isolated lonely times only) or ML = 1/(k+1)
            if shortest is None or longest < shortest[0]:
                shortest = (longest, r, x)
            # a prime p > 1/longest always has a grid point in the longest interval
            ps = [p for p in primes if x % p and p * longest < 1 and misses_grid(iv, p)
                  and not in_tight_orbit(v, p)]
            for p in ps:
                byp[p] = byp.get(p, 0) + 1
            if ps:
                rows.append({"r": r, "x": x, "largest_prime": ps[-1], "n_primes": len(ps),
                             "longest_interval": str(longest)})
    rows.sort(key=lambda t: -t["largest_prime"])
    return rows, byp, shortest


def scan_two(k, mmax, pmax):
    """Two-entry modifications ([k] minus {r, s}) + {m r, n s}, 2 <= m, n <= mmax, new entries > k."""
    primes = [p for p in range(k + 2, pmax + 1) if is_prime(p)]
    rows, complete = [], True
    for r in range(1, k + 1):
        for s_ in range(r + 1, k + 1):
            for m in range(2, mmax + 1):
                for n in range(2, mmax + 1):
                    x, y = m * r, n * s_
                    if x <= k or y <= k or x == y:
                        continue
                    v = [i for i in range(1, k + 1) if i != r and i != s_] + [x, y]
                    iv = lonely_intervals(v)
                    if not iv:
                        rows.append({"r": r, "s": s_, "x": x, "y": y, "no_lonely_time": True})
                        continue
                    longest = max(b - a for a, b in iv)
                    if longest == 0:
                        continue
                    if 1 / longest > pmax:
                        complete = False
                    ps = [p for p in primes if x % p and y % p and p * longest < 1 and misses_grid(iv, p)
                          and not in_tight_orbit(v, p)]
                    if ps:
                        rows.append({"r": r, "s": s_, "x": x, "y": y, "largest_prime": ps[-1],
                                     "n_primes": len(ps), "longest_interval": str(longest)})
    rows.sort(key=lambda t: -t.get("largest_prime", 0))
    return rows, complete


def ml_strict(k, r, x):
    """True iff v(r, x) has a lonely interval of positive length (so ML > 1/(k+1))."""
    v = [i for i in range(1, k + 1) if i != r] + [x]
    iv = lonely_intervals(v)
    return bool(iv) and max(b - a for a, b in iv) > 0


if __name__ == "__main__" and sys.argv[1] == "two":
    k, mmax, pmax = map(int, sys.argv[2:5])
    rows, complete = scan_two(k, mmax, pmax)
    print(json.dumps({"k": k, "mmax": mmax, "pmax": pmax, "tuples_with_a_base_prime": len(rows),
                      "complete_for_all_primes": complete,
                      "largest_non_rigid_prime": rows[0].get("largest_prime") if rows else None,
                      "top": rows[:15]}))
    sys.exit(0)

if __name__ == "__main__":
    k, xmax, pmax = map(int, sys.argv[1:4])
    rows, byp, shortest = scan(k, xmax, pmax)
    allp = [p for p in range(k + 2, pmax + 1) if is_prime(p)]
    rigid_below = [p for p in allp if p not in byp and p <= rows[0]["largest_prime"]] if rows else []
    print(json.dumps({"k": k, "xmax": xmax, "pmax": pmax, "tuples_with_a_base_prime": len(rows),
                      "largest_non_rigid_prime": rows[0]["largest_prime"] if rows else None,
                      "primes_with_a_one_entry_base": len(byp),
                      # if 1/shortest_longest_interval <= pmax the scan is complete for ALL primes
                      "shortest_longest_interval": [str(shortest[0]), shortest[1], shortest[2]],
                      "complete_for_all_primes": bool(1 / shortest[0] <= pmax),
                      "primes_below_largest_without_one": rigid_below[-40:],
                      "count_by_prime": {str(p): byp[p] for p in sorted(byp)},
                      "top": rows[:15]}))
