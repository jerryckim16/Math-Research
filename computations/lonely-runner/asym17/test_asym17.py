"""Tests for asym17 (notes/lonely-runner/asymptotic17.md).  Run: python3 -m pytest test_asym17.py

About 1 minute.  Negative controls: a hardpart build that reports every base as hard
(HP_NEG1), a non-gate prime, a non-tight tuple, a wrong height.
"""
import json
import os
import subprocess
import sys
from fractions import Fraction

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, LR)

import ladder  # noqa: E402
import summarize  # noqa: E402
import bonferroni  # noqa: E402
import nearbase  # noqa: E402
from hardheight import heights  # noqa: E402
from lonely import max_loneliness  # noqa: E402

ENV = dict(os.environ, LRC_PRUNE="0", LRC_ORDERLY="1", LRC_IRR="2", LRC_ORDER="1", LRC_FINISH="1")


@pytest.fixture(scope="session")
def work(tmp_path_factory):
    w = str(tmp_path_factory.mktemp("asym17"))
    b = ladder.build(w)
    subprocess.check_call(["gcc", "-O2", "-march=native", "-DHP_NEG1", "-o", b + "/hardpart_neg", HERE + "/hardpart.c"])
    return w


def level_one(work, k, p):
    b = work + "/bin"
    out = subprocess.check_output(["bash", "-c", "%s/cg %d %d 2>/dev/null | %s/expand %d %d 2>/dev/null" % (b, k, p, b, k, p)], env=ENV)
    return out.decode()


def run(cmd, inp):
    r = subprocess.run(cmd, input=inp.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(os.environ, XC_QUIET="1"))
    return sorted(tuple(sorted(map(int, l.split()))) for l in r.stdout.decode().splitlines() if l.strip())


@pytest.mark.parametrize("k,p,q", [(7, 43, 2), (7, 43, 3), (7, 43, 5), (8, 67, 2), (8, 67, 3), (9, 101, 2),
                                   (9, 101, 3), (5, 31, 2), (5, 31, 3), (5, 31, 5), (6, 43, 5), (7, 89, 5)])
def test_hardpart_equals_cascade_step(work, k, p, q):
    """F_q from hardpart (qlift search) = the bases left open by one xcascq lift by q."""
    bases = level_one(work, k, p)
    assert bases.strip()
    b = work + "/bin"
    mine = run([b + "/hardpart", str(k), str(p), str(q), "1"], bases)
    ref = run([b + "/xcascq", str(k), str(p), str(q)], bases)
    assert mine == ref


def test_hardpart_negative_control(work):
    """The HP_NEG1 build reports every base; the comparison above must then fail."""
    bases = level_one(work, 9, 101)
    b = work + "/bin"
    neg = run([b + "/hardpart_neg", "9", "101", "2", "1"], bases)
    ref = run([b + "/xcascq", "9", "101", "2"], bases)
    assert neg != ref and len(neg) > len(ref)


def test_rigid_level_one_k7(work):
    """At k = 7, p = 631 level one is exactly the three tight instances, and 631 is a gate."""
    rec = ladder.run_one((work, 7, 631, "2,3,5", 200000))
    assert rec["level_one_list"] == [[1, 2, 3, 4, 5, 6, 7], [1, 2, 3, 4, 5, 7, 12], [1, 4, 5, 6, 7, 11, 13]]
    for t in rec["level_one_list"]:
        assert max_loneliness(t)[0] == Fraction(1, 8)
    assert rec["gate"] and rec["hard_orbits"] == 3


def test_non_gate_is_reported(work):
    """Negative control: k = 7, p = 17 does not close along 2,2,2,2."""
    rec = ladder.run_one((work, 7, 17, "2,3,5", 200000))
    assert not rec["gate"]


def test_non_tight_is_detected():
    """Negative control for the tightness check."""
    assert max_loneliness([1, 2, 3, 4, 5, 7, 11])[0] > Fraction(1, 8)
    assert max_loneliness(list(range(1, 18)))[0] == Fraction(1, 18)


def test_heights():
    p = 251
    tight = list(range(1, 18))
    scaled = sorted(min(37 * x % p, p - 37 * x % p) for x in tight)
    best, arg = heights(p, [tight, scaled, [1] * 16 + [125]])
    assert list(best[:2]) == [17, 17]
    # brute force on the third; and a wrong value must not be accepted
    bf = min(max(min(u * x % p, p - u * x % p) for x in [1] * 16 + [125]) for u in range(1, 126))
    assert best[2] == bf and best[2] != 17
    assert ladder.height(tuple(scaled), p) == 17
    assert ladder.canon(tuple(scaled), p) == tuple(tight)


def test_committed_summary_matches_records():
    """results/summary.json is what summarize.py computes from results/ladder_*.jsonl."""
    res = os.path.join(HERE, "results")
    files = sorted(os.path.join(res, f) for f in os.listdir(res) if f.startswith("ladder_") and f.endswith(".jsonl"))
    got = json.loads(json.dumps(summarize.summarize(summarize.load(files))))
    want = json.load(open(os.path.join(res, "summary.json")))
    assert got == want
    # every stable list consists of integer tight instances (ML = 1/(k+1) exactly)
    assert all(v["stable_all_tight"] for v in want.values())


