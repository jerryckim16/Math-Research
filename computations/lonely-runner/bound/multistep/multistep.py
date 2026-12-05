"""Multi-step flag bound for LRC(n), n = 17, with a gate-conditional staged closure.

Written up in notes/lonely-runner/silver-bound-reconstruction.md.  The ideas
(weighted rounding, torus margins from the matroid polytope, contraction of a
parallel class, the waste inequality, the staged closure) are due to
D. H. Silver, Zenodo 10.5281/zenodo.24641893 (unrefereed), who states them only
as Lean lemmas; the statements, proofs, the determinant lemma (Lemma D), the
scenario table and all the arithmetic here are our own.  None of his code was
run.

Setting (notes/lonely-runner/bound.md section 2): v a primitive counterexample
to LRC(n), b_1..b_d a Korkine-Zolotarev basis of Lambda = P Z^n in the E
metric (d = n - 1), t_i = ||b_i^*||_E^2, T_j = t_1 + ... + t_j, g = 1/(n+1),
V_j = span(v, z_1..z_j), M(V_j) the matroid of the coordinate functionals.

Theorem G (section 3 of the note).  If V_j contains s with
||s_k|| >= g + R sqrt(c_k) for all k, then T_j > 4 R^2.

Scenario table (section 4).  Let k1 be the size of a largest parallel class of
the coloop-free part of M(V_j).  Then T_j > 4 R^2 as soon as one of
  (A) R <= 1/(n+1-j) - g                      (Allikvere's Prop. 3.4),
  (N) the budget test with no class pinned,
  (P) the budget test with one largest class pinned (needs LRC(k1)),
holds; the tests are the exact rational predicates ok_A, ok_N, ok_P below.

Exclusion (section 5).  If T_j <= F and C is a parallel class of M(V_j) with
k elements and gcd d, then (Lemma D) rho_C <= d^2 2^j (F/j)^j, and (Lemma S)
  ln prod v <= (1/2) [ k ln psibar(rho/(2k)) + (n-k-1) ln Phi_n ] - (n/2) ln K
for every lower bound K of prod t_i, where phi_n(u) = u^2 / q(u)^n,
Phi_n = sup phi_n and psibar(x) = sup{phi_n(u) : u^2/q(u) <= x} <= x.  The waste inequality bounds
d by exp(Delta/(k-1)), Delta = (prior on ln prod v) - ln N_L.

Closure (section 6).  run_step proves "ln prod v < lower" from
"ln prod v < prior" for every counterexample whose product is divisible by
D N_L with ln(D N_L) >= T.  verify_chain checks a descending chain of such
steps ending at lower = T, which contradicts ln prod v >= ln(D N_L) >= T.

Arithmetic: thresholds are exact rationals; every inequality between
logarithms is decided in interval arithmetic (mpmath.iv, 50 digits) with the
safe endpoint.  K is the exact block minimum of Lemma M.
"""
import os
import sys
from fractions import Fraction as Fr

from mpmath import iv, mpf

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from flag_n import B, R_N, lcm_upto  # noqa: E402

iv.dps = 50
RHO = Fr(3, 4)
GRID = 10 ** 6            # radii are multiples of 1/GRID
PSI_CELLS = 20000         # grid for Psi (Lemma R); exact rationals on every cell
PLAIN = False             # True: no Lemma R refinement (radius 2 k m)
SIMPLE_S = False          # True: Lemma S with psibar(x) <= x
JOINT_S = True            # also try Lemma S' (joint form of Lemmas D and S)


# ------------------------------------------------------------------ intervals
def ivq(x):
    """Interval enclosing the rational x."""
    x = Fr(x)
    return iv.mpf(x.numerator) / iv.mpf(x.denominator)


def ln_hi(x):
    return iv.log(ivq(x)).b


def ln_lo(x):
    return iv.log(ivq(x)).a


def lt(a, b):
    """Rigorous a < b for intervals / numbers."""
    a = a if hasattr(a, "b") else iv.mpf(a)
    b = b if hasattr(b, "a") else iv.mpf(b)
    return a.b < b.a


