"""Gate target for LRC(17) with the window bounds of window.py / windowc.c (exact).

Per rank r and support a the factor is J(r, a) = (2 r_17)^2 G(17, r, a) /
(C_r tau_r g(r, a)), as in bound/relrank_n.py, with g(r, a) the best proved
bound on the saturated Gram determinant at support a:

  rank 4   the deep-point factor of rank4x (bound-rank4-exclusion.md):
           J(4) = (2 r_17)^2 gamma / (C_4 tau_4 133), gamma from rho^2 >= 1989/62500
           (minimum over the 34 admitted records; machine-checked there);
  rank 5   a <= 9: census g_max (bound-rank5.md section 4);
           windowed supports: g(5, a) = max of prod s over the profiles with
           s_5 <= a and prod s <= g*, and of any g admitted by the window
           (the window lists every greedy basis with det(H H^T) > g*);
           other supports: coarse min(max prod s, full_row_index);
  rank 6   windowed supports as for rank 5, others coarse;
  rank >= 7  coarse.
C_4, C_5, C_6 are the constrained constants (constrained-shape.md); ranks
1-3 are excluded (bound.md section 5).
"""
import os
import sys
from fractions import Fraction as Fr
from math import prod

HERE = os.path.dirname(os.path.abspath(__file__))
BOUND = os.path.dirname(HERE)
for p in (BOUND, os.path.join(BOUND, "rank4"), os.path.join(BOUND, "rank4x")):
    sys.path.insert(0, p)
from relrank_n import J_cases, G, tau, delta_bounds, survivors, full_row_index  # noqa: E402
from flag_n import R_N, ln, lcm_upto, flag_constants  # noqa: E402

N = 17
C_CONSTRAINED = {4: Fr(2243, 1000), 5: Fr(2855, 1000), 6: Fr(3652, 1000)}
GMAX5_CENSUS = {6: 905, 7: 963, 8: 960, 9: 1021}
RHO2_RANK4 = Fr(1989, 62500)          # bound-rank4-exclusion.md section 5 (F_133, the minimum)

# (r, a) -> (g*, admitted g values above g* found by the window; must be [] here)
WINDOWS = {(5, 10): (10164, []), (5, 11): (15701, []), (6, 8): (103892, []), (6, 10): (420488, [])}


def J4_deep():
    from rank4x import gamma_from_rho2
    gam, _ = gamma_from_rho2(RHO2_RANK4)
    return (2 * R_N[N]) ** 2 * gam / (C_CONSTRAINED[4] * 133 * tau(N, 4))


def window_profiles(r, a, gstar, n=N):
    """Profiles that a window at (r, a, g*) must cover: surviving, s_r <= a, prod s > g*."""
    return [s for s in survivors(n, r, delta_bounds(n)) if s[-1] <= a and prod(s) > gstar]


def g_bound(r, a, windows=WINDOWS, n=N):
    surv = [s for s in survivors(n, r, delta_bounds(n)) if s[-1] <= a]
    if not surv:
        return None
    if (r, a) in windows:
        gstar, adm = windows[(r, a)]
        below = [prod(s) for s in surv if prod(s) <= gstar]
        g = max(below + list(adm)) if (below or adm) else None
    else:
        g = max(prod(s) for s in surv)
    return None if g is None else min(g, full_row_index(r, a))


def J_by_support(r, windows=WINDOWS, n=N):
    t = tau(n, r)
    C = C_CONSTRAINED[r]
    out = {}
    for a in range(r + 1, n + 1):
        if r == 5 and a in GMAX5_CENSUS:
            g = GMAX5_CENSUS[a]
        else:
            g = g_bound(r, a, windows, n)
        if g is None:
            continue
        out[a] = (g, (2 * R_N[n]) ** 2 * G(n, r, a) / (C * Fr(g) * t))
    return out


def assemble(windows=WINDOWS, n=N, deep4=True):
    D, cases = J_cases(n)
    rn = R_N[n]
    scale = {r: (cases[r]["C_r"] / C_CONSTRAINED[r] if r in C_CONSTRAINED else Fr(1)) for r in cases}
    J4 = J4_deep() if deep4 else (2 * rn) ** 2 / (C_CONSTRAINED[4] * 133 * tau(n, 4))
    by = {r: J_by_support(r, windows, n) for r in (5, 6)}
    best_sel, rows = Fr(0), {}
    for rr in sorted(cases):
        cs = cases[rr]
        best_sel = max(best_sel, cs["J_select"] * scale[rr])
        if cs["J_greedy"] is None or rr in (1, 2, 3):
            rows[rr] = "excluded"
        elif rr == 4:
            rows[rr] = max(Fr(1), J4, best_sel)
        elif rr in by:
            rows[rr] = max(Fr(1), min(j for _, j in by[rr].values()), best_sel)
        else:
            rows[rr] = max(Fr(1), cs["J_greedy"] * scale[rr], best_sel)
    rows[n - 1] = max(Fr(1), best_sel)
    live = {k: v for k, v in rows.items() if v != "excluded"}
    arg = min(live, key=lambda k: live[k])
    K, _, _ = flag_constants(n)
    plain = n * (-ln(K) / 2 + ln(rn) - ln(n)) - ln(lcm_upto(n + 1))
    gain = n * ln(live[arg]) / 2
    return {"J(r)": rows, "J_min": live[arg], "argmin": arg, "by_support": by,
            "plain": plain, "gain": gain, "target": plain - gain}


if __name__ == "__main__":
    for (r, a), (gs, adm) in WINDOWS.items():
        print(f"window r={r} a={a} g*={gs}: profiles {window_profiles(r, a, gs)}")
    res = assemble()
    for r in (5, 6):
        print("rank", r, {a: (g, round(float(j), 2)) for a, (g, j) in res["by_support"][r].items()})
    for k in sorted(res["J(r)"])[:8]:
        v = res["J(r)"][k]
        print("  J(%d) =" % k, v if v == "excluded" else float(v))
    print("J_min", float(res["J_min"]), "at rank", res["argmin"])
    print("target", res["target"])
    base = assemble(windows={})
    print("regression (no windows):", base["target"], "J_min", float(base["J_min"]), "rank", base["argmin"])
