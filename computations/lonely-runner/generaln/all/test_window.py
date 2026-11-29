"""Tests for notes/lonely-runner/general-n-window.md (Lemma F, Lemma F',
the closing of n = 94 and n = 124, Theorem A at 1.95 and beyond).

Run from this directory:  python3 -m pytest -q test_window.py

Negative controls: at threshold 1/n instead of 1/(n+1), where n-sets with
no witness exist, the pipeline never produces a certificate and the LP
bound stays <= n-1; truncated certificates, entries whose bad set contains
M, and trees with a missing child are rejected.
"""
import glob
import os
import random
import sys
from fractions import Fraction
from itertools import combinations

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import check_frac as cf  # noqa: E402
import fraccert as fc  # noqa: E402
import primepair as pp  # noqa: E402
import windowA  # noqa: E402
from lonely import find_witness  # noqa: E402

CERTS = os.path.join(HERE, "certs")


def lines_of(path):
    return open(path).read().splitlines()


def test_bad_set_residues_match_definition():
    rng = random.Random(1)
    for _ in range(3000):
        n = rng.randint(2, 60)
        M = rng.randint(n + 1, 2 * n)
        q = rng.randint(2, 5 * n)
        a = rng.randint(1, q - 1)
        while __import__("math").gcd(a, q) != 1:
            a = rng.randint(1, q - 1)
        K = rng.choice([n + 1, n, n + 2])
        assert list(fc.bad_set(K, M, q, pow(a, -1, q))) == cf.bad_def(M, a, q, K)


def test_closing_94_and_124(tmp_path):
    for n, M, Q in ((94, 183, 190), (124, 241, 250)):
        val, b, entries = fc.certificate(n, M, Q)
        assert b > n - 1
        p = str(tmp_path / ("F_%d_%d.txt" % (n, M)))
        fc.write_cert(p, n, M, entries)
        ok, _, _, beta = cf.check(lines_of(p))
        assert ok and beta == b
    # with denominators restricted to Lemma A and Lemma B times the LP is n-1 exactly
    for n, M in ((94, 183), (124, 241)):
        sets, _ = fc.family(n, M, 2 * n + 2, ("A", "B"))
        assert abs(fc.solve_lp(M, sets)[0] - (n - 1)) < 1e-6


def test_stored_certificates_accepted():
    files = sorted(glob.glob(os.path.join(CERTS, "*.txt")))
    assert len(files) >= 2
    for p in files:
        L = lines_of(p)
        if any(l.startswith("N ") for l in L):
            ok = cf.check_tree(L)[0]
        else:
            ok = cf.check(L)[0]
        assert ok, p