# ------------------------------------------------------- scenario predicates
def g_of(n):
    return Fr(1, n + 1)


def R_A(n, j):
    """Allikvere's radius at level j: 1/(n+1-j) - 1/(n+1)."""
    return Fr(1, n + 1 - j) - g_of(n)


_PSI = {}


def Psi_hi(n, k, rho, m, cells=PSI_CELLS):
    """Upper bound (rational) for (sum_{i in F} sqrt(c_i))^2 over a set F of k
    coordinates with rank_V(F) <= rho and trace bound sum_F c_i/q_i <= m
    (Lemma R of the note):
        sup_{0<u<=1} k q(u) min(m, rho - k x(u) / (k x(u) + (n-k)/2)),
    x(u) = u^2/q(u), capped by the plain value 2 k m.  On a cell [a, b] both
    q and x increase, so the value is <= k q(b) min(m, rho - w(a))."""
    key = (n, k, rho, m, cells)
    if key not in _PSI:
        best = Fr(0)
        for i in range(cells):
            a, b = Fr(i, cells), Fr(i + 1, cells)
            xa = a * a / (1 + 2 * a - a * a)
            den = k * xa + Fr(n - k, 2)
            w = k * xa / den if den > 0 else Fr(1)      # k = n: weight share 1
            best = max(best, k * (1 + 2 * b - b * b) * min(Fr(m), rho - w))
        _PSI[key] = min(best, Fr(2 * k * m))
    return _PSI[key]


def flat_ok(n, R, k, m, rhs, rho=None):
    """2 g k + 2 R sqrt(Psi) <= rhs, exactly (g = 1/(n+1), R >= 0 rational),
    for a set of k coordinates of rank <= rho (default: rho = rhs) and trace
    bound m.  With PLAIN = True the radius is the plain 2 k m."""
    rho = rhs if rho is None else rho
    slack = rhs - 2 * g_of(n) * k
    rad = Fr(2 * k * m) if PLAIN else Psi_hi(n, k, rho, m)
    return slack >= 0 and 4 * R * R * rad <= slack * slack


def single_ok(n, R, x):
    """R sqrt(c_k) <= x for one coordinate: c_k <= Psi(1, 1, 1) <= 2."""
    rad = Fr(2) if PLAIN else Psi_hi(n, 1, 1, 1)
    return x >= 0 and rad * R * R <= x * x


def sqrt2_ok(R, x):
    """sqrt(2) R <= x, exactly."""
    return x >= 0 and 2 * R * R <= x * x


def flats_N(n, j, k1):
    """(k, m, rhs, rho) for every set that scheme (N) must test at level j
    when the largest parallel class of the coloop-free part has k1 elements:
    k = size, m = bound for the trace of c/q, rhs = budget, rho = rank.
    Proper flats of rank rho have at most n - j - 2 + rho elements (T7); all
    smaller sizes are listed too, because Psi is not monotone in k."""
    out = [(k, 1, 1, 1) for k in range(1, k1 + 1)]
    for rho in range(2, j + 1):                    # proper flats
        for k in range(rho, n - j - 2 + rho + 1):
            out.append((k, min(rho, j, k), rho, rho))
    for s in range(0, j):                          # whole coloop-free part
        k, rho = n - s, j + 1 - s
        out.append((k, min(rho, j, k), rho, rho))
    return out


def flats_P(n, j, k1):
    """Same for scheme (P): a class C of k1 elements is contracted.  A flat
    F containing C, of rank rho, contributes the set F - C with budget
    rho - 1; its rank is still bounded by rho only."""
    out = []
    for rho in range(2, j + 1):
        for k in range(1, n - j - 2 + rho - k1 + 1):
            out.append((k, min(rho, j, k), rho - 1, rho))
    for s in range(0, j):
        k, rho = n - s - k1, j + 1 - s
        if k >= 1:
            out.append((k, min(rho, j, k), rho - 1, rho))
    return out


def ok_A(n, j, R):
    return R <= R_A(n, j)


