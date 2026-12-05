"""Tests for the forced-divisor lifting tree (notes/lonely-runner/forced-divisor17.md).

Run:  python3 -m pytest computations/lonely-runner/forced17/test_forced17.py -q
The C programs are compiled into a temporary directory.  The long runs
(the E = 5 chain to 1024, E = 6) are not repeated here; the committed lists
in results/ are re-checked instead.
"""
from __future__ import annotations

import gzip
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audit  # noqa: E402

RES = os.path.join(HERE, "results")


@pytest.fixture(scope="module")
def bins(tmp_path_factory):
    d = tmp_path_factory.mktemp("bin")
    out = {}
    for name in ("lift3", "ref_lift"):
        exe = str(d / name)
        subprocess.run(["gcc", "-O2", "-o", exe, os.path.join(HERE, name + ".c")], check=True)
        out[name] = exe
    return out


def step(exe, p, E, M, q, parents, env=None):
    r = subprocess.run([exe, str(p), str(E), str(M), str(q)], input="".join(parents),
                       capture_output=True, text=True, check=True,
                       env=dict(os.environ, **(env or {})))
    return sorted(set(r.stdout.splitlines(keepends=True)))


def chain(exe, p, E, qs):
    lists, cur, M = {1: ["0\n"]}, ["0\n"], 1
    for q in qs:
        cur = step(exe, p, E, M, q, cur)
        M *= q
        lists[M] = cur
        if not cur:
            break
    return lists


def orbits(exe, p, lines):
    r = subprocess.run([exe, "canon", str(p)], input="".join(lines), capture_output=True,
                       text=True, check=True)
    return set(r.stdout.splitlines())


def parse(lines):
    out = []
    for line in lines:
        t = list(map(int, line.split()))
        if t:
            out.append(tuple((t[1 + 2 * i], t[2 + 2 * i]) for i in range(t[0])))
    return out


def read_gz(name):
    with gzip.open(os.path.join(RES, name), "rt") as f:
        return f.readlines()


# ---------------------------------------------------------------- closures

def test_lcm_powers_close(bins):
    """2^4 and 3^2 (the lcm part) close at M = 16 and M = 9, in both programs."""
    for exe in (bins["lift3"], bins["ref_lift"]):
        a = chain(exe, 2, 4, [2, 2, 2, 2])
        assert [len(a[M]) for M in (2, 4, 8, 16)] == [1, 1, 1, 0]
        b = chain(exe, 3, 2, [3, 3])
        assert [len(b[M]) for M in (3, 9)] == [1, 0]


def test_two_implementations_agree_small(bins):
    """lift3 and ref_lift give the same orbit sets on all small levels tried."""
    for (p, E, qs) in [(2, 5, [2] * 6), (2, 6, [2] * 6), (3, 3, [3, 3, 3]), (3, 7, [3, 3, 3]),
                       (2, 4, [2, 2, 2])]:
        a = chain(bins["lift3"], p, E, qs)
        b = chain(bins["ref_lift"], p, E, qs)
        assert a.keys() == b.keys()
        for M in a:
            assert orbits(bins["ref_lift"], p, a[M]) == orbits(bins["ref_lift"], p, b[M]), (p, E, M)


def test_e5_level_counts(bins):
    a = chain(bins["lift3"], 2, 5, [2] * 6)
    assert [len(a[2 ** k]) for k in range(1, 7)] == [1, 1, 1, 1, 1, 7]


# ---------------------------------------------------------------- stored nodes are real

def test_stored_nodes_valid_and_realised(bins):
    """Every node at M <= 64 (E = 5) covers all times, has val < E, and extends to
    a genuine survivor mod M (brute-force check of (W) and (V))."""
    a = chain(bins["lift3"], 2, 5, [2] * 6)
    for M, lines in a.items():
        if M == 1:
            continue
        for C in parse(lines):
            assert audit.node_valid(C, 2, 5, M)
            audit.survivor_from_node(C, 2, 5, M)


@pytest.mark.skipif(not os.path.exists(os.path.join(RES, "e5_M512.txt.gz")), reason="results missing")
def test_committed_e5_tail():
    """The two nodes at M = 512 are real survivors (negative control: 2^5 is not
    forced by the grid (1/512)Z); the list at 1024 is empty."""
    n512 = parse(read_gz("e5_M512.txt.gz"))
    assert len(n512) == 2
    for C in n512:
        assert audit.node_valid(C, 2, 5, 512)
        X = audit.survivor_from_node(C, 2, 5, 512)
        assert audit.witness_free(X, 512) and audit.valsum(X, 2, 5, 512) < 5
    assert read_gz("e5_M1024.txt.gz") == []


