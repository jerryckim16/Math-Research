"""Tests for allikvere17.py (flag bound of arXiv:2609.02604v2 at n = 17)."""
import math
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allikvere17 as A  # noqa: E402
import flag_n  # noqa: E402


def inside(iv, lo, hi):
    return Fr(lo) <= iv[0] <= iv[1] <= Fr(hi)


def test_ln_enclosure_is_tight_and_contains_float():
    for x in (Fr(1, 3), Fr(2), Fr(7, 5), Fr(10 ** 40 + 1, 3), Fr(3, 10 ** 25), Fr(1)):
        lo, hi = A.ln_iv(x)
        assert lo <= hi and hi - lo < Fr(1, 10 ** 60)
        f = math.log(x.numerator) - math.log(x.denominator)
        assert float(lo) - 1e-9 <= f <= float(hi) + 1e-9
    assert A.ln_iv(1) [0] <= 0 <= A.ln_iv(1)[1]
    # exp-free consistency: ln(a) + ln(b) and ln(ab) enclosures overlap
    a, b = Fr(951, 2000), Fr(12252240)
    s, p = A.add(A.ln_iv(a), A.ln_iv(b)), A.ln_iv(a * b)
    assert s[0] <= p[1] and p[0] <= s[1]


def test_regression_paper_n13_n14():
    # constants printed in the paper (Theorem 3.8, Remark 3.9, Table 1)
    _, K14, r14 = A.constants(14)
    assert K14 == Fr(2289670297, 97243124257250844122250000000000000000)
    assert r14 == Fr(847, 513) and A.constants(13)[2] == Fr(1175, 688)
    b14 = A.flag_log_bound(14, Fr(1, 2))
    assert inside(b14, "414.77936455669981", "414.77936455669982")
    b13 = A.flag_log_bound(13, Fr(101, 200))
    assert inside(b13, "341.03199", "341.031991")
    # A_14 = 206083383792625.44..., A_13 = 6362078580113.54...  (A^2 = 1/K)
    assert Fr("206083383792625.44") ** 2 < 1 / K14 < Fr("206083383792625.45") ** 2
    K13 = A.constants(13)[1]
    # the paper prints 6362078580113.54...; the value is ...113.5367..., so the
    # printed digits are rounded, not truncated
    assert Fr("6362078580113.5367") ** 2 < 1 / K13 < Fr("6362078580113.5368") ** 2
    assert inside(A.mss_log_bound(14), "810.07", "810.0740")
    assert inside(A.mss_log_bound(13), "670.345", "670.355")
    assert inside(A.minima_log_bound(14), "570.46", "570.47")
    assert inside(A.minima_log_bound(13), "470.175", "470.185")
    assert A.lcm_upto(15) == 360360


def test_n17_matches_flag_n_and_is_far_above_540():
    c, K, rmin = A.constants(17)
    assert len(c) == 16 and K == flag_n.flag_constants(17)[0]
    assert rmin == Fr(948, 625) > Fr(4, 3)
    lb = A.flag_log_bound(17, A.R17)
    old = Fr(str(flag_n.log_bound(17, A.R17)))            # 50-digit Decimal
    assert lb[0] - Fr(1, 10 ** 40) <= old <= lb[1] + Fr(1, 10 ** 40)
    assert inside(lb, "686.602944", "686.602945")
    rep = A.report17()
    assert inside(rep["target, lcm(2..18)"], "670.281725", "670.281726")
    assert inside(rep["target, D_ours"], "666.005058", "666.005059")
    assert inside(rep["our target T - ln D_ours"], "519.402114", "519.402115")
    assert rep["excess over T = 540"][0] > 146
    assert A.D_LCM == 12252240 and A.D_OURS % A.D_LCM == 0 and A.D_OURS // A.D_LCM == 72


def test_method_floor():
    # sup R_17 >= R_17(U17): no shape lemma can bring Theorem 3.8 below this
    fl = A.method_floor(17, A.U17)
    lb = A.flag_log_bound(17, A.R17)
    assert fl[1] < lb[0] and lb[0] - fl[1] < Fr(3, 1000)
    assert fl[0] > 686
    # R_17(U17) < 951/2000, consistent with the shape lemma
    lnR = A.ln_R_at(A.U17)
    assert lnR[1] < A.ln_iv(A.R17)[0]
    # at n = 14 the shape (1, t, ..., t) stays below 1/2 (paper, Lemma 3.7)
    for t in (Fr(1, 20), Fr(7, 100), Fr(1, 10), Fr(1, 2), Fr(1)):
        assert A.ln_R_at([Fr(1)] + [t] * 13)[1] < A.ln_iv(Fr(1, 2))[0]

