"""Tests for the multi-step flag bound (multistep.py) and its lemmas.

  python3 -m pytest test_multistep.py        (about 2 minutes)
"""
import itertools
import math
import os
import random
import sys
from fractions import Fraction as Fr

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))

import multistep as ms          # noqa: E402
import numeric_checks as nc     # noqa: E402
from flag_n import B            # noqa: E402
from hyperplane import block_min  # noqa: E402

N = 17


# ---------------------------------------------------------------- arithmetic
def test_flat_predicates_match_the_real_inequality():
    g = 1 / 18
    rng = random.Random(1)
    ms.PLAIN = True
    try:
        for _ in range(2000):
            k, m, rhs = rng.randint(1, 17), rng.randint(1, 16), rng.randint(1, 16)
            R = Fr(rng.randint(0, 400000), 10 ** 6)
            real = 2 * g * k + 2 * float(R) * math.sqrt(2 * k * m)
            if abs(real - rhs) > 1e-9:
                assert ms.flat_ok(N, R, k, m, rhs) == (real <= rhs)
    finally:
        ms.PLAIN = False
    assert ms.sqrt2_ok(Fr(3, 10), Fr(1, 2) - Fr(1, 18)) and not ms.sqrt2_ok(Fr(32, 100), Fr(1, 2) - Fr(1, 18))


def _psi_float(n, k, rho, m):
    us = np.linspace(1e-6, 1, 400001)
    q = 1 + 2 * us - us * us
    x = us * us / q
    w = k * x / (k * x + (n - k) / 2) if k < n else np.ones_like(x)
    return min(float(np.max(k * q * np.minimum(m, rho - w))), 2 * k * m)


def test_Psi_bound():
    for (k, rho, m) in [(1, 1, 1), (10, 2, 2), (16, 2, 2), (17, 2, 1), (9, 2, 2), (5, 1, 1), (12, 7, 7)]:
        true, hi = _psi_float(N, k, rho, m), float(ms.Psi_hi(N, k, rho, m))
        assert true <= hi + 1e-12 and hi <= true * 1.002 + 1e-9, (k, rho, m, true, hi)
        assert hi <= 2 * k * m
    assert ms.Psi_hi(N, 17, 2, 1) == 34                      # whole set: no gain
    assert 30 < float(ms.Psi_hi(N, 10, 2, 2)) < 30.4         # against the plain 40
    # q is concave as a function of x = u^2/q(u) (Jensen step of Lemma R)
    us = np.linspace(1e-4, 1, 20001)
    q = 1 + 2 * us - us * us
    x = us * us / q
    slope = np.diff(q) / np.diff(x)
    assert np.all(np.diff(slope) < 0)


def test_block_min_dp_equals_enumeration():
    F0 = [B(N, j) for j in range(0, N)]
    assert ms.block_min_dp(F0) == block_min(F0)[0]
    F1 = list(F0)
    F1[15] = Fr(37, 81)                      # Lemma H: a merged block appears
    assert ms.block_min_dp(F1) == block_min(F1)[0]
    F2 = ms.repair([Fr(0)] + [max(B(N, j), 4 * Fr(j, 150) ** 2) for j in range(1, 16)] + [B(N, 16)])
    assert ms.block_min_dp(F2) == block_min(F2)[0]


def test_baseline_reproduces_the_published_targets():
    Rs = {j: ms.R_A(N, j) for j in range(1, 16)}
    lcm = float(ms.ln_lo(ms.LCM18))
    plain = ms.ln_bound_hi(N, ms.block_min_dp(ms.thresholds_from_R(N, Rs, use_H=False)))
    with_H = ms.ln_bound_hi(N, ms.block_min_dp(ms.thresholds_from_R(N, Rs, use_H=True)))
    assert abs(float(plain) - lcm - 670.281725) < 2e-6       # bound.md section 3
    assert abs(float(with_H) - lcm - 667.928566) < 2e-6      # bound.md section 2


