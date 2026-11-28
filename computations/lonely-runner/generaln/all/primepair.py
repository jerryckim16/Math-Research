"""Prime pairing for speeds below 2n (notes/lonely-runner/general-n-all.md).

Lemma P.  Let V be a set of n distinct positive integers with max M.  If a
prime P satisfies  n + 2 + floor(M/2) <= P <= 2n + 2,  then V is lonely.

Lemma P+.  If a prime P <= 2n + 1 satisfies floor(M/2) = P - n - 1 and
n + 2 <= M <= 2n, then V is lonely.

Theorem P (both lemmas with P = the largest prime <= 2n+1).  Every n-set
with v_n <= B_P(n) is lonely, where
    B_P(n) = min(2n, 2P - 2n - 1)   if 2P >= 3n + 4,
    B_P(n) = 2P - 2n - 3            otherwise.

Everything here is exact integer arithmetic.  Contents:

  * sieve / largest prime                        (sieve, prev_prime_table)
  * B_P(n)                                       (bound_P)
  * the proof of Lemmas P and P+ as a procedure  (proof_witness): returns the
    witness the proof produces, re-checked by lonely.check_witness in tests
  * the scan behind Theorem A: for alpha = a/b, the n <= L where
    floor(alpha n) > B_P(n), and how the computed small-n data cover them
    (scan_alpha, small_n_bounds, all_n_report)
  * the tail n > L (tail_check): exact check of the inequalities that let
    Dusart's or Schoenfeld's prime-in-short-interval theorem finish the proof.

Usage:
    python3 primepair.py alpha a b [L] [strict]   # Theorem A, alpha = a/b
                                            # (strict: v_n < alpha n)
    python3 primepair.py nP a b [L]         # last n <= L where Theorem P fails
    python3 primepair.py table [L]          # n_P(alpha) for a list of alpha
"""
import os
import sys
from fractions import Fraction
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..", "results")

DEFAULT_L = 5_000_000          # sieve covers 2n+2 for n <= L


# ---------------------------------------------------------------- primes
def sieve(N):
    """bytearray s with s[k] = 1 iff k is prime, 0 <= k <= N."""
    s = bytearray([1]) * (N + 1)
    s[0] = 0
    if N >= 1:
        s[1] = 0
    p = 2
    while p * p <= N:
        if s[p]:
            s[p * p::p] = bytes(len(range(p * p, N + 1, p)))
        p += 1
    return s


def is_prime_trial(k):
    """Independent primality test by trial division (for tests)."""
    if k < 2:
        return False
    d = 2
    while d * d <= k:
        if k % d == 0:
            return False
        d += 1
    return True


def largest_primes_upto(L, s=None):
    """Generator of (n, P) for n = 1..L, P = largest prime <= 2n+1."""
    if s is None:
        s = sieve(2 * L + 2)
    P = 3
    for n in range(1, L + 1):
        top = 2 * n + 1
        # P is nondecreasing in n; advance to the largest prime <= top
        q = top
        while q > P and not s[q]:
            q -= 1
        if q > P:
            P = q
        yield n, P


def bound_P(n, P):
    """B_P(n) for a prime P <= 2n+1 (normally the largest one)."""
    if 2 * P >= 3 * n + 4:
        return min(2 * n, 2 * P - 2 * n - 1)
    return 2 * P - 2 * n - 3


