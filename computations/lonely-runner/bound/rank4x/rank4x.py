"""Rank-4 deep-point factor for LRC(17) (n = 17, 18 runners), exact arithmetic.

notes/lonely-runner/bound-rank4-exclusion.md has the statements and proofs.

Input: the admitted rank-4 sections of the census (bound/rank4/sect.c, all 49
greedy profiles; bound-rank4.md section 4).  Every admitted section has
support a = 6.  For each admitted record this script

  1. rebuilds the 4 x 6 relation matrix H_c and an integral basis K (6 x 2)
     of the saturated kernel lattice ker(H_c) cap Z^6, and checks
     det(K^T K) = g;
  2. picks a rational centre theta' in R^2 (a point of the connected torus of
     the relation space on the core; the 11 free coordinates get phase 1/2)
     and sets h_i = ||K_i theta'|| - 1/18, eta = 1/2 - 1/18 = 4/9;
  3. certifies, uniformly over every shape of the counterexample (direction
     of the core parameter p, core scale t, the 11 free speeds), a lower
     bound rho2 for the squared pair radius rho^2 of the projected box
     (Lemma P of the note; Allikvere's Lemma rank4-pair-facets), using only
     q(u) <= 2:
        core-core  (h_i c_j + h_j c_i)^2 g / (2 d_ij^2 sum_k c_k^2), c = |K p|
        mixed      min(eta^2, eta^2/2 + h_i eta/2,
                       min_{0<=u<=1} (h_i + eta u)^2 / (2 pi_i + 2 u^2)),
                   pi_i = K_i (K^T K)^{-1} K_i^T
        free-free  eta^2
     by exact branch-and-bound in rationals;
  4. turns sum_{i<=12} t_i > 4 rho2 into the product factor gamma by the
     pooled certificate (audit_relations.pooled, with F_j = B_j for j <= 11
     and F_12 = max(B_12, 4 rho2));
  5. returns J_4(record) = (2 r_17)^2 gamma / (C_4 tau_4 g) with the
     constrained Schur constant C_4 = 2243/1000 (constrained-shape.md).

The assembly replaces the rank-4 factor in the target of bound-rank5.md
(rank 5: census g_max(a) for a <= 9, coarse for a >= 10; constrained C_4,
C_5, C_6).
"""
import os
import sys
from fractions import Fraction as Fr
from math import gcd, prod

HERE = os.path.dirname(os.path.abspath(__file__))
BOUND = os.path.dirname(HERE)
for p in (BOUND, os.path.join(BOUND, "rank4"), os.path.join(BOUND, "rank5"), os.path.join(BOUND, "constrained")):
    sys.path.insert(0, p)
from relrank_n import J_cases, G, tau  # noqa: E402
from flag_n import R_N, B, ln, lcm_upto, flag_constants  # noqa: E402
from audit_relations import pooled  # noqa: E402
from classes import parse  # noqa: E402

N = 17
THETA = Fr(1, N + 1)
ETA = Fr(1, 2) - THETA
C_CONSTRAINED = {4: Fr(2243, 1000), 5: Fr(2855, 1000), 6: Fr(3652, 1000)}   # constrained-shape.md section 4
GMAX5_CENSUS = {6: 905, 7: 963, 8: 960, 9: 1021}                           # bound-rank5.md section 4 (a <= 9)