def ok_N(n, j, k1, R):
    if not 1 <= k1 <= n - j - 1:
        return False
    if not single_ok(n, R, Fr(1, 2) - g_of(n)):    # coloops get margin 1/2
        return False
    return all(flat_ok(n, R, k, m, rhs, rho) for k, m, rhs, rho in flats_N(n, j, k1))


def ok_P(n, j, k1, R):
    if not 2 <= k1 <= n - j - 1:
        return False
    if not single_ok(n, R, Fr(1, 2) - g_of(n)):
        return False
    if not single_ok(n, R, Fr(1, k1 + 1) - g_of(n)):   # pinned class, LRC(k1)
        return False
    return all(flat_ok(n, R, k, m, rhs, rho) for k, m, rhs, rho in flats_P(n, j, k1))


def covered(n, j, k1, R):
    """Radius R is proved at level j in the scenario 'largest class = k1'.
    k1 = n - j is the scenario of j coloops and one class."""
    return ok_A(n, j, R) or ok_N(n, j, k1, R) or ok_P(n, j, k1, R)


_COV = {}


def covered_fast(n, j, k1, R):
    """Same value as covered(n, j, k1, R).  Every condition in ok_A, ok_N,
    ok_P has the form 'const * R^2 <= const' or 'R <= const', so the set of
    covered radii is an interval [0, R*]; the largest covered multiple of
    1/GRID is found once by bisection, and only radii strictly between two
    grid points are tested directly."""
    key = (n, j, k1)
    if key not in _COV:
        lo, hi = 0, GRID // 2
        assert covered(n, j, k1, Fr(0)) and not covered(n, j, k1, Fr(hi, GRID))
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if covered(n, j, k1, Fr(mid, GRID)) else (lo, mid)
        _COV[key] = lo
    i = _COV[key]
    if R <= Fr(i, GRID):
        return True
    if R >= Fr(i + 1, GRID):
        return False
    return covered(n, j, k1, R)


# ------------------------------------------------------------- shape bounds
_PHI = {}
PHI_CELLS = 4000


def _phi_prefix(n):
    """Exact prefix maxima of the cell bounds of phi_n(u) = u^2 / q(u)^n on
    the grid i / PHI_CELLS: entry i bounds sup of phi_n over (0, i/PHI_CELLS].
    q increases on [0,1], so on a cell [x, y] phi_n <= y^2 / q(x)^n."""
    if n not in _PHI:
        pref, best = [Fr(0)], Fr(0)
        for i in range(PHI_CELLS):
            x, y = Fr(i, PHI_CELLS), Fr(i + 1, PHI_CELLS)
            best = max(best, y * y / (1 + 2 * x - x * x) ** n)
            pref.append(best)
        _PHI[n] = (pref, {})
    return _PHI[n]


def ln_Phi_hi(n):
    """Upper bound for ln Phi_n, Phi_n = sup_{0<u<=1} u^2 / q(u)^n."""
    pref, cache = _phi_prefix(n)
    if "all" not in cache:
        cache["all"] = ln_hi(pref[-1])
    return cache["all"]


def ln_psibar_hi(n, x0_hi):
    """Upper bound for ln psibar(x0), psibar(x0) = sup{phi_n(u): x(u) <= x0},
    x(u) = u^2/q(u), for x0 <= x0_hi (an mpf or interval upper endpoint)."""
    pref, cache = _phi_prefix(n)
    # Lemma S needs Phi_n = phi_n(u*), i.e. the maximum is not at u = 1:
    assert n >= 7 and Fr(7, 100) ** 2 / (1 + 2 * Fr(7, 100) - Fr(7, 100) ** 2) ** n > Fr(1, 2 ** n) \
        or SIMPLE_S, "Jensen step of Lemma S not justified for this n"
    lo, hi = 0, PHI_CELLS                    # smallest grid index i with x(i/cells) > x0_hi
    xval = lambda i: Fr(i, PHI_CELLS) ** 2 / (1 + 2 * Fr(i, PHI_CELLS) - Fr(i, PHI_CELLS) ** 2)
    if not lt(iv.mpf(x0_hi), ivq(xval(hi))):
        return ln_Phi_hi(n)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if lt(iv.mpf(x0_hi), ivq(xval(mid))):
            hi = mid
        else:
            lo = mid
    if hi not in cache:
        cache[hi] = ln_hi(pref[hi])
    return cache[hi]