def test_repair_only_lowers_and_restores_the_ratio():
    F = [Fr(0)] + [max(B(N, j), 4 * Fr(j * j, 2000) ** 2) for j in range(1, 16)] + [B(N, 16)]
    G = ms.repair(F)
    assert all(G[i] <= F[i] for i in range(len(F))) and G[-1] == F[-1]
    e = [G[i] - G[i - 1] for i in range(1, len(G))]
    assert all(x > 0 for x in e) and all(e[i + 1] > Fr(3, 4) * e[i] for i in range(len(e) - 1))


def test_Phi_bound_is_above_and_close_to_the_maximum():
    for a in (3, 7, 12, 17):
        us = np.linspace(1e-6, 1, 200001)
        true = float(np.max(2 * np.log(us) - a * np.log(1 + 2 * us - us * us)))
        hi = float(ms.ln_Phi_hi(a))
        assert true <= hi <= true + 0.02, (a, true, hi)
    assert abs(float(ms.ln_Phi_hi(3)) - (-3 * math.log(2))) < 0.02     # n <= 6: maximum at u = 1
    assert -7.47 < float(ms.ln_Phi_hi(17)) < -7.46


# ----------------------------------------------------------- scenario table
def test_scenario_table_spot_values():
    def sup(pred):
        lo, hi = 0, 500000
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if pred(Fr(mid, 10 ** 6)) else (lo, mid)
        return lo / 10 ** 6
    ms.PLAIN = True
    try:
        # level 8, no class, plain radius: seven coloops, 10 elements of rank 2
        assert abs(sup(lambda R: ms.ok_N(N, 8, 1, R)) - (2 - 20 / 18) / (2 * math.sqrt(2 * 10 * 2))) < 2e-6
        # a pinned class of 13 at level 1, plain: sqrt(2) R <= 1/14 - 1/18
        assert abs(sup(lambda R: ms.ok_P(N, 1, 13, R)) - (1 / 14 - 1 / 18) / math.sqrt(2)) < 2e-6
    finally:
        ms.PLAIN = False
    # level 1, no class: the whole set (17 elements, rank 2) binds
    assert abs(sup(lambda R: ms.ok_N(N, 1, 1, R)) - (2 - 34 / 18) / (2 * math.sqrt(2 * 17 * 1))) < 2e-6
    # level 8, no class, with Lemma R: the same set binds with radius Psi(10, 2, 2)
    assert abs(sup(lambda R: ms.ok_N(N, 8, 1, R))
               - (2 - 20 / 18) / (2 * math.sqrt(float(ms.Psi_hi(N, 10, 2, 2))))) < 2e-6
    # the scenario of j coloops and one class of n - j elements is Allikvere's
    for j in range(1, 16):
        assert ms.covered(N, j, N - j, ms.R_A(N, j))
        assert not ms.covered(N, j, N - j, ms.R_A(N, j) + Fr(1, 10 ** 6))


def test_predicates_are_monotone_in_R():
    for j in range(1, 16):
        for k1 in range(1, N - j + 1):
            seen_false = False
            for i in range(0, 400):
                ok = ms.covered(N, j, k1, Fr(i, 1000))
                assert not (ok and seen_false)
                seen_false = seen_false or not ok


def test_T7_flat_bound_on_random_matroids():
    """Proper flats of the coloop-free part have at most |E'| - (r(E') - r(F)) - 1 elements."""
    rng = np.random.default_rng(7)
    checked = 0
    for _ in range(300):
        n, r = int(rng.integers(4, 8)), int(rng.integers(2, 4))
        V = rng.integers(-2, 3, size=(r, n)).astype(float)
        V[0] = rng.integers(1, 6, size=n)              # a positive vector: no loops
        if rng.random() < 0.5:                          # plant a parallel class
            V[1:, 1] = V[1:, 0] * V[0, 1] / V[0, 0]
        if np.linalg.matrix_rank(V) < r:
            continue
        rk = lambda F: np.linalg.matrix_rank(V[:, list(F)], tol=1e-9) if F else 0
        allE = tuple(range(n))
        colo = [e for e in allE if rk(tuple(x for x in allE if x != e)) < r]
        E1 = tuple(e for e in allE if e not in colo)
        if not E1:
            continue
        rE = rk(E1)
        for size in range(1, len(E1)):
            for F in itertools.combinations(E1, size):
                if rk(F) < rE:
                    assert len(F) <= len(E1) - (rE - rk(F)) - 1
                    checked += 1
    assert checked > 2000


