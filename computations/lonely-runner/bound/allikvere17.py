"""The flag bound of Allikvere, arXiv:2609.02604v2 (Theorem 3.8), at n = 17
(LRC(17), 18 runners), with rigorous rational enclosures of every logarithm.

Written from the paper's statements only; none of the author's code is used.
It does not import flag_n.py, so the two scripts check each other
(test_allikvere17.py compares them).

Statement used (paper, Section 3; n speeds, n+1 runners):
  B_r = (2r / ((n+1)(n+1-r)))^2  (r = 0..n-1),   c_i = B_i - B_{i-1},
  K_n = prod_{i<n} c_i,  A_n = K_n^(-1/2).
  Assume LRC(m) for all m < n, v a primitive positive counterexample to LRC(n),
  and c_{i+1}/c_i > 4/3 for 1 <= i < n-1.  If R_n < r_n on the simplex, then
      v_1 ... v_n < (A_n r_n / n)^n.
The paper proves R_13 < 101/200 and R_14 < 1/2 only.  For n = 17 the shape
bound R_17 < 951/2000 is ours (notes/lonely-runner/bound.md, section 3;
flag_n.py re-runs its exact checks).  It is an input here, not re-proved.

Arithmetic: K_n is an exact rational.  ln of a positive rational is enclosed
in a rational interval [lo, hi] by the atanh series with an explicit
remainder bound; sums and rational multiples of enclosures are exact.
"""
import sys
from fractions import Fraction as Fr
from math import factorial, lcm

TERMS = 60          # atanh terms; remainder < 5^-121


# ---------------------------------------------------------------- intervals
def _atanh_iv(y):
    """Enclosure of atanh(y) for a rational |y| <= 1/5.
    atanh(y) = sum_{j>=0} y^(2j+1)/(2j+1); for y >= 0 the tail after J terms
    is positive and at most y^(2J+1) / ((2J+1)(1-y^2))."""
    assert abs(y) <= Fr(1, 5)
    a = abs(y)
    s = sum(a ** (2 * j + 1) / (2 * j + 1) for j in range(TERMS))
    tail = a ** (2 * TERMS + 1) / ((2 * TERMS + 1) * (1 - a * a))
    lo, hi = s, s + tail
    return (lo, hi) if y >= 0 else (-hi, -lo)


def _ln2_iv():
    # ln 2 = 2 atanh(1/3) is outside |y| <= 1/5; use ln 2 = ln(4/3) - ln(2/3)
    # with (4/3-1)/(4/3+1) = 1/7 and (2/3-1)/(2/3+1) = -1/5.
    a = _atanh_iv(Fr(1, 7))
    b = _atanh_iv(Fr(-1, 5))
    return (2 * a[0] - 2 * b[1], 2 * a[1] - 2 * b[0])


_LN2 = _ln2_iv()


def ln_iv(x):
    """Rational enclosure (lo, hi) of ln x for a rational x > 0."""
    x = Fr(x)
    assert x > 0
    k = 0
    while x > Fr(4, 3):
        x /= 2
        k += 1
    while x < Fr(2, 3):
        x *= 2
        k -= 1
    a = _atanh_iv((x - 1) / (x + 1))          # |.| <= 1/5 on [2/3, 4/3]
    lo2, hi2 = (k * _LN2[0], k * _LN2[1]) if k >= 0 else (k * _LN2[1], k * _LN2[0])
    return (2 * a[0] + lo2, 2 * a[1] + hi2)


def add(*ivs):
    return (sum(i[0] for i in ivs), sum(i[1] for i in ivs))


def scale(c, iv):
    c = Fr(c)
    return (c * iv[0], c * iv[1]) if c >= 0 else (c * iv[1], c * iv[0])


def neg(iv):
    return (-iv[1], -iv[0])


