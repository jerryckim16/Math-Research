"""Joint (pair) certificates at a squarefree modulus N (notes/lonely-runner/new-ideas17.md, §5).

Claim being certified, for N = p q (or any squarefree N whose prime factors
all exceed k+1):

    every integer tuple v in Z_{>0}^k with gcd(v_i, N) = 1 for all i is lonely,

i.e. every counterexample to LRC(k) has a speed divisible by some prime of N.

Pipeline (same rules as smallp/xcascade.py, at a composite modulus):
  level one  : all k-multisets of folded units of Z_N with no witness on the
               grid (1/N)Z (enumerated exactly, one representative per orbit
               of the unit group of Z_N acting by multiplication, with signs);
  lifts      : liftfree.c (repo code) gives the witness-free lifts by c;
  discarded  : gcd clause at level l, Lemma S at every divisor d >= 2 of l
               (both need LRC(m) for m < k; xcascade.gcd_clause, shift_ok);
  closes     : the retained set is empty at some level L with gcd(L, N) = 1.

Why this proves the claim (Remark L, in composite form): reduce v mod L N.
Every coordinate is a unit mod N, so (up to a unit of Z_{LN} and a
permutation, which preserve all three discard rules) v mod N is a level-one
orbit representative, or it has a witness on (1/N)Z.  If the representative
closes at L_b, the projection of v mod (lcm_b L_b) N to level L_b is
extended-proper, hence v is lonely.

Usage:
  python3 joint.py k N CHAIN [single]
     CHAIN e.g. 2,3,2,2 (lift factors, coprime to N).
     'single' just runs the same pipeline (N prime is allowed).
Prints one JSON line per level-one orbit and a summary line.
"""
import json
import os
import sys
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "smallp"))
import xcascade  # noqa: E402  (repo code: liftfree wrapper, gcd clause, Lemma S)


def dist(x, n):
    x %= n
    return min(x, n - x)


def level_one(k, N):
    """Orbit representatives of k-multisets of folded units of Z_N with no witness on (1/N)Z."""
    types = [w for w in range(1, N // 2 + 1) if gcd(w, N) == 1]
    times = list(range(1, N // 2 + 1))
    cov = {}
    for w in types:
        m = 0
        for i, a in enumerate(times):
            if (k + 1) * dist(a * w, N) < N:
                m |= 1 << i
        cov[w] = m
    full = (1 << len(times)) - 1
    maxsz = max(bin(c).count("1") for c in cov.values())
    units = [u for u in range(1, N) if gcd(u, N) == 1]
    out = set()
    T = len(types)
    # suffix unions for pruning
    suf = [0] * (T + 1)
    for i in range(T - 1, -1, -1):
        suf[i] = suf[i + 1] | cov[types[i]]

    def canon(ms):
        best = None
        for u in units:
            t = tuple(sorted(min((u * w) % N, N - (u * w) % N) for w in ms))
            if best is None or t < best:
                best = t
        return best

    def rec(i, chosen, unc):
        if len(chosen) == k:
            if unc == 0:
                out.add(canon(chosen))
            return
        if unc and (unc & ~suf[i]):
            return
        if bin(unc).count("1") > (k - len(chosen)) * maxsz:
            return
        for j in range(i, T):
            w = types[j]
            if unc and (unc & ~suf[j]):
                return
            chosen.append(w)
            rec(j, chosen, unc & ~cov[w])
            chosen.pop()

    rec(0, [], full)
    return sorted(out)


def main():
    k, N = int(sys.argv[1]), int(sys.argv[2])
    chain = [int(x) for x in sys.argv[3].split(",")]
    for c in chain:
        assert gcd(c, N) == 1, "lift factors must be coprime to N"
    bases = level_one(k, N)
    closed = 0
    worst = 0
    for b in bases:
        tr, empty_at = xcascade.cascade(k, N, b, chain)
        closed += empty_at is not None
        worst = max(worst, max(n for _, n in tr) if tr else 0)
        print(json.dumps({"base": b, "trace": tr, "empty_at": empty_at}))
    print(json.dumps({"summary": True, "k": k, "N": N, "chain": chain, "orbits": len(bases),
                      "closed": closed, "max_retained": worst}))


if __name__ == "__main__":
    main()
