"""Forced prime-power divisors by a single-modulus covering search.

Independent re-derivation for the audit of D. H. Silver's forced divisor
D_17 = 2^8 * 3^4 * 5 * 7 * 11 * 13 * 17 (Zenodo 10.5281/zenodo.24641893).
None of Silver's code or certificates is used.

Claim checked.  Let K = 17 (threshold 1/(K+1) = 1/18), p prime, E >= 1, M >= 1.
Assume LRC(m) for all m < K.  Call a multiset X of K residues mod M a
*survivor* if all of the following hold:

  (W) X is witness-free: for every T in Z/M some x in X has
      (K+1) * |T x mod M|_sym < M, where |r|_sym = min(r, M - r);
  (V) sum_{x in X} min(v_p(gcd(x, M)), E) < E;
  (P) for every prime l | M, some x in X is not divisible by l;
  (S) for every d | M with d >= 2, the set X_d = {x : d does not divide x} is
      non-empty and sum_{x in X_d} cost_d(x) >= d, where
      cost_d(x) = g * ceil(2d / ((K+1) g)), g = gcd(x, d).

Lemma.  If there is no survivor mod M, then p^E | prod v for every primitive
counterexample v to LRC(K).

Proof.  Let v be a primitive counterexample and X = v mod M.  If (W) failed at
T, then t = T/M would satisfy ||t v_i|| >= 1/(K+1) for all i (because
||T v_i / M|| = |T v_i mod M|_sym / M), so v would not be a counterexample.
If (P) failed, the prime l would divide every v_i, against primitivity.  If
(S) failed at d, then either d divides every v_i (against primitivity) or the
weighted shift lemma (Lemma NG, notes/lonely-runner/structure.md; Silver's
Lemma A.2) gives v a lonely time; it applies because gcd(v_i, d) = gcd(x_i, d)
when d | M.  So X satisfies (W), (P), (S); as it is no survivor, (V) fails:
sum_i min(v_p(v_i), E) >= sum_i min(v_p(gcd(x_i, M)), E) >= E, hence
p^E | prod v.  QED

Search.  A multiset satisfies (W) iff it contains a *cover*, a set C of
residues whose kill sets kill(x) = {T : (K+1)|T x mod M|_sym < M} cover Z/M.
Conditions (V), (P), (S) depend only on the multiset of gcd(x, M).  So a
survivor exists iff some cover C with |C| <= K has a gcd-profile that can be
completed by K - |C| further gcd values (divisors of M) to a profile meeting
(V), (P), (S).  Covers are enumerated by depth-first search: branch on the
uncovered T with fewest killers, child j adds the j-th killer and forbids the
earlier ones (each minimal cover is reached).  Partial covers are pruned when
their own (V)-sum already reaches E or they exceed K elements.  Everything is
exact integer arithmetic.
"""

from __future__ import annotations

import sys
from functools import lru_cache
from math import gcd


