"""Floating-point cross-checks of the lemmas behind multistep.py.

These are sanity tests of the *statements* on explicit integer speed vectors;
they prove nothing.  They are designed so that a wrong constant in Theorem G,
in the trace bound, in Lemma D or in Lemma S shows up as a violation.

Conventions: v positive integers, u = v / max v, q = 1 + 2u - u^2, the star
inner product <x, y>_* = sum x_k y_k / q_k, pi = star-projection off v, and
||P x||_E = ||pi(x)||_* (notes/lonely-runner/silver-bound-reconstruction.md,
section 2).
"""
import itertools
import math
from fractions import Fraction as Fr

import numpy as np


def loneliness(v):
    """max_t min_k ||t v_k||, exactly (the maximum is attained where two of
    the distances agree or one equals 1/2)."""
    cand = set()
    for i in range(len(v)):
        for p in range(0, 2 * v[i] + 1):
            cand.add(Fr(p, 2 * v[i]))
        for j in range(i + 1, len(v)):
            for s in (v[i] + v[j], abs(v[i] - v[j])):
                for p in range(s + 1):
                    cand.add(Fr(p, s))
    best = Fr(0)
    for t in cand:
        best = max(best, min(min((t * x) % 1, 1 - (t * x) % 1) for x in v))
    return best


