"""Tests and negative controls for the Silver audit (forced divisor, tight threshold).

Run: python3 -m pytest -q computations/lonely-runner/silver/divisor
All tests are exact; the whole file takes a few minutes on one core.
"""

import os
import sys
from fractions import Fraction
from math import ceil

sys.path.insert(0, os.path.dirname(__file__))

import pytest

from forced_cover import CoverSearch, shift_cost_check, survivor_check
from tight_interval import (bad_sets, breakpoint_intervals, diagonal,
                            nondiagonal_unrefuted_exists, unrefuted_dfs,
                            unrefuted_sat, witness_free_bruteforce,
                            witness_free_set_brute, witness_free_set_sat)

K = 17


# ---------------------------------------------------------------- shift lemma

def test_cost_table_k17():
    # c(g) = g * ceil(2d / (18 g)), as in notes/lonely-runner/small-primes.md
    assert shift_cost_check(17, 9, 1) == 1 and shift_cost_check(17, 9, 3) == 3
    assert shift_cost_check(17, 16, 1) == 2 and shift_cost_check(17, 16, 8) == 8
    assert shift_cost_check(17, 18, 1) == 2 and shift_cost_check(17, 18, 9) == 9
    assert shift_cost_check(17, 36, 1) == 4


def test_arc_count():
    """An open arc of length 2/18 holds at most ceil(2n/18) points of a coset
    of (1/n)Z/Z, with equality for some coset (exact, n <= 120)."""
    for n in range(1, 121):
        best = 0
        # the extreme cases are cosets offset by multiples of 1/(18 n)
        for k in range(18):
            x = Fraction(k, 18 * n)
            cnt = 0
            for j in range(n):
                y = (x + Fraction(j, n)) % 1
                if min(y, 1 - y) < Fraction(1, 18):
                    cnt += 1
            best = max(best, cnt)
        assert best == ceil(Fraction(2 * n, 18)), n


# ------------------------------------------------------- forced divisor search

@pytest.mark.parametrize("M,p,E", [(16, 2, 4), (9, 3, 2), (5, 5, 1), (7, 7, 1),
                                   (11, 11, 1), (13, 13, 1), (17, 17, 1)])
def test_lcm_part_has_no_survivor(M, p, E):
    """lcm(2..18) = 2^4 3^2 5 7 11 13 17: each prime power closes at M = p^E."""
    found, ex, _ = CoverSearch(K, M, p, E).run()
    assert not found


@pytest.mark.parametrize("M,p,E", [(16, 2, 5), (9, 3, 3), (25, 5, 2), (19, 19, 1)])
def test_one_more_power_survives(M, p, E):
    """Negative controls: one more power (or the prime 19 > 18) is not forced at M."""
    found, ex, _ = CoverSearch(K, M, p, E).run()
    assert found
    X = ex[0] + [1] * (K - len(ex[0]))  # completion by units always survives here
    chk = survivor_check(X, K, M, p, E)
    assert chk["W"] and chk["V"] and chk["P"] and chk["S"]


def test_survivor_check_rejects_closed():
    # all even: (P) fails at M = 2
    assert not survivor_check([2] * K, K, 2, 2, 8)["P"]
    # sixteen coordinates divisible by 4 and one odd: weighted shift d = 4 fires
    assert not survivor_check([1] + [4] * 16, K, 4, 2, 8)["S"]


# ------------------------------------------------------- tight threshold

def test_intervals_at_336():
    ivs = breakpoint_intervals(K, 336)
    assert len(ivs) == 36
    assert {b - a for (a, b, _) in ivs} == {Fraction(1, 306)}


def test_interval_model_cannot_certify_336():
    """Silver's checkTightCertTree 17 d 336 needs every non-diagonal m refuted."""
    ex2 = nondiagonal_unrefuted_exists(K, 2, 336)
    ex9 = nondiagonal_unrefuted_exists(K, 9, 336)
    assert ex2 is not None and ex2 not in diagonal(K, 2)
    assert ex9 is not None and ex9 not in diagonal(K, 9)
    s1 = sorted(unrefuted_sat(K, 2, 336))
    s2 = sorted(set(unrefuted_dfs(K, 2, 336)))
    assert s1 == s2 and len(s1) == 21870


