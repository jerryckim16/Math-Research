"""Independent checks for the audit of the product bound in D. H. Silver,
"Unconditional computer-assisted proofs and Lean 4 verification of the lonely
runner conjecture up to 18 runners", Zenodo 10.5281/zenodo.24641893 (v1.0.1).

Nothing from that archive is executed or imported.  The numbers marked CLAIMED
below were read from its text (paper, canonical_state.json, tables/bounds.tex,
Lean sources) and are treated as data to be tested.

Everything is exact (Fractions, integers) except logarithms, which are
enclosed by mpmath interval arithmetic (iv, 200 bits).

Sections
  1  capacity   ln D + sum ln q for the seven K = 17 rows of tables/bounds.tex
  2  flag       K_n, tau_r, the plain flag bound, a rigorous lower bound for
                the flag constant from the family u = (1, t, ..., t)
  3  cells      the interface (prod v)^(2/n) <= X tau_r / (gamma 4 n^2 K_n),
                weighted-PAV pooling, the Lean certificate of "Theorem R"
  4  budget     the exact rational budget test (Lean Budget.AllOK) and the
                tables of BudgetTables.lean
  5  rpp        phiUpQ / withinRppQ of RppBound.lean
  6  waste      the waste inequality and the heavy-class closure
  7  closure    what the staged closure does and does not conclude
"""
from fractions import Fraction as Fr
from math import gcd, prod

from mpmath import iv

iv.prec = 200

# ---------------------------------------------------------------- 0. helpers


def ln_iv(x):
    """Interval enclosure of ln x for a positive rational or integer x."""
    x = Fr(x)
    assert x > 0
    return iv.log(iv.mpf(x.numerator)) - iv.log(iv.mpf(x.denominator))


def lo(x):
    """Exact rational lower end of an interval."""
    from mpmath.libmp import to_rational
    return Fr(*to_rational(x._mpi_[0]))


def hi(x):
    """Exact rational upper end of an interval."""
    from mpmath.libmp import to_rational
    return Fr(*to_rational(x._mpi_[1]))


def dec(s):
    """Exact rational value of a decimal string."""
    return Fr(s)


def primes_between(a, b):
    out = []
    for p in range(max(a, 2), b + 1):
        if all(p % d for d in range(2, int(p ** 0.5) + 1)):
            out.append(p)
    return out


# ---------------------------------------------------------------- 1. capacity

D1 = 2 ** 7 * 3 ** 4 * 5 * 7 * 11 * 13 * 17      # CLAIMED divisor, K = 16 and rows 17a-c
D2 = 2 * D1                                        # CLAIMED divisor, rows 17d-g
LCM18 = 2 ** 4 * 3 ** 2 * 5 * 7 * 11 * 13 * 17     # lcm(2..18), the divisor we have proved


def gate_list(top, small=False):
    """Primes of [173, top]; with small=True add 31, 53, 71 and drop 181
    (the dagger of tables/bounds.tex)."""
    P = primes_between(173, top)
    if small:
        P = [31, 53, 71] + [p for p in P if p != 181]
    return P


# CLAIMED rows of tables/bounds.tex (K = 17): step -> (D, B, #primes, largest,
# capacity to 2 decimals, margin to 4 decimals, small-prime variant)
ROWS17 = {
    "17a": (D1, "662.88", 106, 829, "668.02", "5.1322", False),
    "17b": (D1, "654.17", 104, 823, "654.58", "0.4064", False),
    "17c": (D1, "647.81", 103, 821, "647.86", "0.0573", False),
    "17d": (D2, "647.81", 103, 821, "648.56", "0.7505", False),
    "17e": (D2, "614.64", 98, 773, "615.10", "0.4623", False),
    "17f": (D2, "583.78", 95, 743, "588.39", "4.6114", True),
    "17g": (D2, "561.98", 91, 719, "561.99", "0.0094", True),
}
# CLAIMED six-decimal stage values (canonical_state.json, bound_progression)
STAGES17 = {
    "flag_bound": "686.600750",
    "relation_bound_R": "662.883067",
    "relation_cells_1": "654.170878",
    "relation_cells_2_thmK": "647.806943",
    "planes_P_P1": "614.641427",
    "planes2_staged": "583.779615",
    "Rpp_PB_final": "561.98",
    "scenario": "551.074377",
}
CLAIMED_CAPACITY_17 = "561.989374310"      # canonical_state.json, log_sum_D_and_full_list


