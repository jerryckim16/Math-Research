"""Tests for cells.py (section 9 of silver-bound-reconstruction.md).

Rigorous parts: the facts about ell, the exact predicates, the cover trees,
the certificates.  Numerical cross-checks (floating point, they prove
nothing): Lemma C against brute force on random shapes.

The full re-verification of a certificate takes several minutes per chain
on four cores; here every step is checked on a sample of its cells.  Run
`python3 cells.py` for all of it, or set CELLS_FULL=1.
"""
import itertools
import math
import os
import random
from fractions import Fraction as Fr

import pytest
from mpmath import iv, mpf

import cells as C
import multistep as M

N = C.N
NF = C.NF


def _q(u):
    return 1 + 2 * u - u * u


def _x(u):
    return u * u / _q(u)


def _ell(u):
    return 2 * math.log(u) - N * math.log(_q(u))


def _rat(f, up):
    """A rational with denominator 10^6 just above (up) or below f."""
    k = math.floor(f * 10 ** 6)
    return Fr(k + (1 if up else 0), 10 ** 6)


def random_profile(rng):
    """16 values of u, decreasing, of mixed sizes."""
    kind = rng.random()
    us = []
    for _ in range(NF):
        r = rng.random()
        if kind < 0.3:
            us.append(rng.uniform(0.03, 0.2))
        elif r < 0.6:
            us.append(rng.uniform(0.02, 0.3))
        elif r < 0.8:
            us.append(rng.uniform(0.3, 0.999))
        else:
            us.append(10 ** rng.uniform(-6, -1.5))
    return sorted(us, reverse=True)


def cell_around(us, rng):
    """A cell that contains the profile us: random blocks, and intervals of
    random width around the true block means."""
    sizes, left = [], NF
    while left:
        s = rng.randint(1, min(left, 6))
        sizes.append(s)
        left -= s
    cell, pos = [], 0
    for s in sizes:
        mu = sum(_x(u) for u in us[pos:pos + s]) / s
        um = (mu + math.sqrt(mu * (1 + 2 * mu))) / (1 + mu)        # x(um) = mu
        w = rng.choice([0.0, 0.01, 0.1, 0.5])
        a = max(Fr(0), _rat(um * (1 - w) - 2e-6, False))
        b = min(Fr(1), _rat(um * (1 + w) + 2e-6, True))
        cell.append((s, a, b))
        pos += s
    return C.tighten(tuple(cell))


def contains(cell, us, tol=1e-12):
    pos = 0
    for s, a, b in cell:
        mu = sum(_x(u) for u in us[pos:pos + s]) / s
        if not (_x(float(a)) - tol <= mu <= _x(float(b)) + tol):
            return False
        pos += s
    return True


# ------------------------------------------------------------ facts about ell
def test_shape_facts():
    facts = C.check_shape_facts()
    assert facts == {"u_star": True, "concave_convex": True, "far_line": True}


def test_gamma_formula_numeric():
    """d ell / d x = q D_n / (u^2 (1+u)), and NUM has the sign of its derivative."""
    p = C.gamma_num()
    for u in [0.01, 0.05, 0.0722, 0.1, 0.13, 0.14, 0.3, 0.6, 0.9]:
        h = 1e-6
        d = (_ell(u + h) - _ell(u - h)) / (_x(u + h) - _x(u - h))
        D = (N - 1) * u * u - (N - 2) * u + 1
        G = lambda t: _q(t) * ((N - 1) * t * t - (N - 2) * t + 1) / (t * t * (1 + t))
        assert abs(d - G(u)) < 1e-4 * max(1, abs(d))
        num = sum(float(c) * u ** i for i, c in enumerate(p))
        dG = (G(u + h) - G(u - h)) / (2 * h)
        assert (num > 0) == (dG > 0)
    assert float(C.UCA) < 0.1367 < float(C.UCB)          # the inflection is in between


def test_far_line_is_tight_and_a_wrong_one_fails():
    gap = min(float(C.FAR_C) + float(C.FAR_S) * _x(i / 10 ** 5) - _ell(i / 10 ** 5)
              for i in range(1, 10 ** 5 + 1))
    assert 0 < gap < 0.01
    old = C.FAR_C
    try:
        C.FAR_C = old - Fr(1, 100)
        assert not C._far_line_ok(Fr(0), Fr(1), 0)
    finally:
        C.FAR_C = old


