"""Tests for the audit of the product-bound part of Silver's LRC(17) claim.

Run:  python3 -m pytest computations/lonely-runner/silver/bound/test_silver_bound.py

Everything here is recomputed by our own exact / interval code.  Numbers
marked CLAIMED in silver_bound.py are Silver's and enter only as data to be
compared.  Each block has a negative control.
"""
import json
import os
import random
import sys
from fractions import Fraction as Fr
from math import prod

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "bound"))

import silver_bound as S  # noqa: E402
import relrank_n as RR  # noqa: E402

OUR_PROVED_TARGET_17 = Fr("634.881845")   # notes/lonely-runner/bound-ceiling.md


def f(x):
    return float(x)


# ------------------------------------------------------------ capacity rows

SIX = {"17a": "662.883067", "17b": "654.170878", "17c": "647.806943",
       "17d": "647.806943", "17e": "614.641427", "17f": "583.78", "17g": "561.98"}


@pytest.mark.parametrize("step", list(S.ROWS17))
def test_capacity_rows(step):
    D, B, npr, top, cap2, mar4, small = S.ROWS17[step]
    c, _ = S.row_check(step)
    assert abs(f(S.lo(c)) - float(cap2)) < 0.005 + 1e-9
    # the published margin is capacity minus the stage value of SIX
    mar = S.lo(c) - Fr(SIX[step])
    assert mar > 0
    assert abs(f(mar) - float(mar4)) < 6e-5
    assert S.hi(c) - S.lo(c) < Fr(1, 10 ** 12)


def test_final_capacity_and_margin():
    c, mar = S.row_check("17g")
    assert S.lo(c) > Fr("561.989374309") and S.hi(c) < Fr("561.989374311")
    assert Fr("0.00937") < S.lo(mar) and S.hi(mar) < Fr("0.00938")


def test_final_row_negative_controls():
    P = S.gate_list(719, small=True)
    B = Fr("561.98")
    assert S.lo(S.capacity(S.D2, P)) > B
    # dropping ANY one gate prime destroys the contradiction
    for q in P:
        assert S.hi(S.capacity(S.D2, [p for p in P if p != q])) < B
    # so does the divisor D1 = D2/2, and so does the divisor we have proved
    assert S.hi(S.capacity(S.D1, P)) < B
    assert S.hi(S.capacity(S.LCM18, P)) < B
    assert S.D2 % S.LCM18 == 0 and S.D2 // S.LCM18 == 144
    # the Lean master theorem's 95-prime list (up to 743) is NOT the 91 list
    P95 = S.gate_list(743, small=True)
    assert len(P95) == 95 and sorted(set(P95) - set(P)) == [727, 733, 739, 743]


def test_scenario_is_far_below_capacity():
    c, _ = S.row_check("17g")
    slack = S.lo(c) - Fr(S.STAGES17["scenario"])
    assert Fr("10.91") < slack < Fr("10.92")


# ------------------------------------------------------------ flag stage

def test_flag_constants_equal_lean_rationals():
    assert S.Kn(16) == S.LEAN_K16
    assert S.Kn(17) == S.LEAN_K17
    assert S.tau(16, 4) == S.LEAN_TAU_16_4
    assert S.Kn(17) != S.LEAN_K16          # control


def test_flag_bound_17_and_reconciliation():
    fb = S.flag_bound(17, Fr(951, 2000))
    assert Fr("686.602943") < S.lo(fb) and S.hi(fb) < Fr("686.602945")
    # our tables record  ln(prod v / lcm(2..18));  670.28 + ln lcm = 686.60
    target = S.lo(fb) - S.hi(S.ln_iv(S.LCM18))
    assert abs(f(target) - 670.281725) < 2e-6


def test_flag_claim_rounding_direction():
    # rigorous LOWER bound for the best constant the flag inequality can give
    fam = S.family_flag_value(17, Fr(63226, 10 ** 6))
    assert S.lo(fam) > Fr(S.STAGES17["flag_bound"])       # 686.600750 is rounded DOWN
    assert S.lo(fam) - Fr(S.STAGES17["flag_bound"]) < Fr(1, 10 ** 6)
    fam16 = S.family_flag_value(16, Fr(67, 1000))
    assert S.hi(fam16) < Fr("587.249508")                 # control: K = 16 is fine on this family


# ------------------------------------------------------------ cells

def test_pooled_matches_repo_implementation():
    import audit_relations as AR
    for n, r, a in [(16, 4, 7), (17, 4, 6), (17, 4, 7), (17, 4, 11), (17, 5, 8)]:
        Fs = S.support_thresholds(n, r, a)
        assert S.pooled(Fs) == AR.pooled(Fs)
        assert S.gamma(n, r, a) == RR.G(n, r, a)