def capacity(D, primes):
    """Interval enclosure of ln D + sum ln q."""
    assert len(set(primes)) == len(primes)
    assert all(gcd(D, q) == 1 for q in primes)
    return ln_iv(D * prod(primes))


def row_check(step):
    """Recompute one row; returns (capacity interval, margin interval)."""
    D, B, npr, top, cap2, mar4, small = ROWS17[step]
    P = gate_list(top, small)
    assert len(P) == npr and max(P) == top, (step, len(P), max(P))
    c = capacity(D, P)
    return c, c - iv.mpf(Fr(B).numerator) / Fr(B).denominator


# ---------------------------------------------------------------- 2. flag


def Bj(n, r):
    """B_r = (2r / ((n+1)(n+1-r)))^2, Allikvere Prop. 3.4."""
    return Fr(2 * r, (n + 1) * (n + 1 - r)) ** 2 if r else Fr(0)


def cj(n, j):
    return Bj(n, j) - Bj(n, j - 1)


def Kn(n):
    return prod(cj(n, j) for j in range(1, n))


def tau(n, r):
    return prod(cj(n, j) for j in range(n - r, n))


# CLAIMED (Lean StagedBounds.flagK_16, flagK_17, flagTau_16_4)
LEAN_K16 = Fr(10135711517637019653643,
              849413517394726036287015664301622449271885791232000000000)
LEAN_K17 = Fr(12284840569, 1891874009617192087541004654473009185161216000000)
LEAN_TAU_16_4 = Fr(19904837, 121773618000)


def flag_bound(n, r_n):
    """Interval for n(-ln K_n / 2 + ln r_n - ln n): ln prod v is below this
    whenever the shape radius is at most r_n (Allikvere Thm 3.8)."""
    return n * (-ln_iv(Kn(n)) / 2 + ln_iv(r_n) - ln_iv(n))


def family_flag_value(n, t):
    """The flag inequality K_n prod(q) M^2 sum(u^2/q) < 1 gives
    2 ln prod v < -n ln K_n + ln sup_u P(u), P(u) = prod u^2 / (prod q * S)^n,
    S = sum u^2/q, q = 1 + 2u - u^2.  Evaluating P at u = (1, t, ..., t) for a
    rational t in (0, 1] is a rigorous LOWER bound for the supremum, hence for
    the constant the flag bound can deliver.  Returns the interval of
    (ln P(1,t,..,t) - n ln K_n) / 2."""
    t = Fr(t)
    assert 0 < t <= 1
    qt = 1 + 2 * t - t * t
    S = Fr(1, 2) + (n - 1) * t * t / qt
    lnP = 2 * (n - 1) * ln_iv(t) - n * (ln_iv(2) + (n - 1) * ln_iv(qt) + ln_iv(S))
    return (lnP - n * ln_iv(Kn(n))) / 2


# ---------------------------------------------------------------- 3. cells


def pooled(F):
    """Weighted pool-adjacent-violators on the increments of F with weights
    (4/3)^i: the pointwise-largest d > 0 with 3 d_{i+1} >= 4 d_i and prefix
    sums <= F.  Own implementation (stack form)."""
    m = len(F)
    e = [F[0]] + [F[i] - F[i - 1] for i in range(1, m)]
    a = [Fr(4, 3) ** i for i in range(m)]
    st = []                                   # blocks: [sum e, sum a, first, last]
    for i in range(m):
        st.append([e[i], a[i], i, i])
        while len(st) > 1 and st[-2][0] * st[-1][1] > st[-1][0] * st[-2][1]:
            b = st.pop()
            st[-1] = [st[-1][0] + b[0], st[-1][1] + b[1], st[-1][2], b[3]]
    d = [None] * m
    for se, sa, i0, i1 in st:
        for i in range(i0, i1 + 1):
            d[i] = a[i] * se / sa
    assert check_pool(F, d)
    return d


