"""Expand jointcov leaves into level-one base orbits, and brute-force references.

notes/lonely-runner/enumfree17.md, section 2.

A leaf "LEAF r v1:r1 ... vt:rt" stands for every base whose multiset of
classes is {v1, ..., vt} plus any r further classes (with repetition).  By the
argument in the header of jointcov.c, the union of these is exactly the set of
bases (up to the unit action of Z_p) that have the property searched for.

Functions:
  read_leaves(path)            -> list of (r, classes)
  expand(leaves, p)            -> set of canonical base orbits
  canon(base, p)               -> orbit representative (min over units of the
                                  sorted folded multiset)
  covering_bases(k, p)         -> all covering k-multisets (brute force, small p)
"""
import itertools
import sys


def fold(x, p):
    x %= p
    return min(x, p - x)


def canon(base, p):
    best = None
    for u in range(1, p):
        c = tuple(sorted(fold(u * x, p) for x in base))
        if best is None or c < best:
            best = c
    return best


def read_leaves(path):
    out = []
    for line in open(path):
        if not line.startswith("LEAF"):
            continue
        f = line.split()
        r = int(f[1])
        cls = [int(t.split(":")[0]) for t in f[2:]]
        out.append((r, cls))
    return out


def expand(leaves, p):
    h = (p - 1) // 2
    seen = set()
    for r, cls in leaves:
        for extra in itertools.combinations_with_replacement(range(1, h + 1), r):
            seen.add(canon(list(cls) + list(extra), p))
    return seen


def covers(base, k, p):
    h = (p - 1) // 2
    for a in range(1, h + 1):
        if not any((k + 1) * fold(a * v, p) < p for v in base):
            return False
    return True


def covering_bases(k, p):
    """All covering sorted k-multisets of folded classes (small p only)."""
    h = (p - 1) // 2
    out = []
    for b in itertools.combinations_with_replacement(range(1, h + 1), k):
        if covers(b, k, p):
            out.append(b)
    return out


if __name__ == "__main__":
    p = int(sys.argv[2])
    for c in sorted(expand(read_leaves(sys.argv[1]), p)):
        print(" ".join(map(str, c)))