def test_psibar_bound_against_dense_maximum():
    us = [i / 10 ** 5 for i in range(1, 10 ** 5 + 1)]
    for x0 in [1e-6, 1e-3, 0.004, 0.0048, 0.01, 0.3]:
        true = max(_ell(u) for u in us if _x(u) <= x0)
        hi = float(C.ln_psibar_hi(mpf(x0)))
        assert true <= hi + 1e-12
        assert hi - true < 0.03                     # tight, up to the grid of this test
    # tiny x: psibar(x) = phi(u(x)) is just below x
    hi = float(C.ln_psibar_hi(mpf(10) ** -40))
    assert math.log(1e-40) - 1e-6 < hi <= math.log(1e-40) + 1e-9


def test_u_of_x_hi_exact():
    rng = random.Random(5)
    for _ in range(200):
        xv = Fr(rng.randint(1, 10 ** 9), 2 * 10 ** 9) * Fr(1, 10 ** rng.randint(0, 40))
        u = C.u_of_x_hi(xv)
        assert 0 < u <= 1 and C.xf(u) >= xv
        assert float(C.xf(u)) <= float(xv) * (1 + 1e-5)


# -------------------------------------------------------- Lemma C, numerically
def test_lemma_C_numeric():
    """On random shapes inside random cells: (C1) the shape factor, (C2) the
    bound for (sum_F q)(rho - w_F) over all sets F by brute force, (C3) the
    weight of the lightest k runners, (C4) the product of the largest q."""
    rng = random.Random(11)
    done = 0
    while done < 12:
        us = random_profile(rng)
        cell = cell_around(us, rng)
        if cell is None or not contains(cell, us):
            continue
        done += 1
        rc = C.RCell(cell)
        xs = [0.5] + [_x(u) for u in us]
        qs = [2.0] + [_q(u) for u in us]
        S = sum(xs)
        assert float(rc.Slo) <= S * (1 + 1e-9) and S <= float(rc.Shi) * (1 + 1e-9)
        # (C1)
        halfP = 0.5 * (sum(_ell(u) for u in us) - N * math.log(2 * S))
        assert halfP <= float(rc.half) + 1e-9
        # (C2): all subsets of sizes 1, 2, 3 and a few larger sizes
        for k in [1, 2, 3, rng.randint(4, 8), rng.randint(9, 16), 17]:
            worst2, worst1 = 0.0, 0.0
            for F in itertools.combinations(range(N), k):
                Q = sum(qs[i] for i in F)
                w = sum(xs[i] for i in F) / S
                worst2 = max(worst2, Q * min(min(2, k), 2 - w))
                worst1 = max(worst1, Q * min(1, 1 - w))
            if k >= 2:
                assert worst2 <= float(rc.Psi(k, 2, min(2, k))) * (1 + 1e-9)
            if k <= 16:
                assert worst1 <= float(rc.Psi(k, 1, 1)) * (1 + 1e-9)
        # (C3), (C4)
        asc = sorted(xs)
        desc = sorted(qs, reverse=True)
        for k in range(1, NF + 1):
            assert float(rc.Xbot[k]) <= sum(asc[:k]) * (1 + 1e-9)
        for j in range(1, N - 1):
            assert sum(math.log(v) for v in desc[:j]) <= float(rc.lnQ[j]) + 1e-9
        # per-rank bounds used by the light branch
        ls = sorted((_ell(u) for u in us), reverse=True)
        for m in range(NF + 1):
            assert sum(ls[:m]) <= float(rc.rest[m]) + 1e-9


def test_J_bound_on_blocks():
    """(1/s) sum ell(x_i) <= J for blocks in the concave zone, the convex
    zone and across both."""
    rng = random.Random(3)
    for lo, hi in [(0.01, 0.13), (0.14, 0.9), (0.02, 0.6), (1e-5, 0.07)]:
        for _ in range(40):
            s = rng.randint(2, 8)
            us = sorted((rng.uniform(lo, hi) for _ in range(s)), reverse=True)
            mu = sum(_x(u) for u in us) / s
            um = (mu + math.sqrt(mu * (1 + 2 * mu))) / (1 + mu)
            a, b = _rat(um - 1e-6, False), _rat(um + 1e-6, True)
            al, bu = _rat(us[-1], False), _rat(us[0], True)
            mean = sum(_ell(u) for u in us) / s
            assert mean <= float(C.J_hi(s, a, b, al, bu)) + 1e-9
            assert mean <= C._J(s, float(a), float(b), float(al), float(bu)) + 1e-6


def test_root_cell_is_the_shape_free_bound():
    rc = C.RCell(C.ROOT)
    assert rc.half == C.HALF_GLOBAL
    for key in [(1, 1, 1), (8, 2, 2), (16, 2, 2), (5, 3, 3)]:
        assert rc.Psi(*key) == C.psi_old(*key)
    assert rc.Xbot[5] == 0 and rc.lnXb[5] == C.NEG


