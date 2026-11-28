"""Float sanity checks of the geometric lemmas behind rank4x.py (heuristic
checks only; the proofs are in the note).  Used by test_rank4x.py.

  exact_rho2(K, h, u_core_signs, u_core, z)  the exact pair radius of (R1)
        with the true metric C = K_*(K_*^T Q^{-1} K_*)^{-1} K_*^T;
  box_membership(...)  checks rho (E cap U) in P prod[-h_i, h_i] by sampling
        points of the boundary and testing the one-dimensional interval
        intersection directly (Helly in R^1).
"""
import numpy as np

N = 17
THETA = 1.0 / (N + 1)
ETA = 0.5 - THETA


def q(x):
    return 1 + 2 * x - x * x


def full_shape(K, p, t, z, rng=None):
    """Normalised speeds: core u = t |K p| / max|K p|, free z; returns
    (u, signs, Kc) where Kc = diag(signs) K is the kernel of the signed
    relation matrix, so that u_core = Kc p'."""
    K = np.asarray(K, float)
    val = K @ p
    sg = np.sign(val)
    sc = t / np.max(np.abs(val))
    u = np.concatenate([np.abs(val) * sc, z])
    Kc = (sg[:, None] * K)
    return u, Kc


def metric_C(Kc, u, nfree):
    """C = K_*(K_*^T Q^{-1} K_*)^{-1} K_*^T, K_* = diag(Kc, I)."""
    a = Kc.shape[0]
    Ks = np.zeros((a + nfree, 2 + nfree))
    Ks[:a, :2] = Kc
    Ks[a:, 2:] = np.eye(nfree)
    Qi = np.diag(1 / q(u))
    M = Ks.T @ Qi @ Ks
    return Ks @ np.linalg.solve(M, Ks.T), Ks, M


def exact_rho2(Kc, h_full, u, nfree):
    C, _, _ = metric_C(Kc, u, nfree)
    n = len(u)
    best = np.inf
    for i in range(n):
        for j in range(i + 1, n):
            nij = np.zeros(n)
            nij[i], nij[j] = u[j], -u[i]
            den = nij @ C @ nij
            if den > 1e-14:
                best = min(best, (h_full[i] * u[j] + h_full[j] * u[i]) ** 2 / den)
    return best


def in_projected_box(x, u, h_full, tol=1e-9):
    lo = np.max((-h_full - x) / u)
    hi = np.min((h_full - x) / u)
    return lo <= hi + tol


def sample_boundary(Kc, u, nfree, rho, rng, count=2000):
    """Points x = P y with y in ker A, y^T Q^{-1} y = rho^2 (the relative
    boundary of rho (E cap U)), plus the maximisers of each pair functional."""
    C, Ks, M = metric_C(Kc, u, nfree)
    L = np.linalg.cholesky(np.linalg.inv(M))
    vhat = u / np.linalg.norm(u)
    pts = []
    for _ in range(count):
        w = rng.standard_normal(M.shape[0])
        w /= np.linalg.norm(w)
        y = Ks @ (L @ w) * rho
        pts.append(y - (y @ vhat) * vhat)
    return pts


def pair_maximisers(Kc, u, nfree, rho):
    C, Ks, M = metric_C(Kc, u, nfree)
    n = len(u)
    vhat = u / np.linalg.norm(u)
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            nij = np.zeros(n)
            nij[i], nij[j] = u[j], -u[i]
            Cn = C @ nij
            s = np.sqrt(nij @ Cn)
            if s > 1e-12:
                y = rho * Cn / s          # maximiser of nij . y on {y in ker A: y^T Q^{-1} y <= rho^2}
                out.append(y - (y @ vhat) * vhat)
    return out