def test_theorem_R_16_cell():
    T = S.THMR16
    n, r, a = T["n"], T["r"], T["a"]
    Fs = S.support_thresholds(n, r, a)
    assert len(Fs) == T["m"]
    assert S.check_pool(Fs, T["ds"])
    assert S.pooled(Fs) == T["ds"]
    assert S.gamma_from_pool(n, T["ds"]) == T["gamma"] == S.gamma(n, r, a)
    X = T["C"] * T["g"]
    ratio = X * S.tau(n, r) / (T["gamma"] * 4 * n * n * S.Kn(n))
    m, t, rr = T["cert"]
    assert S.rat_log_cert(n, ratio, T["B"], m, t, rr)
    cb = S.cell_bound(n, r, X, T["gamma"])
    assert S.hi(cb) < T["B"] and T["B"] - S.lo(cb) < Fr(1, 10 ** 6)
    # controls
    assert not S.rat_log_cert(n, ratio, T["B"] - Fr(1, 1000), m, t, rr)
    assert not S.rat_log_cert(n, ratio * Fr(1001, 1000), T["B"], m, t, rr)
    bad = list(T["ds"])
    bad[-1] += Fr(1, 10 ** 6)
    assert not S.check_pool(Fs, bad)
    bad = list(T["ds"])
    bad[0], bad[1] = bad[1], bad[0]
    assert not S.check_pool(Fs, bad)


def test_C4_is_a_valid_shape_constant():
    # our own rigorous rank-4 shape constants (relrank_n.shape_constant) sit
    # below the decimals used / implied by Silver
    c16 = RR.shape_constant(16, 4, omegas=[Fr(1479, 400000)])[0]
    c17 = RR.shape_constant(17, 4, omegas=[Fr(1314, 400000)])[0]
    assert c16 <= Fr(2543008, 10 ** 6)
    assert c17 <= Fr(2371029, 10 ** 6)
    assert c16 > Fr(2542, 1000) and c17 > Fr(2370, 1000)   # and not by much


def test_rank4_cells_reproduce_stages_2_to_4():
    C = Fr(2371029, 10 ** 6)
    for name, (a, g) in S.RANK4_FIT_17.items():
        cb = S.cell_bound(17, 4, C * g, S.gamma(17, 4, a))
        assert abs(f(S.lo(cb)) - float(S.STAGES17[name])) < 2e-6, name
        ic = S.implied_C(17, 4, a, g, S.STAGES17[name])
        assert Fr("2.371028") < S.lo(ic) and S.hi(ic) < Fr("2.371030")
    # the fit is not unique in a at the bottom: supports a <= 6 have gamma = 1
    assert S.gamma(17, 4, 5) == S.gamma(17, 4, 6) == 1
    # control: a larger support or another determinant does not reproduce them
    for name, (a, g) in S.RANK4_FIT_17.items():
        for a2, g2 in [(a + 1, g), (a, g + 1)]:
            cb = S.cell_bound(17, 4, C * g2, S.gamma(17, 4, a2))
            assert abs(f(S.lo(cb)) - float(S.STAGES17[name])) > 1e-3


def test_our_proved_bound_vs_stages():
    ours = OUR_PROVED_TARGET_17 + S.hi(S.ln_iv(S.LCM18))      # ln prod v < this
    assert abs(f(ours) - 651.2030) < 1e-3
    assert ours < Fr(S.STAGES17["relation_bound_R"])          # implies stage 2
    assert ours < Fr(S.STAGES17["relation_cells_1"])          # implies stage 3
    assert ours > Fr(S.STAGES17["relation_cells_2_thmK"])     # does NOT imply stage 4
    assert ours > Fr("561.98")


# ------------------------------------------------------------ budget tables

@pytest.fixture(scope="module")
def claimed():
    with open(os.path.join(HERE, "data", "budget_tables_claimed.json")) as fh:
        return json.load(fh)


@pytest.mark.parametrize("rhomin,key", [(1, "tableA"), (2, "tableB")])
def test_budget_tables_recomputed(claimed, rhomin, key):
    mine = S.budget_table(rhomin)
    got = sorted([n, j, s, a] for (n, j, s), a in mine.items() if a is not None)
    none = sorted([n, j, s] for (n, j, s), a in mine.items() if a is None)
    assert got == sorted(claimed[key])
    assert none == sorted(claimed[key + "_none"])
    assert len(got) + len(none) == 254


