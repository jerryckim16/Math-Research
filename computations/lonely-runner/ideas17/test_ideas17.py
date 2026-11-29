"""Tests for computations/lonely-runner/ideas17 (notes/lonely-runner/new-ideas17.md).

Run: python3 -m pytest test_ideas17.py   (about 1 minute)
"""
import itertools
import json
import os
import subprocess
import sys
import tempfile
from fractions import Fraction as F
from math import gcd

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import halfshift  # noqa: E402
import joint  # noqa: E402

BIN = tempfile.mkdtemp(prefix="ideas17_")


def build(name):
    out = os.path.join(BIN, name)
    if not os.path.exists(out):
        subprocess.run(["cc", "-O2", "-o", out, os.path.join(HERE, name + ".c")], check=True)
    return out


def build_xcasc():
    out = os.path.join(BIN, "xcasc")
    if not os.path.exists(out):
        subprocess.run(["cc", "-O3", "-o", out, os.path.join(HERE, "..", "midp17", "xcasc.c")], check=True)
    return out


def d(x, n):
    x %= n
    return min(x, n - x)


def brute(k, p, mode):
    h = (p - 1) // 2
    if mode == 1:
        N, types, times, r = p, range(1, h + 1), range(1, h + 1), k
    elif mode == 0:
        N, r = p, k
        types = [w for w in range(1, p // 2 + 1) if gcd(w, p) == 1]
        times = range(1, p // 2 + 1)
    else:
        N, types, times, r = 2 * p, range(1, p), range(1, p + 1, 2), k - mode + 1
    cov = [frozenset(a for a in times if (k + 1) * d(t * a, N) < N) for t in types]
    allt = set(times)
    return sum(1 for ms in itertools.combinations_with_replacement(range(len(cov)), r)
               if set().union(*[cov[i] for i in ms]) >= allt)


@pytest.mark.parametrize("k,p,mode", [(4, 13, 1), (4, 13, 2), (4, 13, 3), (5, 17, 1), (5, 17, 2), (5, 17, 3),
                                      (4, 35, 0), (5, 77, 0)])
def test_ccount_matches_brute_force(k, p, mode):
    out = subprocess.run([build("ccount"), str(k), str(p), str(mode)], capture_output=True, text=True, check=True).stdout
    assert int(json.loads(out)["multisets"]) == brute(k, p, mode)


@pytest.mark.parametrize("N", [11, 13, 17, 143])
def test_jcover_matches_python(N):
    res = subprocess.run([build("jcover"), "7", str(N)], capture_output=True, text=True, check=True).stdout
    c = sorted(tuple(map(int, l.split())) for l in res.splitlines() if l.strip())
    assert c == sorted(joint.level_one(7, N))


def test_tight_half_shift_configurations_k17():
    """U = {1,3,5,7} unshifted, H = {1..8} half-shifted (12 runners) misses exactly the
    points j/18 with 3 !| j, each at distance exactly 1/18: a tight half-shifted
    configuration, hence an order-2 level-2 cover at every prime.  The other 12-runner
    cover found at p = 251, U = {1,3,5,7,12}, H = {1,2,3,4,5,7,8}, has a genuine gap
    (19/216, 4/45) and covers only at some primes (251, 263; not 401, 1021)."""
    R = halfshift.runners_from([1, 3, 5, 7], [1, 2, 3, 4, 5, 6, 7, 8])
    ivs = []
    for s_, sh in R:
        ivs += halfshift.intervals(s_, F(sh), 18)
    ends = sorted({e for iv in ivs for e in iv if 0 <= e <= 1})
    unc = [x for x in ends if not any(a < x < b for a, b in ivs)]
    assert unc == sorted({F(j, 18) for j in range(1, 18) if j % 3})
    assert all(halfshift.direct_check(R, 18, x) == F(1, 18) for x in unc)
    # endpoints are the only candidates for uncovered points (open intervals), so this is exact
    for p in (251, 263, 401, 1021):
        types = [1, 3, 5, 7] + [p - h for h in range(1, 9)]
        for a in range(1, 2 * p, 2):
            assert any(18 * d(a * w, 2 * p) < 2 * p for w in types), (p, a)
    R1 = halfshift.runners_from([1, 3, 5, 7, 12], [1, 2, 3, 4, 5, 7, 8])
    assert halfshift.direct_check(R1, 18, F(4441, 50000)) >= F(1, 18)   # inside (19/216, 4/45)
    for p, ok in ((251, True), (263, True), (401, False), (1021, False)):
        types = [1, 3, 5, 7, 12] + [p - h for h in (1, 2, 3, 4, 5, 7, 8)]
        assert all(any(18 * d(a * w, 2 * p) < 2 * p for w in types) for a in range(1, 2 * p, 2)) == ok


def test_small_k7_half_shift():
    R = halfshift.runners_from([1, 3], [1, 2, 3])
    assert halfshift.first_gap(R, 8) == F(1, 8)
    assert halfshift.first_gap(halfshift.runners_from(range(1, 8), []), 8) == F(1, 8)   # tight (1..7)


def test_joint_221_k10_closes_from_data():
    """Pair certificate N = 13*17 at k = 10: all 380 joint orbits close (379 at level 2, the
    tight orbit at level 11)."""
    xc = build_xcasc()
    reps = open(os.path.join(HERE, "data", "jc_10_221.txt")).read()
    assert len(reps.split("\n")) - 1 == 380
    out = subprocess.run([xc, "10", "221", "2", "200000"], input=reps, capture_output=True, text=True, check=True).stdout
    rows = [json.loads(l) for l in out.splitlines()]
    open_ = [r["base"] for r in rows if r["empty_at"] is None]
    assert open_ == [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]]
    out = subprocess.run([xc, "10", "221", "11", "200000"], input="1 2 3 4 5 6 7 8 9 10\n",
                         capture_output=True, text=True, check=True).stdout
    assert json.loads(out)["empty_at"] == 11


def test_single_13_k10_is_lemma_T_obstructed():
    """Negative control: tau_10(13) = 6 <= k-2, so Lemma T keeps a retained tuple at every level
    coprime to 13; the cascade from the stored run never empties."""
    rows = [json.loads(l) for l in open(os.path.join(HERE, "data", "xcasc_10_13_single.jsonl"))]
    assert rows and all(r["empty_at"] is None for r in rows)
    # tau: the base classes 1..6 are all needed (m = 1 at p = 13, k = 10)
    assert all(len(set(r["base"])) == 6 for r in rows)


def test_joint_reps_have_all_classes_k10():
    """tau_joint(221) = 10 = k at k = 10: every joint orbit uses 10 distinct classes."""
    reps = [tuple(map(int, l.split())) for l in open(os.path.join(HERE, "data", "jc_10_221.txt")) if l.strip()]
    assert all(len(set(r)) == 10 for r in reps)


def test_joint_437_k17_partial_sample_and_tight_orbit():
    """k = 17, N = 19*23: the tight orbit closes at level 18 (3,2,3), and every orbit of the
    stored partial (non-uniform) sample closes under 2,3,3,2."""
    xc = build_xcasc()
    out = subprocess.run([xc, "17", "437", "3,2,3", "2000000"], input=" ".join(map(str, range(1, 18))) + "\n",
                         capture_output=True, text=True, check=True).stdout
    assert json.loads(out)["empty_at"] == 18
    reps = open(os.path.join(HERE, "data", "jc_17_437_partial.txt")).read()
    out = subprocess.run([xc, "17", "437", "2,3,3,2", "2000000"], input=reps, capture_output=True, text=True,
                         check=True).stdout
    rows = [json.loads(l) for l in out.splitlines()]
    assert len(rows) == 35 and all(r["empty_at"] in (2, 18) for r in rows)
    for r in rows:
        b = r["base"]
        assert all(gcd(w, 437) == 1 for w in b)
        assert not any(all(18 * d(a * w, 437) >= 437 for w in b) for a in range(1, 437))   # no level-one witness