def test_negative_control_truncated_and_bad_entries():
    L = lines_of(os.path.join(CERTS, "F_124_241.txt"))
    head, body = L[:2], L[2:]
    assert cf.check(L)[0]
    assert not cf.check(head + body[: len(body) // 2])[0]
    # an entry whose bad set contains M = 241: time 1/241 has bad set {241}
    assert not cf.check(L + ["241 1 1 1"])[0]
    # a zero weight
    assert not cf.check(L + ["250 1 0 1"])[0]


def test_negative_control_tree_missing_child():
    p = os.path.join(CERTS, "T_71_139.txt")
    L = lines_of(p)
    assert cf.check_tree(L)[0]
    # drop the last leaf block
    idx = max(i for i, l in enumerate(L) if l.startswith("N "))
    assert not cf.check_tree(L[:idx])[0]


def test_negative_control_threshold_1_over_n():
    """At threshold 1/n (K = n) the conjecture's analogue is false
    ([1, n] has ML = 1/(n+1) < 1/n).  For n <= 6 and every M in [n, 2n]:
    if some n-set with max M has no witness at 1/n (exact search), the
    pipeline must not produce a certificate, flat or tree."""
    hits = 0
    for n in range(2, 7):
        for M in range(n + 1, 2 * n + 1):
            exists_bad = any(not find_witness(list(r) + [M], Fraction(1, n))[0]
                             for r in combinations(range(1, M), n - 1))
            val, b, entries = fc.certificate(n, M, 4 * n, K=n)
            ok_tree, _ = fc.bnb(n, M, 4 * n, max_nodes=64, K=n)
            if exists_bad:
                hits += 1
                assert not (b is not None and b > n - 1)
                assert not ok_tree
    assert hits >= 5


def test_soundness_small_n():
    """Whenever the pipeline certifies (n, M) at threshold 1/(n+1) for
    n <= 7, every n-set with max M is lonely by the exact search."""
    seen = 0
    for n in range(2, 8):
        for M in range(n + 1, 2 * n + 1):
            val, b, entries = fc.certificate(n, M, 4 * n)
            if b is not None and b > n - 1:
                seen += 1
                for r in combinations(range(1, M), n - 1):
                    assert find_witness(list(r) + [M])[0]
    assert seen >= 10


def test_theorem_A_195_all_certified():
    """alpha = 39/20: every (n, M) left by Theorem P and the earlier data
    has a stored certificate that the independent checker accepts."""
    todo = windowA.needed(39, 20, 20000)
    assert [n for n, _, _ in todo] == [94, 124]
    for n, lo, hi in todo:
        for M in range(lo + 1, hi + 1):
            f = os.path.join(CERTS, "F_%d_%d.txt" % (n, M))
            t = os.path.join(CERTS, "T_%d_%d.txt" % (n, M))
            assert (os.path.exists(f) and cf.check(lines_of(f))[0]) or \
                   (os.path.exists(t) and cf.check_tree(lines_of(t))[0])


def test_obstructions_q_2n2():
    """results/obstruct_2n2_5_40.txt: a (2n+2)-transversal is listed exactly
    for the n with 2n+1 composite, and every listed set is re-verified."""
    import obstruct as ob
    seen = {}
    for line in open(os.path.join(HERE, "results", "obstruct_2n2_5_40.txt")):
        p = line.split()
        n = int(p[0])
        if "none" in line:
            seen[n] = None
            assert "undecided" not in line
            continue
        V = [int(x) for x in line[line.index("[") + 1: line.index("]")].split(",")]
        M = int(p[1].split("=")[1])
        assert ob.verify_transversal(n, M, 2 * n + 2, V)
        seen[n] = M
    assert sorted(seen) == list(range(5, 41))
    for n, M in seen.items():
        assert (M is None) == pp.is_prime_trial(2 * n + 1), n
    # negative controls: [1, n] is no transversal (1/(n+1) has an empty bad set),
    # and the n = 7 example is killed by a time with denominator 19 <= 4n
    assert not ob.verify_transversal(6, 6, 14, list(range(1, 7)))
    V = [1, 5, 6, 7, 8, 11, 13]
    assert ob.verify_transversal(7, 13, 18, V)
    assert not ob.verify_transversal(7, 13, 19, V)
    assert find_witness(V)[0]


def test_top_of_window_certificates():
    """M = 2n+1 and M = 2n+2 for 3 <= n <= 40 (certs_top/)."""
    top = os.path.join(HERE, "certs_top")
    for n in range(3, 41):
        for M in (2 * n + 1, 2 * n + 2):
            f = os.path.join(top, "F_%d_%d.txt" % (n, M))
            t = os.path.join(top, "T_%d_%d.txt" % (n, M))
            ok = (os.path.exists(f) and cf.check(lines_of(f))[0]) or \
                 (os.path.exists(t) and cf.check_tree(lines_of(t))[0])
            assert ok, (n, M)


def test_dense_window_52_128():
    """Every M in (M*(n), 2n] for 52 <= n <= 128 has an accepted certificate."""
    import fracscan
    ms = fracscan.mstar_table()
    for n in range(52, 129):
        for M in range(ms[n] + 1, 2 * n + 1):
            assert _certified(n, M), (n, M)


def _certified(n, M):
    f = os.path.join(CERTS, "F_%d_%d.txt" % (n, M))
    t = os.path.join(CERTS, "T_%d_%d.txt" % (n, M))
    if os.path.exists(f):
        return cf.check(lines_of(f))[0]
    if os.path.exists(t):
        return cf.check_tree(lines_of(t))[0]
    return False


def test_theorem_A_198_all_certified():
    """alpha = 99/50: all 114 (n, M) left by Theorem P and the earlier data
    (n <= 349) are certified, and the tail/sieve part holds (primepair)."""
    todo = windowA.needed(99, 50, 20000)
    assert sum(h - l for _, l, h in todo) == 114
    assert max(n for n, _, _ in todo) == 349
    for n, lo, hi in todo:
        for M in range(lo + 1, hi + 1):
            assert _certified(n, M), (n, M)
    assert pp.tail_check(99, 50, pp.DEFAULT_L)
    # the full sieve scan to 5e6 has no exception above 2810 (results/nP_table.txt)
    assert "alpha=99/50=1.9800  P_fails=341  n_P=2811  tail_ok=True" in \
        open(os.path.join(HERE, "results", "nP_table.txt")).read()


def test_lemma_C_certificates_alpha_198(tmp_path):
    """Regenerate and independently re-check every Lemma C matching that the
    1.98 statement takes from the earlier scan."""
    import subprocess
    import check_matching as cm
    exe = str(tmp_path / "matchcrit")
    subprocess.run(["gcc", "-O2", "-o", exe, os.path.join(HERE, "..", "matchcrit.c")], check=True)
    small = pp.small_n_bounds()
    count = 0
    for n, need, bp in pp.scan_alpha(99, 50, 20000):
        if n in small and small[n][1] == "LemmaC" and small[n][0] > bp:
            M = min(need, small[n][0])
            out = subprocess.run([exe, "cert", str(n), str(M)], capture_output=True,
                                 text=True, check=True).stdout
            pairs = {}
            for line in out.splitlines():
                p = line.split()
                if len(p) == 2 and p[0].isdigit():
                    pairs[int(p[0])] = int(p[1])
            ok, why = cm.check_certificate(n, M, pairs)
            assert ok, (n, M, why)
            count += 1
    assert count > 200
