"""Independent completeness check for jcover output (new-ideas17.md, §5.3).

Sum over the listed orbit representatives of the orbit size (number of
distinct sorted folded multisets u*b, u a unit of Z_N) and compare with the
number of covering k-multisets counted by ccount.c mode 0 (a different
algorithm: include/exclude DFS over all classes, no symmetry).  Also checks
that each representative has no witness on (1/N)Z and that no two
representatives lie in the same orbit.

Usage: python3 orbit_total.py k N reps.txt [expected_multisets]
"""
import sys
from math import gcd


def main():
    k, N = int(sys.argv[1]), int(sys.argv[2])
    reps = [tuple(map(int, l.split())) for l in open(sys.argv[3]) if l.strip()]
    units = [u for u in range(1, N) if gcd(u, N) == 1]

    def fold(x):
        x %= N
        return min(x, N - x)

    seen = set()
    total = 0
    for b in reps:
        assert len(b) == k
        for a in range(1, N):
            if all((k + 1) * fold(a * w) >= N for w in b):
                raise SystemExit("representative %s has a witness a=%d" % (b, a))
        orb = {tuple(sorted(fold(u * w) for w in b)) for u in units}
        assert not (orb & seen), "two representatives in one orbit"
        seen |= orb
        total += len(orb)
    print("orbits %d, multisets in their union %d" % (len(reps), total))
    if len(sys.argv) > 4:
        exp = int(sys.argv[4])
        print("ccount mode 0:", exp, "MATCH" if exp == total else "MISMATCH")
        sys.exit(0 if exp == total else 1)


if __name__ == "__main__":
    main()
