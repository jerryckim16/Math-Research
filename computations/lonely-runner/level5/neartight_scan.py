"""Near-tight neighbours of the tight tuple: which of them survive level 5, and at which primes.

notes/lonely-runner/level5.md, section 5.5.  Exact (Fractions), no level one.

For each integer tuple v obtained from (1, ..., k) by replacing r speeds
(r = 1 or 2) by speeds in (k, J], compute the lonely set L(v) exactly
(nearlonely.lonely_intervals).  By Proposition A, v mod p is a base with a
witness-free l-lift (the lift v mod l) iff L(v) misses the grid (1/(lp)) Z;
that lift is retained iff, in addition, v mod l is not settled (gcd clause,
Lemma S; enumfree/slices.settled).  Report, for the primes PLO <= p <= PHI:
  base[p]      : number of tuples v that are bases at p
  retained[l][p]: number of them whose own lift v mod l is retained, for
                 l in LEVELS = 2, 3, 5, 6, 9, 18, 30, 36
  examples     : [p, l, v, longest lonely interval] for l in 5, 18, 30, 36
This is a LOWER bound for the retained sets: only the lift "v mod l" of the
small integer representative is tested (neighbours.py tests every 5-lift).

Usage: python3 neartight_scan.py k r J PLO PHI
"""
import itertools
import json
import sys

import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "enumfree"))
from nearlonely import is_prime, lonely_intervals, misses_grid  # noqa: E402
from slices import settled  # noqa: E402

LEVELS = (2, 3, 5, 6, 9, 18, 30, 36)


def scan(k, r, J, plo, phi):
    primes = [p for p in range(plo, phi + 1) if is_prime(p)]
    out = {"k": k, "replaced": r, "J": J, "plo": plo, "phi": phi, "tuples": 0, "base": {},
           "retained": {str(l): {} for l in LEVELS}, "examples": []}
    for drop in itertools.combinations(range(1, k + 1), r):
        keep = [x for x in range(1, k + 1) if x not in drop]
        for new in itertools.combinations(range(k + 1, J + 1), r):
            v = keep + list(new)
            out["tuples"] += 1
            iv = lonely_intervals(v)
            if not iv:
                raise SystemExit("EMPTY lonely set: %r would be a counterexample to LRC" % (v,))
            longest = max(b - a for a, b in iv)
            if longest * plo >= 1:
                continue                      # an interval of length >= 1/p contains a point of (1/p) Z
            unsettled = {l: not settled([x % l for x in v], k, l) for l in LEVELS}
            for p in primes:
                if any(x % p == 0 for x in v) or not misses_grid(iv, p):
                    continue
                out["base"][str(p)] = out["base"].get(str(p), 0) + 1
                for l in LEVELS:
                    if unsettled[l] and misses_grid(iv, l * p):
                        d = out["retained"][str(l)]
                        d[str(p)] = d.get(str(p), 0) + 1
                        if l in (5, 18, 30, 36) and len(out["examples"]) < 2000:
                            out["examples"].append([p, l, v, str(longest)])
    return out


if __name__ == "__main__":
    k, r, J, plo, phi = map(int, sys.argv[1:6])
    print(json.dumps(scan(k, r, J, plo, phi)))
