"""Ceiling of the relation-rank gate target for LRC(17) (n = 17), see
notes/lonely-runner/bound-ceiling.md.

Every counterexample has an odd relation space of some rank r in 4..16
(ranks 1-3 excluded, bound.md section 5), so the target is
    plain - (n/2) ln min_r J(r),   plain = 670.281725.
This script answers: if all cells of ranks below R were raised to at least
the coarse J(R), what target results (the "rank ladder"), and what min J
each gate line needs.  J values are exact rationals (relrank_n, assemble5);
logarithms to 50 digits.  Gate counts and costs come from k17/gate_set.py
(heuristic cost model).
"""
import math
import os
import sys
from fractions import Fraction as Fr
from math import prod

HERE = os.path.dirname(os.path.abspath(__file__))
BOUND = os.path.dirname(HERE)
for p in (BOUND, os.path.join(BOUND, "rank5x"), os.path.join(BOUND, "rank4x"), os.path.join(BOUND, "rank4")):
    sys.path.insert(0, p)
from relrank_n import J_cases, G, tau, survivors, full_row_index  # noqa: E402
from flag_n import R_N, ln, lcm_upto, flag_constants  # noqa: E402

N = 17
# smallest exact-metric pair radius sampled for F_133 at the certified centre
# (bound-rank4-exclusion.md, coordinator's review banner; heuristic float value)
RHO2_SAMPLED_F133 = Fr(428, 10000)


def plain_target(n=N):
    K, _, _ = flag_constants(n)
    return n * (-ln(K) / 2 + ln(R_N[n]) - ln(n)) - ln(lcm_upto(n + 1))


def target_from_J(J, n=N):
    return plain_target(n) - n * ln(J) / 2


def J_needed(target, n=N):
    """min J that gives exactly `target` (float; for tables only)."""
    return math.exp(2 * (float(plain_target(n)) - target) / n)


def current_rows():
    from assemble5 import assemble
    return assemble()


def ladder(rows, n=N):
    """[(R, J(R), min_{r >= R} J(r), target)] for the live ranks R: the
    target that results if every rank below R is dealt with completely
    (excluded, or raised to that minimum) and ranks >= R keep their current
    proved factors (coarse for r >= 7)."""
    live = {r: v for r, v in rows.items() if v != "excluded"}
    out = []
    for R in sorted(live):
        m = min(v for r, v in live.items() if r >= R)
        out.append((R, live[R], m, target_from_J(m, n)))
    return out


def coarse_by_support(r, n=N, cases=None):
    """Coarse per-support factor J(r, a) with the unconstrained C_r."""
    if cases is None:
        D, cases = J_cases(n)
    else:
        from relrank_n import delta_bounds
        D = delta_bounds(n)
    C = cases[r]["C_r"]
    surv = survivors(n, r, D)
    out = {}
    for a in range(r + 1, n + 1):
        ls = [s for s in surv if s[-1] <= a]
        if not ls:
            continue
        g = min(max(prod(s) for s in ls), full_row_index(r, a))
        out[a] = (g, (2 * R_N[n]) ** 2 * G(n, r, a) / (C * Fr(g) * tau(n, r)))
    return out


def rank4_J_from_rho2(rho2, g=133):
    """Rank-4 factor of a class with Gram determinant g if the last prefix
    bound of Lemma P held with radius rho2."""
    from rank4x import gamma_from_rho2, C_CONSTRAINED
    gam, _ = gamma_from_rho2(Fr(rho2))
    return (2 * R_N[N]) ** 2 * gam / (C_CONSTRAINED[4] * g * tau(N, 4))


if __name__ == "__main__":
    print("plain", float(plain_target()))
    res = current_rows()
    print("current target", float(res["target"]), "J_min", float(res["J_min"]), "rank", res["argmin"])
    for R, J, m, t in ladder(res["J(r)"]):
        print(f"R={R:2d} J(R)={float(J):.6g} min_(r>=R)={float(m):.6g} target={float(t):.6f}")
    D, cases = J_cases(N)
    for r in (7, 8):
        print("rank", r, {a: (g, round(float(j), 1)) for a, (g, j) in coarse_by_support(r, cases=cases).items()})
    print("F133, sampled rho2 0.0428 (heuristic): J = %.2f" % float(rank4_J_from_rho2(RHO2_SAMPLED_F133)))
    print("F133, rho2 = eta^2 = 16/81 (largest value Lemma U can return): J = %.1f" % float(rank4_J_from_rho2(Fr(16, 81))))
    for T in (628.483, 621.6, 561.98 - math.log(1764322560), 551.07 - math.log(1764322560)):
        print("target %.3f needs min J >= %.4g" % (T, J_needed(T)))