def dec(x, places=6, up=True):
    """Decimal string of a rational, rounded up (or down) at `places`."""
    s = 10 ** places
    m = -((-x.numerator * s) // x.denominator) if up else (x.numerator * s) // x.denominator
    sign = "-" if m < 0 else ""
    m = abs(m)
    return f"{sign}{m // s}.{m % s:0{places}d}"


# ---------------------------------------------------------------- the bound
def B(n, r):
    return Fr(2 * r, (n + 1) * (n + 1 - r)) ** 2


def constants(n):
    """c_1..c_{n-1}, K_n, min ratio c_{i+1}/c_i."""
    c = [B(n, i) - B(n, i - 1) for i in range(1, n)]
    K = Fr(1)
    for x in c:
        K *= x
    return c, K, min(c[i + 1] / c[i] for i in range(n - 2))


def flag_log_bound(n, r):
    """Enclosure of n ln(A_n r / n) = n(-ln K_n / 2 + ln r - ln n)."""
    _, K, _ = constants(n)
    return scale(n, add(scale(Fr(-1, 2), ln_iv(K)), ln_iv(r), neg(ln_iv(n))))


def mss_log_bound(n):
    """n((n-1) ln C(n+1,2) - ln n): the bound from Malikiosis-Santos-Schymura
    as used by Sungkawichai-Trakulthongchai (paper, Remark 3.9)."""
    return scale(n, add(scale(n - 1, ln_iv(n * (n + 1) // 2)), neg(ln_iv(n))))


def minima_log_bound(n):
    """n ln((n+1)! n! / (2^n n)): successive minima (paper, Remark 3.9)."""
    return scale(n, ln_iv(Fr(factorial(n + 1) * factorial(n), 2 ** n * n)))


def lcm_upto(m):
    L = 1
    for i in range(2, m + 1):
        L = lcm(L, i)
    return L


# -------------------------------------------- a shape where R_17 is large
def q(u):
    return 1 + 2 * u - u * u


def ln_R_at(u):
    """Enclosure of ln R_n at the shape u (rationals in (0,1], max = 1).
    R_n^2 = n^2 / H(u),  H = (sum_i u_i^2/q_i) * prod_i q_i / u_i^(2/n)
    (paper, proof of Lemma 3.7)."""
    n = len(u)
    assert max(u) == 1 and min(u) > 0
    lnH = add(ln_iv(sum(x * x / q(x) for x in u)),
              *[ln_iv(q(x)) for x in u],
              scale(Fr(-2, n), add(*[ln_iv(x) for x in u])))
    return add(ln_iv(n), scale(Fr(-1, 2), lnH))


def method_floor(n, u):
    """Theorem 3.8 needs r_n >= sup R_n >= R_n(u), so its bound is at least
    n ln(A_n R_n(u) / n) whatever shape lemma is proved.  Returns an enclosure
    of that number."""
    _, K, _ = constants(n)
    return scale(n, add(scale(Fr(-1, 2), ln_iv(K)), ln_R_at(u), neg(ln_iv(n))))


# ------------------------------------------------------------------ report
R17 = Fr(951, 2000)                                   # bound.md section 3 (ours)
D_LCM = lcm_upto(18)                                  # 2^4 3^2 5 7 11 13 17
D_OURS = 2 ** 7 * 3 ** 4 * 5 * 7 * 11 * 13 * 17       # forced-divisor17*.md
T_OURS = 540                                          # silver-bound-reconstruction.md 10.6
U17 = [Fr(1)] + [Fr(632, 10000)] * 16                 # near the numeric maximiser of R_17


def report17():
    n = 17
    c, K, rmin = constants(n)
    lb = flag_log_bound(n, R17)
    out = {
        "K_17": K,
        "min c_{i+1}/c_i": rmin,
        "ratio hypothesis (> 4/3)": rmin > Fr(4, 3),
        "ln prod v <": lb,
        "ln lcm(2..18)": ln_iv(D_LCM),
        "ln D_ours": ln_iv(D_OURS),
        "target, lcm(2..18)": add(lb, neg(ln_iv(D_LCM))),
        "target, D_ours": add(lb, neg(ln_iv(D_OURS))),
        "our target T - ln D_ours": add((Fr(T_OURS), Fr(T_OURS)), neg(ln_iv(D_OURS))),
        "method floor (any shape lemma)": method_floor(n, U17),
        "MSS/ST bound": mss_log_bound(n),
        "successive-minima bound": minima_log_bound(n),
    }
    out["excess over T = 540"] = add(lb, (Fr(-T_OURS), Fr(-T_OURS)))
    out["floor excess over T = 540"] = add(out["method floor (any shape lemma)"],
                                           (Fr(-T_OURS), Fr(-T_OURS)))
    return out


def main():
    for n, r in ((13, Fr(101, 200)), (14, Fr(1, 2))):
        _, K, rmin = constants(n)
        lb = flag_log_bound(n, r)
        print(f"n = {n} (regression against the paper): min ratio {rmin}, "
              f"ln prod v < [{dec(lb[0], 12, False)}, {dec(lb[1], 12)}], "
              f"MSS {dec(mss_log_bound(n)[1], 2)}, minima {dec(minima_log_bound(n)[1], 2)}")
        if n == 14:
            print("  K_14 =", K)
    print("n = 17")
    for k, v in report17().items():
        if isinstance(v, tuple):
            assert v[1] - v[0] < Fr(1, 10 ** 30)
            print(f"  {k}: [{dec(v[0], 6, False)}, {dec(v[1], 6)}]")
        else:
            print(f"  {k}: {v}")
    print("  below T = 540:", report17()["excess over T = 540"][1] < 0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