# ------------------------------------------------- lemmas, numeric cross-checks
def _cases():
    rng = random.Random(3)
    cases = [list(range(1, n + 1)) for n in range(4, 8)]
    for n in range(4, 8):
        for _ in range(12):
            v = sorted(rng.sample(range(1, 3 * n + 2), n))
            if math.gcd(*v) == 1:
                cases.append(v)
    for n in (5, 6, 7):
        for r in (2, 3, n):
            v = sorted((set(range(1, n + 1)) - {r}) | {2 * r})
            if len(v) == n and math.gcd(*v) == 1:
                cases.append(v)
    return cases


def test_theorem_G_end_to_end_numeric():
    """Theorem G + torus margins at the true loneliness of v: T_j > 4 R^2.
    Control: with the rounding term halved (margins 2g' + R sqrt(c)) the same
    inequality is violated, so the test detects a wrong constant."""
    ratios = [r for v in _cases() for r in nc.theorem_G_ratios(v)]
    assert len(ratios) > 60
    assert min(ratios) > 1.0, min(ratios)
    wrong = [r for v in _cases() for r in nc.theorem_G_ratios(v, coeff=1.0)]
    assert min(wrong) < 1.0


def test_rounding_core_and_trace_bound():
    rng = np.random.default_rng(5)
    for v in _cases()[:25]:
        for j in range(1, len(v) - 1):
            worst, tr = nc.rounding_core_gap(v, j, rng)
            assert worst <= 1 + 1e-7 and tr <= 1e-7


def test_lemma_R_numeric():
    """(sum_F sqrt(c_k))^2 <= Psi(n, |F|, rank F, min(rank F, j, |F|)) for every
    subset F, on actual lattice data; and the bound is attained to within 40%
    somewhere, so it is not vacuous."""
    best = 0.0
    for v in _cases()[:30]:
        n = len(v)
        zs = nc.flag(v)
        for j in range(1, n - 1):
            T, c, V = nc.level_data(v, zs, j)
            for F, rk in nc.all_ranks(V).items():
                k = len(F)
                lhs = float(np.sqrt(np.maximum(c[list(F)], 0)).sum()) ** 2
                psi = _psi_float(n, k, int(rk), min(int(rk), j, k))
                assert lhs <= psi * (1 + 1e-6) + 1e-9, (v, j, F, lhs, psi)
                best = max(best, lhs / psi)
    assert best > 0.6


def test_lemma_D_numeric():
    """det_*(M)^2 / W >= 2^(-j) rho_C / d^2 for lattices with a parallel class."""
    rng = random.Random(11)
    gaps = []
    for _ in range(400):
        n = rng.randint(4, 7)
        k = rng.randint(2, n - 1)
        d = rng.choice([1, 1, 2, 3, 6])
        m = sorted(rng.sample(range(1, 12), k))
        if math.gcd(*m) != 1:
            continue
        rest = [rng.randint(1, 40) for _ in range(n - k)]
        v = [d * x for x in m] + rest
        if math.gcd(*v) != 1 or len(set(v)) < n:
            continue
        j = rng.randint(1, n - k)
        zs = []
        for _ in range(j):
            lam = rng.randint(-2, 2)
            zs.append([lam * x for x in m] + [rng.randint(-3, 3) for _ in range(n - k)])
        M = np.array([v] + zs, dtype=float)
        if np.linalg.matrix_rank(M) < j + 1:
            continue
        gaps.append(nc.lemma_D_gap(v, list(range(k)), zs))
    plain, sharp = [g[0] for g in gaps], [g[1] for g in gaps]
    assert len(gaps) > 150 and min(plain) >= 1 - 1e-9 and min(sharp) >= 1 - 1e-9
    assert min(sharp) < 30         # the bound is not vacuous on this family