def check_pool(Fs, ds):
    """Lean StagedBounds.checkPool: d > 0, 3 d_{i+1} >= 4 d_i, prefix sums <= F."""
    m = len(ds)
    if len(Fs) != m or any(x <= 0 for x in ds):
        return False
    if any(3 * ds[i + 1] < 4 * ds[i] for i in range(m - 1)):
        return False
    s = Fr(0)
    for j in range(m):
        s += ds[j]
        if s > Fs[j]:
            return False
    return True


def gamma_from_pool(n, ds):
    return prod(ds) / prod(cj(n, j + 1) for j in range(len(ds)))


def support_thresholds(n, r, a):
    """Prefix thresholds on a rank-r relation section of support a:
    B_{j+1} for j >= n+2-a (support-prefix lemma, needs n-1-j >= 3), else B_j."""
    m = n - 1 - r
    return [Bj(n, j + 1) if (j >= n + 2 - a and n - 1 - j >= 3) else Bj(n, j)
            for j in range(1, m + 1)]


def gamma(n, r, a):
    return gamma_from_pool(n, pooled(support_thresholds(n, r, a)))


def cell_bound(n, r, X, gam):
    """Interval of (n/2) ln( X tau_r / (gam * 4 n^2 K_n) ): the bound on
    ln prod v in a cell with section constant X and pooled gain gam."""
    ratio = Fr(X) * tau(n, r) / (Fr(gam) * 4 * n * n * Kn(n))
    return ln_iv(ratio) * n / 2


def rat_log_cert(n, ratio, B, m, t, r):
    """Lean StagedBounds.checkRatLogCert: certifies (n/2) ln ratio < B from
    ratio^n < (2718281828/10^9)^m * sum_{i<t} r^i/i!, m + r <= 2B, r >= 0."""
    from math import factorial
    e_lo = Fr(2718281828, 10 ** 9)
    taylor = sum(Fr(r) ** i / factorial(i) for i in range(t))
    return ratio > 0 and r >= 0 and m + Fr(r) <= 2 * Fr(B) and Fr(ratio) ** n < e_lo ** m * taylor


# CLAIMED: the one concrete cell in the Lean sources, K = 16 "Theorem R"
THMR16 = dict(n=16, r=4, a=7, m=11, C=Fr(2543008, 10 ** 6), g=375,
              gamma=Fr(9648, 3425), B=Fr(564703886, 10 ** 6),
              cert=(1129, 7, Fr(101943, 250000)),
              ds=[Fr(1, 18496), Fr(47, 244800), Fr(73, 187425), Fr(95, 140777),
                  Fr(113, 103428), Fr(127, 74052), Fr(137, 51425), Fr(143, 34425),
                  Fr(145, 22032), Fr(143, 13328), Fr(1072, 20825)])

# Rank-4 cells (support a, saturated Gram determinant g) whose interface value
# reproduces the CLAIMED K = 17 stages 2-4.  Found by us by inverting the
# interface formula; Silver's text does not name them.
RANK4_FIT_17 = {"relation_bound_R": (7, 375),
                "relation_cells_1": (6, 48),
                "relation_cells_2_thmK": (11, 432)}


def implied_C(n, r, a, g, B):
    """The section constant C with (n/2) ln(C g tau_r/(gamma 4n^2 K_n)) = B,
    as an interval."""
    Bq = Fr(B)
    e = iv.exp(2 * iv.mpf(Bq.numerator) / Bq.denominator / n)
    c = gamma(n, r, a) * 4 * n * n * Kn(n) / (tau(n, r) * g)
    return e * iv.mpf(c.numerator) / c.denominator


# ---------------------------------------------------------------- 4. budget


def gq(n):
    return Fr(1, n + 1)


def den(n, j, a):
    return Fr(n + 1 - j) - Fr(a, 8)


