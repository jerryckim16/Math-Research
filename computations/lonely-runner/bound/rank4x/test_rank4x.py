"""Tests for the rank-4 deep-point factor (run: python3 -m pytest test_rank4x.py).
About 4 minutes.  Compiles bound/rank4/sect.c and reruns the two n = 17
profiles that admit rank-4 sections, (3,3,3,3) and (3,3,5,5); that the other
47 greedy profiles admit nothing is tested in bound/test_bound.py (full census).
"""
import os
import subprocess
import sys
from fractions import Fraction as Fr

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rank4x as X  # noqa: E402
import sanity as S  # noqa: E402
from run_census import endpoints, QD  # noqa: E402  (bound/rank4, on the path via rank4x)
from classes import parse  # noqa: E402
from flag_n import B  # noqa: E402

PROFILES = ((3, 3, 3, 3), (3, 3, 5, 5))


@pytest.fixture(scope="module")
def census(tmp_path_factory):
    d = tmp_path_factory.mktemp("r4x")
    binary = str(d / "sect4")
    subprocess.run(["gcc", "-O2", "-DR=4", "-o", binary, os.path.join(X.BOUND, "rank4", "sect.c")], check=True)
    lo, hi = endpoints(17)
    for prof in PROFILES:
        with open(d / f"n17_r4_{'_'.join(map(str, prof))}.txt", "w") as f:
            subprocess.run([binary, "17", str(lo.numerator), str(hi.numerator), str(QD), "2"] + [str(x) for x in prof],
                           stdout=f, check=True)
    return str(d)


@pytest.fixture(scope="module")
def analysed(census):
    return X.analyse_census(census)


def test_census_records_and_kernels(census, analysed):
    # bound-rank4.md section 4: 28 + 6 orbit representatives, all of support 6, g in {48, 55, 133}
    assert len(analysed) == 34
    assert sorted({r["g"] for _, _, r in analysed}) == [48, 55, 133]
    # three kernels up to GL_2(Z), coordinate signs and permutations: the sets of forms
    #   {x, y, x+y, x-y, 2x-y, x-2y} (g = 48), {x, y, x+y, x-y, x+2y, x-2y} (55), {x, y, x+y, x-y, 3x-y, x-3y} (133)
    def canon(K):
        def sgn(r):
            return r if r > (0, 0) else (-r[0], -r[1])
        Ms = [(a, b, c, d) for a in range(-3, 4) for b in range(-3, 4) for c in range(-3, 4) for d in range(-3, 4)
              if abs(a * d - b * c) == 1]
        return min(tuple(sorted(sgn((x * a + y * c, x * b + y * d)) for x, y in K)) for a, b, c, d in Ms)
    forms = {48: [(1, 0), (0, 1), (1, 1), (1, -1), (2, -1), (1, -2)],
             55: [(1, 0), (0, 1), (1, 1), (1, -1), (1, 2), (1, -2)],
             133: [(1, 0), (0, 1), (1, 1), (1, -1), (3, -1), (1, -3)]}
    for _, _, r in analysed:
        assert canon(r["K"]) == canon(forms[r["g"]])


def test_all_certified_and_J4(analysed):
    assert all(r["certified"] and min(r["h"]) > 0 for _, _, r in analysed)
    J = {g: min(r["J4"] for _, _, r in analysed if r["g"] == g) for g in (48, 55, 133)}
    assert 107.3 < J[48] < 107.4 and 320.4 < J[55] < 320.5 and 88.73 < J[133] < 88.74
    assert min(J.values()) == J[133]
    # every certified F_12 beats the plain B_12 bound: all gammas exceed 2
    assert all(r["gamma"] > 2 for _, _, r in analysed)


def test_gamma_matches_block_minimisation(analysed):
    # Lemma M (bound/hyperplane.block_min) gives the exact minimum over block points;
    # the pooled certificate must not exceed it, and here they agree.
    import hyperplane
    for _, _, r in analysed[:4] + analysed[-2:]:
        F = [Fr(0)] + [B(17, j) for j in range(1, 12)] + [r["F12"]]
        P, _ = hyperplane.block_min(F)
        c = 1
        for j in range(1, 13):
            c *= B(17, j) - B(17, j - 1)
        assert r["gamma"] <= P / c
        assert r["gamma"] == P / c