# ------------------------------------------- the proof, as a procedure
def proof_witness(V, P):
    """Follow the proofs of Lemma P / Lemma P+ for the n-set V and prime P.

    Returns (t, step) with t a Fraction, or None if the hypotheses fail or
    the case split does not produce a witness (which the lemmas say cannot
    happen when the hypotheses hold).  Steps:
      'small'  M <= n, V = [1, n], t = 1/(n+1)
      'top'    some j in (M/2, n+1] missing, t = 1/j            (Lemma A)
      'pair'   s, P-s both missing, t = c/P, c = s^-1 mod P      (Lemma B)
      'u'      (P+ only) u = P - M missing, Lemma B for (u, P), N = 2P - M
    """
    V = sorted(set(V))
    n = len(V)
    S = set(V)
    M = V[-1]
    A = M // 2
    if M <= n:
        return Fraction(1, n + 1), "small"
    plus = (A == P - n - 1)
    if plus:
        if not (P <= 2 * n + 1 and n + 2 <= M <= 2 * n):
            return None
    elif not (n + 2 + A <= P <= 2 * n + 2):
        return None
    for j in range(A + 1, n + 2):                 # step (i)
        if j not in S:
            return Fraction(1, j), "top"
    for s in range(1, A + 1):                     # step (ii)
        t = P - s
        if s not in S and t not in S and gcd(s, P) == 1:
            return Fraction(pow(s, -1, P), P), "pair"
    if plus:                                      # step (iii)
        u = P - M
        N = u + P
        if 1 <= u and u not in S and gcd(u, P) == 1 and M < N <= 2 * n + 2:
            return Fraction(pow(u, -1, N), N), "u"
    return None


# ------------------------------------------------- small-n computed data
def small_n_bounds():
    """Computed upper limits from general-n.md / general-n-explicit.md.

    Returns dict n -> (B, source): every n-set with v_n <= B is lonely
    (computed).  Sources:
      'DW'      full dense window [1,2n], dwsolve, n <= 51
      'DW195'   window [1, floor(1.95 n)], dwsolve, n = 58, 59, 60
      'LemmaC'  M*(n) of the matching criterion, n <= 12000
      'F14'     2n - 14 (matching criterion at fixed deficiency), 12001..28560
    """
    out = {1: (2, "trivial")}       # one speed v: t = 1/(2v) works
    for name in ("dw_full_m2_47.txt", "dw_full_m48_plus.txt"):
        for line in open(os.path.join(RESULTS, name)):
            if line.startswith("m=") and "result=DW_HOLDS" in line:
                m = int(line.split()[0][2:])
                assert "H=%d " % (2 * m) in line and "K=%d " % (m + 1) in line
                out[m] = (2 * m, "DW")
    for line in open(os.path.join(RESULTS, "matchcrit_scan_1_12000.txt")):
        n, Ms, _ = (int(x) for x in line.split())
        if n not in out or out[n][0] < Ms:
            out[n] = (Ms, "LemmaC")
    for line in open(os.path.join(RESULTS, "window_195_100_extra.txt")):
        if line.startswith("m=") and "result=DW_HOLDS" in line:
            m = int(line.split()[0][2:])
            H = int(line.split()[1][2:])
            assert H == 195 * m // 100
            if out[m][0] < H:
                out[m] = (H, "DW195")
    txt = open(os.path.join(RESULTS, "matchcrit_fixed14_12001_28560.txt")).read()
    assert "SUMMARY F=14 n=12001..28560 tested=16560 fails=0" in txt
    for n in range(12001, 28561):
        out[n] = (2 * n - 14, "F14")
    return out


# ------------------------------------------------------------ the scans
def need_of(a, b, n, strict=False):
    """Largest v_n to be covered: floor(an/b), or the largest integer < an/b."""
    return (a * n - 1) // b if strict else a * n // b


def scan_alpha(a, b, L=DEFAULT_L, s=None, strict=False):
    """List of (n, need, B_P(n)) for n <= L with need > B_P(n)."""
    fails = []
    for n, P in largest_primes_upto(L, s):
        need = need_of(a, b, n, strict)
        if need > bound_P(n, P):
            fails.append((n, need, bound_P(n, P)))
    return fails


