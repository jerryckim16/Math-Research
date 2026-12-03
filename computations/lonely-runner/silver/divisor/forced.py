"""Independent p-adic lifting-tree search for forced prime-power divisors.

Written for the audit of D. H. Silver's claim (Zenodo 10.5281/zenodo.24641893,
v1.0.1) that every primitive counterexample v to LRC(17) satisfies
2^8 * 3^4 | prod v (assuming LRC(m) for m < 17).  None of Silver's code is used.

Setting.  K speeds, threshold 1/(K+1).  A *counterexample* is v in Z_{>0}^K with
no t such that ||t v_i|| >= 1/(K+1) for all i.  Let p be a prime and E a target
exponent.  We prove p^E | prod v for every primitive counterexample v by a
breadth-first search over the orbits of v mod p^a (a = 1, 2, ...) under
coordinate permutations and multiplication by units of Z/p^a.  A residue
multiset r mod M = p^a is *closed* when one of the following holds for every v
reducing to r:

  (V) valuation:   sum_i min(v_p(gcd(r_i, M)), E) >= E, so p^E | prod v;
  (W) grid witness: some T in Z/M has ||T r_i / M|| >= 1/(K+1) for all i, so
                    t = T/M is a lonely time of v (no counterexample);
  (P) primitivity: p | r_i for all i (impossible for primitive v);
  (S) weighted shift (Lemma NG of notes/lonely-runner/structure.md, equal to
      Silver's Lemma A.2): for some d | M, d >= 2, the set
      X = {i : d does not divide r_i} is non-empty and
      sum_{i in X} g_i * ceil(2d / ((K+1) g_i)) < d,  g_i = gcd(r_i, d);
      then v has a lonely time, assuming LRC(m) for all m < K.

Each test depends only on the orbit, so one representative per orbit suffices.
If no orbit survives at some level L, the claim is proved (conditional on
LRC(m), m < K, through (S) only).  All arithmetic is exact integer arithmetic.
"""

from __future__ import annotations

import itertools
import sys
from collections import Counter

import numpy as np