def test_lemma_S_numeric():
    rng = np.random.default_rng(13)
    worst, cnt = -1e9, 0
    for _ in range(6000):
        n = int(rng.integers(7, 18))
        k = int(rng.integers(1, n))
        u = np.exp(rng.uniform(-8, 0, size=n))
        u[k:] = np.exp(rng.uniform(-3, 0, size=n - k))
        u[rng.integers(k, n)] = 1.0
        gap = nc.lemma_S_gap(u, list(range(k)))
        if gap is not None:
            worst, cnt = max(worst, gap), cnt + 1
    assert cnt > 1500 and worst <= 1e-7, worst
    # near-extremal shapes: equal class speeds, the others at the optimum of phi_n
    for n, k, uc in ((17, 5, 1e-4), (17, 5, 0.03), (17, 9, 0.02), (17, 11, 0.035), (12, 3, 0.01)):
        a = n - k
        us = np.linspace(1e-4, 0.4, 100001)
        ustar = us[np.argmax(2 * np.log(us) - n * np.log(1 + 2 * us - us * us))]
        u = np.array([uc] * k + [1.0] + [ustar] * (a - 1))
        gap = nc.lemma_S_gap(u, list(range(k)))
        assert gap is not None and -3.5 < gap <= 1e-7, (n, k, uc, gap)
    # the rigorous grid bounds dominate the floating-point values and are close
    for x0 in (1e-5, 6.7e-4, 1.3e-3, 4e-3, 0.2):
        hi, true = float(ms.ln_psibar_hi(17, x0)), nc.ln_psibar(17, x0)
        assert true <= hi + 1e-9 and (hi <= true + 0.12 or x0 < 1e-4), (x0, hi, true)
    # phi_17 increases up to u* and ln(phi) is concave in x there (Jensen step)
    us = np.linspace(1e-4, 0.0722, 4001)
    q = 1 + 2 * us - us * us
    x, lp = us * us / q, 2 * np.log(us) - 17 * np.log(q)
    slope = np.diff(lp) / np.diff(x)
    assert np.all(slope > 0) and np.all(np.diff(slope) < 0)
    assert np.all(slope * x[:-1] <= 1 + 1e-6)          # elasticity at most 1


def test_lemma_S_joint_numeric():
    """Lemma S' (joint form with the product Q_j of the largest q outside the class)."""
    rng = np.random.default_rng(19)
    worst, cnt = -1e9, 0
    for _ in range(6000):
        n = 17
        k = int(rng.integers(2, 15))
        j = int(rng.integers(1, n - k + 1))
        u = np.exp(rng.uniform(-9, -1, size=n))
        u[k:] = np.exp(rng.uniform(-3.5, 0, size=n - k))
        u[rng.integers(k, n)] = 1.0
        gap = nc.lemma_S_joint_gap(u, list(range(k)), j)
        if gap is not None:
            worst, cnt = max(worst, gap), cnt + 1
    assert cnt > 1500 and worst <= 1e-7, worst
    # near-extremal: class tiny and equal, j-1 others at the optimum of phi_{n-k}, the rest at that of phi_n
    us = np.linspace(1e-4, 1, 200001)
    for k, j in ((5, 9), (9, 4), (14, 2)):
        n, a = 17, 17 - k
        opt = lambda m: us[np.argmax(2 * np.log(us) - m * np.log(1 + 2 * us - us * us))]
        u = np.array([3e-3] * k + [1.0] + [opt(n - k)] * (j - 1) + [opt(n)] * (a - j))
        gap = nc.lemma_S_joint_gap(u, list(range(k)), j)
        assert gap is not None and -13.0 < gap <= 1e-7, (k, j, gap)   # holds, and is not vacuous