def U_hi(n, k, ln_rho_hi, ln_K_lo):
    """Lemma S.  Upper bound for ln prod v when a class of k speeds has weight
    share rho <= exp(ln_rho_hi) and prod t_i >= K:
        ln P(u) <= k ln psibar(rho/(2k)) + (n-k-1) ln Phi_n,
        2 ln prod v <= ln P(u) - n ln K.
    With SIMPLE_S the weaker psibar(x) <= x is used.
    None if the bound does not apply (it needs rho < 1/(n-k+1))."""
    a = n - k
    lr = iv.mpf(ln_rho_hi)
    if not lt(lr, iv.log(ivq(Fr(1, a + 1)))):
        return None
    lnP = k * _ln_class(n, k, lr) + (a - 1) * iv.mpf(ln_Phi_hi(n))
    return (lnP / 2 - iv.mpf(n) / 2 * iv.mpf(ln_K_lo)).b


def _ln_class(n, k, lr):
    """Upper bound (interval) for ln psibar(rho/(2k)), rho = exp(lr)."""
    cls = lr - iv.log(2 * k)                 # psibar(x) <= x
    if not SIMPLE_S:                         # the grid bound is better unless x is tiny
        grid = iv.mpf(ln_psibar_hi(n, (iv.exp(lr) / (2 * k)).b))
        if grid.b < cls.b:
            cls = grid
    return cls


def U_joint_hi(n, j, k, ln_rho0_hi, ln_K_lo):
    """Lemma S'.  Same conclusion from the sharper form of Lemma D,
    rho_C <= rho0 * Q, Q = product of the j largest q_i outside the class,
    rho0 = d^2 (F/j)^j:
        ln P(u) <= k ln psibar(rho0/(2k)) + k ln 2 + (j-1) ln Phi_{n-k}
                   + (n-k-j) ln Phi_n.
    None if it does not apply (it needs rho0 2^j < 1/(n-k+1))."""
    a = n - k
    lr0 = iv.mpf(ln_rho0_hi)
    if not lt(lr0 + j * iv.log(2), iv.log(ivq(Fr(1, a + 1)))):
        return None
    lnP = (k * _ln_class(n, k, lr0) + k * iv.log(2)
           + (j - 1) * iv.mpf(ln_Phi_hi(n - k)) + (a - j) * iv.mpf(ln_Phi_hi(n)))
    return (lnP / 2 - iv.mpf(n) / 2 * iv.mpf(ln_K_lo)).b


def excluded(n, j, k, R, Delta_hi, ln_K_lo, lower):
    """A parallel class of k >= 2 elements at level j, together with
    T_j <= 4 R^2, contradicts ln prod v >= lower (Lemma E)."""
    if k < 2:
        return False
    F = 4 * R * R
    Dk = Delta_hi[k] if isinstance(Delta_hi, dict) else Delta_hi
    ln_rho0 = (2 * iv.mpf(Dk) / (k - 1) + j * iv.log(ivq(F / j))).b
    U = U_hi(n, k, (iv.mpf(ln_rho0) + j * iv.log(2)).b, ln_K_lo)
    if U is not None and lt(U, ivq(lower)):
        return True
    if JOINT_S:
        U = U_joint_hi(n, j, k, ln_rho0, ln_K_lo)
        return U is not None and lt(U, ivq(lower))
    return False


# -------------------------------------------------------------- the product
def repair(F):
    """Lower thresholds until the increments satisfy e_{i+1}/e_i > 3/4
    (hypothesis of Lemma M).  Lowering a threshold keeps it valid."""
    F = list(F)
    d = len(F) - 1
    for _ in range(10000):
        changed = False
        for i in range(1, d):
            e_i, e_n = F[i] - F[i - 1], F[i + 1] - F[i]
            if not e_n > RHO * e_i:
                r = Fr(19, 25)
                F[i] = (F[i + 1] + r * F[i - 1]) / (1 + r)
                changed = True
        if not changed:
            return F
    raise RuntimeError("repair did not converge")