@pytest.mark.skipif(not os.path.exists(os.path.join(RES, "e5_M512.txt.gz")), reason="results missing")
def test_committed_e5_last_steps(bins):
    """Recompute 256 -> 512 on a sample and 512 -> 1024 in full, with both programs."""
    n256 = read_gz("e5_M256.txt.gz")
    n512 = read_gz("e5_M512.txt.gz")
    assert step(bins["lift3"], 2, 5, 512, 2, n512) == []
    assert step(bins["ref_lift"], 2, 5, 512, 2, n512) == []
    sample = n256[::997]
    a = step(bins["lift3"], 2, 5, 256, 2, sample)
    b = step(bins["ref_lift"], 2, 5, 256, 2, sample)
    assert orbits(bins["ref_lift"], 2, a) == orbits(bins["ref_lift"], 2, b)
    assert orbits(bins["ref_lift"], 2, a) <= orbits(bins["ref_lift"], 2, n512)


# ---------------------------------------------------------------- direct CSP (csp.c)

def csp(exe, p, E, M, Mt, lines):
    r = subprocess.run([exe, str(p), str(E), str(M), str(Mt)], input="".join(lines),
                       capture_output=True, text=True, check=True)
    out = r.stdout.splitlines()
    feas = []
    for i, line in enumerate(out):
        if line.startswith("FEAS "):
            X = list(map(int, out[i + 1].split(":")[1].split()))
            feas.append((line[5:] + "\n", X))
    return feas


@pytest.fixture(scope="module")
def cspbin(tmp_path_factory):
    exe = str(tmp_path_factory.mktemp("cspbin") / "csp")
    subprocess.run(["gcc", "-O2", "-o", exe, os.path.join(HERE, "csp.c")], check=True)
    return exe


def check_witness(C, X, p, E, Mt):
    assert len(X) == 17
    assert audit.witness_free(X, Mt) and audit.valsum(X, p, E, Mt) < E
    assert audit._inject([(audit.cls(x, m), m) for (x, m) in C], X)


def test_csp_root(cspbin):
    """From the empty node: S(M) is empty exactly at the lcm closures, and every
    'feasible' answer comes with a brute-force-checked witness."""
    for (p, E, Mt, expect) in [(2, 4, 8, 1), (2, 4, 16, 0), (3, 2, 3, 1), (3, 2, 9, 0),
                               (2, 5, 32, 1), (2, 5, 64, 1), (3, 7, 27, 1), (19, 1, 19, 1)]:
        f = csp(cspbin, p, E, 1, Mt, ["0\n"])
        assert len(f) == expect, (p, E, Mt)
        for (_, X) in f:
            check_witness([], X, p, E, Mt)


@pytest.mark.skipif(not os.path.exists(os.path.join(RES, "e5_M512.txt.gz")), reason="results missing")
def test_csp_e5_last_steps(bins, cspbin):
    """CSP: exactly 3 of the 85,018 nodes at 256 extend to S(512), their lift3
    children are the 2 nodes at 512, and neither of those extends to S(1024)."""
    n256, n512 = read_gz("e5_M256.txt.gz"), read_gz("e5_M512.txt.gz")
    f = csp(cspbin, 2, 5, 256, 512, n256)
    assert len(f) == 3
    for (line, X) in f:
        check_witness(parse([line])[0], X, 2, 5, 512)
    assert step(bins["lift3"], 2, 5, 256, 2, [line for (line, _) in f]) == sorted(n512)
    f = csp(cspbin, 2, 5, 512, 512, n512)
    assert len(f) == 2
    assert csp(cspbin, 2, 5, 512, 1024, n512) == []


@pytest.mark.skipif(not os.path.exists(os.path.join(RES, "e6_M512.txt.gz")), reason="results missing")
def test_csp_e6_tail(bins, cspbin):
    """E = 6 tail: the 33 CSP-feasible nodes at 256 extend to S(512) with checked
    witnesses, lift3 on them gives exactly the 27 nodes at 512, every one of those
    is a real survivor mod 512 (negative control), and none extends to S(1024)."""
    f33, n512 = read_gz("e6_M256_feasible512.txt.gz"), read_gz("e6_M512.txt.gz")
    assert len(f33) == 33 and len(n512) == 27
    f = csp(cspbin, 2, 6, 256, 512, f33)
    assert len(f) == 33
    for (line, X) in f:
        check_witness(parse([line])[0], X, 2, 6, 512)
        assert audit.captured(X, parse(n512), 2, 512) is not None
    assert step(bins["lift3"], 2, 6, 256, 2, f33) == sorted(n512)
    for C in parse(n512):
        assert audit.node_valid(C, 2, 6, 512)
    assert csp(cspbin, 2, 6, 512, 1024, n512) == []
    assert read_gz("e6_M1024.txt.gz") == []


