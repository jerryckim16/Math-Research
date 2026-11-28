"""Tests for notes/lonely-runner/general-n-all.md (Lemma P, Lemma P+,
Theorem P, Theorem A).

Run from this directory:  python3 -m pytest -q test_all.py

Negative controls: the proof procedure fails one step above B_P(n), and
with a composite modulus (Bonfioli's example); a corrupted witness is
rejected; alpha = 39/20 and alpha = 241/124 (non-strict) are reported as
not covered for all n; the tail check rejects a sieve range that is too
short and alpha = 2.
"""
import os
import subprocess
import sys
from fractions import Fraction
from itertools import combinations

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import primepair as pp  # noqa: E402
from lonely import check_witness, find_witness  # noqa: E402
import check_matching as cm  # noqa: E402

BIG = pp.DEFAULT_L


@pytest.fixture(scope="module")
def big_sieve():
    return pp.sieve(2 * BIG + 2)


def largest_prime_brute(x):
    while not pp.is_prime_trial(x):
        x -= 1
    return x


def test_sieve_and_largest_prime():
    s = pp.sieve(20000)
    assert all(bool(s[k]) == pp.is_prime_trial(k) for k in range(20001))
    for n, P in pp.largest_primes_upto(3000):
        assert P == largest_prime_brute(2 * n + 1)


def test_theorem_D_recovered():
    # 2n+1 prime  =>  B_P(n) = 2n (Bonfioli's Theorem D), for n >= 2
    for n, P in pp.largest_primes_upto(5000):
        if n >= 2 and P == 2 * n + 1:
            assert pp.bound_P(n, P) == 2 * n


def _sets_with_max(n, M):
    for rest in combinations(range(1, M), n - 1):
        yield rest + (M,)


def test_lemmas_P_exhaustive():
    """For n <= 8, every prime P <= 2n+1 and every M in the range of Lemma P
    or Lemma P+, the proof yields a witness for every n-set with max M, and
    lonely.check_witness confirms it."""
    steps = {}
    total = 0
    for n in range(2, 9):
        for P in range(n + 2, 2 * n + 2):
            if not pp.is_prime_trial(P):
                continue
            for M in range(n + 1, 2 * n + 1):
                A = M // 2
                inP = n + 2 + A <= P
                inPplus = (A == P - n - 1 and M >= n + 2)
                if not (inP or inPplus):
                    continue
                for V in _sets_with_max(n, M):
                    r = pp.proof_witness(V, P)
                    assert r is not None, (V, P)
                    t, step = r
                    assert check_witness(V, t), (V, P, t, step)
                    steps[step] = steps.get(step, 0) + 1
                    total += 1
    assert total > 10000
    # Lemma P+ step (iii) is really used
    assert steps.get("u", 0) > 0 and steps.get("pair", 0) > 0 and steps.get("top", 0) > 0


def test_theorem_P_window_exhaustive():
    """For n <= 11, every n-subset of [1, B_P(n)] gets a witness from the proof."""
    count = 0
    for n, P in pp.largest_primes_upto(11):
        B = pp.bound_P(n, P)
        if B < 1:
            continue
        for V in combinations(range(1, B + 1), n):
            r = pp.proof_witness(V, P)
            assert r is not None and check_witness(V, r[0]), (V, P)
            count += 1
    assert count > 100000


def test_negative_control_one_above_bound():
    """One step above B_P(n) the case split fails on some set (n = 7, 10, 13,
    where n < B_P(n) + 1 <= 2n).  Those sets are still lonely (the conjecture is
    known for these n): it is the proof that stops, as it should."""
    seen = 0
    for n, P in pp.largest_primes_upto(13):
        B = pp.bound_P(n, P)
        if n in (4, 12) or B + 1 <= n or B >= 2 * n:   # n = 12 skipped for time
            continue
        bad = [V for V in _sets_with_max(n, B + 1) if pp.proof_witness(V, P) is None]
        assert bad, n
        assert find_witness(list(bad[0]))[0]
        seen += 1
    assert seen >= 3