# ------------------------------------------------------------------ exact lattice helpers
def kernel_basis(Hc):
    """Integral basis of ker(Hc) cap Z^k by unimodular column operations
    (Hc an integer matrix of full row rank); returned as a list of k rows of
    length k - rank, i.e. the matrix K with Hc K = 0."""
    rows, k = len(Hc), len(Hc[0])
    M = [list(r) for r in Hc]
    U = [[int(i == j) for j in range(k)] for i in range(k)]

    def colop(a, b, f):           # col_a -= f * col_b
        for r in M:
            r[a] -= f * r[b]
        for r in U:
            r[a] -= f * r[b]

    def swap(a, b):
        for r in M:
            r[a], r[b] = r[b], r[a]
        for r in U:
            r[a], r[b] = r[b], r[a]

    piv = 0
    for i in range(rows):
        while True:
            nz = [j for j in range(piv, k) if M[i][j]]
            if not nz:
                break
            j0 = min(nz, key=lambda j: abs(M[i][j]))
            swap(piv, j0)
            done = True
            for j in range(piv + 1, k):
                if M[i][j]:
                    colop(j, piv, M[i][j] // M[i][piv])
                    if M[i][j]:
                        done = False
            if done:
                piv += 1
                break
    assert piv == rows, "H_c must have full row rank"
    K = [[U[r][c] for c in range(piv, k)] for r in range(k)]
    for r in Hc:                  # H_c K = 0
        assert all(sum(r[t] * K[t][c] for t in range(k)) == 0 for c in range(k - piv))
    return K


def gram(K):
    d = len(K[0])
    return [[sum(row[a] * row[b] for row in K) for b in range(d)] for a in range(d)]


def det2(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


def lagrange_reduce(K):
    """Gauss-Lagrange reduction of the two columns (same lattice)."""
    x = [r[0] for r in K]
    y = [r[1] for r in K]
    dot = lambda a, b: sum(s * t for s, t in zip(a, b))
    while True:
        if dot(x, x) > dot(y, y):
            x, y = y, x
        mu = Fr(dot(x, y), dot(x, x))
        m = round(mu)
        if m == 0:
            break
        y = [b - m * a for a, b in zip(x, y)]
    return [[a, b] for a, b in zip(x, y)]


def core_matrix(types, m):
    cols = [types[k] for k, c in enumerate(m) for _ in range(c)]
    return [[col[i] for col in cols] for i in range(len(cols[0]))]


def dist(x):
    x = Fr(x) - (Fr(x).numerator // Fr(x).denominator)
    return min(x, 1 - x)


# ------------------------------------------------------------------ certified radius bounds
def charts(K):
    """All directions p of R^2 up to sign: p = (1, s) and p = (s, 1), s in
    [-1, 1], split at the zeros of the forms K_k p (so every |K_k p| is
    affine on each piece)."""
    out = []
    for chart in (0, 1):
        brk = {Fr(-1), Fr(1)}
        for a, b in K:
            # form value: chart 0: a + b s ; chart 1: a s + b
            al, be = (a, b) if chart == 0 else (b, a)
            if be != 0:
                z = Fr(-al, be)
                if -1 < z < 1:
                    brk.add(z)
        pts = sorted(brk)
        out += [(chart, pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    return out


def forms_at(K, chart, s):
    return [(a + b * s) if chart == 0 else (a * s + b) for a, b in K]


def cc_ratio_lb(K, h, g, chart, s0, s1, pairs):
    """Lower bound, on the piece [s0, s1] (no sign change inside), of
    min over pairs (h_i c_j + h_j c_i)^2 g / (2 d_ij^2 sum c^2)."""
    v0, v1 = forms_at(K, chart, s0), forms_at(K, chart, s1)
    S2 = max(sum(x * x for x in v0), sum(x * x for x in v1))   # convex quadratic: max at an end
    best = None
    for i, j, d in pairs:
        num = min(h[i] * abs(v0[j]) + h[j] * abs(v0[i]), h[i] * abs(v1[j]) + h[j] * abs(v1[i]))  # affine: min at an end
        val = num * num * g / (2 * d * d * S2)
        best = val if best is None or val < best else best
    return best


def certify_cc(K, h, g, target, max_depth=60):
    """True iff the core-core pair bound >= target is certified on every
    direction; also returns the number of terminal intervals."""
    pairs = []
    for i in range(len(K)):
        for j in range(i + 1, len(K)):
            d = abs(K[i][0] * K[j][1] - K[i][1] * K[j][0])
            if d:
                pairs.append((i, j, d))
    leaves = 0
    stack = [(c, a, b, 0) for c, a, b in charts(K)]
    while stack:
        chart, s0, s1, dep = stack.pop()
        if cc_ratio_lb(K, h, g, chart, s0, s1, pairs) >= target:
            leaves += 1
            continue
        if dep >= max_depth:
            return False, leaves
        mid = (s0 + s1) / 2
        stack += [(chart, s0, mid, dep + 1), (chart, mid, s1, dep + 1)]
    return True, leaves


def certify_mixed(hi, pii, target, max_depth=60):
    """min over u in [0,1] of (h + eta u)^2 / (2 pi + 2 u^2) >= target,
    together with eta^2 >= target and eta^2/2 + h eta/2 >= target."""
    if ETA ** 2 < target or ETA ** 2 / 2 + hi * ETA / 2 < target:
        return False, 0
    stack, leaves = [(Fr(0), Fr(1), 0)], 0
    while stack:
        u0, u1, dep = stack.pop()
        if (hi + ETA * u0) ** 2 / (2 * pii + 2 * u1 * u1) >= target:
            leaves += 1
            continue
        if dep >= max_depth:
            return False, leaves
        m = (u0 + u1) / 2
        stack += [(u0, m, dep + 1), (m, u1, dep + 1)]
    return True, leaves


def float_rho2(K, h, g, npts=20000, qfac=2):
    """Float estimate of the uniform bound (to choose targets).  qfac = 2 is
    the bound q(u) <= 2; qfac = 1 is a deliberately broken variant used only
    as a negative control."""
    import math
    best = float(ETA) ** 2
    Kf = [(float(a), float(b)) for a, b in K]
    hf = [float(x) for x in h]
    for t in range(npts + 1):
        phi = math.pi * t / npts
        p = (math.cos(phi), math.sin(phi))
        c = [abs(a * p[0] + b * p[1]) for a, b in Kf]
        S2 = sum(x * x for x in c)
        for i in range(6):
            for j in range(i + 1, 6):
                d = abs(K[i][0] * K[j][1] - K[i][1] * K[j][0])
                if d:
                    best = min(best, (hf[i] * c[j] + hf[j] * c[i]) ** 2 * g / (qfac * d * d * S2))
    GI = gram(K)
    dg = det2(GI)
    for i, (a, b) in enumerate(K):
        pii = (GI[1][1] * a * a - 2 * GI[0][1] * a * b + GI[0][0] * b * b) / dg
        for t in range(2001):
            u = t / 2000
            best = min(best, (hf[i] + float(ETA) * u) ** 2 / (qfac * pii + 2 * u * u))
        best = min(best, float(ETA) ** 2 / 2 + hf[i] * float(ETA) / 2)
    return best


def best_centre(K, g, qmax=24):
    """Rational centre theta' = (a/q, b/q) with all h_i > 0 maximising the
    float estimate of the uniform radius bound (search only; certification
    is separate)."""
    best = None
    seen = set()
    for q in range(2, qmax + 1):
        for a in range(q):
            for b in range(q):
                th = (Fr(a, q), Fr(b, q))
                if th in seen:
                    continue
                seen.add(th)
                h = [dist(x * th[0] + y * th[1]) - THETA for x, y in K]
                if min(h) <= 0:
                    continue
                if best is not None and min(h) < best[2] * Fr(1, 2):
                    continue
                r = float_rho2(K, h, g, npts=360)
                if best is None or r > best[0] + 1e-12:
                    best = (r, th, min(h))
    return best[1]


def gamma_from_rho2(rho2, n=N, r=4):
    m = n - 1 - r
    F = [B(n, j) for j in range(1, m)] + [max(B(n, m), 4 * rho2)]
    d = pooled(F)
    return prod(d) / prod(B(n, j) - B(n, j - 1) for j in range(1, m + 1)), F


def round_down(x, den=10 ** 6):
    return Fr(int(x * den), den)


def analyse_record(types, rec, centre=None, slack=Fr(999, 1000), C4=C_CONSTRAINED[4]):
    Hc = core_matrix(types, rec["m"])
    assert len(Hc[0]) == rec["a"] == 6
    K = lagrange_reduce(kernel_basis(Hc))
    g = det2(gram(K))
    assert g == rec["g"], (g, rec["g"])
    for i in range(6):                                 # no zero row, no two rows equal up to sign
        assert any(K[i])
        for j in range(i + 1, 6):
            assert K[i] != K[j] and K[i] != [-x for x in K[j]]
    th = centre or best_centre(K, g)
    h = [dist(x * th[0] + y * th[1]) - THETA for x, y in K]
    assert min(h) > 0
    target = round_down(Fr(float_rho2(K, h, g)) * slack)
    ok_cc, leaves_cc = certify_cc(K, h, g, target)
    GI = gram(K)
    pis = [Fr(GI[1][1] * a * a - 2 * GI[0][1] * a * b + GI[0][0] * b * b, g) for a, b in K]
    ok_mx, leaves_mx = True, 0
    for hi, pii in zip(h, pis):
        ok, lv = certify_mixed(hi, pii, target)
        ok_mx &= ok
        leaves_mx += lv
    assert ETA ** 2 >= target
    certified = ok_cc and ok_mx
    rho2 = target if certified else Fr(0)
    gam, F = gamma_from_rho2(rho2)
    J = (2 * R_N[N]) ** 2 * gam / (C4 * g * tau(N, 4))
    return {"K": K, "g": g, "centre": th, "h": h, "pi": pis, "rho2": rho2, "certified": certified,
            "leaves": (leaves_cc, leaves_mx), "gamma": gam, "J4": J, "F12": F[-1]}


def analyse_census(outdir, profiles=((3, 3, 3, 3), (3, 3, 5, 5)), **kw):
    out = []
    for prof in profiles:
        path = os.path.join(outdir, f"n{N}_r4_{'_'.join(map(str, prof))}.txt")
        types, recs, p = parse(path)
        assert p == prof
        for rec in recs:
            out.append((prof, rec, analyse_record(types, rec, **kw)))
    return out


# ------------------------------------------------------------------ assembly
def assemble(J4_new, n=N, gmax5=GMAX5_CENSUS, amax5=9, C=C_CONSTRAINED):
    """Target with the rank-4 factor J4_new (None: the old classified value
    with g_max(6) = 133, gamma = 1), rank 5 as in bound-rank5.md (census for
    a <= 9, coarse above), constrained C_4, C_5, C_6, ranks 1-3 excluded."""
    from rank5_bound import J5_by_support
    D, cases = J_cases(n)
    rn = R_N[n]
    scale = {r: (cases[r]["C_r"] / C[r] if r in C else Fr(1)) for r in cases}
    if J4_new is None:
        J4_new = (2 * rn) ** 2 / (C[4] * Fr(133) / G(n, 4, 6) * tau(n, 4))
    by_a = J5_by_support(n, gmax5, amax5, C[5])
    J5c = min(v[2] for v in by_a.values() if v[0] != "excluded")
    best_sel, rows = Fr(0), {}
    for rr in sorted(cases):
        cs = cases[rr]
        best_sel = max(best_sel, cs["J_select"] * scale[rr])
        if cs["J_greedy"] is None or rr in (1, 2, 3):
            rows[rr] = "excluded"
        elif rr == 4:
            rows[rr] = max(Fr(1), J4_new, best_sel)
        elif rr == 5:
            rows[rr] = max(Fr(1), J5c, best_sel)
        else:
            rows[rr] = max(Fr(1), cs["J_greedy"] * scale[rr], best_sel)
    rows[n - 1] = max(Fr(1), best_sel)
    live = {k: v for k, v in rows.items() if v != "excluded"}
    arg = min(live, key=lambda k: live[k])
    K, _, _ = flag_constants(n)
    plain = n * (-ln(K) / 2 + ln(rn) - ln(n)) - ln(lcm_upto(n + 1))
    gain = n * ln(live[arg]) / 2
    return {"J(r)": rows, "J_min": live[arg], "argmin": arg, "plain": plain, "gain": gain,
            "target": plain - gain, "J5_by_support": by_a}


if __name__ == "__main__":
    outdir = sys.argv[1]
    res = analyse_census(outdir)
    seen = {}
    for prof, rec, r in res:
        key = (rec["g"], tuple(map(tuple, r["K"])))
        seen.setdefault(key, []).append(r)
    Jmin = None
    for (g, K), rs in sorted(seen.items()):
        r = rs[0]
        print(f"g={g} K={K} records={len(rs)} centre={tuple(str(x) for x in r['centre'])} "
              f"h_min={min(r['h'])} rho2>={r['rho2']} ({float(r['rho2']):.5f}) certified={r['certified']} "
              f"leaves={r['leaves']} gamma={float(r['gamma']):.4f} J4={float(r['J4']):.3f}")
    Jmin = min(r["J4"] for _, _, r in res)
    assert all(r["certified"] for _, _, r in res)
    print("records", len(res), " min J4 over admitted rank-4 sections:", float(Jmin))
    old = assemble(None)
    new = assemble(Jmin)
    print("regression (gamma = 1): target", old["target"], "J_min", float(old["J_min"]), "rank", old["argmin"])
    for k in sorted(new["J(r)"])[:7]:
        v = new["J(r)"][k]
        print("  J(%d) =" % k, v if v == "excluded" else float(v))
    print("new target", new["target"], "J_min", float(new["J_min"]), "rank", new["argmin"])
