"""Shape cells for the multi-step flag bound (section 9 of
notes/lonely-runner/silver-bound-reconstruction.md).

The scenario table of multistep.py bounds (sum_F sqrt(c_i))^2 by the worst
case of Lemma R over all shapes u = v / max v, and the product bound uses
the worst case of P(u) over all shapes.  The two worst cases are far apart.
Here the space of shapes is covered by cells, and the staged closure of
Proposition 6.1 is run in every cell with bounds that hold in that cell.

Cells.  The n - 1 runners other than the fastest are sorted by
x_i = u_i^2 / q(u_i), in decreasing order, and cut into consecutive blocks of
sizes s_1, ..., s_G.  A cell prescribes, for every block g, rationals
a_g <= b_g in [0, 1] with x(a_g) <= (mean of x over block g) <= x(b_g).
The means decrease with g, so every element of block g lies in
[x(a_{g+1}), x(b_{g-1})] (with a_{G+1} = 0, b_0 = 1).

In a cell (Lemma C of the note):
  * ln P(u) <= sum_g s_g J_g - n ln(2 Sigma_lo)          (Jensen, block by block)
  * (sum_F q_i) min(m, rho - w_F) <= Psi_cell(|F|, rho, m) for every set F
  * every set of k runners has weight share >= Xbot[k] / Sigma_hi
  * the product of the j largest q_i is <= exp(lnQ[j])
A parallel class of k speeds at level j is excluded at radius R (Lemma E'
of the note) if its weight share would have to be smaller than the cell
allows ("weight"), or if the cell bound for ln prod v with such a light class
is below the lower value of the step ("light"), or by Lemma E of
multistep.py.

Section 10 of the note (certificates with "shift", "pieces", "layers"):
  * shift: the gcd d of a class of k >= 9 speeds is at most D(k) (Lemma SH,
    shift_D), so Delta(k) is replaced by min(Delta(k), (k-1) ln D(k))
    (WasteShift); the weight test is strict;
  * pieces = n: in the dynamic programme behind Psi_cell the mean interval
    of a whole block is cut into n pieces as well, and the fronts are kept
    in integer arrays (RCell(cell, n), dense_dp);
  * layers: a leaf may be checked on a subdivision of [Sigma_lo, Sigma_hi]
    (RCell.layer, verify_leaf).

Arithmetic.  Cell boundaries are rationals.  q and x are exact rationals,
rounded outward to multiples of 2^-64 before they are added up.  Thresholds
for radii are exact rationals.  Logarithms are intervals (mpmath.iv); every
comparison uses the unfavourable endpoint.  The floating-point evaluator
`fev` is used only to search for covers and to propose radii; nothing it
returns is trusted (`check_stages` re-derives every stage).
"""
import bisect
import gzip
import json
import math
import os
import sys
from fractions import Fraction as Fr

from mpmath import iv, mpf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multistep as M  # noqa: E402
from multistep import ivq, ln_hi, ln_lo, lt  # noqa: E402

N = M.N
NF = N - 1                      # runners other than the fastest
GRID = M.GRID
SC = 1 << 64                    # fixed-point scale for sums of q and x
PSI_OLD_CELLS = 2000            # grid for the shape-free Psi of Lemma R
NT = 5                          # pieces for partial picks from a block
NEG = mpf("-inf")
SHRINK = (1, Fr(999, 1000), Fr(199, 200), Fr(49, 50), Fr(19, 20), Fr(9, 10), Fr(4, 5), Fr(3, 5))
G_ = Fr(1, N + 1)


def qf(u):
    return 1 + 2 * u - u * u


def xf(u):
    return u * u / qf(u)


# --------------------------------------------------------- facts about phi_n
# ell(u) = ln phi_n(u) = 2 ln u - n ln q(u), as a function of x = x(u):
#   d ell / d x = Gamma(u) = q(u) D_n(u) / (u^2 (1 + u)),
#   D_n(u) = (n-1) u^2 - (n-2) u + 1.
# Gamma'(u) has the sign of NUM(u) = (q D_n)'(u) u (1+u) - q D_n (u) (2 + 3u).
U_LO = Fr(361, 5000)            # < u* (first root of D_n): phi_n increases on (0, U_LO]
U_HI = Fr(181, 2500)            # > u*, below the second root
UCA = Fr(17, 125)               # ell is concave in x on (0, x(UCA)]
UCB = Fr(11, 80)                # ell is convex in x on [x(UCB), 1/2]
FAR_C = Fr(-7429, 1000)         # far line: ell(u) <= FAR_C + FAR_S x(u) on (0, 1]
FAR_S = Fr(-87, 10)