def Rq(n, j, a):
    return 1 / den(n, j, a) - gq(n)


def withinQ(g, R, k, rho, m):
    """2 g k + 2 R sqrt(2 k m) <= rho, with the square root removed."""
    return 2 * g * k <= rho and 8 * R * R * k * m <= (rho - 2 * g * k) ** 2


def all_ok(rhomin, n, j, s, a):
    """Lean Budget.AllOK: delta < 1/2; every flat (size k, rank rho) with
    rhomin <= rho <= j-s+1 and 1 <= k <= n-j-2+rho; the whole non-coloop set;
    and, with coloops (s >= 1), sqrt(2) R <= 1/2 - g."""
    if not den(n, j, a) > 2:
        return False
    g, R = gq(n), Rq(n, j, a)
    for rho in range(rhomin, j - s + 2):
        for k in range(1, n - j - 2 + rho + 1):
            if not withinQ(g, R, k, rho, min(rho, j)):
                return False
    if not withinQ(g, R, n - s, j - s + 1, min(j - s + 1, j)):
        return False
    if s >= 1 and not 2 * R * R <= (Fr(1, 2) - g) ** 2:
        return False
    return True


def budget_table(rhomin, ns=(16, 17), amax=24):
    """{(n, j, s): largest a in 0..amax with all_ok, or None}; the range of
    (n, j, s) is 1 <= j <= n-2, 0 <= s <= j as in BudgetTables.lean."""
    out = {}
    for n in ns:
        for j in range(1, n - 1):
            for s in range(0, j + 1):
                ok = [a for a in range(amax + 1) if all_ok(rhomin, n, j, s, a)]
                out[(n, j, s)] = max(ok) if ok else None
    return out


def first_failing_flat(rhomin, n, j, s, a):
    """The first (k, rho) violating the test, for diagnostics."""
    g, R = gq(n), Rq(n, j, a)
    for rho in range(rhomin, j - s + 2):
        for k in range(1, n - j - 2 + rho + 1):
            if not withinQ(g, R, k, rho, min(rho, j)):
                return (k, rho)
    return None


def flagFdelta(n, j, a):
    """4 (delta - g)^2, delta = 1/(n+1-j-a/8): the prefix threshold that
    Theorem G delivers at shift a/8.  a = 0 gives B_j."""
    return 4 * Rq(n, j, a) ** 2


def theorem_G_ceiling(n, table, s=0):
    """The plain flag bound with every prefix threshold B_j (1 <= j <= n-2)
    replaced by flagFdelta(n, j, a_max(n, j, s)), pooled.  This is what
    Theorem G would give if its side conditions (no failing rank-1 flat, s
    coloops) held at every level; it is an illustration, not a bound proved
    here.  Returns (gamma, list of a)."""
    F, used = [], []
    for j in range(1, n - 1):
        a = table.get((n, j, s))
        a = a or 0
        used.append(a)
        F.append(flagFdelta(n, j, a))
    F.append(Bj(n, n - 1))
    # thresholds must be usable as lower bounds of increasing prefix sums
    for i in range(1, len(F)):
        F[i] = max(F[i], F[i - 1])
    d = pooled(F)
    return gamma_from_pool(n, d), used


def t3w_kmax(n, j, a):
    """Largest size k of a class C for which the side condition of Lean
    theorem_G_T3w, sqrt(2) R_delta <= 1/(k+1) - 1/(n+1), holds at shift a/8
    (0 if none).  Classes larger than this cannot be treated by T3w at that
    level and shift."""
    R, g = Rq(n, j, a), gq(n)
    best = 0
    for k in range(1, n):
        m = Fr(1, k + 1) - g
        if m >= 0 and 2 * R * R <= m * m:
            best = k
    return best


def U_bound(n, k, pref, K, th2, d):
    """Float version of Lean NearestPlane.U_bound (Lemma X(X3) curve)."""
    from math import log
    rho = d * d * th2
    assert 0 < rho < 1
    return n / 2 * log(pref * ((n - k) * rho / (k * (1 - rho))) ** (k / n) / (4 * n * n * K))