def test_budget_table_counts_and_rank1_obstruction(claimed):
    assert len(claimed["tableA"]) == 50 and len(claimed["tableB"]) == 219
    A, B = S.budget_table(1), S.budget_table(2)
    # the literal test (all flats) passes only in the last three levels
    assert all(j >= n - 3 for (n, j, s), a in A.items() if a is not None)
    # wherever B passes and A fails, the failure is at a rank-1 flat
    k = 0
    for key, a in B.items():
        if a is not None and A[key] is None:
            n, j, s = key
            bad = S.first_failing_flat(1, n, j, s, 0)
            assert bad is not None and bad[1] == 1
            k += 1
    assert k == 219 - 50
    # control: the table is sensitive to the shift
    n, j, s = 17, 8, 0
    assert S.all_ok(2, n, j, s, B[(n, j, s)]) and not S.all_ok(2, n, j, s, B[(n, j, s)] + 1)


def test_t3w_class_size_limit():
    # side condition of theorem_G_T3w, sqrt(2) R_delta <= 1/(k+1) - 1/(n+1), at shift 0
    km = [S.t3w_kmax(17, j, 0) for j in range(1, 16)]
    assert km == sorted(km, reverse=True)
    # exact spot check against the definition
    n, j, k = 17, 5, S.t3w_kmax(17, 5, 0)
    R = S.Rq(n, j, 0)
    assert 2 * R * R <= (Fr(1, k + 1) - Fr(1, n + 1)) ** 2
    assert not 2 * R * R <= (Fr(1, k + 2) - Fr(1, n + 1)) ** 2


def test_rpp_radius():
    # Lean RppBound comment: phiUpQ 17 12 6 2 16 < 24 = 2 k rho (trace-subtraction gain)
    assert S.phiUpQ(17, 12, 6, 2, 16) < 24
    assert S.rppRadQ(17, 12, 6, 2, 16) == S.phiUpQ(17, 12, 6, 2, 16)
    # R++ never loses against the plain radius 2 k min(rho, j)
    for k in range(1, 17):
        for rho in range(1, 6):
            assert S.rppRadQ(17, 12, k, rho, 16) <= 2 * k * min(rho, 12)
    # the R++ test is implied by the plain one (same g, R)
    g, R = S.gq(17), S.Rq(17, 12, 0)
    for k in range(1, 12):
        for rho in range(2, 8):
            if S.withinQ(g, R, k, rho, min(rho, 12)):
                assert S.withinRppQ(17, 12, g, R, k, rho, 16)


# ------------------------------------------------------------ waste, closure

def test_waste_inequality_random():
    rnd = random.Random(20261203)
    primes = [p for p in range(2, 60) if S._is_prime(p)]
    n_checked = 0
    for _ in range(3000):
        k = rnd.randint(2, 6)
        g = rnd.choice([1, 2, 3, 4, 6])
        M = sorted(rnd.sample(range(k), rnd.randint(1, k)))
        v = [rnd.randint(1, 40) for _ in range(k)]
        for i in M:
            v[i] *= g
        pv = prod(v)
        # gate primes: ALL distinct primes dividing prod v (worst case)
        P = [q for q in primes if pv % q == 0]
        if S.waste_hypotheses(v, P, g, M):
            n_checked += 1
            assert S.waste_holds(v, P, g, M)
    assert n_checked > 2500


def test_waste_negative_controls():
    # primes dividing g are harmless (rad(g W) <= g W): equality case
    assert S.waste_holds([2, 2], [2], 2, [0, 1]) and prod([2]) * 2 == prod([2, 2])
    # a non-squarefree "N_L" breaks it: N_L = 4 | prod v = 4, g = 2, |M| = 2
    assert not 4 * 2 ** (2 - 1) <= prod([2, 2])
    # the exponent |M| instead of |M| - 1 is false: v = (3, 3), P = (3), g = 3
    assert not prod([3]) * 3 ** 2 <= prod([3, 3])
    # a prime not dividing prod v breaks it: v = (2, 2), P = (2, 5)
    assert not S.waste_hypotheses([2, 2], [2, 5], 1, [0])
    assert not S.waste_holds([2, 2], [2, 5], 1, [0])


def test_staged_closure_gives_only_the_max():
    B, Bs = Fr("561.98"), Fr("551.074377")
    assert S.staged_closure_conclusion(B, Bs) == B
    # L = 555 satisfies "L >= B -> L < B_scen" although 555 > B_scen:
    assert S.closure_model(Fr(555), B, Bs)
    assert not S.closure_model(Fr(562), B, Bs)
    # hence the capacity must exceed B = 561.98, not merely 551.07
    c, _ = S.row_check("17g")
    assert S.lo(c) > B