def ceil_div(a: int, b: int) -> int:
    return -((-a) // b)


def shift_cost(K: int, d: int, a: int) -> int:
    """cost_d(a) = g * ceil(2d / ((K+1) g)), g = gcd(a, d)."""
    from math import gcd

    g = gcd(a, d)
    return g * ceil_div(2 * d, (K + 1) * g)


def vp(x: int, p: int, cap: int) -> int:
    """min(v_p(x), cap), with v_p(0) = infinity."""
    e = 0
    while e < cap and x % p == 0:
        x //= p
        e += 1
    return e


class Search:
    def __init__(self, K: int, p: int, target: int, use_shift: bool = True,
                 use_witness: bool = True):
        self.K = K
        self.p = p
        self.target = target
        self.use_shift = use_shift
        self.use_witness = use_witness
        self._units: dict[int, np.ndarray] = {}
        self._T: dict[int, np.ndarray] = {}

    # ---- closure tests -------------------------------------------------
    def val_closed(self, r: tuple[int, ...], a: int) -> bool:
        cap = min(a, self.target)
        return sum(vp(x, self.p, cap) for x in r) >= self.target

    def prim_closed(self, r: tuple[int, ...]) -> bool:
        return all(x % self.p == 0 for x in r)

    def witness(self, r: tuple[int, ...], M: int):
        """Return the least T in [0, M) that is a grid witness, else None."""
        if M not in self._T:
            self._T[M] = np.arange(M, dtype=np.int64)
        T = self._T[M]
        rr = np.asarray(r, dtype=np.int64) % M
        rem = (T[:, None] * rr[None, :]) % M
        K1 = self.K + 1
        ok = ((K1 * rem >= M) & (K1 * (M - rem) >= M)).all(axis=1)
        idx = np.flatnonzero(ok)
        return int(idx[0]) if idx.size else None

    def shift(self, r: tuple[int, ...], a: int):
        """Return the least d = p^j (j <= a) for which (S) fires, else None.

        Only d | M = p^a are used (d a power of p)."""
        from math import gcd

        K1 = self.K + 1
        for j in range(1, a + 1):
            d = self.p ** j
            X = [x for x in r if x % d != 0]
            if not X:
                continue
            c = 0
            for x in X:
                g = gcd(x, d)
                c += g * ceil_div(2 * d, K1 * g)
                if c >= d:
                    break
            if c < d:
                return d
        return None

    def closed(self, r: tuple[int, ...], a: int):
        M = self.p ** a
        if self.val_closed(r, a):
            return "V"
        if self.prim_closed(r):
            return "P"
        if self.use_shift and self.shift(r, a) is not None:
            return "S"
        if self.use_witness and self.witness(r, M) is not None:
            return "W"
        return None

    # ---- orbits ---------------------------------------------------------
    def units(self, M: int) -> np.ndarray:
        if M not in self._units:
            self._units[M] = np.array(
                [u for u in range(1, M) if u % self.p != 0] or [1], dtype=np.int64)
        return self._units[M]

    def canon(self, r: tuple[int, ...], M: int) -> tuple[int, ...]:
        U = self.units(M)
        rows = (U[:, None] * np.asarray(r, dtype=np.int64)[None, :]) % M
        rows.sort(axis=1)
        order = np.lexsort(rows.T[::-1])
        return tuple(int(x) for x in rows[order[0]])

    def lifts(self, r: tuple[int, ...], M: int):
        """All residue multisets mod pM reducing to the multiset r mod M."""
        cnt = Counter(r)
        classes = sorted(cnt)
        p = self.p
        per_class = []
        for c in classes:
            m = cnt[c]
            # distribute m copies of class c among its p lifts c + jM
            opts = []
            for comp in compositions(m, p):
                vec = []
                for j, k in enumerate(comp):
                    vec.extend([c + j * M] * k)
                opts.append(vec)
            per_class.append(opts)
        for choice in itertools.product(*per_class):
            out = []
            for vec in choice:
                out.extend(vec)
            yield tuple(sorted(out))

    # ---- breadth-first search --------------------------------------------
    def run(self, max_level: int, verbose: bool = False, keep: int = 0):
        """Return (closed_at_level or None, per-level stats, survivors)."""
        K, p = self.K, self.p
        level_orbits = {tuple([0] * K)}  # level 0: M = 1
        stats = []
        for a in range(1, max_level + 1):
            M_old = p ** (a - 1)
            M = p ** a
            new = set()
            why = Counter()
            for r in level_orbits:
                for child in self.lifts(r, M_old):
                    w = self.closed(child, a)
                    if w is not None:
                        why[w] += 1
                        continue
                    new.add(self.canon(child, M))
            stats.append((a, M, len(new), dict(why)))
            if verbose:
                print(f"level {a} (M={M}): {len(new)} surviving orbits; "
                      f"closed lifts by reason {dict(why)}", flush=True)
            level_orbits = new
            if not new:
                return a, stats, []
        surv = sorted(level_orbits)[:keep] if keep else sorted(level_orbits)
        return None, stats, surv


def compositions(m: int, parts: int):
    """All tuples of `parts` non-negative integers summing to m."""
    if parts == 1:
        yield (m,)
        return
    for k in range(m + 1):
        for rest in compositions(m - k, parts - 1):
            yield (k,) + rest


def main(argv):
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--K", type=int, default=17)
    ap.add_argument("--p", type=int, required=True)
    ap.add_argument("--target", type=int, required=True)
    ap.add_argument("--max-level", type=int, default=12)
    ap.add_argument("--no-shift", action="store_true")
    ap.add_argument("--show", type=int, default=5)
    args = ap.parse_args(argv)
    s = Search(args.K, args.p, args.target, use_shift=not args.no_shift)
    done, stats, surv = s.run(args.max_level, verbose=True)
    if done:
        print(f"PROVED: {args.p}^{args.target} | prod v for every primitive "
              f"counterexample (K={args.K}); tree closes at level {done} "
              f"(M = {args.p}^{done})")
    else:
        print(f"NOT CLOSED by level {args.max_level}: {len(surv)} orbits survive")
        for r in surv[: args.show]:
            print("  survivor", r)
    return 0 if done else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
