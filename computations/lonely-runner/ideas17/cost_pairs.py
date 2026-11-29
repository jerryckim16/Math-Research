"""Heuristic cost comparison for the pair-certificate idea (new-ideas17.md, §5.5).

Cost model (heuristic, gates.md §6.2): level one at a prime p costs
N_17(p) / 1.8e6 CPU-seconds with N_17(p) = 2.9e-4 p^6.62 nodes; the gate 251
actually took 63.4 CPU-h for level one plus cascade, so we also report the
model scaled to that measurement.

Scenario A (current route): gates are the primes p >= 251 in increasing order
until sum ln p exceeds the target 641.293533 (after lcm(2..18)).

Scenario B (pairs): every prime 19 <= p <= 250 is put in one set S, and a
pair certificate "p | prod v or q | prod v" is assumed for every pair of S.
Then at most one prime of S misses prod v, so the target drops by
sum_S ln p - max_S ln p.  Gates p >= 251 are then added as in A.  The cost
of the pair certificates is NOT modelled (unknown; see the note) -- the
script prints the break-even budget instead.
"""
from math import log


def primes(a, b):
    out = []
    for n in range(max(2, a), b + 1):
        if all(n % q for q in range(2, int(n ** 0.5) + 1)):
            out.append(n)
    return out


TARGET = 641.293533
SCALE = 63.4 / (2.9e-4 * 251 ** 6.62 / 1.8e6 / 3600)   # model -> measured at 251


def cpuh(p):
    return 2.9e-4 * p ** 6.62 / 1.8e6 / 3600


def gates_for(target, start=251):
    s, used = 0.0, []
    for p in primes(start, 5000):
        if s > target:
            break
        used.append(p)
        s += log(p)
    return used, s


def report(name, target):
    g, s = gates_for(target)
    c = sum(cpuh(p) for p in g)
    print("%-34s target %.2f: %3d gates 251..%d (sum ln p = %.2f); level-one model %.3g CPU-h (x%.1f to match 251: %.3g)"
          % (name, target, len(g), g[-1], s, c, SCALE, c * SCALE))
    return c


if __name__ == "__main__":
    S = primes(19, 250)
    gain = sum(log(p) for p in S) - max(log(p) for p in S)
    print("primes 19..250: %d, sum ln p = %.2f, gain with all pairs = %.2f" % (len(S), sum(log(p) for p in S), gain))
    cA = report("A: current route", TARGET)
    cB = report("B: all pairs of 19..250", TARGET - gain)
    small = [p for p in S if p < 83]
    gs = sum(log(p) for p in small) - log(max(small))
    cC = report("C: all pairs of 19..79 only", TARGET - gs)
    print("pairs needed: B %d, C %d" % (len(S) * (len(S) - 1) // 2, len(small) * (len(small) - 1) // 2))
    print("break-even pair budget: B %.3g CPU-h total (%.3g per pair); C %.3g (%.3g per pair)"
          % (cA - cB, (cA - cB) / (len(S) * (len(S) - 1) // 2), cA - cC, (cA - cC) / (len(small) * (len(small) - 1) // 2)))