def test_target_and_regression():
    old = X.assemble(None)
    assert abs(float(old["target"]) - 646.040584) < 1e-6 and old["argmin"] == 4    # bound-rank5.md section 4
    new = X.assemble(Fr(8873, 100))
    assert new["argmin"] == 5 and abs(float(new["J_min"]) - 30.276611) < 1e-6
    assert abs(float(new["target"]) - 641.293533) < 1e-6
    assert new["target"] < Fr(64221, 100)


def test_uniform_bound_below_exact_radius(analysed):
    """Heuristic float check: at random counterexample-like shapes the exact
    pair radius (true metric, Allikvere's (R1)) is >= the certified rho2."""
    rng = np.random.default_rng(1)
    for _, _, r in analysed[::5]:
        K = np.array(r["K"], float)
        h_core = np.array([float(x) for x in r["h"]])
        for _ in range(60):
            phi = rng.uniform(0, np.pi)
            p = np.array([np.cos(phi), np.sin(phi)])
            t = rng.choice([1.0, rng.uniform(0.02, 1)])
            z = rng.uniform(0.001, 1, 11)
            if t < 1:
                z[0] = 1.0
            u, Kc = S.full_shape(K, p, t, z)
            h = np.concatenate([h_core, np.full(11, S.ETA)])
            assert S.exact_rho2(Kc, h, u, 11) >= float(r["rho2"]) * (1 - 1e-9)


def test_pair_lemma_and_sharpness():
    """Heuristic float check of the pair lemma (R1): rho(E cap U) lies in the
    projected box at the exact rho; at 1.02 rho a pair maximiser leaves it
    (negative control: the radius is sharp, so the check has teeth)."""
    rng = np.random.default_rng(2)
    K = np.array([(1, 0), (0, 1), (1, 1), (1, -1), (3, -1), (1, -3)], float)
    h_core = np.array([float(X.dist(Fr(a) * Fr(2, 7) + Fr(b) * Fr(10, 21)) - X.THETA) for a, b in K.astype(int)])
    for _ in range(5):
        phi = rng.uniform(0, np.pi)
        u, Kc = S.full_shape(K, np.array([np.cos(phi), np.sin(phi)]), 1.0, rng.uniform(0.01, 1, 11))
        h = np.concatenate([h_core, np.full(11, S.ETA)])
        rho = np.sqrt(S.exact_rho2(Kc, h, u, 11))
        for x in S.sample_boundary(Kc, u, 11, rho, rng, 400) + S.pair_maximisers(Kc, u, 11, rho):
            assert S.in_projected_box(x, u, h)
        assert not all(S.in_projected_box(x, u, h) for x in S.pair_maximisers(Kc, u, 11, 1.02 * rho))


def test_negative_controls(census, analysed):
    # 1. dropping the factor 2 from G^{-1} <= 2 (K^T K)^{-1} (i.e. pretending q <= 1)
    #    gives a "bound" above the exact radius at some shape: the factor is load-bearing.
    rng = np.random.default_rng(3)
    _, _, r = next(a for a in analysed if a[2]["g"] == 133)
    K = np.array(r["K"], float)
    h_core = np.array([float(x) for x in r["h"]])
    broken = X.float_rho2(r["K"], r["h"], r["g"], npts=2000, qfac=1)
    assert broken > float(r["rho2"])
    violated = False
    for _ in range(400):
        phi = rng.uniform(0, np.pi)
        u, Kc = S.full_shape(K, np.array([np.cos(phi), np.sin(phi)]), 1.0, rng.uniform(0.3, 1, 11))
        h = np.concatenate([h_core, np.full(11, S.ETA)])
        if S.exact_rho2(Kc, h, u, 11) < broken:
            violated = True
            break
    assert violated
    # 2. a centre with a coordinate distance <= 1/18 is rejected
    types, recs, _ = parse(os.path.join(census, "n17_r4_3_3_5_5.txt"))
    with pytest.raises(AssertionError):
        X.analyse_record(types, recs[0], centre=(Fr(0), Fr(1, 2)))
    # 3. a record with g altered by one is rejected by the kernel check
    bad = dict(recs[0])
    bad["g"] += 1
    with pytest.raises(AssertionError):
        X.analyse_record(types, bad, centre=(Fr(2, 7), Fr(10, 21)))
    # 4. an uncertifiable radius target is refused, not silently accepted
    res = X.analyse_record(types, recs[0])
    ok, _ = X.certify_cc(res["K"], res["h"], res["g"], res["rho2"] * Fr(11, 10))
    assert not ok
    # 5. with gamma = 1 (no deep point) rank 4 binds again at 646.040584
    assert X.assemble(None)["argmin"] == 4