# ---------------------------------------------------------------- 5. R++


def speedWeightQ(t):
    return 1 + 2 * t - t * t


def rppGQ(n, k, t):
    return 2 * k * t * t / (2 * k * t * t + (n - k) * speedWeightQ(t))


def phiUpQ(n, j, k, rho, M):
    """Lean RppBound.phiUpQ."""
    if n <= k:
        return Fr(2 * k * min(rho, j))
    best = Fr(0)
    for m in range(M):
        a, b = Fr(m, M), Fr(m + 1, M)
        best = max(best, k * speedWeightQ(b) * min(rho - rppGQ(n, k, a), Fr(j)))
    return best


def rppRadQ(n, j, k, rho, M):
    return min(Fr(2 * k * min(rho, j)), phiUpQ(n, j, k, rho, M))


def withinRppQ(n, j, g, R, k, rho, M):
    return 2 * g * k <= rho and 4 * R * R * rppRadQ(n, j, k, rho, M) <= (rho - 2 * g * k) ** 2


# ---------------------------------------------------------------- 6. waste


def waste_holds(v, P, g, M):
    """(prod P) * g^(|M|-1) <= prod v, the conclusion of the waste inequality.
    Hypotheses (checked by the caller): P distinct primes each dividing
    prod v, g >= 1 dividing v_i for i in M, |M| >= 1."""
    return prod(P) * g ** (len(M) - 1) <= prod(v)


def waste_hypotheses(v, P, g, M):
    pv = prod(v)
    return (len(set(P)) == len(P) and all(_is_prime(q) and pv % q == 0 for q in P)
            and g >= 1 and len(M) >= 1 and all(v[i] % g == 0 for i in M))


def _is_prime(q):
    return q >= 2 and all(q % d for d in range(2, int(q ** 0.5) + 1))


def heavy_class_threshold(B0, lnNL, k):
    """Smallest common divisor d of k speeds that the waste inequality alone
    excludes under ln prod v < B0: ln d >= (B0 - lnNL)/(k-1).  Returns the
    exponent (B0 - lnNL)/(k-1) as a float (illustration)."""
    return float(B0 - lnNL) / (k - 1)


# ---------------------------------------------------------------- 7. closure


def staged_closure_conclusion(B, B_scen):
    """Lemma A.8 / Lean staged_closure concludes L < max(B, B_scen) and
    nothing better.  Returns that maximum."""
    return max(Fr(B), Fr(B_scen))


def closure_model(L, B, B_scen):
    """A two-case model of the hypotheses of Lemma A.8 for a real number L
    (standing for ln prod v): they are 'L >= B implies L < B_scen'.  Returns
    True iff L satisfies them."""
    return (not L >= B) or L < B_scen


if __name__ == "__main__":
    for step in ROWS17:
        c, mar = row_check(step)
        print(step, "capacity in [%.9f, %.9f]" % (float(lo(c)), float(hi(c))),
              "margin in [%.6f, %.6f]" % (float(lo(mar)), float(hi(mar))))
    f = flag_bound(17, Fr(951, 2000))
    print("plain flag bound, r = 951/2000: %.6f" % float(hi(f)))
    fam = family_flag_value(17, Fr(63226, 10 ** 6))
    print("flag constant >= %.9f (family u = (1,t,..,t), t = 0.063226)" % float(lo(fam)))
    for name, (a, g) in RANK4_FIT_17.items():
        C = implied_C(17, 4, a, g, STAGES17[name])
        print(name, "rank 4, a = %d, g = %d, implied C_4 in [%.7f, %.7f]"
              % (a, g, float(lo(C)), float(hi(C))))
    tb = budget_table(2, ns=(17,))
    gam, used = theorem_G_ceiling(17, tb)
    print("Theorem G ceiling (illustration): gamma = %.4f, shifts 8*sigma = %s" % (float(gam), used))
    print("  plain flag 686.6008 - (17/2) ln gamma = %.3f"
          % (686.600750 - 8.5 * float(ln_iv(gam).b)))
