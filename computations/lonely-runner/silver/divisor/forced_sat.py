"""Survivor existence mod M by one exact SAT instance (second method).

Survivor notion and the lemma "no survivor mod M => p^E | prod v" are those of
forced_cover.py.  Reduction used here:

  * (V), (P), (S) depend only on the gcd-profile of the multiset, i.e. the
    multiset {gcd(x, M)} of K divisors of M.  Let G be the set of profiles of
    size K that pass (V), (P), (S) ("surviving profiles"); it is enumerated
    exactly (depth-first over divisors, pruned by the (V) budget only).
  * A survivor exists iff some set C of residues covers Z/M (every T killed)
    and its type counts c_g = #{x in C : gcd(x, M) = g} satisfy c_g <= n_g for
    some n in G.  (Given such C, fill the remaining K - |C| slots with any
    residues of the missing types; extra elements never un-cover a T.
    Conversely a survivor contains a cover C and its profile is in G.)

SAT encoding: a Boolean y_x per class x in {0, ..., M//2} (x ~ -x; every
condition is invariant under negating one coordinate, and T ~ -T); one clause
per time class T >= 1 (some killer chosen); one selector s_n per profile n in G with "at least one
selector"; for every type g a totalizer over the y_x of that type, and the
implications s_n -> (count_g <= n_g).  UNSAT means no survivor mod M.
"""

from __future__ import annotations

import sys
from math import gcd

from forced_cover import ceil_div, divisors, prime_factors, survivor_check, vp_cap


def surviving_profiles(K: int, M: int, p: int, E: int, use_shift: bool = True):
    divs = divisors(M)
    val = {g: vp_cap(g, p, E) for g in divs}
    primes = prime_factors(M)
    pdivs = [d for d in divs if d >= 2]
    K1 = K + 1
    cost = {(d, g): (gcd(g, d) * ceil_div(2 * d, K1 * gcd(g, d)) if g % d else 0)
            for d in pdivs for g in divs}
    out = []

    def ok(prof):
        for l in primes:
            if all(g % l == 0 for g in prof):
                return False
        if use_shift:
            for d in pdivs:
                if all(g % d == 0 for g in prof):
                    return False
                if sum(cost[(d, g)] for g in prof) < d:
                    return False
        return True

    def rec(start, left, budget, acc):
        if left == 0:
            if ok(acc):
                out.append(tuple(acc))
            return
        for k in range(start, len(divs)):
            g = divs[k]
            if val[g] > budget:
                continue
            acc.append(g)
            rec(k, left - 1, budget - val[g], acc)
            acc.pop()

    rec(0, K, E - 1, [])
    return out


def sat_survivor(K: int, M: int, p: int, E: int, use_shift: bool = True,
                 return_profiles: bool = False):
    """Return (status, example) with status 'SAT' or 'UNSAT'."""
    from pysat.card import ITotalizer
    from pysat.solvers import Cadical153

    G = surviving_profiles(K, M, p, E, use_shift)
    if not G:
        return ("UNSAT", None, 0)
    K1 = K + 1
    # Fold x ~ -x: kill sets, gcds and the four conditions are invariant under
    # x -> -x (per coordinate) and T -> -T, so classes 0..M//2 suffice.
    H = M // 2
    y = lambda x: x + 1
    top = H + 1
    clauses = []
    for T in range(1, H + 1):  # T = 0 is killed by every x
        cl = []
        for x in range(H + 1):
            r = (T * x) % M
            if K1 * min(r, M - r) < M:
                cl.append(y(x))
        clauses.append(cl)
    types = {}
    for x in range(H + 1):
        types.setdefault(gcd(x, M), []).append(y(x))
    # totalizers per type, bound K + 1
    tots = {}
    for g, lits in types.items():
        t = ITotalizer(lits=lits, ubound=min(K + 1, len(lits)), top_id=top)
        top = t.top_id
        clauses.extend(t.cnf.clauses)
        tots[g] = t
    sel = []
    for n in G:
        top += 1
        s = top
        sel.append(s)
        cnt = {}
        for g in n:
            cnt[g] = cnt.get(g, 0) + 1
        for g, t in tots.items():
            b = cnt.get(g, 0)
            if b < len(t.rhs):
                # t.rhs[k] true iff at least k+1 inputs are true
                clauses.append([-s, -t.rhs[b]])
    clauses.append(sel)
    with Cadical153(bootstrap_with=clauses) as S:
        res = S.solve()
        if res:
            model = set(l for l in S.get_model() if l > 0)
            C = [x for x in range(H + 1) if y(x) in model]
            # explicit survivor: C completed by residues g of the missing types
            n = next(G[i] for i, s in enumerate(sel) if s in model)
            need = list(n)
            for x in C:
                need.remove(gcd(x, M))
            X = C + [g % M for g in need]
            chk = survivor_check(X, K, M, p, E)
            assert all(chk.values()), chk
            return ("SAT", sorted(X), len(G))
        return ("UNSAT", None, len(G))


def main(argv):
    import argparse
    import time

    ap = argparse.ArgumentParser()
    ap.add_argument("--K", type=int, default=17)
    ap.add_argument("--p", type=int, required=True)
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--M", type=int, nargs="+", required=True)
    ap.add_argument("--no-shift", action="store_true")
    a = ap.parse_args(argv)
    for M in a.M:
        t0 = time.time()
        st, C, nG = sat_survivor(a.K, M, a.p, a.E, not a.no_shift)
        print(f"M={M} p={a.p} E={a.E}: {st} (surviving profiles {nG}; "
              f"{time.time()-t0:.1f}s)" + (f" cover={C}" if C else ""), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