def test_cell_radii_improve_on_the_table():
    """In a cell around the product-extremal shape the covered radius of the
    binding scenario is larger than the shape-free one, and equals the
    closed form (j/18) / sqrt(Psi) for the set E'."""
    one = C.RCell(((NF, Fr(7, 100), Fr(8, 100)),))
    rc = C.RCell(tuple((1, Fr(7, 100), Fr(8, 100)) for _ in range(NF)))
    root = C.RCell(C.ROOT)
    for j in (4, 8, 12):
        r2, r2root = rc.cov(j, 1)[1], root.cov(j, 1)[1]
        assert r2 > r2root * (Fr(13, 10) if j >= 8 else Fr(11, 10))
        assert r2 >= one.cov(j, 1)[1] > r2root
        k = N - j + 1
        assert r2 <= Fr(j, N + 1) ** 2 / rc.Psi(k, 2, 2)
        if j >= 8:                                  # the set E' is the one that binds
            assert r2 == Fr(j, N + 1) ** 2 / rc.Psi(k, 2, 2)
    # exact predicate agrees with the threshold
    r2 = rc.cov(8, 1)[1]
    R = Fr(int(math.isqrt(int(r2 * 10 ** 12))), 10 ** 6)
    assert rc.covered(8, 1, R) and not rc.covered(8, 1, R + Fr(1, 10 ** 5))
    assert M.covered(N, 8, 1, Fr(M._COV[(N, 8, 1)], M.GRID)) if (N, 8, 1) in M._COV else True


# ------------------------------------------------------------------- covers
def test_splits_cover_the_parent():
    rng = random.Random(7)
    seen = 0
    while seen < 200:
        us = random_profile(rng)
        cell = cell_around(us, rng)
        if cell is None or not contains(cell, us):
            continue
        seen += 1
        i = rng.randrange(len(cell))
        s, a, b = cell[i]
        if s >= 2 and rng.random() < 0.5:
            assert contains(C.split_rank(cell, i), us)
        elif b > a:
            th = a + (b - a) * Fr(rng.randint(1, 9), 10)
            hi, lo = C.split_mean(cell, i, th)
            assert (hi is not None and contains(hi, us)) or (lo is not None and contains(lo, us))


def test_tree_leaves_cover_all_profiles():
    """Every random profile lies in a leaf of a cover tree found by the search."""
    tree = C.search(562.0, M.D74, 646.0, 641.0, limit=5000)
    L = C.leaves(tree)
    assert len(L) > 50
    # a sample of the leaves passes the rigorous check
    assert all(C.verify_leaf((c, Fr(562), M.D74, Fr(646), Fr(641))) for c in L[::40])
    rng = random.Random(1)
    for _ in range(300):
        us = random_profile(rng)
        assert any(contains(c, us) for c in L)


def test_malformed_tree_is_rejected():
    tree = ["m", 0, "1/2", ["L"], None]             # the lower child is missing
    with pytest.raises(AssertionError):
        C.leaves(tree)
    with pytest.raises(AssertionError):
        C.leaves(["m", 0, "3/2", ["L"], ["L"]])     # threshold outside the block


# ------------------------------------------------------- float against exact
def test_float_and_rigorous_closure_agree():
    T, D = Fr(562), M.D74
    waste = M.Waste.refined(T, D)
    cases = [
        (((4, Fr(1, 10), Fr(1, 5)), (8, Fr(1, 20), Fr(1, 10)), (4, Fr(1, 100), Fr(1, 20))),
         Fr(600), Fr(500)),
        (((2, Fr(1, 2), Fr(1)), (6, Fr(1, 10), Fr(3, 10)), (8, Fr(0), Fr(1, 100))),
         Fr(640), Fr(500)),
        (((8, Fr(9, 100), Fr(1, 10)), (4, Fr(7, 100), Fr(8, 100)), (4, Fr(6, 100), Fr(7, 100))),
         Fr(686), Fr(500)),
    ]
    for cell, prior, lower in cases:
        Bf, stages = C.fev(cell, float(T), C.bonus_f(D), float(prior), float(lower),
                           want_stages=True)
        B = C.check_stages(C.RCell(cell), waste, prior, lower, stages)
        assert abs(float(B) - Bf) < 0.05, (float(B), Bf)
    # the last cell is a fine cell around a near-extremal shape: it closes far below 571
    assert float(B) < 545