def test_torus_margin_lemma_on_rank_two_subspaces():
    """Lemma W+ for V of dimension 2 in R^4: points of the independence
    polytope (scaled by 0.9) are realised; a point outside is not."""
    rng = random.Random(17)
    done = 0
    while done < 25:
        a = [rng.randint(1, 4) for _ in range(4)]
        b = [rng.randint(-3, 3) for _ in range(4)]
        V = np.array([a, b], dtype=float)
        if np.linalg.matrix_rank(V) < 2:
            continue
        # V cap Z^4 must be generated by a, b: all 2x2 minors coprime
        mins = [a[i] * b[j] - a[j] * b[i] for i in range(4) for j in range(i + 1, 4)]
        if math.gcd(*mins) != 1:
            continue
        ranks = nc.all_ranks(V)
        ell = np.array([rng.random() for _ in range(4)])
        scale = min(rk / ell[list(F)].sum() for F, rk in ranks.items())
        assert nc.torus_point_exists(V, 0.9 * scale * ell)
        done += 1
    # the lemma is only sufficient: here (1/2, ..., 1/2) lies in V + Z^4
    V = np.array([[1, 1, 1, 1], [0, 1, 2, 3]], dtype=float)
    assert nc.torus_point_exists(V, np.array([0.5] * 4) * 0.98)
    assert nc.torus_point_exists(V, np.array([0.9] * 4), grid=400)
    assert not nc.torus_point_exists(V, np.array([1.1] * 4), grid=400)     # distance > 1/2: control


# ------------------------------------------------------------- the closure
def test_single_step_closes_at_620():
    ln_NL_lo = (ms.ivq(620) - ms.iv.mpf(ms.ln_hi(ms.LCM18))).a
    bound, stages = ms.run_step(N, ms.PRIOR_RELRANK, Fr(620), ln_NL_lo)
    assert ms.lt(bound, ms.ivq(620))
    assert 571.404 < float(bound) < 571.405          # the floor, with Psi bounded on 20000 cells
    assert ms.check_stage_list(N, ms.PRIOR_RELRANK, Fr(620), ln_NL_lo, stages) == bound
    # the floor is the bound with the column k1 = 1 of the table at every level
    Rs = {j: Fr(ms._COV[(N, j, 1)], ms.GRID) for j in range(1, 16)}
    K = ms.block_min_dp(ms.repair(ms.thresholds_from_R(N, Rs)))
    assert ms.ln_bound_hi(N, K) == bound


def test_covered_fast_equals_covered():
    rng = random.Random(23)
    for _ in range(300):
        j = rng.randint(1, 15)
        k1 = rng.randint(1, N - j)
        R = Fr(rng.randint(0, 400000), 10 ** 6) + Fr(rng.randint(0, 3), 7 * 10 ** 6)
        assert ms.covered_fast(N, j, k1, R) == ms.covered(N, j, k1, R)


@pytest.mark.parametrize("name", ["main", "flag", "4lcm"])
def test_chains_close(name):
    assert ms.verify_named(name)


def test_gate_targets():
    assert 563.92 < float(ms.gate_target_hi("main")) < 563.93
    assert 564.67 < float(ms.gate_target_hi("flag")) < 564.68
    assert 564.29 < float(ms.gate_target_hi("4lcm")) < 564.30