def test_negative_control_composite_modulus():
    # Bonfioli's composite example (general-n.md, §2): m = 7, N = 15
    V = (1, 2, 4, 5, 6, 7, 8)
    assert pp.proof_witness(V, 15) is None
    assert find_witness(list(V))[0]            # lonely, but not by this proof
    # and a prime that is too small: hypotheses fail
    assert pp.proof_witness((1, 2, 3, 4, 5, 6, 7, 9, 10, 13), 13) is None


def test_negative_control_corrupted_witness():
    V = (1, 2, 3, 5, 6, 8, 9)
    n, P = 7, 13
    t, _ = pp.proof_witness(V, P)
    assert check_witness(V, t)
    assert not check_witness(V, Fraction(1, P))   # ||1/13|| < 1/8
    assert not check_witness(V, Fraction(0))


def test_lemma_P_matching_is_a_lemma_C_matching():
    """s -> P - s is a matching of G(n, 2P-2n-3) (Lemma C), accepted by the
    independent checker; and 2P-2n-3 <= M*(n) in the Lemma C scan file."""
    scan = {}
    for line in open(os.path.join(pp.RESULTS, "matchcrit_scan_1_12000.txt")):
        n, Ms, _ = (int(x) for x in line.split())
        scan[n] = Ms
    for n, P in pp.largest_primes_upto(12000):
        M = 2 * P - 2 * n - 3
        if not (n + 1 <= M <= 2 * n):
            continue
        assert M <= scan[n], n
        if n <= 1500:
            pairs = {s: P - s for s in range(1, M // 2 + 1)}
            ok, why = cm.check_certificate(n, M, pairs)
            assert ok, (n, why)


def test_theorem_A_193(big_sieve):
    r = pp.all_n_report(193, 100, BIG, big_sieve)
    assert r["tail_ok"] and not r["uncovered"]
    assert r["P_fails"][-1][0] == 679 and len(r["P_fails"]) == 57


def test_theorem_A_19435_and_strict(big_sieve):
    r = pp.all_n_report(3887, 2000, BIG, big_sieve)
    assert r["tail_ok"] and not r["uncovered"]
    r = pp.all_n_report(241, 124, BIG, big_sieve, strict=True)
    assert r["tail_ok"] and not r["uncovered"]


def test_negative_controls_alpha(big_sieve):
    r = pp.all_n_report(39, 20, BIG, big_sieve)
    assert [x[0] for x in r["uncovered"]] == [94, 124]
    r = pp.all_n_report(241, 124, BIG, big_sieve)            # non-strict
    assert [x[0] for x in r["uncovered"]] == [124]
    assert not pp.tail_check(193, 100, 100000)                # sieve too short
    assert not pp.tail_check(2, 1, BIG)                       # alpha = 2
    assert pp.tail_check(199, 100, BIG)


def test_lemma_C_certificates_for_small_exceptions(tmp_path):
    """Regenerate and independently re-check the Lemma C certificates for the
    n that Theorem A (alpha = 1.9435) takes from the Lemma C scan."""
    exe = str(tmp_path / "matchcrit")
    subprocess.run(["gcc", "-O2", "-o", exe, os.path.join(HERE, "..", "matchcrit.c")], check=True)
    r = pp.all_n_report(3887, 2000, 2000)
    ns = r["by_source"]["LemmaC"]
    assert len(ns) == 55
    for n in ns:
        M = 3887 * n // 2000
        out = subprocess.run([exe, "cert", str(n), str(M)], capture_output=True, text=True, check=True).stdout
        pairs = {}
        for line in out.splitlines():
            parts = line.split()
            if len(parts) == 2 and parts[0].isdigit():
                pairs[int(parts[0])] = int(parts[1])
        ok, why = cm.check_certificate(n, M, pairs)
        assert ok, (n, M, why)