def test_bonferroni_numbers():
    """Exact truncated inclusion-exclusion constants of section 6."""
    r = bonferroni.table(17)
    assert r["first_positive_odd_order"] == 5
    assert r["partial"][5] == sum((-1) ** j * bonferroni.comb(17, j) * Fraction(1, 9) ** j for j in range(6))
    assert r["partial"][3] < 0 < r["partial"][5]
    assert bonferroni.table(18)["first_positive_odd_order"] == 5
    assert bonferroni.table(7)["first_positive_odd_order"] == 3
    # the threshold p >= 2 ((k+1)/2)^5 at which a 5-fold intersection has expected size 1
    assert r["p_needed"] == 2 * 9 ** 5


def test_nearbase_matches_ladder_k7():
    """Proposition A scan (no level one) against the enumerated level one at k = 7.

    (1,2,3,4,5,7,18) is a base at 617 and at no larger prime; the ladder's last
    non-rigid prime is 617 and its level one there contains that tuple."""
    rows, byp, shortest = nearbase.scan(7, 40, 2000)
    assert rows[0]["largest_prime"] == 617 and (rows[0]["r"], rows[0]["x"]) == (6, 18)
    assert 1 / shortest[0] <= 2000          # so the scan is complete for all primes
    recs = summarize.load([os.path.join(HERE, "results", "ladder_k4to8.jsonl")])
    assert [1, 2, 3, 4, 5, 7, 18] in recs[(7, 617)]["level_one_list"]
    assert summarize.summarize(recs)[7]["P_one"] == 617
    # every prime <= 797 at which the scan predicts (1,2,3,4,5,7,18) is a base: the ladder agrees
    v = [1, 2, 3, 4, 5, 7, 18]
    iv = nearbase.lonely_intervals(v)
    for (k, p), r in recs.items():
        if k == 7 and p > 300 and "level_one_list" in r:
            pred = nearbase.misses_grid(iv, p) and not nearbase.in_tight_orbit(v, p)
            assert pred == (v in r["level_one_list"]), p


def test_nearbase_negative_controls():
    """A tight tuple is never reported; a unit multiple of (1..k) is recognised."""
    assert not nearbase.ml_strict(7, 6, 12)             # (1,2,3,4,5,7,12) is tight
    assert nearbase.ml_strict(7, 6, 18)
    assert nearbase.in_tight_orbit([2, 3, 4, 5, 198], 199)      # 198 = -1 mod 199
    assert not nearbase.in_tight_orbit([1, 2, 3, 4, 5, 7, 18], 617)


def test_committed_nearbase_k17():
    d = json.load(open(os.path.join(HERE, "results", "nearbase_k17.json")))
    assert d["complete_for_all_primes"] and d["largest_non_rigid_prime"] == 1693
    assert (d["top"][0]["r"], d["top"][0]["x"]) == (16, 32)
    # direct check at 1693 with the level-one definition: (1..15,17,32) covers every time
    p, k = 1693, 17
    v = list(range(1, 16)) + [17, 32]
    assert all(any((k + 1) * min(a * x % p, p - a * x % p) < p for x in v) for a in range(1, (p - 1) // 2 + 1))
    # and the next prime is not covered
    p = 1697
    assert not all(any((k + 1) * min(a * x % p, p - a * x % p) < p for x in v) for a in range(1, (p - 1) // 2 + 1))


def test_tailclose(work):
    """The one-entry tail at k = 17, primes 1400..1700: few bases, none with a retained 3-lift."""
    import tailclose
    byp = tailclose.pairs(17, 60, 1400, 1700)
    v = list(range(1, 16)) + [17, 32]
    assert sorted(byp) == [1423, 1429, 1483, 1499, 1531, 1553, 1693] and all(vs == [v] for vs in byp.values())
    out = subprocess.run([sys.executable, os.path.join(HERE, "tailclose.py"), work, "17", "60", "1400", "1700"],
                         stdout=subprocess.PIPE, check=True).stdout
    d = json.loads(out)
    assert d["pairs"] == 7 and d["in_F3"] == 0 and d["in_F2F3F5"] == 0
    # negative control: the tight orbit itself is hard at every prime (retained 2-, 3-, 5-lifts)
    b = work + "/bin"
    r = subprocess.run([b + "/hardpart", "17", "1693", "2,3,5", "2"], input=b"1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17\n",
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert r.stdout.decode().split() == [str(i) for i in range(1, 18)]
    c = json.load(open(os.path.join(HERE, "results", "tailclose_k17.json")))
    assert c["pairs"] == 1285 and c["in_F2F3F5"] == 0 and c["in_F2F3"] == 17
    c = json.load(open(os.path.join(HERE, "results", "tailclose_k18.json")))
    assert c["pairs"] == 866 and c["in_F3"] == 0
