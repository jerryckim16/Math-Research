"""Tests for ceiling.py (a few minutes: J_cases and the assembly are slow)."""
import os
import sys
from fractions import Fraction as Fr

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ceiling as c  # noqa: E402


@pytest.fixture(scope="module")
def res():
    return c.current_rows()


def test_regression_current_target(res):
    assert abs(float(res["target"]) - 634.881845) < 1e-6
    assert res["argmin"] == 6
    lad = c.ladder(res["J(r)"])
    assert lad[0][0] == 4 and abs(float(lad[0][3]) - 634.881845) < 1e-6


def test_ladder_values(res):
    lad = {R: (float(m), float(t)) for R, _, m, t in c.ladder(res["J(r)"])}
    expect = {7: 624.595445, 8: 609.151639, 9: 589.802509, 10: 565.422502, 16: 388.406286}
    for R, t in expect.items():
        assert abs(lad[R][1] - t) < 1e-6
    ts = [lad[R][1] for R in sorted(lad)]
    assert all(a >= b for a, b in zip(ts, ts[1:]))          # targets fall with R
    assert set(res["J(r)"]) >= set(range(4, 17))            # every rank 4..16 is a live cell
    assert all(res["J(r)"][r] == "excluded" for r in (1, 2, 3))


def test_gate_lines():
    assert abs(c.J_needed(628.483) - 136.7) < 0.1          # 98 gates
    assert 300 < c.J_needed(621.636) < 310                  # 97 gates
    assert c.J_needed(621.636) > 215.91                     # coarse rank 7 blocks the 97-gate line


def test_rank7_binding_support():
    by = c.coarse_by_support(7)
    a = min(by, key=lambda k: by[k][1])
    assert a == 12 and abs(float(by[a][1]) - 215.909) < 1e-3


def test_rank4_factors():
    assert abs(float(c.rank4_J_from_rho2(Fr(1989, 62500))) - 88.7366) < 1e-4   # certified value
    j = float(c.rank4_J_from_rho2(c.RHO2_SAMPLED_F133))
    assert 128 < j < 130 and j < 136.7      # heuristic: the sampled exact radius misses the 98-gate line


def test_negative_controls(res):
    rows = dict(res["J(r)"])
    # 1. a rank that was not excluded caps everything: rank 3 at its coarse J
    rows3 = dict(rows)
    rows3[3] = Fr(20862, 10000)
    assert float(c.ladder(rows3)[0][3]) > 660
    # 2. a weak high-rank cell binds the whole ladder below it
    rows9 = dict(rows)
    rows9[9] = Fr(50)
    lad = {R: float(t) for R, _, _, t in c.ladder(rows9)}
    assert lad[4] > 634.9 and lad[9] > 634.9 and lad[10] < 566
    # 3. the target formula is strictly decreasing in J
    assert c.target_from_J(Fr(65)) < c.target_from_J(Fr(64))