def tail_check(a, b, L=DEFAULT_L):
    """Exact check of the inequalities used for n > L (note, §4).

    For n > L put x = n + 1 + floor(floor(an/b)/2), an integer with
    n + 1 <= x <= n + 1 + c n, c = a/(2b).  We check:
      (1) L + 2 >= 3.8e6 and L + 2 > 2010760, so x is above the thresholds
          of Dusart's Prop. 6.8 (396738; his written proof covers x >= 3.8e6)
          and of Schoenfeld's theorem (2010759.9);
      (2) e^15 < L + 2 (exactly, from e < 2.71829), so ln x > 15 and
          1/(25 ln^2 x) < 1/5625;
      (3) for d = 1/16597 and d = 1/5625:  c < 1 and d (1 + c) <= 1 - c.
    (3) gives x (1 + d) <= n(1 + c)(1 + d) + (1 + d) <= 2n + 2, so either
    theorem yields a prime P with x < P <= 2n + 2, i.e. P >= n + 2 +
    floor(floor(an/b)/2), and Lemma P applies to every M <= floor(an/b).
    Returns True iff (1)-(3) hold.
    """
    c = Fraction(a, 2 * b)
    e_up = Fraction(271829, 100000)               # e < 2.71829
    if not e_up ** 15 < L + 2:                    # so ln x > 15 for x >= L+2
        return False
    if not (L + 2 >= 3_800_000 and L + 2 > 2_010_760):
        return False
    if not c < 1:
        return False
    for d in (Fraction(1, 16597), Fraction(1, 5625)):
        if not d * (1 + c) <= 1 - c:
            return False
        if not d <= 1:
            return False
    return True


def all_n_report(a, b, L=DEFAULT_L, s=None, strict=False):
    """Theorem A for alpha = a/b: which n are proved by Theorem P, which by
    the computed small-n data, and which are not covered."""
    fails = scan_alpha(a, b, L, s, strict)
    small = small_n_bounds()
    by_source, uncovered = {}, []
    for n, need, bp in fails:
        if n in small and small[n][0] >= need:
            by_source.setdefault(small[n][1], []).append(n)
        else:
            uncovered.append((n, need, bp, small.get(n)))
    return {
        "alpha": (a, b), "L": L, "P_fails": fails, "by_source": by_source,
        "uncovered": uncovered, "tail_ok": tail_check(a, b, L),
    }


def main(argv):
    strict = "strict" in argv
    argv = [x for x in argv if x != "strict"]
    if len(argv) >= 4 and argv[1] in ("alpha", "nP"):
        a, b = int(argv[2]), int(argv[3])
        L = int(argv[4]) if len(argv) > 4 else DEFAULT_L
        if argv[1] == "nP":
            f = scan_alpha(a, b, L)
            print("alpha=%d/%d L=%d P_fails=%d last=%s" % (a, b, L, len(f), f[-1] if f else None))
            return
        r = all_n_report(a, b, L, strict=strict)
        f = r["P_fails"]
        print("alpha = %d/%d (%s), sieve range n <= %d" % (
            a, b, "v_n < alpha n" if strict else "v_n <= alpha n", L))
        print("Theorem P fails at %d values of n <= L; largest: %s" % (len(f), f[-1][0] if f else None))
        for src, ns in sorted(r["by_source"].items()):
            print("  covered by %-7s %4d values: %s" % (src, len(ns), ns if len(ns) <= 30 else ns[:15] + ["..."] + ns[-5:]))
        print("  NOT covered: %s" % [x[0] for x in r["uncovered"]])
        print("tail n > L (Dusart / Schoenfeld inequalities): %s" % r["tail_ok"])
        print("RESULT alpha=%d/%d: %s" % (a, b, "ALL n COVERED" if not r["uncovered"] and r["tail_ok"] else "NOT ALL n"))
        return
    if len(argv) >= 2 and argv[1] == "table":
        L = int(argv[2]) if len(argv) > 2 else DEFAULT_L
        s = sieve(2 * L + 2)
        for a, b in ((147, 100), (3, 2), (8, 5), (17, 10), (9, 5), (19, 10), (193, 100),
                     (3887, 2000), (39, 20), (197, 100), (99, 50), (199, 100)):
            f = scan_alpha(a, b, L, s)
            print("alpha=%d/%d=%.4f  P_fails=%d  n_P=%d  tail_ok=%s" % (
                a, b, a / b, len(f), (f[-1][0] + 1) if f else 1, tail_check(a, b, L)))
        return
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