def test_inflated_radius_is_not_accepted():
    """check_stages never uses a radius it cannot justify."""
    T, D = Fr(562), M.D74
    cell = ((8, Fr(9, 100), Fr(1, 10)), (4, Fr(7, 100), Fr(8, 100)), (4, Fr(6, 100), Fr(7, 100)))
    rc = C.RCell(cell)
    waste = M.Waste.refined(T, D)
    honest = C.check_stages(rc, waste, Fr(686), Fr(500), [])
    fake = [{j: 400000 for j in range(1, N - 1)}]
    assert C.check_stages(rc, waste, Fr(686), Fr(500), fake) == honest


def test_exclusion_predicates_are_monotone_in_R():
    T, D = Fr(562), M.D74
    cell = ((8, Fr(9, 100), Fr(1, 10)), (8, Fr(6, 100), Fr(8, 100)))
    rc = C.RCell(cell)
    Delta = M.Waste.refined(T, D).delta(mpf(600), N)
    lnK = M.ln_lo(C.K_A())
    for j, k in [(3, 12), (6, 9), (10, 5), (12, 3)]:
        last = True
        for r in range(1, 300):
            R = Fr(r, 1000)
            cur = rc.weight_ok(j, k, R, Delta[k])
            assert last or not cur
            last = cur


# -------------------------------------------------------------- certificates
CERTS = sorted(f[:-8] for f in os.listdir(C.CERT_DIR) if f.endswith(".json.gz")) \
    if os.path.isdir(C.CERT_DIR) else []


@pytest.mark.parametrize("name", CERTS)
def test_certificate_structure_and_sample(name):
    """The chain is well formed, every tree replays, and a sample of the
    leaves of every step passes the rigorous check."""
    cert = C.load_cert(name)
    T, D = Fr(cert["T"]), int(cert["D"])
    cur = M.PRIOR_FLAG
    for st in cert["steps"]:
        assert Fr(st["prior"]) == cur and T <= Fr(st["lower"]) < cur
        cur = Fr(st["lower"])
        assert len(C.leaves(st["tree"])) >= 1
    assert cur == T
    full = os.environ.get("CELLS_FULL") == "1"
    assert C.verify_cert(name, sample=None if full else 6)


@pytest.mark.parametrize("name", CERTS[:1])
def test_certificate_negative_controls(name):
    """A leaf does not pass with a lower target, and a coarser cover fails."""
    cert = C.load_cert(name)
    T, D = Fr(cert["T"]), int(cert["D"])
    st = cert["steps"][-1]
    prior, lower = Fr(st["prior"]), Fr(st["lower"])
    cells = C.leaves(st["tree"])
    assert not all(C.verify_leaf((c, T - 40, D, prior, T - 40)) for c in cells[:5])
    assert not C.verify_leaf((C.ROOT, T, D, prior, lower))


def test_beta_is_monotone_in_the_exponent():
    """beta_p(k) of Lemma F does not decrease with e_p, so the Delta(k) of a
    divisor of D is at most that of D (one certificate serves lcm, D7, D74)."""
    beta = lambda e, k: max((k - 1) * (e // k), e - e // k - 1)
    for k in range(2, N + 1):
        for e in range(1, 7):
            assert beta(e, k) <= beta(e + 1, k)
    b74, b7, bl = C.bonus_f(M.D74), C.bonus_f(M.D7), C.bonus_f(M.LCM18)
    assert all(bl[k] <= b7[k] <= b74[k] for k in range(2, N + 1))
    assert M.D74 % M.D7 == 0 and M.D7 % M.LCM18 == 0


def test_gate_targets_of_d74_560():
    if "d74_560" not in CERTS:
        pytest.skip("certificate missing")
    cert = C.load_cert("d74_560")
    assert Fr(cert["T"]) == 560 and int(cert["D"]) == M.D74
    T = M.ivq(Fr(560))
    assert (T - iv.log(M.D74)).b < 539.402115 < (T - iv.log(M.D74)).b + 1e-6
    assert (T - iv.log(M.D7)).b < 541.599340 < (T - iv.log(M.D7)).b + 2e-6
    assert (T - iv.log(M.LCM18)).b < 543.678781 < (T - iv.log(M.LCM18)).b + 1e-6
    assert sum(len(C.leaves(s["tree"])) for s in cert["steps"]) == 22432


def test_prior_is_the_plain_flag_bound():
    """The chain starts at a number derived from flag_n.py, not a typed decimal."""
    from flag_n import flag_constants
    hi = M.ln_bound_hi(N, flag_constants(N)[0])
    assert C.prior_flag_ok() and float(M.PRIOR_FLAG) - float(hi) < 1e-6