def test_negative_controls():
    ln_D_hi = ms.ln_hi(ms.LCM18)
    # (a) below the floor (Psi bounded on 20000 cells) nothing can close
    assert not ms.verify_chain(N, ms.PRIOR_RELRANK, [Fr(571)], Fr(571), ln_D_hi)
    # (b) the main chain with its last step cut out does not close
    D, prior, T, chain = ms.CHAINS["main"]
    assert not ms.verify_chain(N, prior, chain[:3] + [T], T, ln_D_hi)
    # (c) without gate primes (ln N_L >= 0 only) the waste inequality is too weak
    bound, _ = ms.run_step(N, ms.PRIOR_RELRANK, Fr(620), 0)
    assert not ms.lt(bound, ms.ivq(620))
    # (d) the checker rejects an inflated radius
    ln_NL_lo = (ms.ivq(620) - ms.iv.mpf(ln_D_hi)).a
    bound, stages = ms.run_step(N, ms.PRIOR_RELRANK, Fr(620), ln_NL_lo)
    bad = [dict(s) for s in stages]
    bad[0][9] = bad[0][9] + Fr(1, 10)
    with pytest.raises(AssertionError):
        ms.check_stage_list(N, ms.PRIOR_RELRANK, Fr(620), ln_NL_lo, bad)
    # (e) a class that is not light is not excluded: huge Delta
    assert not ms.excluded(N, 8, 5, Fr(7, 100), 400, ms.ln_lo(Fr(1, 10 ** 60)), Fr(620))
    # (f) the weaker lemmas alone do not close the main chain's first step
    ms.JOINT_S, ms.SIMPLE_S = False, True
    try:
        ln_NL = (ms.ivq(T) - ms.iv.mpf(ln_D_hi)).a
        b, _ = ms.run_step(N, prior, chain[0], ln_NL)
        assert not ms.lt(b, ms.ivq(chain[0]))
    finally:
        ms.JOINT_S, ms.SIMPLE_S = True, False


# ------------------------------------------------ refined waste inequality
def test_refined_waste_bonus_by_brute_force():
    """Lemma F: (k-1) ln d <= cost + sum_p beta_p(k) ln p for every d, where
    cost = ln lcm(d^k, D N) - ln(D N); checked over all small d, and attained."""
    D = ms.D74
    fac = ms.factor_small(D)
    assert fac == {2: 7, 3: 4, 5: 1, 7: 1, 11: 1, 13: 1, 17: 1}
    NL = 19 * 23                                   # a squarefree gate product coprime to D
    for k in range(2, 12):
        bonus = sum(max((k - 1) * (e // k), e - e // k - 1) * math.log(p) for p, e in fac.items())
        assert abs(bonus - float(ms.Waste.refined(600, D).bonus[k])) < 1e-9
        best = -1e9
        for d in range(1, 3000):
            lcm = math.lcm(d ** k, D * NL)
            cost = math.log(lcm) - math.log(D * NL)
            slack = (k - 1) * math.log(d) - cost
            assert slack <= bonus + 1e-9, (k, d)
            best = max(best, slack)
        if k <= 8:
            assert best > bonus - 1e-9             # attained by d = 2^a 3^b
    # for the plain lcm the bonus is at most 3 ln 2 + ln 3, far below ln D
    w = ms.Waste.refined(600, ms.LCM18)
    assert max(float(w.bonus[k]) for k in range(2, 18)) < 3 * math.log(2) + math.log(3) + 1e-9


@pytest.mark.parametrize("name", ["lcm+", "d7+", "d7+flag", "d74+"])
def test_refined_chains_close(name):
    assert ms.verify_named(name)


def test_refined_gate_targets():
    assert 555.08 < float(ms.gate_target_hi("lcm+")) < 555.09
    assert 553.00 < float(ms.gate_target_hi("d7+")) < 553.01
    assert 550.81 < float(ms.gate_target_hi("d74+")) < 550.82
    # T cannot go below the floor (Psi bounded on 20000 cells), whatever the divisor
    assert not ms.verify_chain(N, ms.PRIOR_RELRANK, [Fr(5714, 10)], Fr(5714, 10),
                               ms.ln_hi(ms.D7), D=ms.D7)