def test_csp_e7_tail(bins, cspbin):
    """E = 7 tail: the 149 CSP-feasible nodes at 256 extend to S(512) with checked
    witnesses, lift3 on them gives exactly the 148 nodes at 512, every one is a real
    survivor mod 512 (negative control), the E = 5 and E = 6 survivors at 512 are
    captured, and none extends to S(1024)."""
    f149, n512 = read_gz("e7_M256_feasible512.txt.gz"), read_gz("e7_M512.txt.gz")
    assert len(f149) == 149 and len(n512) == 148
    f = csp(cspbin, 2, 7, 256, 512, f149)
    assert len(f) == 149
    for (line, X) in f:
        check_witness(parse([line])[0], X, 2, 7, 512)
        assert audit.captured(X, parse(n512), 2, 512) is not None
    assert step(bins["lift3"], 2, 7, 256, 2, f149) == sorted(n512)
    for C in parse(n512):
        assert audit.node_valid(C, 2, 7, 512)
    for E in (5, 6):
        for C in parse(read_gz("e%d_M512.txt.gz" % E))[:3]:
            X = audit.survivor_from_node(C, 2, E, 512)
            assert audit.captured(X, parse(n512), 2, 512) is not None
    assert csp(cspbin, 2, 7, 512, 1024, n512) == []
    assert step(bins["lift3"], 2, 7, 512, 2, n512) == []
    assert read_gz("e7_M1024.txt.gz") == []


@pytest.mark.skipif(not os.path.exists(os.path.join(RES, "e6_M64.txt.gz")), reason="results missing")
def test_e6_small_levels(bins):
    """The committed E = 6 lists at M <= 64 are what both programs compute."""
    for exe in (bins["lift3"], bins["ref_lift"]):
        a = chain(exe, 2, 6, [2] * 6)
        assert [len(a[2 ** k]) for k in range(1, 7)] == [1, 1, 1, 1, 2, 36]
        assert orbits(bins["ref_lift"], 2, a[64]) == orbits(bins["ref_lift"], 2, read_gz("e6_M64.txt.gz"))


# ---------------------------------------------------------------- negative controls

def test_tight_vector_is_a_permanent_survivor(bins):
    """(1,...,17) has no lonely time on (1/M)Z when 18 does not divide M (its
    lonely times have denominator 18), and sum min(v_3, 7) = 6 < 7.  So it lies in
    S(3^a) for E = 7 and in S(19) for p = 19, E = 1: the tree must keep capturing it
    and can never close there."""
    X = list(range(1, 18))
    a = chain(bins["lift3"], 3, 7, [3, 3, 3])
    for M in (3, 9, 27):
        assert audit.witness_free(X, M) and audit.valsum(X, 3, 7, M) <= 6
        assert audit.captured(X, parse(a[M]), 3, M) is not None
    b = chain(bins["lift3"], 19, 1, [19])
    assert audit.witness_free(X, 19)
    assert audit.captured(X, parse(b[19]), 19, 19) is not None
    assert not audit.witness_free(X, 18)


def test_e5_survivors_captured(bins):
    """Survivors found independently (by hand / search) are captured at their level."""
    a = chain(bins["lift3"], 2, 5, [2] * 6)
    X = [1, 1, 1, 1, 1, 1, 1, 3, 5, 16, 17, 19, 21, 23, 25, 27, 31]
    assert audit.witness_free(X, 64) and audit.valsum(X, 2, 5, 64) < 5
    assert audit.captured(X, parse(a[64]), 2, 64) is not None


def test_witness_detected():
    """A vector with a lonely grid time is not a survivor (sanity of witness_free)."""
    assert not audit.witness_free([1] * 17, 4)        # t = 1/4 is lonely for all-ones
    assert audit.witness_free(list(range(1, 18)), 16)


def test_budget_matters(bins):
    """Negative control on the budget test: with E large the tree does not close."""
    a = chain(bins["lift3"], 2, 9, [2, 2, 2, 2, 2])
    assert all(len(a[2 ** k]) > 0 for k in range(1, 6))
