"""Tests for the shift lemma (Lemma SH, section 10 of
silver-bound-reconstruction.md) and its use in cells.py.

Rigorous parts: the constants mu(m) and D(k) against their definitions; the
counting step of the proof by brute force; the monotonicity of the capped
Delta.  The end-to-end test runs the construction of the proof on small
cases (n = 7), where it must produce a lonely time.
"""
import math
import random
from fractions import Fraction as Fr

from mpmath import iv, mpf

import cells as C
import multistep as M

N = C.N


def dist(x):
    """Distance of the rational x to the nearest integer."""
    f = x - math.floor(x)
    return min(f, 1 - f)


def test_mu_against_definition():
    """mu(m) = max{delta >= 1 : ceil(2 g delta) / delta >= 1/m}, searched far
    beyond the proved bound m (n+1) / (n+1-2m)."""
    for n in (7, 11, 17):
        g = Fr(1, n + 1)
        for m in range(1, (n + 1) // 2 + 1):
            if 2 * m >= n + 1:
                continue
            brute = max(dl for dl in range(1, 5000)
                        if Fr(math.ceil(2 * g * dl), dl) >= Fr(1, m))
            assert C.shift_mu(m, n) == brute
            assert brute < Fr(m * (n + 1), n + 1 - 2 * m) + 1
    assert [C.shift_mu(m) for m in range(1, 9)] == [1, 2, 3, 4, 10, 12, 28, 64]


def test_D_values():
    D = C.shift_D()
    assert D == {16: 1, 15: 2, 14: 6, 13: 24, 12: 240, 11: 2880, 10: 80640, 9: 5160960}
    assert C.shift_D(7) == {6: 1, 5: 2, 4: 18}


def test_counting_step_by_brute_force():
    """For every runner outside the class, the number of a in Z/d with
    ||(x + a) v / d|| < g is at most e * ceil(2 g d / e), e = gcd(v, d)."""
    rng = random.Random(5)
    for _ in range(4000):
        n = rng.choice([7, 17])
        g = Fr(1, n + 1)
        d = rng.randint(1, 60)
        v = rng.randint(1, 400)
        x = Fr(rng.randint(0, 10 ** 6), 10 ** 6)
        e = math.gcd(v, d)
        bad = sum(1 for a in range(d) if dist((x + a) * Fr(v, d)) < g)
        assert bad <= e * math.ceil(2 * g * Fr(d, e))


def _lonely_time_of_class(ms, g, rng):
    """Some rational x with ||x m|| >= g for all m (found by search)."""
    for _ in range(20000):
        x = Fr(rng.randint(1, 10 ** 5 - 1), 10 ** 5)
        if all(dist(x * m) >= g for m in ms):
            return x
    return None


def test_shift_construction_end_to_end():
    """n = 7, g = 1/8.  Speeds with k = 5 or 6 of them divisible by d and
    sum_i ceil(2 g d_i) / d_i < 1: the proof produces a lonely time
    (x + a) / d, so the speeds are not a counterexample."""
    rng = random.Random(11)
    n, g, found = 7, Fr(1, 8), 0
    while found < 150:
        k = rng.choice([5, 6])
        d = rng.randint(2, 30)
        ms = rng.sample(range(1, 40), k)
        others = rng.sample(range(1, 400), n - k)
        if any(o % d == 0 for o in others):
            continue
        tot = sum(Fr(math.ceil(2 * g * Fr(d, math.gcd(o, d))), d // math.gcd(o, d)) for o in others)
        if tot >= 1:
            continue
        x = _lonely_time_of_class(ms, g, rng)
        assert x is not None
        v = [d * m for m in ms] + others
        good = [a for a in range(d) if all(dist((x + a) * Fr(s, d)) >= g for s in v)]
        assert good, (d, ms, others)
        found += 1


def test_D_bounds_every_admissible_d_for_small_n():
    """The recursion of the corollary, replayed for n = 7: if d divides k of
    the speeds and the necessary condition of Lemma SH holds for the class
    and for every larger class it forces, then d <= D(k)."""
    n, g = 7, Fr(1, 8)
    D = C.shift_D(n)
    f = lambda dl: Fr(math.ceil(2 * g * dl), dl)
    for k in (6, 5, 4):
        m = n - k
        nxt = D[k + 1] if k + 1 < n else 1
        for d in range(1, 400):
            ok = any(d % dl == 0 and d // dl <= nxt and f(dl) >= Fr(1, m)
                     for dl in range(1, d + 1))
            assert (not ok) or d <= D[k]


def test_capped_delta():
    T, D = Fr(545), M.D74
    w = C.WasteShift(T, D)
    base = M.Waste.refined(T, D)
    for B in (mpf(686), mpf(600), mpf(546)):
        dn, do = w.delta(B, N), base.delta(B, N)
        for k in range(2, N + 1):
            assert dn[k] <= do[k]
            if k in C.shift_D():
                assert dn[k] <= ((k - 1) * iv.log(C.shift_D()[k])).b
            else:
                assert dn[k] == do[k]
        assert dn[16] == 0                       # a class of 16 speeds has gcd 1
    # the cap does not depend on D, so the Delta of a divisor of D is still smaller
    w7 = C.WasteShift(T, M.D7)
    assert all(w7.delta(mpf(600), N)[k] <= w.delta(mpf(600), N)[k] for k in range(2, N + 1))


def test_weight_test_is_strict():
    """With a non-strict bound for d the weight exclusion needs a strict
    comparison; at an exact tie it must not fire."""
    cell = ((8, Fr(9, 100), Fr(1, 10)), (8, Fr(6, 100), Fr(8, 100)))
    rc = C.RCell(cell)
    j, k = 3, 12
    old = rc.ln_rho_star
    try:
        rc.ln_rho_star = lambda *a: iv.mpf(rc.lnXb[k])
        assert not rc.weight_ok(j, k, Fr(1, 100), mpf(10))
    finally:
        rc.ln_rho_star = old


def test_shift_makes_the_first_step_long():
    """The root cell closes the step from the flag bound to 660 with the
    shift lemma and not without it (T = 545)."""
    T, D = Fr(545), M.D74
    assert C.verify_leaf((C.ROOT, T, D, M.PRIOR_FLAG, Fr(660), True))
    assert not C.verify_leaf((C.ROOT, T, D, M.PRIOR_FLAG, Fr(660), False))


# ------------------------------------------------- fine dynamic programme (10.3)
import itertools

import test_cells as TC


def test_fine_lemma_C2_numeric():
    """Fine mode: (sum_F q) min(m, rho - w_F) <= Psi for all sets F by brute
    force, on random profiles in random cells (as test_lemma_C_numeric)."""
    rng = random.Random(23)
    done = 0
    while done < 10:
        us = TC.random_profile(rng)
        cell = TC.cell_around(us, rng)
        if cell is None or not TC.contains(cell, us):
            continue
        done += 1
        rc = C.RCell(cell, 12)
        xs = [0.5] + [TC._x(u) for u in us]
        qs = [2.0] + [TC._q(u) for u in us]
        S = sum(xs)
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


def _fine_items(cell, n):
    """The options of RCell in fine mode, rebuilt independently of RCell."""
    items = []
    for i, (s, a, b) in enumerate(cell):
        al, bu = C.neighbours(cell, i)
        xa, xb, xal, xbu = C.xf(a), C.xf(b), C.xf(al), C.xf(bu)
        opts = [(0, 0, 0)]
        for c in range(1, s):
            tl, th = C.trange(s, xa, xb, xal, xbu, c)
            if tl > th:
                continue
            cap = s * C.qf(b) - (s - c) * C.qf(al)
            pts = C.piece_points_lin(tl, th, n)
            for p, r in zip(pts, pts[1:]):
                opts.append((c, C._up(min(c * C.qf(C.u_of_x_hi(r / c)), cap)), C._dn(p)))
        pts = C.piece_points_lin(s * xa, s * xb, n)
        for p, r in zip(pts, pts[1:]):
            opts.append((s, C._up(min(s * C.qf(C.u_of_x_hi(r / s)), s * C.qf(b))), C._dn(p)))
        items.append(opts)
    return items


def test_dense_dp_dominates_the_exact_front():
    """Every point of the exact Pareto front (front_dp, no rounding) is
    dominated by a point of dense_dp, and the loss is small."""
    cell = ((2, Fr(3, 10), Fr(1, 2)), (3, Fr(1, 10), Fr(1, 5)), (3, Fr(1, 20), Fr(1, 10)),
            (8, Fr(1, 100), Fr(1, 20)))
    items = _fine_items(cell, 4)
    exact = C.front_dp(items)
    rc_nb = (C.RCell(cell).Shi_int >> C.EX_SHIFT) + 2
    dense = C.dense_dp(items, rc_nb)
    assert set(exact) == set(dense)
    for k, pts in exact.items():
        for Q, X in pts:
            assert any(Q2 >= Q and X2 <= X for Q2, X2 in dense[k])
        # and not much is lost: every dense point is close to an exact one
        for Q2, X2 in dense[k]:
            assert any(Q >= Q2 - 20 * (1 << C.Q_SHIFT) and X <= X2 + 5 * (1 << C.EX_SHIFT)
                       for Q, X in pts)


def test_near_max_filter_is_exact():
    """Psi in fine mode equals the maximum over the whole front."""
    cell = ((4, Fr(2, 10), Fr(3, 10)), (4, Fr(1, 10), Fr(3, 10)), (4, Fr(3, 100), Fr(1, 10)),
            (4, Fr(1, 100), Fr(1, 10)))
    rc = C.RCell(cell, 12)
    assert max(len(v) for v in rc.front.values()) > 24          # the filter is in use
    for k, rho, m in [(8, 2, 2), (9, 2, 2), (17, 2, 1), (5, 1, 1), (12, 3, 3), (3, 2, 2)]:
        S, best = rc.Shi_int, 0
        for Q, X in rc.front.get(k, ()):
            best = max(best, Q * min(m * S, rho * S - X))
        for Q, X in rc.front.get(k - 1, ()):
            best = max(best, (Q + 2 * C.SC) * min(m * S, rho * S - X - C.SC // 2))
        assert rc.Psi(k, rho, m) == min(Fr(best, S * C.SC), C.psi_old(k, rho, m))


def test_fine_mode_is_tighter_here_and_float_agrees():
    """In a wide cell the fine programme gives larger radii than the one of
    section 9.3, and the floating-point closure agrees with the rigorous one."""
    cell = ((4, Fr(187, 1000), Fr(289, 1000)), (4, Fr(1, 10), Fr(289, 1000)),
            (4, Fr(27, 1000), Fr(108, 1000)), (4, Fr(1, 100), Fr(108, 1000)))
    old, new = C.RCell(cell), C.RCell(cell, 12)
    assert new.Psi(8, 2, 2) < old.Psi(8, 2, 2) * Fr(95, 100)
    T, D = Fr(545), M.D74
    waste = C.WasteShift(T, D)
    Bf, stages = C.fev(cell, float(T), C.bonus_f(D), 565.0, 540.0, want_stages=True,
                       dcap=C.cap_f(), fine=12)
    B = C.check_stages(new, waste, Fr(565), Fr(540), stages)
    assert abs(float(B) - Bf) < 0.01
    Bf0 = C.fev(cell, float(T), C.bonus_f(D), 565.0, 540.0, dcap=C.cap_f())
    assert Bf < Bf0 - 2, (Bf, Bf0)


# ------------------------------------------------------- layers of Sigma (10.5)
def test_layer_edges_cover():
    rng = random.Random(2)
    for _ in range(200):
        lo = Fr(rng.randint(500, 3000), 1000)
        hi = lo + Fr(rng.randint(1, 5000), 1000)
        for nl in C.LAYER_COUNTS:
            ed = C.layer_edges(lo, hi, nl)
            assert ed[0] == lo and ed[-1] == hi and len(ed) <= nl + 1
            assert all(x < y for x, y in zip(ed, ed[1:]))


def test_layer_bounds_hold_for_profiles_in_the_layer():
    """Lemma C in the layer that contains Sigma: (C1), (C2) by brute force,
    (C3); and the layer is at least as good as the cell."""
    rng = random.Random(31)
    done = 0
    while done < 8:
        us = TC.random_profile(rng)
        cell = TC.cell_around(us, rng)
        if cell is None or not TC.contains(cell, us):
            continue
        rc = C.RCell(cell, 12)
        if rc.Shi <= rc.Slo * Fr(11, 10):
            continue
        done += 1
        xs = [0.5] + [TC._x(u) for u in us]
        qs = [2.0] + [TC._q(u) for u in us]
        S = sum(xs)
        ed = C.layer_edges(rc.Slo, rc.Shi, 4)
        i = max(j for j in range(len(ed) - 1) if float(ed[j]) <= S * (1 + 1e-12))
        lay = rc.layer(ed[i], ed[i + 1])
        assert float(lay.Slo) <= S * (1 + 1e-9) and S <= float(lay.Shi) * (1 + 1e-9)
        halfP = 0.5 * (sum(TC._ell(u) for u in us) - N * math.log(2 * S))
        assert halfP <= float(lay.half) + 1e-9 and lay.half <= rc.half
        for k in [2, 3, rng.randint(4, 8), rng.randint(9, 16)]:
            worst2, worst1 = 0.0, 0.0
            for F in itertools.combinations(range(N), k):
                Q = sum(qs[j] for j in F)
                w = sum(xs[j] for j in F) / S
                worst2 = max(worst2, Q * min(2, 2 - w))
                worst1 = max(worst1, Q * min(1, 1 - w))
            assert worst2 <= float(lay.Psi(k, 2, 2)) * (1 + 1e-9)
            assert worst1 <= float(lay.Psi(k, 1, 1)) * (1 + 1e-9)
            assert lay.Psi(k, 2, 2) <= rc.Psi(k, 2, 2) and lay.Psi(k, 1, 1) <= rc.Psi(k, 1, 1)
        asc = sorted(xs)
        for k in range(1, C.NF + 1):
            if lay.lnXb[k] != C.NEG:
                assert float(lay.lnXb[k]) <= math.log(sum(asc[:k]) / S) + 1e-9
    assert rc.layer(rc.Shi + 1, rc.Shi + 2) is None


def test_a_leaf_that_needs_layers():
    """A cell that the rigorous check accepts with layers and not without."""
    T, D = Fr(545), M.D74
    cell = ((4, Fr(187, 1000), Fr(289, 1000)), (4, Fr(1, 10), Fr(289, 1000)),
            (4, Fr(27, 1000), Fr(108, 1000)), (4, Fr(1, 100), Fr(108, 1000)))
    bon, cap = C.bonus_f(D), C.cap_f()
    B1 = C.fev(cell, float(T), bon, 565.0, 540.0, dcap=cap, fine=12)
    lower = Fr(int(B1 * 100) - 100, 100)                  # one below the bound of the cell
    assert C.fev_layers(cell, float(T), bon, 565.0, float(lower), dcap=cap, fine=12) in (2, 4, 8)
    assert not C.verify_leaf((cell, T, D, Fr(565), lower, True, 12, 0))
    assert C.verify_leaf((cell, T, D, Fr(565), lower, True, 12, 8))


# ---------------------------------------------------------------- certificates
import os

import pytest

SHIFT_CERTS = [("d74_shift_552", 552, 10736, 0, 0), ("d74_shift_545", 545, 1187, 12, 8),
               ("d74_shift_540", 540, 5828, 12, 8)]


@pytest.mark.parametrize("name,T,cells,pieces,layers", SHIFT_CERTS)
def test_gate_targets_of_the_shift_certificates(name, T, cells, pieces, layers):
    if not os.path.exists(C.cert_path(name)):
        pytest.skip("certificate missing")
    cert = C.load_cert(name)
    assert Fr(cert["T"]) == T and int(cert["D"]) == M.D74 and cert.get("shift") is True
    assert int(cert.get("pieces", 0)) == pieces and int(cert.get("layers", 0)) == layers
    assert sum(len(C.leaves(s["tree"])) for s in cert["steps"]) == cells
    t = M.ivq(Fr(T))
    for D, ref in [(M.D74, Fr(539402115, 10 ** 6)), (M.D7, Fr(541599340, 10 ** 6)),
                   (M.LCM18, Fr(543678781, 10 ** 6))]:
        hi = (t - iv.log(D)).b
        want = float(ref) - (560 - T)                 # the targets of section 9.6, shifted
        assert hi < want < hi + 2e-6


def test_shift_certificates_need_the_shift():
    """Negative controls: the first step of a shift certificate does not
    verify without Lemma SH, a leaf of the last step does not verify for a
    target 30 lower, and the root cell does not close the last step."""
    name = "d74_shift_545"
    if not os.path.exists(C.cert_path(name)):
        pytest.skip("certificate missing")
    cert = C.load_cert(name)
    T, D = Fr(cert["T"]), int(cert["D"])
    st = cert["steps"][0]
    prior, lower = Fr(st["prior"]), Fr(st["lower"])
    L = C.leaves(st["tree"])
    assert all(C.verify_leaf((c, T, D, prior, lower, True, 12, 8)) for c in L)
    assert not all(C.verify_leaf((c, T, D, prior, lower, False, 12, 8)) for c in L)
    st = cert["steps"][-1]
    prior, lower = Fr(st["prior"]), Fr(st["lower"])
    L = C.leaves(st["tree"])
    assert not all(C.verify_leaf((c, T - 30, D, prior, T - 30, True, 12, 8)) for c in L[:5])
    assert not C.verify_leaf((C.ROOT, T, D, prior, lower, True, 12, 8))


def test_guided_search_gives_a_cover_that_verifies():
    """cells_search2 on one cheap step: the leaves pass the rigorous check
    and every random profile lies in one of them."""
    import cells_search2 as S2
    T, D = Fr(545), M.D74
    tree = S2.search(float(T), D, 600.0, 595.0, limit=5000)
    L = C.leaves(tree)
    assert 2 <= len(L) <= 200
    assert all(C.verify_leaf((c, T, D, Fr(600), Fr(595), True, S2.FINE, max(S2.LAYERS))) for c in L)
    rng = random.Random(4)
    for _ in range(200):
        us = TC.random_profile(rng)
        assert any(TC.contains(c, us) for c in L)


def test_tree_with_a_bad_block_index_is_rejected():
    """A negative block index used to be accepted by the slicing in
    split_mean and dropped a cell silently (found by the code referee)."""
    bad = ["r", 0, ["m", 0, "1/2", ["m", 1, "1/4", ["L"], ["m", -1, "1/8", None, None]], ["L"]]]
    with pytest.raises(AssertionError):
        C.leaves(bad)
    good = ["r", 0, ["m", 0, "1/2", ["m", 1, "1/4", ["L"], ["m", 1, "1/8", ["L"], ["L"]]], ["L"]]]
    assert len(C.leaves(good)) == 4
    for t in (["r", 5, ["L"]], ["r", "0", ["L"]], ["m", 0, "1/2", ["L"]], ["r", True, ["L"]]):
        with pytest.raises(AssertionError):
            C.leaves(t)


def test_fine_and_layers_must_not_be_negative():
    with pytest.raises(AssertionError):
        C.RCell(C.ROOT, -1)
