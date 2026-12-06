"""Brute-force checks for the small-gate trees (independent of mclift.c).

Everything here is written from the definitions in
notes/lonely-runner/small-gates17.md, section 1 and 2, with plain Python and
numpy; nothing is shared with the C programs.

    python3 audit.py nodes q N FILE        every line is an open minimal cover at N
    python3 audit.py closed q N FILE       every line is a minimal cover closed by the shift test
    python3 audit.py nolift q N FILE [k]   the first k nodes (17 classes each) have no
                                           witness-free lift mod 2N (all 2^17 lifts tried)
"""
import itertools
import sys
from math import gcd

import numpy as np

K = 17


def kills(y, T, N):
    r = (y * T) % N
    return 18 * min(r, N - r) < N


def is_cover(A, N, skip=None):
    """Every T = 1..N-1 is killed by some element (t = T/N, all non-zero grid times)."""
    for T in range(1, N):
        if not any(kills(a, T, N) for i, a in enumerate(A) if i != skip):
            return False
    return True


def is_minimal_cover(A, N, q):
    if len(A) > K or len(set(A)) != len(A):
        return False
    if any(a % q == 0 or not (1 <= a <= N // 2) for a in A):
        return False
    return is_cover(A, N) and not any(is_cover(A, N, skip=i) for i in range(len(A)))


def cost(x, d):
    """Lemma NG cost of a coordinate x at modulus d (0 if d | x)."""
    g = gcd(x, d)
    return 0 if g == d else g * -((-2 * d) // (18 * g))


def admissible_completion(A, N):
    """A tuple of residues mod 2^j for the free coordinates such that for every
    d = 2^e | N the cost sum is >= d (so neither 'd divides everything' nor
    Lemma NG applies), or None.  Brute force over residues, not over types."""
    j = 0
    while N % (2 ** (j + 1)) == 0:
        j += 1
    D = 2 ** j
    f = K - len(A)
    for free in itertools.combinations_with_replacement(range(D), f):
        v = list(A) + list(free)
        if all(sum(cost(x, 2 ** e) for x in v) >= 2 ** e for e in range(1, j + 1)):
            return free
    return None


def is_tight(A, N):
    """A is a unit multiple of {1..17} mod N (up to sign)."""
    if len(A) != K:
        return False
    S = sorted(A)
    for u in range(1, N):
        if gcd(u, N) == 1 and sorted(min(u * a % N, N - u * a % N) for a in A) == list(range(1, K + 1)):
            return True
    return S == list(range(1, K + 1))


def read(path):
    for line in open(path):
        t = line.split()
        if t:
            yield [int(x) for x in t[1:1 + int(t[0])]]


def witness_free_lifts(A, N):
    """Number of lifts (one of the two lifts mod 2N of each class) that are
    witness-free on (1/2N)Z; all 2^len(A) lifts, numpy."""
    n = len(A)
    M = 2 * N
    T = np.arange(1, N + 1, dtype=np.int64)          # times up to sign
    lifts = [(a, N - a) for a in A]
    km = np.zeros((n, 2, N), dtype=bool)
    for i, (y0, y1) in enumerate(lifts):
        for b, y in enumerate((y0, y1)):
            r = (y * T) % M
            km[i, b] = 18 * np.minimum(r, M - r) < M
    count = 0
    half = n // 2
    # split the bits: first half enumerated in numpy, second half in a loop
    lo = np.zeros((1 << half, N), dtype=bool)
    for m in range(1 << half):
        c = np.zeros(N, dtype=bool)
        for i in range(half):
            c |= km[i, (m >> i) & 1]
        lo[m] = c
    for m in range(1 << (n - half)):
        c = np.zeros(N, dtype=bool)
        for i in range(n - half):
            c |= km[half + i, (m >> i) & 1]
        count += int(np.all(lo | c, axis=1).sum())
    return count


def main(argv):
    mode, q, N, path = argv[0], int(argv[1]), int(argv[2]), argv[3]
    n = bad = 0
    if mode == "nolift":
        k = int(argv[4]) if len(argv) > 4 else 1
        for A in itertools.islice(read(path), k):
            assert len(A) == K
            w = witness_free_lifts(A, N)
            n += 1
            bad += w != 0
            print("node", A, "witness-free lifts mod", 2 * N, ":", w)
    else:
        for A in read(path):
            n += 1
            ok = is_minimal_cover(A, N, q)
            comp = admissible_completion(A, N)
            if mode == "nodes":
                ok = ok and comp is not None and not (N >= 336 and is_tight(A, N))
            else:
                ok = ok and comp is None
            bad += not ok
    print(f"{mode}: {n} nodes checked, {bad} bad")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