def _egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, s, t = _egcd(b, a % b)
    return g, t, s - (a // b) * t


def unimodular_with_first_row(v):
    """Integer matrix of determinant +-1 whose first row is the primitive v."""
    n = len(v)
    W = [[int(i == j) for j in range(n)] for i in range(n)]
    a = list(v)
    for i in range(n - 1, 0, -1):
        x, y = a[i - 1], a[i]
        g, s, t = _egcd(x, y)
        for r in range(n):
            c1, c2 = W[r][i - 1], W[r][i]
            W[r][i - 1], W[r][i] = s * c1 + t * c2, (-y // g) * c1 + (x // g) * c2
        a[i - 1], a[i] = g, 0
    Z = np.rint(np.linalg.inv(np.array(W, dtype=float))).astype(int)
    assert abs(abs(np.linalg.det(Z)) - 1) < 1e-6 and list(Z[0]) == list(v)
    return Z


def lll(rows, G, delta=0.99):
    """LLL reduction of integer rows for the (semi-definite) form G."""
    rows = [np.array(r, dtype=object) for r in rows]
    m = len(rows)

    def gs():
        bs, mu, nr = [], np.zeros((m, m)), []
        for i in range(m):
            b0 = np.array(rows[i], dtype=float)
            b = b0.copy()
            for k in range(i):
                mu[i, k] = (b0 @ G @ bs[k]) / nr[k]
                b = b - mu[i, k] * bs[k]
            bs.append(b)
            nr.append(float(b @ G @ b))
        return mu, nr

    k = 1
    while k < m:
        mu, nr = gs()
        for j in range(k - 1, -1, -1):
            r = round(mu[k, j])
            if r:
                rows[k] = rows[k] - int(r) * rows[j]
                mu, nr = gs()
        if nr[k] >= (delta - mu[k, k - 1] ** 2) * nr[k - 1]:
            k += 1
        else:
            rows[k], rows[k - 1] = rows[k - 1], rows[k]
            k = max(k - 1, 1)
    return [np.array(r, dtype=int) for r in rows]


def geometry(v):
    v = list(v)
    vv = np.array(v, dtype=float)
    u = vv / max(v)
    q = 1 + 2 * u - u * u
    Qi = np.diag(1 / q)
    W = vv @ Qi @ vv
    Mq = Qi - np.outer(Qi @ vv, Qi @ vv) / W          # the E form on R^n / R v
    return vv, q, Qi, W, Mq


def flag(v):
    """A reduced basis z_1..z_{n-1} of Z^n / Z v (lifts) for the E form."""
    vv, q, Qi, W, Mq = geometry(v)
    Z = unimodular_with_first_row(v)
    return lll([Z[i] for i in range(1, len(v))], Mq)


def level_data(v, zs, j):
    """T_j, the leverage weights c_k of L_j = pi(V_j), and the matrix of V_j."""
    vv, q, Qi, W, Mq = geometry(v)
    bs, T = [], 0.0
    for i in range(j):
        z = zs[i].astype(float)
        b = z.copy()
        for bb in bs:
            b = b - (z @ Mq @ bb) / (bb @ Mq @ bb) * bb
        bs.append(b)
        T += b @ Mq @ b
    L = np.array([z.astype(float) - (z.astype(float) @ Qi @ vv) / W * vv for z in zs[:j]])
    Qm, _ = np.linalg.qr((L @ np.diag(1 / np.sqrt(q))).T)
    c = q * np.sum(Qm ** 2, axis=1)
    V = np.array([vv] + [z.astype(float) for z in zs[:j]])
    return T, c, V


def all_ranks(V):
    n = V.shape[1]
    return {F: np.linalg.matrix_rank(V[:, list(F)], tol=1e-7)
            for r in range(1, n + 1) for F in itertools.combinations(range(n), r)}


def max_radius(gp, c, ranks, coeff=2.0):
    """sup R with ell_k = 2 g' + coeff R sqrt(c_k) in the independence polytope."""
    def feas(R):
        ell = 2 * gp + coeff * R * np.sqrt(np.maximum(c, 0))
        return all(ell[list(F)].sum() <= rk + 1e-12 for F, rk in ranks.items())
    if not feas(0.0):
        return None
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if feas(mid) else (lo, mid)
    return lo


def theorem_G_ratios(v, coeff=2.0):
    """For g' just above the loneliness of v, Theorem G with the torus-margin
    lemma predicts T_j > 4 R^2 for every R with margins in the polytope.
    Returns the list of T_j / (4 R_max^2) over the levels j."""
    zs = flag(v)
    gp = float(loneliness(v)) + 1e-9
    out = []
    for j in range(1, len(v) - 1):
        T, c, V = level_data(v, zs, j)
        R = max_radius(gp, c, all_ranks(V), coeff)
        if R:
            out.append(T / (4 * R * R))
    return out


def rounding_core_gap(v, j, rng):
    """max over random y in L_j of |y_k| / (||y||_* sqrt(c_k)); must be <= 1.
    Also returns max over subsets F of sum_F c_k/q_k - rank(V_j|F) (<= 0)."""
    vv, q, Qi, W, Mq = geometry(v)
    zs = flag(v)
    T, c, V = level_data(v, zs, j)
    L = np.array([z.astype(float) - (z.astype(float) @ Qi @ vv) / W * vv for z in zs[:j]])
    worst = 0.0
    for _ in range(200):
        y = rng.normal(size=j) @ L
        worst = max(worst, float(np.max(np.abs(y) / (math.sqrt(y @ Qi @ y) * np.sqrt(c) + 1e-300))))
    tr = max(float((c / q)[list(F)].sum() - rk) for F, rk in all_ranks(V).items())
    return worst, tr


def lemma_D_gap(v, C, zs_rows):
    """Lemma D for the lattice M = Z v + sum Z z_i, where every z_i restricted
    to C is an integer multiple of m = v_C / gcd(v_C).  Returns the two ratios
    (det_*(M)^2 / W) / (rho_C / (d^2 2^j))  and  ... / (rho_C / (d^2 Q_j)),
    Q_j = product of the j largest q_i outside C; both must be >= 1."""
    vv, q, Qi, W, Mq = geometry(v)
    d = math.gcd(*[v[c] for c in C])
    rows = np.array([vv] + [np.array(z, dtype=float) for z in zs_rows])
    j = len(zs_rows)
    det2 = np.linalg.det(rows @ Qi @ rows.T)
    WC = sum(v[c] ** 2 / q[c] for c in C)
    Qj = float(np.prod(sorted([q[i] for i in range(len(v)) if i not in C])[-j:]))
    base = (det2 / W) / ((WC / W) / d ** 2)
    return base * 2.0 ** j, base * Qj


def shape_P(u):
    u = np.array(u, dtype=float)
    q = 1 + 2 * u - u * u
    return 2 * np.sum(np.log(u)) - len(u) * (np.sum(np.log(q)) + math.log(np.sum(u * u / q)))


def ln_phi(n, u):
    return 2 * math.log(u) - n * math.log(1 + 2 * u - u * u)


def ln_psibar(n, x0):
    """ln sup{phi_n(u): u^2/q(u) <= x0}, in floating point: phi_n increases
    up to the smaller root u* of (n-1)u^2 - (n-2)u + 1 (n >= 7), and its
    global maximum over (0,1] is max(phi_n(u*), phi_n(1))."""
    lo, hi = 0.0, 1.0
    for _ in range(200):                       # u0 with x(u0) = x0
        mid = (lo + hi) / 2
        if mid * mid / (1 + 2 * mid - mid * mid) <= x0:
            lo = mid
        else:
            hi = mid
    us = np.linspace(1e-9, max(lo, 1e-9), 40001)
    return float(np.max(2 * np.log(us) - n * np.log(1 + 2 * us - us * us)))


def lemma_S_gap(u, C):
    """ln P(u) minus the Lemma S bound for the class C (must be <= 0).
    Returns None when the hypothesis rho < 1/(a+1) fails."""
    u = np.array(u, dtype=float)
    n, k = len(u), len(C)
    a = n - k
    q = 1 + 2 * u - u * u
    x = u * u / q
    rho = x[list(C)].sum() / x.sum()
    if rho >= 1.0 / (a + 1):
        return None
    return shape_P(u) - (k * ln_psibar(n, rho / (2 * k)) + (a - 1) * ln_psibar(n, 0.5))


def lemma_S_joint_gap(u, C, j):
    """ln P(u) minus the Lemma S' bound, with rho0 = rho_C / Q_j the smallest
    value allowed by Lemma D (must be <= 0).  None if rho0 2^j >= 1/(a+1)."""
    u = np.array(u, dtype=float)
    n, k = len(u), len(C)
    a = n - k
    q = 1 + 2 * u - u * u
    x = u * u / q
    rho = x[list(C)].sum() / x.sum()
    Qj = float(np.prod(sorted([q[i] for i in range(n) if i not in C])[-j:]))
    rho0 = rho / Qj
    if rho0 * 2.0 ** j >= 1.0 / (a + 1):
        return None
    bound = (k * ln_psibar(n, rho0 / (2 * k)) + k * math.log(2)
             + (j - 1) * ln_psibar(n - k, 0.5) + (a - j) * ln_psibar(n, 0.5))
    return shape_P(u) - bound


def torus_point_exists(V2, ell, grid=240):
    """Brute force for a 2-dimensional rational V (rows a, b integer, spanning
    V cap Z^n): is there theta in V + Z^n with ||theta_k|| >= ell_k / 2 - tol?
    Scans alpha a + beta b over a grid of the unit square."""
    a, b = (np.array(r, dtype=float) for r in V2)
    al = (np.arange(grid) + 0.5) / grid
    A, Bm = np.meshgrid(al, al)
    ok = np.ones_like(A, dtype=bool)
    for k in range(len(a)):
        th = (A * a[k] + Bm * b[k]) % 1.0
        ok &= np.minimum(th, 1 - th) >= ell[k] / 2 - 1.5 * (abs(a[k]) + abs(b[k])) / grid
    return bool(ok.any())
