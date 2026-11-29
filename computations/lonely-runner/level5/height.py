"""Height of a retained lift: is it the reduction of a small integer tuple?

notes/lonely-runner/level5.md, section 3.

A level-q lift (b, e) of a base b mod p is a tuple w in Z_{qp}^k (CRT).  Its
HEIGHT is  min over units u of Z_{qp}  of  max_i |u w_i|  (centred residues).
If the height is H, then w = u^{-1} v for the integer tuple v = (u w_i) with
|v_i| <= H, and "w has no grid witness at level q" says that no time n/(qp)
is a lonely time of v.

Usage: python3 height.py census.jsonl      (the output of census.py)
"""
import json
import os
import sys
from fractions import Fraction
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))


def crt(b, e, p, q):
    """The w in [0, qp) with w = b mod p and w = e mod q."""
    return (b * q * pow(q, -1, p) + e * p * pow(p, -1, q)) % (q * p)


def height(w, n):
    """(H, v): the least max |u w_i| over units u of Z_n, and the tuple attaining it."""
    best = None
    for u in range(1, n // 2 + 1):
        if gcd(u, n) != 1:
            continue
        v = []
        m = 0
        for x in w:
            y = u * x % n
            if y > n - y:
                y -= n
            v.append(y)
            m = max(m, abs(y))
            if best is not None and m >= best[0]:
                break
        else:
            best = (m, sorted(abs(y) for y in v))
    return best


def blocked(v, k, n):
    """True iff no time m/n (m = 1..n-1) is a witness for the integer tuple v at 1/(k+1)."""
    for m in range(1, n):
        if all((k + 1) * min(m * x % n, n - m * x % n) >= n for x in v):
            return False
    return True


if __name__ == "__main__":
    from lonely import max_loneliness
    for line in open(sys.argv[1]):
        r = json.loads(line)
        k, q, p = r["k"], r["q"], r["p"]
        rows = []
        for key, (b, e) in r["example_lift"].items():
            w = [crt(x, y, p, q) for x, y in zip(b, e)]
            H, v = height(w, q * p)
            ml = max_loneliness(sorted(set(v)))[0] if H <= 4 * k and len(set(v)) == k else None
            rows.append((H, v, str(ml) if ml is not None else "-"))
        rows.sort()
        print(f"k={k} q={q} p={p}: {len(rows)} orbits")
        for H, v, ml in rows[:int(os.environ.get("TOP", "12"))]:
            print(f"   height {H:4d}  v={v}  ML={ml}")