def block_min_dp(F):
    """Exact minimum of prod t over all block points (Lemma M), by dynamic
    programming over the last block.  Equals hyperplane.block_min(F)[0]."""
    d = len(F) - 1
    e = [F[i] - F[i - 1] for i in range(1, d + 1)]
    assert all(x > 0 for x in e)
    assert all(e[i + 1] > RHO * e[i] for i in range(d - 1))
    w = [RHO ** i for i in range(d)]
    best = [Fr(1)] + [None] * d
    for b in range(1, d + 1):
        for a in range(b):
            zeta = (F[b] - F[a]) / sum(w[a:b])
            val = best[a]
            for i in range(a, b):
                val *= w[i] * zeta
            if best[b] is None or val < best[b]:
                best[b] = val
    return best[d]


def thresholds_from_R(n, Rs, use_H=True):
    """F_0..F_d from radii R_1..R_{d-1} (dict), with Lemma H at level d-1."""
    d = n - 1
    F = [Fr(0)] + [max(B(n, j), 4 * Rs[j] ** 2) for j in range(1, d)] + [B(n, d)]
    if use_H:
        F[d - 1] = max(F[d - 1], min(B(n, d) - Fr(1, 3), 4 * (Fr(2, 5) - g_of(n)) ** 2))
    return F


def ln_bound_hi(n, K):
    """Upper bound for ln prod v given prod t_i >= K: n ln(r_n/n) - (n/2) ln K."""
    return (n * iv.log(ivq(R_N[n]) / n) - iv.mpf(n) / 2 * iv.log(ivq(K))).b


# ------------------------------------------------------------- staged closure
def factor_small(D):
    """Prime factorisation {p: e} of D by trial division."""
    out, p = {}, 2
    while D > 1:
        while D % p == 0:
            out[p] = out.get(p, 0) + 1
            D //= p
        p += 1
    return out