def test_interval_model_threshold_1621():
    for d in (2, 9):
        assert nondiagonal_unrefuted_exists(K, d, 1585) is not None
        assert nondiagonal_unrefuted_exists(K, d, 1621) is None
    # second method (clause branching) on the 2^17 case
    assert set(unrefuted_dfs(K, 2, 1621)) <= diagonal(K, 2)


def test_H_335_fails_336_holds():
    """Negative control at Q = 335, and the boundary Q = 336, by two methods."""
    for Q, expect_nondiag in ((335, True), (336, False)):
        a = sorted(witness_free_set_sat(K, Q, 2))
        b = sorted(witness_free_set_brute(K, Q, 2))
        assert a == b
        nd = [m for m in a if m not in diagonal(K, 2)]
        assert bool(nd) == expect_nondiag
    m = (0,) * 7 + (1,) + (0,) * 9
    assert witness_free_bruteforce(K, 335, 2, m)  # x = (1..7, 343, 9..17)
    assert not witness_free_bruteforce(K, 336, 2, m)


def test_interval_model_sound_small_K():
    """Soundness of the interval model on K = 5 (N = 6): every m that is
    witness-free for some Q >= Q0 is unrefuted by the model at Q0."""
    k = 5
    for d in (2, 3):
        Q0 = 40
        unref = set(unrefuted_sat(k, d, Q0))
        for Q in range(Q0, Q0 + 25):
            for m in witness_free_set_sat(k, Q, d):
                assert m in unref


# ------------------------------------------------------- SAT survivor search

def test_sat_agrees_with_dfs_small():
    from forced_sat import sat_survivor
    assert sat_survivor(K, 16, 2, 4)[0] == "UNSAT"
    assert sat_survivor(K, 9, 3, 2)[0] == "UNSAT"
    assert sat_survivor(K, 16, 2, 5)[0] == "SAT"   # negative control
    assert sat_survivor(K, 9, 3, 3)[0] == "SAT"    # negative control


@pytest.mark.parametrize("M,p,E", [(256, 2, 8), (324, 3, 4), (243, 3, 4)])
def test_survivors_for_silver_exponents(M, p, E):
    """2^8 and 3^4 are not closed at these moduli (survivor re-checked)."""
    from forced_sat import sat_survivor
    st, X, _ = sat_survivor(K, M, p, E)
    assert st == "SAT"
    assert all(survivor_check(X, K, M, p, E).values())


# ------------------------------------------------------- tight lifts, gates

def test_H_at_gate_tight_moduli():
    """H(17, Q) at moduli where Silver's gates close by a tight lift."""
    for Q in (496, 424, 568, 346, 662):
        for d in (2, 9):
            assert set(witness_free_set_sat(K, Q, d)) <= diagonal(K, d), (Q, d)


def test_is_tight():
    from gate_sat import is_tight
    Q = 496
    assert is_tight([(5 * i) % Q for i in range(1, 18)], Q)
    assert is_tight([(-5 * i) % Q if i % 2 else (5 * i) % Q for i in range(1, 18)], Q)
    assert not is_tight(list(range(1, 17)) + [19], Q)


def test_gate31_low_levels_survive():
    """Below 336 no tight rule applies: the tight orbit itself survives mod 124
    and 248 (negative control, Lemma T1); at 496 it is blocked and another
    survivor is found."""
    from gate_sat import gate_sat
    tight = list(range(1, 18))
    for J in (2, 3):
        st, X, _ = gate_sat(31, J)
        assert st == "SAT"
        assert all(survivor_check(tight, K, 31 * 2 ** J, 31, 1).values())
    st, X, _ = gate_sat(31, 4)
    assert st == "SAT" and sorted(X) != list(range(1, 18))