def _poly_mul(p, r):
    out = [Fr(0)] * (len(p) + len(r) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(r):
            out[i + j] += a * b
    return out


def _poly_der(p):
    return [i * p[i] for i in range(1, len(p))]


def _poly_sub(p, r):
    m = max(len(p), len(r))
    p, r = p + [Fr(0)] * (m - len(p)), r + [Fr(0)] * (m - len(r))
    return [a - b for a, b in zip(p, r)]


def gamma_num(n=N):
    """Coefficients (low degree first) of NUM(u)."""
    qD = _poly_mul([Fr(1), Fr(2), Fr(-1)], [Fr(1), Fr(-(n - 2)), Fr(n - 1)])
    return _poly_sub(_poly_mul(_poly_der(qD), [Fr(0), Fr(1), Fr(1)]),
                     _poly_mul(qD, [Fr(2), Fr(3)]))


def _poly_range(p, lo, hi):
    """Enclosure of p on [lo, hi], 0 <= lo <= hi, exact rationals: positive
    and negative coefficients are evaluated at the favourable endpoint."""
    up = sum(c * (hi if c > 0 else lo) ** i for i, c in enumerate(p))
    dn = sum(c * (lo if c > 0 else hi) ** i for i, c in enumerate(p))
    return dn, up


def check_shape_facts(n=N, cells=4000):
    """Exact / interval checks of the facts about ell used by the cells:
      (1) D_n(U_LO) > 0 > D_n(U_HI) and U_HI < (n-2)/(2(n-1)): so
          U_LO < u* < U_HI < u**, phi_n increases on (0, U_LO], and on
          [U_HI, 1] it first decreases and then increases;
      (2) NUM < 0 on (0, UCA] and NUM > 0 on [UCB, 1]: ell is concave in x
          on (0, x(UCA)] and convex on [x(UCB), 1/2];
      (3) ell(u) <= FAR_C + FAR_S x(u) for 0 < u <= 1.
    Returns a dict of booleans."""
    D = lambda u: (n - 1) * u * u - (n - 2) * u + 1
    out = {"u_star": D(U_LO) > 0 and D(U_HI) < 0 and U_HI < Fr(n - 2, 2 * (n - 1))}
    p = gamma_num(n)
    ok = True
    for i in range(cells):
        lo, hi = UCA * i / cells, UCA * (i + 1) / cells
        ok = ok and _poly_range(p, lo, hi)[1] < 0
        lo, hi = UCB + (1 - UCB) * i / cells, UCB + (1 - UCB) * (i + 1) / cells
        ok = ok and _poly_range(p, lo, hi)[0] > 0
    out["concave_convex"] = ok
    out["far_line"] = _far_line_ok(Fr(0), Fr(1), 0)
    return out


def _far_line_ok(lo, hi, depth):
    """ell <= FAR_C + FAR_S x on [lo, hi]: on the interval
    ell <= 2 ln hi - n ln q(lo) and the line is >= FAR_C + FAR_S x(hi)."""
    line = ivq(FAR_C + FAR_S * xf(hi)).a
    top = (2 * iv.log(ivq(hi)) - N * iv.log(ivq(qf(lo)))).b
    if top <= line:
        return True
    if depth > 40:
        return False
    mid = (lo + hi) / 2
    return _far_line_ok(lo, mid, depth + 1) and _far_line_ok(mid, hi, depth + 1)


def ell_iv(u):
    """Interval for ell(u), u > 0 rational."""
    return 2 * iv.log(ivq(u)) - N * iv.log(ivq(qf(u)))


def fr_of_mpf(m):
    """The exact rational value of an mpf."""
    m = mpf(m)
    return Fr(int(m.man)) * Fr(2) ** int(m.exp) * (-1 if m < 0 else 1)


def ln_psibar_hi(x_hi):
    """Upper bound for ln psibar(x), psibar(x) = sup{phi_n(u): x(u) <= x},
    for every x <= x_hi (an mpf).  For u' <= U_LO with x(u') >= x_hi,
    psibar(x_hi) <= phi_n(u'), because phi_n increases on (0, U_LO]."""
    xv = fr_of_mpf(x_hi)
    if xv <= 0:
        return NEG
    if xv >= xf(U_LO):
        return M.ln_Phi_hi(N)
    u = u_of_x_hi(xv)
    return ell_hi(u) if u <= U_LO else M.ln_Phi_hi(N)


def ell_hi(u):
    return NEG if u <= 0 else ell_iv(u).b


def E_hi(lo, hi):
    """Upper bound for max of ell over u in [lo, hi] (fact (1))."""
    if hi <= U_LO:
        return ell_hi(hi)
    if lo >= U_HI:
        return max(ell_hi(lo), ell_hi(hi))
    return M.ln_Phi_hi(N)


def glob_hi(a, b):
    """Upper bound for the concave majorant min(ln psibar, far line) on
    x(a) <= mu <= x(b)."""
    v = ell_hi(b) if b <= U_LO else M.ln_Phi_hi(N)
    return min(v, ivq(FAR_C + FAR_S * xf(a)).b)


def J_hi(s, a, b, al, bu):
    """Upper bound for (1/s) sum of ell(x_i) over a block of s runners with
    mean of x in [x(a), x(b)] and all x_i in [x(al), x(bu)] (Lemma C1)."""
    if s == 1:
        return E_hi(a, b)
    best = min(E_hi(al, bu), glob_hi(a, b))
    if bu <= UCA:                                  # ell concave on the range
        best = min(best, E_hi(a, b))
    elif al >= UCB and bu > al:                    # ell convex: chord
        la, lb = ell_iv(al), ell_iv(bu)
        xa, xb = xf(al), xf(bu)
        ch = lambda t: (la + (lb - la) * ivq((t - xa) / (xb - xa))).b
        best = min(best, max(ch(xf(a)), ch(xf(b))))
    return best


# ------------------------------------------------------------------ cells
def tighten(cell):
    """Use that block means decrease: a_g >= a_{g+1}, b_g <= b_{g-1}.
    Returns None if the cell is empty."""
    c = [list(g) for g in cell]
    for i in range(len(c) - 2, -1, -1):
        c[i][1] = max(c[i][1], c[i + 1][1])
    for i in range(1, len(c)):
        c[i][2] = min(c[i][2], c[i - 1][2])
    if any(g[1] > g[2] for g in c):
        return None
    return tuple(tuple(g) for g in c)


def neighbours(cell, i):
    """(al, bu): bounds for the elements of block i."""
    bu = cell[i - 1][2] if i > 0 else type(cell[i][2])(1)
    al = cell[i + 1][1] if i < len(cell) - 1 else type(cell[i][1])(0)
    return al, bu


def split_mean(cell, i, th):
    """Children of a mean split of block i at th: mean >= x(th), mean <= x(th)."""
    s, a, b = cell[i]
    assert a < th < b
    hi = tighten(cell[:i] + ((s, th, b),) + cell[i + 1:])
    lo = tighten(cell[:i] + ((s, a, th),) + cell[i + 1:])
    return hi, lo


def split_rank(cell, i):
    """Block i (s >= 2) is cut into its top floor(s/2) ranks and the rest."""
    s, a, b = cell[i]
    assert s >= 2
    al, bu = neighbours(cell, i)
    s1 = s // 2
    return cell[:i] + ((s1, a, bu), (s - s1, al, b)) + cell[i + 1:]


ROOT = ((NF, Fr(0), Fr(1)),)


def trange(s, xa, xb, xal, xbu, c):
    """Range of the sum of x over any c elements (1 <= c < s) of a block."""
    return max(c * xal, s * xa - (s - c) * xbu), min(c * xbu, s * xb - (s - c) * xal)


def piece_points(tl, th):
    """Cut [tl, th] into at most NT pieces (floats decide where; the cover is
    exact because the end points are kept)."""
    ftl, fth = float(tl), float(th)
    if fth <= ftl * 1.02 or fth < 1e-9:
        return [tl, th]
    if ftl > 0 and fth / ftl < 50:
        mids = [ftl * (fth / ftl) ** (i / NT) for i in range(1, NT)]
    else:
        mids = [fth * 0.25 ** (NT - 1 - i) for i in range(NT - 1)]
    pts = [tl] + [p for p in (Fr(m) for m in mids) if tl < p < th] + [th]
    return sorted(set(pts))


def piece_points_lin(tl, th, n):
    """Cut [tl, th] into n pieces of equal length (exact rationals)."""
    if th <= tl * Fr(51, 50) or th <= 0:
        return [tl, th]
    return [tl + (th - tl) * i / n for i in range(n + 1)]


def u_of_x_hi(xv):
    """Rational u in [0, 1] with x(u) >= xv (0 <= xv <= 1/2)."""
    if xv >= Fr(1, 2):
        return Fr(1)
    f = float(xv)
    u = Fr((f + math.sqrt(f * (1 + 2 * f))) / (1 + f) * (1 + 1e-12))
    for _ in range(200):
        if u >= 1:
            return Fr(1)
        if xf(u) >= xv:
            return u
        u = u * Fr(1000001, 1000000) + Fr(1, 10 ** 300)
    raise RuntimeError("u_of_x_hi")


def front_dp(items):
    """items: per block a list of options (count, Q, X).  Returns, for every
    total count, the Pareto front of (Q, X) (Q large and X small dominate)."""
    fr = {0: [(0, 0)]}
    for opts in items:
        new = {}
        for k, lst in fr.items():
            for Q, X in lst:
                for c, dq, dx in opts:
                    new.setdefault(k + c, []).append((Q + dq, X + dx))
        fr = {}
        for k, lst in new.items():
            lst.sort(key=lambda t: (t[1], -t[0]))
            out, bq = [], -1
            for Q, X in lst:
                if Q > bq:
                    out.append((Q, X))
                    bq = Q
            fr[k] = out
    return fr


EX_SHIFT = 53                   # fine mode: X is rounded down to multiples of 2^-11
Q_SHIFT = 24                    # fine mode: Q is rounded up to multiples of 2^-40
_NEGBIG = -(1 << 62)


def dense_dp(items, nb):
    """Fine mode.  items: per block a list of options (count, Q, X), Q and X
    non-negative integers in units of 1/SC.  Q is rounded up to a multiple of
    2^-40 and X down to a multiple of 2^-11 (option by option, so every sum
    is rounded the same way).  Returns {count: (Q, X) front} in units of
    1/SC, as front_dp does: every choice of one option per block with that
    total count has sum of Q <= Q' and sum of X >= X' for a point (Q', X')
    of the front.  The sums are exact 64-bit integers: each Q is below 2^46 and there are at
    most 16 blocks.
    nb: a number of X-buckets that no sum can reach."""
    import numpy as np
    cur = {0: np.full(nb, _NEGBIG, dtype=np.int64)}
    cur[0][0] = 0
    for opts in items:
        io = [(c, -((-Q) >> Q_SHIFT), X >> EX_SHIFT) for c, Q, X in opts]
        assert all(0 <= dq < (1 << 46) and 0 <= db < nb for c, dq, db in io)
        new = {}
        for k, a in cur.items():
            for c, dq, db in io:
                t = new.get(k + c)
                if t is None:
                    t = new[k + c] = np.full(nb, _NEGBIG, dtype=np.int64)
                if db == 0:
                    np.maximum(t, a + dq, out=t)
                else:
                    np.maximum(t[db:], a[:nb - db] + dq, out=t[db:])
        cur = new
    out = {}
    for k, a in cur.items():
        m = np.maximum.accumulate(a)
        idx = np.flatnonzero(a[1:] > m[:-1]) + 1
        pts = [(int(a[0]) << Q_SHIFT, 0)] if a[0] >= 0 else []
        pts += [(int(a[i]) << Q_SHIFT, int(i) << EX_SHIFT) for i in idx if a[i] >= 0]
        out[k] = pts
    return out


_PSI_OLD = {}


def psi_old(k, rho, m):
    key = (k, rho, m)
    if key not in _PSI_OLD:
        _PSI_OLD[key] = M.Psi_hi(N, k, rho, m, PSI_OLD_CELLS)
    return _PSI_OLD[key]


_FN = {}
_FP = {}


def flats_N(j, k1):
    if (j, k1) not in _FN:
        _FN[(j, k1)] = M.flats_N(N, j, k1)
    return _FN[(j, k1)]


def flats_P(j, k1):
    if (j, k1) not in _FP:
        _FP[(j, k1)] = M.flats_P(N, j, k1)
    return _FP[(j, k1)]


HALF_GLOBAL = (N * iv.log(ivq(M.R_N[N]) / N)).b      # (1/2) ln P(u) <= n ln(r_n / n)


class RCell:
    """Rigorous bounds in a cell (Lemma C of the note).  fine = 0: the
    dynamic programme of section 9.3.  fine = n > 0 (section 10.3): every
    range of partial sums is cut into n equal pieces, the mean interval of a
    whole block is cut in the same way, and the fronts are thinned by
    dense_dp."""

    def __init__(self, cell, fine=0):
        assert type(fine) is int and fine >= 0
        self.cell = cell
        self.fine = fine
        G = len(cell)
        gr = []
        for i, (s, a, b) in enumerate(cell):
            al, bu = neighbours(cell, i)
            assert 0 <= al <= a <= b <= bu <= 1 and s >= 1
            gr.append((s, a, b, al, bu))
        assert sum(g[0] for g in gr) == NF
        self.gr = gr
        xs = [(xf(a), xf(b), xf(al), xf(bu)) for s, a, b, al, bu in gr]
        self.Slo = Fr(1, 2) + sum(g[0] * t[0] for g, t in zip(gr, xs))
        self.Shi = Fr(1, 2) + sum(g[0] * t[1] for g, t in zip(gr, xs))
        shi_cell = -((-self.Shi.numerator * SC) // self.Shi.denominator)
        # ---- shape factor
        J = [J_hi(*g) for g in gr]
        tot = iv.mpf(0)
        for g, v in zip(gr, J):
            tot += g[0] * iv.mpf(v)
        self._Jtot = tot
        el = []
        for s, a, b, al, bu in gr:
            el += [E_hi(a, b) if s == 1 else E_hi(al, bu)] * s
        el.sort(reverse=True)
        self.rest = [mpf(0)]
        for v in el:
            self.rest.append((iv.mpf(self.rest[-1]) + iv.mpf(v)).b)
        # ---- partial picks, bottom sums, top products
        items = []
        self.Xbot = [Fr(0)] * (NF + 1)
        lnQ = [None] * (N + 1)
        part = []
        for (s, a, b, al, bu), (xa, xb, xal, xbu) in zip(gr, xs):
            opts = [(0, 0, 0)]
            info = {}
            for c in range(1, s):
                tl, th = trange(s, xa, xb, xal, xbu, c)
                if tl > th:
                    continue                     # no such choice of c elements
                cap = s * qf(b) - (s - c) * qf(al)
                pts = piece_points_lin(tl, th, fine) if fine else piece_points(tl, th)
                info[c] = (tl, th)
                for i in range(len(pts) - 1):
                    Q = min(c * qf(u_of_x_hi(pts[i + 1] / c)), cap)
                    opts.append((c, _up(Q), _dn(pts[i])))
            if fine:                             # the whole block, by pieces of s * mean
                pts = piece_points_lin(s * xa, s * xb, fine)
                for i in range(len(pts) - 1):
                    Q = min(s * qf(u_of_x_hi(pts[i + 1] / s)), s * qf(b))
                    opts.append((s, _up(Q), _dn(pts[i])))
            else:
                opts.append((s, _up(s * qf(b)), _dn(s * xa)))
            items.append(opts)
            part.append(info)
        self.front = (dense_dp(items, ((shi_cell >> EX_SHIFT) + 2)) if fine
                      else front_dp(items))
        acc, cnt = Fr(0), 0
        for (s, a, b, al, bu), (xa, xb, xal, xbu), info in zip(gr[::-1], xs[::-1], part[::-1]):
            for p in range(1, s):
                self.Xbot[cnt + p] = acc + (max(Fr(0), info[p][0]) if p in info else Fr(0))
            acc += s * xa
            cnt += s
            self.Xbot[cnt] = acc
        acc, cnt = iv.log(2), 1
        lnQ[1] = acc.b
        for (s, a, b, al, bu), info in zip(gr, part):
            for p in range(1, s):
                if p in info:
                    lnQ[cnt + p] = (acc + p * iv.log(ivq(qf(u_of_x_hi(info[p][1] / p))))).b
                else:                            # cannot happen for a non-empty cell
                    lnQ[cnt + p] = (acc + p * iv.log(2)).b
            acc = acc + s * iv.log(ivq(qf(b)))
            cnt += s
            lnQ[cnt] = acc.b
        self.lnQ = lnQ
        self._fnp = {}
        self._set_sigma(self.Slo, self.Shi)

    def _set_sigma(self, Slo, Shi):
        """Everything that depends on the bounds Slo <= Sigma <= Shi."""
        assert Fr(1, 2) <= Slo <= Shi
        self.Slo, self.Shi = Slo, Shi
        self.Shi_int = -((-Shi.numerator * SC) // Shi.denominator)
        self.half = min(((self._Jtot - N * iv.log(ivq(2 * Slo))) / 2).b, HALF_GLOBAL)
        self.lnXb = [None] + [
            (iv.log(ivq(self.Xbot[k] / Shi)).a if self.Xbot[k] > 0 else NEG)
            for k in range(1, NF + 1)]
        self.ln2Slo = iv.log(ivq(2 * Slo)).a
        self.lnSlo_hi = iv.log(ivq(Slo)).b
        self._psi = {}
        self._cov = {}
        self._f2 = {}

    def layer(self, lo, hi):
        """The same cell with the additional hypothesis lo <= Sigma <= hi
        (section 10.5 of the note): a copy in which Sigma_lo, Sigma_hi are
        replaced by max(Sigma_lo, lo), min(Sigma_hi, hi).  None if empty."""
        lo, hi = max(self.Slo, Fr(lo)), min(self.Shi, Fr(hi))
        if lo > hi:
            return None
        import copy
        rc = copy.copy(self)
        rc._set_sigma(lo, hi)
        return rc

    # ---- Lemma R in the cell
    def Psi(self, k, rho, m):
        key = (k, rho, m)
        if key not in self._psi:
            # Q min(m, rho - X / Shi), with numerators over the denominator Shi_int * SC
            S, best = self.Shi_int, 0
            for Q, X in self._near_max(k, 0, 0, rho, m):
                best = max(best, Q * min(m * S, rho * S - X))
            for Q, X in self._near_max(k - 1, 2 * SC, SC // 2, rho, m):
                best = max(best, (Q + 2 * SC) * min(m * S, rho * S - X - SC // 2))
            self._psi[key] = min(Fr(best, S * SC), psi_old(k, rho, m))
        return self._psi[key]

    def _near_max(self, k, dQ, dX, rho, m):
        """The points (Q, X) of the front of count k at which
        (Q + dQ) min(m S, rho S - X - dX) can be maximal.  For a short front:
        all of them.  For a long one the values are first computed in
        double precision; a point is dropped only if its floating value is
        below the largest one by more than 2^-30 of (Q_max + dQ) rho S, which
        exceeds the rounding error of the two values by a wide margin.  The
        filter is used in fine mode only: there Q is a multiple of 2^24 below
        2^70 and X a multiple of 2^53 below 2^68 (units of 1/SC), so every
        input except S is exactly representable, S has relative error 2^-53,
        and there are three operations.  The exact maximum over the points
        that are kept is then the exact maximum over the front."""
        pts = self.front.get(k, ())
        if not self.fine or len(pts) <= 24:
            return pts
        if k not in self._fnp:
            import numpy as np
            self._fnp[k] = (np.array([float(Q) for Q, X in pts]), np.array([float(X) for Q, X in pts]))
        import numpy as np
        Qa, Xa = self._fnp[k]
        Sf = float(self.Shi_int)
        v = (Qa + float(dQ)) * np.minimum(m * Sf, rho * Sf - Xa - float(dX))
        tol = (float(Qa.max()) + float(dQ)) * rho * Sf * 2.0 ** -30
        return [pts[i] for i in np.flatnonzero(v >= v.max() - tol)]

    def _flat2(self, k, m, rhs, rho):
        """Largest R^2 allowed by 2 g k + 2 R sqrt(Psi) <= rhs (None: no R)."""
        key = (k, m, rhs, rho)
        if key not in self._f2:
            slack = rhs - 2 * G_ * k
            self._f2[key] = None if slack < 0 else slack * slack / (4 * self.Psi(k, rho, m))
        return self._f2[key]

    def _single2(self, x):
        return None if x < 0 else x * x / self.Psi(1, 1, 1)

    def cov(self, j, k1):
        """(R_A, R2): the scenario 'largest class k1' is covered at level j
        for R <= R_A or R^2 <= R2 (schemes A, N, P of Theorem 4.2)."""
        key = (j, k1)
        if key not in self._cov:
            best = Fr(0)
            if 1 <= k1 <= N - j - 1:
                c = [self._single2(Fr(1, 2) - G_)] + [self._flat2(*f) for f in flats_N(j, k1)]
                if None not in c:
                    best = max(best, min(c))
            if 2 <= k1 <= N - j - 1:
                c = [self._single2(Fr(1, 2) - G_), self._single2(Fr(1, k1 + 1) - G_)] \
                    + [self._flat2(*f) for f in flats_P(j, k1)]
                if None not in c:
                    best = max(best, min(c))
            self._cov[key] = (M.R_A(N, j), best)
        return self._cov[key]

    def covered(self, j, k1, R):
        ra, r2 = self.cov(j, k1)
        return R <= ra or R * R <= r2

    # ---- Lemma E in the cell
    def ln_rho_star(self, j, k, R, Dk):
        """Interval for ln of exp(2 Delta/(k-1)) Q_j (4R^2/j)^j (upper data)."""
        return 2 * iv.mpf(Dk) / (k - 1) + iv.mpf(self.lnQ[j]) + j * iv.log(ivq(4 * R * R / j))

    def weight_ok(self, j, k, R, Dk):
        return self.lnXb[k] != NEG and self.lnXb[k] > self.ln_rho_star(j, k, R, Dk).b

    def light_ok(self, j, k, R, Dk, ln_K_lo, lower):
        lr = self.ln_rho_star(j, k, R, Dk)
        if not lt(lr, iv.log(ivq(Fr(1, N - k + 1)))):
            return False
        cls = ln_psibar_hi((iv.exp(lr) * ivq(self.Slo) / k).b)
        lnP = k * iv.mpf(cls) - N * iv.mpf(self.ln2Slo) + iv.mpf(self.rest[N - 1 - k])
        U = (lnP / 2 - iv.mpf(N) / 2 * iv.mpf(ln_K_lo)).b
        return lt(U, ivq(lower))

    @staticmethod
    def joint_ok(j, k, R, Dk, ln_K_lo, lower):
        """Lemma S' (no cell data): rho_C <= rho0 Q_j, rho0 = d^2 (F/j)^j."""
        if not 1 <= j <= N - k:
            return False
        lr0 = 2 * iv.mpf(Dk) / (k - 1) + j * iv.log(ivq(4 * R * R / j))
        if not lt(lr0 + j * iv.log(2), iv.log(ivq(Fr(1, N - k + 1)))):
            return False
        cls = ln_psibar_hi((iv.exp(lr0) / (2 * k)).b)
        lnP = (k * iv.mpf(cls) + k * iv.log(2) + (j - 1) * iv.mpf(M.ln_Phi_hi(N - k))
               + (N - k - j) * iv.mpf(M.ln_Phi_hi(N)))
        U = (lnP / 2 - iv.mpf(N) / 2 * iv.mpf(ln_K_lo)).b
        return lt(U, ivq(lower))

    def level_valid(self, j, R, Delta, ln_K_lo, lower):
        for k1 in range(1, N - j + 1):
            if self.covered(j, k1, R):
                continue
            if k1 < 2:
                return False
            if self.weight_ok(j, k1, R, Delta[k1]):
                continue
            if self.light_ok(j, k1, R, Delta[k1], ln_K_lo, lower):
                continue
            if self.joint_ok(j, k1, R, Delta[k1], ln_K_lo, lower):
                continue
            return False
        return True

    def bound(self, K):
        """Upper bound for ln prod v given prod t_i >= K."""
        return (iv.mpf(self.half) - iv.mpf(N) / 2 * iv.log(ivq(K))).b


def _up(fr):
    return -((-fr.numerator * SC) // fr.denominator)


def _dn(fr):
    return (fr.numerator * SC) // fr.denominator


def _K_of(Rs):
    return M.block_min_dp(M.repair(M.thresholds_from_R(N, Rs)))


_KA = {}


def K_A():
    if "K" not in _KA:
        _KA["K"] = _K_of({j: M.R_A(N, j) for j in range(1, N - 1)})
    return _KA["K"]


# ------------------------------------------------------------ shift lemma
def shift_mu(m, n=N):
    """Largest integer delta >= 1 with ceil(2 g delta) / delta >= 1/m,
    g = 1/(n+1); needs 2 g m < 1.  The inequality forces
    delta < m (n+1) / (n+1-2m), so the search is finite."""
    assert 1 <= m and 2 * m < n + 1
    best, top = 1, (m * (n + 1)) // (n + 1 - 2 * m) + 1
    for dl in range(1, top + 1):
        if dl <= m * (-((-2 * dl) // (n + 1))):
            best = dl
    return best


def shift_D(n=N):
    """{k: D(k)} for n - k < (n+1)/2.  Lemma SH of the note (section 10):
    an integer d that divides k of the speeds of a primitive counterexample
    to LRC(n) satisfies d <= D(k), given LRC(k'), k <= k' <= n-1.
    D(n) = 1 and D(k) = D(k+1) * shift_mu(n - k)."""
    out, cur, k = {}, 1, n - 1
    while 2 * (n - k) < n + 1:
        cur *= shift_mu(n - k, n)
        out[k] = cur
        k -= 1
    return out


class WasteShift:
    """Lemma F of the note together with Lemma SH: (k-1) ln d <= Delta'(k),
    Delta'(k) = min(Delta(k), (k-1) ln D(k)).  The inequality is not strict
    (Lemma SH gives d <= D(k)), which is why weight_ok is strict."""

    def __init__(self, T, D):
        self.base = M.Waste.refined(T, D)
        self.cap = {k: ((k - 1) * iv.log(dk)).b for k, dk in shift_D(N).items()}

    def delta(self, B, n):
        d = self.base.delta(B, n)
        return {k: (min(v, self.cap[k]) if k in self.cap else v) for k, v in d.items()}


def cap_f():
    """ln D(k) as floats, for fev."""
    D = shift_D(N)
    return {k: (math.log(D[k]) if k in D else 1e300) for k in range(2, N + 1)}


def check_stages(rc, waste, prior, lower, stages):
    """Rigorous re-check of a list of radius vectors in the cell rc, each
    stage justified from the previous one (as multistep.check_stage_list).
    A radius that fails is replaced by the previous one, so the returned
    number is always a proved upper bound for ln prod v, valid for every
    counterexample in the cell with ln prod v < prior and ln prod v >= lower
    whose product satisfies the divisibility hypotheses of `waste`."""
    Rs = {j: M.R_A(N, j) for j in range(1, N - 1)}
    K = K_A()
    B = min(iv.mpf(ivq(prior).b).b, rc.bound(K))
    for new in stages:
        if lt(B, ivq(lower)):
            break
        Delta = waste.delta(B, N)
        ln_K_lo = ln_lo(K)
        cur = {}
        for j in range(1, N - 1):
            R = max(Rs[j], Fr(new[j], GRID))
            for shrink in SHRINK:
                Rt = max(Rs[j], Fr(int(R * shrink * GRID), GRID))
                if Rt == Rs[j] or rc.level_valid(j, Rt, Delta, ln_K_lo, lower):
                    break
            else:
                Rt = Rs[j]
            cur[j] = Rt
        if cur != Rs:
            Rs = cur
            K = _K_of(Rs)
            B = min(B, rc.bound(K))
    return B


# ------------------------------------------------------ floating-point side
def _q(u):
    return 1 + 2 * u - u * u


def _x(u):
    return u * u / _q(u)


def _ell(u):
    return 2 * math.log(u) - N * math.log(_q(u)) if u > 0 else -1e300


_US = (N - 2 - math.sqrt((N - 2) ** 2 - 4 * (N - 1))) / (2 * (N - 1))
_ELLMAX = float(M.ln_Phi_hi(N))        # the same constant as the rigorous side
_g = 1.0 / (N + 1)
_RA = {j: float(M.R_A(N, j)) for j in range(1, N - 1)}
_ug = [_US * (i / 20000) ** 2 for i in range(1, 20001)]
_eg = [_ell(u) for u in _ug]
_xg = [_x(u) for u in _ug]
_LNPHI = {}


def _lnphi(m):
    if m not in _LNPHI:
        _LNPHI[m] = float(M.ln_Phi_hi(m))
    return _LNPHI[m]


def _phi_inv(y):
    i = bisect.bisect_right(_eg, y) - 1
    return 0.0 if i < 0 else _xg[i]


_ULO, _UHI = float(U_LO), float(U_HI)


def _E(lo, hi):
    if hi <= _ULO:
        return _ell(hi)
    return max(_ell(lo), _ell(hi)) if lo >= _UHI else _ELLMAX


def _J(s, a, b, al, bu):
    if s == 1:
        return _E(a, b)
    best = min(_E(al, bu), _ell(b) if b <= _ULO else _ELLMAX, float(FAR_C) + float(FAR_S) * _x(a))
    if bu <= float(UCA):
        best = min(best, _E(a, b))
    elif al >= float(UCB) and bu > al:
        la, lb, xa, xb = _ell(al), _ell(bu), _x(al), _x(bu)
        ch = lambda t: la + (lb - la) * (t - xa) / (xb - xa)
        best = min(best, max(ch(_x(a)), ch(_x(b))))
    return best


def _qx(xv):
    xv = min(xv, 0.5)
    return _q(min(1.0, (xv + math.sqrt(xv * (1 + 2 * xv))) / (1 + xv)))


_w = [0.75 ** i for i in range(N - 1)]
_ws = [[sum(_w[a:b]) for b in range(N)] for a in range(N)]
_lwp = [0.0]
for _v in _w:
    _lwp.append(_lwp[-1] + math.log(_v))
_Bf = [float(M.B(N, j)) for j in range(N)]


def _lnK(Rs):
    d = N - 1
    F = [0.0] + [max(_Bf[j], 4 * Rs[j] ** 2) for j in range(1, d)] + [_Bf[d]]
    F[d - 1] = max(F[d - 1], min(_Bf[d] - 1 / 3, 4 * (0.4 - _g) ** 2))
    for _ in range(10000):
        ch = False
        for i in range(1, d):
            if not F[i + 1] - F[i] > 0.75 * (F[i] - F[i - 1]) * (1 + 1e-12):
                F[i] = (F[i + 1] + 0.76 * F[i - 1]) / 1.76
                ch = True
        if not ch:
            break
    best = [0.0] + [None] * d
    for b in range(1, d + 1):
        m = None
        for a in range(b):
            val = best[a] + (_lwp[b] - _lwp[a]) + (b - a) * math.log((F[b] - F[a]) / _ws[a][b])
            if m is None or val < m:
                m = val
        best[b] = m
    return best[d]


_LNKA = _lnK(_RA)
_HALFG = N * math.log(float(M.R_N[N]) / N)
_PSIF = {}


def _psi_old_f(k, rho, m):
    key = (k, rho, m)
    if key not in _PSIF:
        _PSIF[key] = float(psi_old(k, rho, m))
    return _PSIF[key]


def bonus_f(D):
    fac = M.factor_small(D)
    return {k: sum(max((k - 1) * (e // k), e - e // k - 1) * math.log(p) for p, e in fac.items())
            for k in range(2, N + 1)}


def _pts_f(tl, th, fine):
    if fine:
        if th <= tl * 1.02 or th <= 0:
            return [tl, th]
        return [tl + (th - tl) * i / fine for i in range(fine + 1)]
    if th <= tl * 1.02 or th < 1e-9:
        return [tl, th]
    if tl > 0 and th / tl < 50:
        return [tl] + [tl * (th / tl) ** (i / NT) for i in range(1, NT)] + [th]
    return [tl] + [p for p in (th * 0.25 ** (NT - 1 - i) for i in range(NT - 1))
                   if tl < p < th] + [th]


def fev(cell, T, bon, prior, lower, want_stages=False, dcap=None, fine=0, sig=None, memo=None,
        info=None):
    """Floating-point version of the staged closure in a cell.  Returns the
    final bound, and the list of radius vectors (integers, in units of
    1/GRID, rounded down by 2 units) if want_stages.  dcap: ln D(k) of the
    shift lemma (cap_f()), or None for the waste inequality alone."""
    cell = tuple((s, float(a), float(b)) for s, a, b in cell)
    gr = []
    for i, (s, a, b) in enumerate(cell):
        al, bu = neighbours(cell, i)
        gr.append((s, a, b, float(al), float(bu)))
    Shi = 0.5 + sum(s * _x(b) for s, a, b, al, bu in gr)
    Slo = 0.5 + sum(s * _x(a) for s, a, b, al, bu in gr)
    Shi_cell = Shi
    if sig is not None:                    # a layer: sig[0] <= Sigma <= sig[1]
        Slo, Shi = max(Slo, sig[0]), min(Shi, sig[1])
    half = min(0.5 * (sum(s * _J(s, a, b, al, bu) for s, a, b, al, bu in gr)
                      - N * math.log(2 * Slo)), _HALFG)
    B = min(prior, half - N / 2 * _LNKA)
    stages = []
    if B < lower:
        return (B, stages) if want_stages else B
    lel = []
    for s, a, b, al, bu in gr:
        lel += [_E(a, b) if s == 1 else _E(al, bu)] * s
    lel.sort(reverse=True)
    rest = [0.0]
    for v in lel:
        rest.append(rest[-1] + v)
    items, part = [], []
    for s, a, b, al, bu in gr:
        opts, info = [(0, 0.0, 0.0)], {}
        xa, xb, xal, xbu = _x(a), _x(b), _x(al), _x(bu)
        for c in range(1, s):
            tl, th = trange(s, xa, xb, xal, xbu, c)
            if tl > th * (1 + 1e-12):
                continue
            info[c] = (tl, th)
            cap = s * _q(b) - (s - c) * _q(al)
            pts = _pts_f(tl, th, fine)
            for i in range(len(pts) - 1):
                opts.append((c, min(c * _qx(pts[i + 1] / c), cap), pts[i]))
        if fine:
            pts = _pts_f(s * xa, s * xb, fine)
            qb = s * _q(b)
            for i in range(len(pts) - 1):
                opts.append((s, min(s * _qx(pts[i + 1] / s), qb), pts[i]))
        else:
            opts.append((s, s * _q(b), s * xa))
        items.append(opts)
        part.append(info)
    frn = None
    if fine:
        import numpy as np
        fr = None
        if memo is not None and "frn" in memo:
            frn = memo["frn"]
        else:
            fi = dense_dp([[(c, int(Q * SC) + 1, int(X * SC)) for c, Q, X in opts]
                           for opts in items], int(Shi_cell * 2048) + 3)
            frn = {k: (np.array([Q / SC for Q, X in lst]), np.array([X / SC for Q, X in lst]))
                   for k, lst in fi.items() if lst}
            if memo is not None:
                memo["frn"] = frn
    else:
        fr = front_dp(items)
    Xbot = [0.0] * (NF + 1)
    acc, cnt = 0.0, 0
    for (s, a, b, al, bu), info in zip(gr[::-1], part[::-1]):
        for p in range(1, s):
            Xbot[cnt + p] = acc + (max(0.0, info[p][0]) if p in info else 0.0)
        acc += s * _x(a)
        cnt += s
        Xbot[cnt] = acc
    lnQ = [0.0] * (N + 1)
    acc, cnt = math.log(2), 1
    lnQ[1] = acc
    for (s, a, b, al, bu), info in zip(gr, part):
        for p in range(1, s):
            lnQ[cnt + p] = acc + p * math.log(_qx(info[p][1] / p) if p in info else 2.0)
        acc += s * math.log(_q(b))
        cnt += s
        lnQ[cnt] = acc
    psi = {}

    def Psi(k, rho, m):
        key = (k, rho, m)
        v = psi.get(key)
        if v is None and frn is not None:
            v = 0.0
            if k in frn:
                Qa, Xa = frn[k]
                v = float((Qa * np.minimum(m, rho - Xa / Shi)).max())
            if k - 1 in frn:
                Qa, Xa = frn[k - 1]
                v = max(v, float(((Qa + 2) * np.minimum(m, rho - (Xa + 0.5) / Shi)).max()))
            v = min(v, _psi_old_f(k, rho, m))
            psi[key] = v
        if v is None:
            v = 0.0
            for Q, X in fr.get(k, ()):
                t = Q * min(m, rho - X / Shi)
                if t > v:
                    v = t
            for Q, X in fr.get(k - 1, ()):
                t = (Q + 2) * min(m, rho - (X + 0.5) / Shi)
                if t > v:
                    v = t
            v = min(v, _psi_old_f(k, rho, m))
            psi[key] = v
        return v

    p1 = math.sqrt(Psi(1, 1, 1))

    def cov(j, k1):
        if k1 > N - j - 1:
            return _RA[j]
        R = (0.5 - _g) / p1
        for k, m, rhs, rho in flats_N(j, k1):
            sl = rhs - 2 * _g * k
            if sl <= 0:
                R = 0
                break
            r = sl / (2 * math.sqrt(Psi(k, rho, m)))
            if r < R:
                R = r
        best = max(_RA[j], R)
        if k1 >= 2:
            R = min(0.5 - _g, 1 / (k1 + 1) - _g) / p1
            for k, m, rhs, rho in flats_P(j, k1):
                sl = rhs - 2 * _g * k
                if sl <= 0:
                    R = 0
                    break
                r = sl / (2 * math.sqrt(Psi(k, rho, m)))
                if r < R:
                    R = r
                if R <= best:
                    break
            best = max(best, R)
        return best

    covt = {j: sorted((cov(j, k1), k1) for k1 in range(1, N - j + 1)) for j in range(1, N - 1)}
    if info is not None:                   # the bound when every class is excluded
        info["floor"] = half - N / 2 * _lnK({j: max(_RA[j], cov(j, 1)) for j in range(1, N - 1)})
    lnXb = [None] + [(math.log(Xbot[k] / Shi) if Xbot[k] > 0 else -1e300)
                     for k in range(1, NF + 1)]
    Rs = dict(_RA)
    lnK = _LNKA
    for _ in range(300):
        lr = {}
        for k in range(2, N):
            y = (2 * (lower + N / 2 * lnK) + N * math.log(2 * Slo) - rest[N - 1 - k]) / k
            cap = math.log(1 / (N - k + 1)) - 1e-9
            if y >= _ELLMAX:
                v = cap
            else:
                xv = _phi_inv(y)
                v = min(math.log(k * xv / Slo) if xv > 0 else -1e300, cap)
            lr[k] = max(v, lnXb[k])
        new = {}
        for j in range(1, N - 1):
            mval = 1.0
            for c, k1 in covt[j]:
                if c >= mval:
                    break
                v = c
                if k1 >= 2:
                    L = lr[k1] - lnQ[j]
                    if j <= N - k1:                       # Lemma S' (shape-free)
                        y = (2 * (lower + N / 2 * lnK) - k1 * math.log(2)
                             - (j - 1) * _lnphi(N - k1) - (N - k1 - j) * _lnphi(N)) / k1
                        cap = math.log(1 / (N - k1 + 1)) - j * math.log(2) - 1e-9
                        if y >= _ELLMAX:
                            L0 = cap
                        else:
                            xv = _phi_inv(y)
                            L0 = min(math.log(2 * k1 * xv) if xv > 0 else -1e300, cap)
                        L = max(L, L0)
                    dl = (B - T + bon[k1]) / (k1 - 1)
                    if dcap is not None and dcap[k1] < dl:
                        dl = dcap[k1]
                    L -= 2 * dl
                    if L > -1e200:
                        e = 0.5 * math.sqrt(j * math.exp(L / j)) if L / j < 50 else 1.0
                        if e > v:
                            v = e
                if v < mval:
                    mval = v
            new[j] = max(Rs[j], mval)
        same = all(new[j] <= Rs[j] + 1e-12 for j in new)
        Rs = new
        if not same:
            stages.append({j: max(0, int(Rs[j] * GRID) - 2) for j in Rs})
            lnK = _lnK({j: max(_RA[j], stages[-1][j] / GRID) for j in Rs})
            B = min(B, half - N / 2 * lnK)
        if same or B < lower - 0.5:
            break
    return (B, stages) if want_stages else B


# ------------------------------------------------------------- cover trees
C0, WL = 0.02, 0.03


def _tau(u):
    return math.log(u + C0) + WL * (math.log(u) if u > 1e-70 else -161.2)


def _nice(th, a, b):
    """A dyadic rational with a 16-bit mantissa near th, strictly inside (a, b)."""
    m, e = math.frexp(th)
    r = Fr(round(m * 65536), 65536) * Fr(2) ** e
    return r if a < r < b else (a + b) / 2


def choose_split(cell):
    """Heuristic choice of the next split (floats; any choice is valid)."""
    best = None
    for i, (s, a, b) in enumerate(cell):
        fa, fb = float(a), float(b)
        if b > a:
            w = (_tau(fb) - _tau(fa)) * (1 + 0.15 * s)
            if best is None or w > best[0]:
                best = (w, "m", i)
        if s > 1:
            al, bu = neighbours(cell, i)
            w = ((_tau(float(bu)) - _tau(fb)) + (_tau(fa) - _tau(float(al)))) * (1 + 0.15 * s) * 0.5
            if best is None or w > best[0]:
                best = (w, "r", i)
    if best is None:
        return None
    _, ty, i = best
    if ty == "r":
        return ("r", i)
    s, a, b = cell[i]
    fa, fb = float(a), float(b)
    lo, hi = fa, fb
    t = (_tau(fa) + _tau(fb)) / 2
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _tau(mid) < t else (lo, mid)
    return ("m", i, _nice((lo + hi) / 2, a, b))


class Limit(Exception):
    pass


def search(T, D, prior, lower, limit=20000, margin=0.02, cell=ROOT, count=None, shift=False,
           fine=0):
    """Depth-first search for a cover of `cell` by cells in which the
    floating-point closure ends below lower - margin.  Returns the tree:
    ["L"] | ["m", i, "num/den", tree_hi, tree_lo] | ["r", i, tree]."""
    bon = bonus_f(D)
    cap = cap_f() if shift else None
    count = count if count is not None else [0]

    def rec(c):
        count[0] += 1
        if count[0] > limit:
            raise Limit()
        if fev(c, T, bon, prior, lower, dcap=cap, fine=fine) < lower - margin:
            return ["L"]
        sp = choose_split(c)
        if sp is None:
            raise Limit()
        if sp[0] == "r":
            return ["r", sp[1], rec(split_rank(c, sp[1]))]
        hi, lo = split_mean(c, sp[1], sp[2])
        return ["m", sp[1], str(sp[2]), None if hi is None else rec(hi),
                None if lo is None else rec(lo)]

    old = sys.getrecursionlimit()
    sys.setrecursionlimit(100000)
    try:
        return rec(cell)
    finally:
        sys.setrecursionlimit(old)


def leaves(tree, cell=ROOT):
    """The cells at the leaves of a cover tree.  The tree is replayed with
    split_mean and split_rank, so the leaves cover `cell` by construction.
    Block indices must be integers in range: a negative index would be
    accepted by Python's slicing and build a wrong cell."""
    out, stack = [], [(tree, cell)]
    while stack:
        t, c = stack.pop()
        if t[0] == "L":
            assert len(t) == 1
            out.append(c)
        elif t[0] == "r":
            assert len(t) == 3 and type(t[1]) is int and 0 <= t[1] < len(c), "bad block index"
            stack.append((t[2], split_rank(c, t[1])))
        elif t[0] == "m":
            assert len(t) == 5 and type(t[1]) is int and 0 <= t[1] < len(c), "bad block index"
            hi, lo = split_mean(c, t[1], Fr(t[2]))
            # a_g < th < b_g, so one of the two children contains a profile
            assert hi is not None or lo is not None, "both children empty"
            for child, sub in ((hi, t[3]), (lo, t[4])):
                assert (child is None) == (sub is None), "tree does not match the split"
                if child is not None:
                    stack.append((sub, child))
        else:
            raise ValueError(t[0])
    return out


_WASTE = {}
LAYER_COUNTS = (2, 4, 8)


def layer_edges(lo, hi, nl):
    """nl + 1 rationals from lo to hi (the end points exact), in geometric
    progression up to rounding; any increasing sequence would do."""
    flo, fhi = float(lo), float(hi)
    mid = [Fr(flo * (fhi / flo) ** (i / nl)) for i in range(1, nl)]
    out = [Fr(lo)] + [m for m in mid if lo < m < hi] + [Fr(hi)]
    return sorted(set(out))


def fev_layers(cell, T, bon, prior, lower, dcap=None, fine=0, counts=LAYER_COUNTS, give_up=8.0,
               info=None):
    """Floating point: the smallest number of layers (1, then `counts`) with
    which every layer of the cell closes below lower; None if none does.
    info (a dict) receives the bound B of the cell without layers and its
    floor."""
    memo = {}
    info = {} if info is None else info
    if "B" in info:                        # already computed by the caller
        B = info["B"]
    else:
        B = fev(cell, T, bon, prior, lower, dcap=dcap, fine=fine, memo=memo, info=info)
        info["B"] = B
        info.setdefault("floor", B)        # the closure ended before the floor was needed
    if B < lower:
        return 1
    if B > lower + give_up:
        return None
    if B > lower + 1.5:                    # few layers will not do
        counts = counts[-1:]
    gr = [(s, float(a), float(b)) for s, a, b in cell]
    Shi = 0.5 + sum(s * _x(b) for s, a, b in gr)
    Slo = 0.5 + sum(s * _x(a) for s, a, b in gr)
    for nl in counts:
        ed = [float(e) for e in layer_edges(Fr(Slo), Fr(Shi), nl)]
        if all(fev(cell, T, bon, prior, lower, dcap=dcap, fine=fine, sig=(ed[i], ed[i + 1]),
                   memo=memo) < lower for i in range(len(ed) - 1)):
            return nl
    return None


def verify_leaf(args):
    """Rigorous check of one leaf: True iff the proved bound is < lower."""
    cell, T, D, prior, lower = args[:5]
    shift = len(args) > 5 and args[5]
    fine = args[6] if len(args) > 6 else 0
    layers = args[7] if len(args) > 7 else 0
    rc = RCell(cell, fine)
    if (T, D, shift) not in _WASTE:
        _WASTE[(T, D, shift)] = WasteShift(T, D) if shift else M.Waste.refined(T, D)
    waste = _WASTE[(T, D, shift)]
    memo = {}

    def closes(r, sig):
        B = min(iv.mpf(ivq(prior).b).b, r.bound(K_A()))
        if lt(B, ivq(lower)):
            return True
        _, stages = fev(cell, float(T), bonus_f(D), float(prior), float(lower), want_stages=True,
                        dcap=cap_f() if shift else None, fine=fine, sig=sig, memo=memo)
        return lt(check_stages(r, waste, prior, lower, stages), ivq(lower))

    if closes(rc, None):
        return True
    # Layers (section 10.5): Sigma lies in one of the intervals [e_i, e_{i+1}],
    # which cover [Sigma_lo, Sigma_hi]; the leaf passes if every layer closes.
    for nl in LAYER_COUNTS:
        if nl > layers:
            break
        ed = layer_edges(rc.Slo, rc.Shi, nl)
        assert ed[0] == rc.Slo and ed[-1] == rc.Shi and all(x < y for x, y in zip(ed, ed[1:]))
        if all(closes(rc.layer(ed[i], ed[i + 1]), (float(ed[i]), float(ed[i + 1])))
               for i in range(len(ed) - 1)):
            return True
    return False


def verify_step(tree, T, D, prior, lower, pool=None, sample=None, shift=False, fine=0, layers=0):
    """All leaves of the tree pass.  Returns (ok, number of leaves, failures)."""
    cells = leaves(tree)
    if sample is not None:
        cells = cells[::max(1, len(cells) // sample)]
    args = [(c, T, D, prior, lower, shift, fine, layers) for c in cells]
    res = pool.map(verify_leaf, args, chunksize=8) if pool else list(map(verify_leaf, args))
    bad = [c for c, r in zip(cells, res) if not r]
    return not bad, len(cells), bad


# ---------------------------------------------------------------- certificates
CERT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cells_cert")


def cert_path(name):
    return os.path.join(CERT_DIR, name + ".json.gz")


def load_cert(name):
    with gzip.open(cert_path(name), "rt") as f:
        return json.load(f)


def save_cert(name, cert):
    os.makedirs(CERT_DIR, exist_ok=True)
    with gzip.open(cert_path(name), "wt") as f:
        json.dump(cert, f, separators=(",", ":"))


def prior_flag_ok():
    """M.PRIOR_FLAG is an upper bound for the plain flag bound
    n ln(r_n / n) - (n/2) ln K_n, with K_n the exact constant of flag_n.py."""
    from flag_n import flag_constants
    return lt(M.ln_bound_hi(N, flag_constants(N)[0]), ivq(M.PRIOR_FLAG))


def verify_cert(name, pool=None, sample=None, log=None):
    """Theorem C'' for the certificate `name`: the chain starts at the plain
    flag bound, each step's lower value is the next prior, the last lower
    value is T, and every leaf of every cover passes.  Returns True/False."""
    cert = load_cert(name)
    T, D = Fr(cert["T"]), int(cert["D"])
    assert D in (M.LCM18, M.D7, M.D74)
    assert int(cert.get("pieces", 0)) >= 0 and int(cert.get("layers", 0)) >= 0
    assert prior_flag_ok()
    cur = M.PRIOR_FLAG
    ok = True
    for st in cert["steps"]:
        prior, lower = Fr(st["prior"]), Fr(st["lower"])
        assert prior == cur and T <= lower < prior
        good, nl, bad = verify_step(st["tree"], T, D, prior, lower, pool, sample,
                                    shift=bool(cert.get("shift", False)),
                                    fine=int(cert.get("pieces", 0)),
                                    layers=int(cert.get("layers", 0)))
        if log:
            log(prior, lower, nl, good)
        ok = ok and good
        cur = lower
    return ok and cur == T


def gate_target_hi(name):
    cert = load_cert(name)
    return (ivq(Fr(cert["T"])) - iv.log(int(cert["D"]))).b


def main(argv):
    import multiprocessing as mp
    names = argv or sorted(f[:-8] for f in os.listdir(CERT_DIR) if f.endswith(".json.gz"))
    facts = check_shape_facts()
    print("facts about ell:", facts)
    assert all(facts.values())
    with mp.Pool() as pool:
        for name in names:
            cert = load_cert(name)
            print(f"certificate '{name}': T = {cert['T']}, D = {cert['D']}")
            ok = verify_cert(name, pool, log=lambda p, l, nl, g: print(
                f"  prior {float(p):.4f} -> lower {float(l):.4f}: {nl} cells  "
                f"{'ok' if g else 'FAILS'}", flush=True))
            print(f"  closes: {ok};  gate target T - ln D < {float(gate_target_hi(name)):.6f}")


if __name__ == "__main__":
    main(sys.argv[1:])