def ceil_div(a: int, b: int) -> int:
    return -((-a) // b)


def shift_cost_check(K: int, d: int, a: int) -> int:
    """cost_d(a) = g * ceil(2d / ((K+1) g)), g = gcd(a, d)."""
    g = gcd(a, d)
    return g * ceil_div(2 * d, (K + 1) * g)


def prime_factors(n: int) -> list[int]:
    out, q = [], 2
    while q * q <= n:
        if n % q == 0:
            out.append(q)
            while n % q == 0:
                n //= q
        q += 1
    if n > 1:
        out.append(n)
    return out


def divisors(n: int) -> list[int]:
    return [d for d in range(1, n + 1) if n % d == 0]


def vp_cap(x: int, p: int, cap: int) -> int:
    e = 0
    while e < cap and x % p == 0:
        x //= p
        e += 1
    return e


class CoverSearch:
    def __init__(self, K: int, M: int, p: int, E: int, use_shift: bool = True):
        self.K, self.M, self.p, self.E = K, M, p, E
        self.use_shift = use_shift
        K1 = K + 1
        # kill sets as Python int bitmasks over T in Z/M
        self.kill = [0] * M
        self.killers = [[] for _ in range(M)]
        for x in range(M):
            mask = 0
            for T in range(M):
                r = (T * x) % M
                if K1 * min(r, M - r) < M:
                    mask |= 1 << T
                    self.killers[T].append(x)
            self.kill[x] = mask
        self.full = (1 << M) - 1
        self.divs = divisors(M)
        self.pdivs = [d for d in self.divs if d >= 2]
        self.primes = prime_factors(M) if M > 1 else []
        # value of a residue under (V): capped p-valuation of gcd(x, M)
        self.val = [vp_cap(gcd(x, M), p, E) if x % M else
                    vp_cap(M, p, E) for x in range(M)]
        self.gtype = [gcd(x, M) for x in range(M)]  # gcd(0, M) = M
        self.nodes = 0
        self.covers_checked = 0

    # ---- profile tests ----------------------------------------------------
    def profile_survives(self, prof: tuple[int, ...]) -> bool:
        """prof: sorted tuple of gcd(x, M) values of all K coordinates."""
        p, E, M = self.p, self.E, self.M
        if sum(vp_cap(g, p, E) for g in prof) >= E:
            return False
        for l in self.primes:
            if all(g % l == 0 for g in prof):
                return False
        if self.use_shift:
            K1 = self.K + 1
            for d in self.pdivs:
                c = 0
                any_e = False
                for g in prof:
                    if g % d:
                        any_e = True
                        gd = gcd(g, d)
                        c += gd * ceil_div(2 * d, K1 * gd)
                if not any_e or c < d:
                    return False
        return True

    def completable(self, part: tuple[int, ...]) -> bool:
        """Can the gcd-profile `part` be completed to a surviving K-profile?"""
        return self._completable(tuple(sorted(part)))

    @lru_cache(maxsize=None)
    def _completable(self, part: tuple[int, ...]) -> bool:
        f = self.K - len(part)
        p, E = self.p, self.E
        base = sum(vp_cap(g, p, E) for g in part)
        if base >= E:
            return False
        # enumerate multisets of f divisors, nondecreasing, with (V) budget
        divs = self.divs
        vals = [vp_cap(g, p, E) for g in divs]
        found = False

        def rec(start: int, left: int, budget: int, acc: list[int]) -> bool:
            if left == 0:
                return self.profile_survives(tuple(sorted(part + tuple(acc))))
            for k in range(start, len(divs)):
                if vals[k] > budget:
                    continue
                acc.append(divs[k])
                if rec(k, left - 1, budget - vals[k], acc):
                    acc.pop()
                    return True
                acc.pop()
            return False

        found = rec(0, f, E - 1 - base, [])
        return found

    # ---- cover search -----------------------------------------------------
    def run(self, want_examples: int = 3, node_limit: int | None = None):
        """Return (survivor_found, examples, nodes)."""
        self.examples = []
        self.want = want_examples
        self.node_limit = node_limit
        self.aborted = False
        self._dfs(0, [], 0, frozenset())
        return bool(self.examples), self.examples, self.nodes

    def _dfs(self, covered: int, chosen: list[int], vsum: int, forbidden: frozenset):
        if len(self.examples) >= self.want or self.aborted:
            return
        self.nodes += 1
        if self.node_limit and self.nodes > self.node_limit:
            self.aborted = True
            return
        if covered == self.full:
            self.covers_checked += 1
            prof = tuple(self.gtype[x] for x in chosen)
            if self.completable(prof):
                self.examples.append(sorted(chosen))
            return
        if len(chosen) >= self.K:
            return
        # pick uncovered T with fewest admissible killers
        best_T, best_c = None, None
        unc = self.full & ~covered
        T = 0
        while unc:
            low = unc & -unc
            T = low.bit_length() - 1
            unc ^= low
            c = [x for x in self.killers[T]
                 if x not in forbidden and vsum + self.val[x] < self.E]
            if best_c is None or len(c) < len(best_c):
                best_T, best_c = T, c
                if len(c) <= 1:
                    break
        if not best_c:
            return
        forb = set(forbidden)
        for x in best_c:
            chosen.append(x)
            self._dfs(covered | self.kill[x], chosen, vsum + self.val[x],
                      frozenset(forb))
            chosen.pop()
            forb.add(x)
            if len(self.examples) >= self.want or self.aborted:
                return


def survivor_check(X: list[int], K: int, M: int, p: int, E: int) -> dict:
    """Independent direct test of the four survivor conditions for a full multiset."""
    K1 = K + 1
    out = {}
    out["W"] = all(any(K1 * min((T * x) % M, M - (T * x) % M) < M for x in X)
                   for T in range(M))
    out["V"] = sum(vp_cap(gcd(x, M), p, E) if x % M else vp_cap(M, p, E)
                   for x in X) < E
    out["P"] = all(any(x % l for x in X) for l in prime_factors(M))
    ok = True
    for d in divisors(M):
        if d < 2:
            continue
        Xd = [x for x in X if x % d]
        c = sum(gcd(x, d) * ceil_div(2 * d, K1 * gcd(x, d)) for x in Xd)
        if not Xd or c < d:
            ok = False
    out["S"] = ok
    return out


def main(argv):
    import argparse
    import time

    ap = argparse.ArgumentParser()
    ap.add_argument("--K", type=int, default=17)
    ap.add_argument("--M", type=int, required=True)
    ap.add_argument("--p", type=int, required=True)
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--no-shift", action="store_true")
    ap.add_argument("--node-limit", type=int, default=0)
    a = ap.parse_args(argv)
    t0 = time.time()
    s = CoverSearch(a.K, a.M, a.p, a.E, use_shift=not a.no_shift)
    found, ex, nodes = s.run(node_limit=a.node_limit or None)
    dt = time.time() - t0
    if s.aborted:
        print(f"ABORTED after {nodes} nodes ({dt:.1f}s)")
        return 2
    if found:
        print(f"SURVIVOR exists mod M={a.M} for {a.p}^{a.E} (K={a.K}); "
              f"nodes={nodes}, {dt:.1f}s")
        for c in ex:
            print("  cover", c, "profile", [gcd(x, a.M) for x in c])
        return 1
    print(f"NO SURVIVOR mod M={a.M}: {a.p}^{a.E} | prod v for every primitive "
          f"counterexample (K={a.K}, assuming LRC(m), m<K); nodes={nodes}, "
          f"covers={s.covers_checked}, {dt:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