class Waste:
    """How the divisibility hypotheses bound the gcd d of k speeds:
    (k - 1) ln d < Delta(k), given ln prod v < B.

    Waste(ln_NL_lo): the plain waste inequality, prod v >= d^(k-1) N_L, so
        Delta(k) = B - ln N_L                       (same for every k).
    Waste.refined(T, D): Lemma F of the note.  D N_L | prod v with N_L
        squarefree and coprime to D, ln(D N_L) >= T.  Then
        Delta(k) = B - T + sum_{p | D} beta_p(k) ln p,
        beta_p(k) = max((k-1) floor(e_p/k), e_p - floor(e_p/k) - 1)."""

    def __init__(self, ln_NL_lo):
        self.base_lo, self.bonus = ln_NL_lo, None

    @classmethod
    def refined(cls, T, D):
        w = cls((ivq(T)).a)
        w.bonus = {}
        fac = factor_small(D)
        # gate primes are > 18 and must not divide D (N_L is prime to D)
        assert all(p <= 18 for p in fac), "D must have only primes <= 18"
        for k in range(2, 64):
            tot = iv.mpf(0)
            for p, e in fac.items():
                beta = max((k - 1) * (e // k), e - e // k - 1)
                tot += beta * iv.log(p)
            w.bonus[k] = tot.b
        return w

    def delta(self, B, n):
        base = (iv.mpf(B) - iv.mpf(self.base_lo)).b
        if self.bonus is None:
            return base
        return {k: (iv.mpf(base) + iv.mpf(self.bonus[k])).b for k in range(2, n + 1)}


def _waste(x):
    return x if isinstance(x, Waste) else Waste(x)


def level_valid(n, j, R, Delta_hi, ln_K_lo, lower):
    for k1 in range(1, n - j + 1):
        if covered_fast(n, j, k1, R):
            continue
        if not excluded(n, j, k1, R, Delta_hi, ln_K_lo, lower):
            return False
    return True


def run_step(n, prior, lower, ln_NL_lo, max_stages=60, log=None):
    """Staged closure.  Hypotheses on a counterexample v: ln prod v < prior,
    ln prod v >= lower, and prod v is divisible by a squarefree product N_L
    of primes with ln N_L >= ln_NL_lo.  Returns (bound, stages): the proved
    upper bound for ln prod v (an mpf) and the list of radius vectors.
    The step succeeds when bound <= lower."""
    d = n - 1
    Rs = {j: R_A(n, j) for j in range(1, d)}
    F = repair(thresholds_from_R(n, Rs))
    K = block_min_dp(F)
    Bcur = min(iv.mpf(ivq(prior).b).b, ln_bound_hi(n, K))
    stages = []
    for st in range(max_stages):
        Delta_hi = _waste(ln_NL_lo).delta(Bcur, n)
        ln_K_lo = ln_lo(K)
        new = {}
        for j in range(1, d):
            lo = int(Rs[j] * GRID)            # floor; lo/GRID <= Rs[j] is valid
            hi = GRID // 2                    # R = 1/2 is never valid
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if level_valid(n, j, Fr(mid, GRID), Delta_hi, ln_K_lo, lower):
                    lo = mid
                else:
                    hi = mid
            new[j] = max(Rs[j], Fr(lo, GRID))
        F = repair(thresholds_from_R(n, new))
        K = block_min_dp(F)
        Bnew = min(Bcur, ln_bound_hi(n, K))
        stages.append(dict(new))
        if log:
            log(st, Bnew, new)
        same = all(new[j] == Rs[j] for j in new)
        Rs, Bcur = new, Bnew
        if same:
            break
    return Bcur, stages


def check_stage_list(n, prior, lower, ln_NL_lo, stages):
    """Independent re-check of a list of radius vectors (as produced by
    run_step, or supplied from a file): each stage is justified from the
    previous one only.  Returns the proved bound for ln prod v."""
    d = n - 1
    Rs = {j: R_A(n, j) for j in range(1, d)}
    K = block_min_dp(repair(thresholds_from_R(n, Rs)))
    Bcur = min(iv.mpf(ivq(prior).b).b, ln_bound_hi(n, K))
    for new in stages:
        Delta_hi = _waste(ln_NL_lo).delta(Bcur, n)
        ln_K_lo = ln_lo(K)
        for j in range(1, d):
            R = Fr(new[j])
            assert R >= Rs[j], "radii must not decrease"
            if R > Rs[j]:
                assert level_valid(n, j, R, Delta_hi, ln_K_lo, lower), (j, R)
        Rs = {j: Fr(new[j]) for j in range(1, d)}
        K = block_min_dp(repair(thresholds_from_R(n, Rs)))
        Bcur = min(Bcur, ln_bound_hi(n, K))
    return Bcur


def verify_chain(n, prior, chain, T, ln_D_hi, log=None, D=None):
    """chain = [lower_1 > lower_2 > ... > lower_m = T].  For a counterexample
    with D N_L | prod v and ln(D N_L) >= T (so ln N_L >= T - ln D), step i
    proves ln prod v < lower_i from ln prod v < lower_{i-1} (lower_0 = prior).
    Returns True iff every step succeeds; then no such counterexample exists."""
    assert chain[-1] == T and all(chain[i] > chain[i + 1] for i in range(len(chain) - 1))
    ln_NL_lo = (ivq(T) - iv.mpf(ln_D_hi)).a
    if D is not None:                        # refined waste inequality (Lemma F)
        ln_NL_lo = Waste.refined(T, D)
    cur = Fr(prior)
    for lower in chain:
        bound, stages = run_step(n, cur, lower, ln_NL_lo)
        again = check_stage_list(n, cur, lower, ln_NL_lo, stages)
        ok = lt(bound, ivq(lower)) and again == bound
        if log:
            log(cur, lower, bound, len(stages), ok)
        if not ok:
            return False
        cur = Fr(lower)
    return True


# ------------------------------------------------------------------ constants
N = 17
LCM18 = lcm_upto(18)                         # 12252240
# Proved prior for ln prod v at n = 17: gate target 634.881845 plus ln lcm(2..18)
# (problems/lonely-runner.md, bound-rank5-deep.md), rounded up.
PRIOR_RELRANK = Fr(634881846, 10 ** 6) + Fr(16321220, 10 ** 6)
# Plain flag bound (bound.md section 3), rounded up.
PRIOR_FLAG = Fr(686602945, 10 ** 6)
# Descending chains found by search.py (which uses the rigorous step) and
# re-verified by main() and by the tests.  Each entry: divisor D, prior,
# T = required ln(D N_L), chain of lower values ending at T.
def _fr(xs):
    return [Fr(x) for x in xs.split()]


CHAINS = {
    # D = lcm(2..18), prior = our relation-rank bound 651.2030
    "main": (LCM18, PRIOR_RELRANK, Fr(2321, 4),
             _fr("644 2553/4 2525/4 1247/2 2463/4 2445/4 1209/2 596 2343/4 2321/4")),
    # D = lcm(2..18), prior = plain flag bound 686.6029 (no relation-rank input)
    "flag": (LCM18, PRIOR_FLAG, Fr(581),
             _fr("646 640 2529/4 2495/4 1227/2 2427/4 598 2349/4 581")),
    # D = 4 lcm(2..18) (forced 2^6, forced-divisor17.md), relation-rank prior
    "4lcm": (4 * LCM18, PRIOR_RELRANK, Fr(582),
             _fr("2565/4 634 2505/4 2469/4 613 1213/2 2393/4 588 582")),
}


# Chains for the refined waste inequality (Lemma F).  D7 = 2^7 3^2 5 7 11 13 17
# (2^7: forced-divisor17.md, Theorem 3); D74 = 2^7 3^4 5 7 11 13 17 is
# conditional on 3^4 | prod v.  All end at T = 571.41, just above the floor
# 571.4045 of the code with Psi bounded on PSI_CELLS = 20000 cells.
D7 = 8 * LCM18
D74 = 72 * LCM18
T_FLOOR = Fr(57141, 100)
REFINED = {
    "lcm+": (LCM18, PRIOR_RELRANK, T_FLOOR,
             _fr("15929/25 15629/25 61041/100 29883/50 58091/100 57141/100")),
    "d7+": (D7, PRIOR_RELRANK, T_FLOOR,
            _fr("63891/100 62941/100 61791/100 15229/25 59841/100 14604/25 57141/100")),
    "d7+flag": (D7, PRIOR_FLAG, T_FLOOR,
                _fr("64441/100 15879/25 15629/25 61241/100 15054/25 29483/50 57141/100")),
    "d74+": (D74, PRIOR_RELRANK, T_FLOOR,
             _fr("16029/25 15854/25 62641/100 61691/100 60941/100 60091/100 29483/50 14329/25 57141/100")),
}


def _entry(name):
    return REFINED[name] if name in REFINED else CHAINS[name]


def verify_named(name, log=None):
    D, prior, T, chain = _entry(name)
    return verify_chain(N, prior, chain, T, ln_hi(D), log, D=D if name in REFINED else None)


def gate_target_hi(name):
    """Upper bound for T - ln D of a named chain."""
    D, prior, T, chain = _entry(name)
    return (ivq(T) - iv.log(D)).b


def main():
    def log(cur, lower, bound, nst, ok):
        print(f"  prior {float(cur):.4f} -> lower {float(lower):.4f}: "
              f"bound {float(bound):.6f} after {nst} stages  {'ok' if ok else 'FAILS'}")

    for name in list(CHAINS) + list(REFINED):
        D, prior, T, chain = _entry(name)
        print(f"chain '{name}': n = {N}, D = {D}, prior {float(prior):.6f}, T = {float(T)}")
        ok = verify_named(name, log)
        print(f"  closes: {ok};  gate target T - ln D < {float(gate_target_hi(name)):.6f}")


if __name__ == "__main__":
    main()
