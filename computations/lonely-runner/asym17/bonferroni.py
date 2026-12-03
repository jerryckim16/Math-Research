"""Truncated inclusion-exclusion constants (notes/lonely-runner/asymptotic17.md, section 6).

For a base b the number of uncovered folded times is
    U(b) = sum_{j=0}^{k} (-1)^j sum_{|S|=j} n_S ,   n_S = #{a : a in N(b_i) for all i in S},
and for every ODD r the partial sum up to j = r is a lower bound for U(b)
(Bonferroni).  If all the n_S were equal to their "independent" values
h (2/(k+1))^|S|, the partial sum would be h * partial[r] with

    partial[r] = sum_{j<=r} (-1)^j C(k,j) (2/(k+1))^j .

This script prints these exact rationals, the first odd order at which the
partial sum is positive, and the prime size 2 ((k+1)/2)^r at which an r-fold
intersection has expected size 1 (below it the n_S are 0/1-valued noise).

Usage: python3 bonferroni.py [k ...]
"""
import json
import sys
from fractions import Fraction
from math import comb


def table(k):
    d = Fraction(2, k + 1)
    partial, s = {}, Fraction(0)
    for j in range(k + 1):
        s += (-1) ** j * comb(k, j) * d ** j
        partial[j] = s
    first = min(j for j in range(1, k + 1, 2) if partial[j] > 0)
    absum = sum(comb(k, j) * d ** j for j in range(1, first + 1))
    return {"k": k, "limit": (1 - d) ** k, "partial": partial, "first_positive_odd_order": first,
            "eps_max": partial[first] / absum,          # relative error of all n_S that still leaves U > 0
            "p_needed": 2 * Fraction(k + 1, 2) ** first}


if __name__ == "__main__":
    for k in (list(map(int, sys.argv[1:])) or [7, 9, 17, 18]):
        r = table(k)
        print(json.dumps({"k": k, "limit": float(r["limit"]),
                          "odd_partials": {j: float(v) for j, v in r["partial"].items() if j % 2 == 1 and j <= 9},
                          "first_positive_odd_order": r["first_positive_odd_order"],
                          "eps_max": float(r["eps_max"]), "p_needed": float(r["p_needed"])}))
