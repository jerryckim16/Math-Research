"""Tests for pairs17 (notes/lonely-runner/pairs17.md).

Run: python3 -m pytest -q computations/lonely-runner/pairs17/test_pairs17.py

jfast.c is checked against
  - bf.c, a brute force over all k-multisets with no symmetry and no pruning;
  - ideas17/jcover.c, the earlier (slow) joint enumerator, orbit list by orbit list;
  - an independent Python re-canonicalisation and coverage check of its output;
  - the recorded k = 10, N = 221 data (380 orbits, 36,000 multisets).
Negative controls: a deliberately broken build (-DBROKEN_FORBID) must disagree
with brute force; a corrupted base must be rejected by the Python checker; a
base with a level-one witness must be flagged by xcasc.
"""
import json
import os
import subprocess
import sys
from math import gcd

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)


@pytest.fixture(scope="session")
def B(tmp_path_factory):
    d = str(tmp_path_factory.mktemp("bin"))
    def cc(out, src, *flags):
        subprocess.run(["gcc", "-O2", *flags, "-o", os.path.join(d, out), src, "-lm"], check=True)
    cc("jfast", os.path.join(HERE, "jfast.c"))
    cc("jfast_broken", os.path.join(HERE, "jfast.c"), "-DBROKEN_FORBID")
    cc("bf", os.path.join(HERE, "bf.c"))
    cc("jcover", os.path.join(LR, "ideas17", "jcover.c"))
    cc("xcasc", os.path.join(LR, "midp17", "xcasc.c"))
    return d


def jfast(B, k, N, binary="jfast", **env):
    e = dict(os.environ, **{a: str(b) for a, b in env.items()})
    r = subprocess.run([os.path.join(B, binary), str(k), str(N)], capture_output=True, text=True, env=e, check=True)
    lines = [tuple(map(int, l.split())) for l in r.stdout.splitlines() if l.strip() and l[0] != "{"]
    return lines, r


def summary(r):
    return json.loads(r.stderr.strip().splitlines()[-1])


def bf(B, k, N):
    return json.loads(subprocess.run([os.path.join(B, "bf"), str(k), str(N)], capture_output=True, text=True, check=True).stdout)


def fold(x, N):
    x %= N
    return min(x, N - x)


def covers(M, k, N):
    """Definition: every folded nonzero time a has some w with (k+1) d_N(a w) < N."""
    return all(any((k + 1) * fold(a * w, N) < N for w in M) for a in range(1, (N - 1) // 2 + 1))


def canon(M, N):
    """Minimum over ALL folded units (not only the w_i^{-1})."""
    return min(tuple(sorted(fold(u * w, N) for w in M)) for u in range(1, (N - 1) // 2 + 1) if gcd(u, N) == 1)


# (k, N): primes, composites with and without covers.  At composite N with a
# prime factor <= k+1 there is no joint base (the times that are multiples of
# N/p cannot be covered).
SMALL = [(7, 11), (7, 13), (7, 17), (7, 19), (10, 13), (10, 17), (8, 19), (9, 23),
         (3, 35), (4, 35), (4, 77), (4, 91), (4, 143), (5, 77), (5, 91), (5, 143), (5, 187), (5, 221),
         (6, 77), (6, 91), (6, 143), (7, 55), (8, 91), (9, 65)]


@pytest.mark.parametrize("k,N", SMALL)
def test_against_brute_force(B, k, N):
    ref = bf(B, k, N)
    lines, r = jfast(B, k, N)
    s = summary(r)
    assert s["orbits"] == ref["orbits"] == len(lines)
    assert s["multisets"] == ref["total"]
    # independent check of every printed base
    assert len(set(lines)) == len(lines)
    for M in lines:
        assert len(M) == k and all(gcd(w, N) == 1 and 1 <= w <= (N - 1) // 2 for w in M)
        assert covers(M, k, N)
        assert canon(M, N) == M
    # tau: the least support budget with a DFS leaf equals the least support size
    tau = -1
    for b in range(1, k + 1):
        if summary(jfast(B, k, N, JF_MODE="tau", JF_BUDGET=b)[1])["leaves"] > 0:
            tau = b
            break
    assert tau == ref["minsupp"]


@pytest.mark.parametrize("k,N", [(7, 143), (6, 221), (8, 143), (7, 17), (9, 187)])
def test_against_jcover(B, k, N):
    lines, _ = jfast(B, k, N)
    r = subprocess.run([os.path.join(B, "jcover"), str(k), str(N)], capture_output=True, text=True, check=True)
    ref = sorted(tuple(map(int, l.split())) for l in r.stdout.splitlines() if l.strip())
    assert sorted(lines) == ref


def test_k10_N221_recorded(B):
    """380 joint orbits and 36,000 joint bases at k = 10, N = 221 (new-ideas17.md, 5.2 and 5.3)."""
    lines, r = jfast(B, 10, 221)
    s = summary(r)
    assert s["orbits"] == 380 and s["multisets"] == 36000
    rec = sorted(tuple(map(int, l.split())) for l in open(os.path.join(LR, "ideas17", "data", "jc_10_221.txt")) if l.strip())
    assert sorted(lines) == rec
    assert all(len(set(M)) == 10 for M in lines)          # tau_joint(221) = 10 = k


def test_strong_bound_changes_nothing(B):
    for k, N in [(7, 143), (7, 17), (5, 221), (10, 17)]:
        a, ra = jfast(B, k, N)
        b, rb = jfast(B, k, N, JF_SB=0)
        assert a == b and summary(ra)["multisets"] == summary(rb)["multisets"]
        assert summary(ra)["nodes"] <= summary(rb)["nodes"]


def test_dual_bound_changes_nothing(B):
    """The LP-dual bound (JF_DUAL = 0, 1, 2, 3) only prunes: identical output."""
    for k, N in [(7, 143), (7, 17), (5, 221), (10, 17), (8, 143)]:
        ref, r0 = jfast(B, k, N, JF_DUAL=0, JF_SB=0)
        for d in (1, 2, 3):
            a, ra = jfast(B, k, N, JF_DUAL=d)
            assert a == ref and summary(ra)["multisets"] == summary(r0)["multisets"]
            assert summary(ra)["nodes"] <= summary(r0)["nodes"]


def test_single_normalisation(B):
    """JF_SINGLE=p (class 1 alone in its class mod p) keeps the existence of a cover of each budget."""
    for k, N, p in [(5, 77, 7), (5, 91, 7), (7, 143, 11), (7, 143, 13), (6, 143, 11), (10, 221, 13)]:
        for b in range(1, min(k, p - 2) + 1):
            plain = summary(jfast(B, k, N, JF_MODE="tau", JF_BUDGET=b)[1])
            sing = summary(jfast(B, k, N, JF_MODE="tau", JF_BUDGET=b, JF_SINGLE=p)[1])
            assert (plain["leaves"] > 0) == (sing["leaves"] > 0)
            assert sing["nodes"] <= plain["nodes"] and sing["single"] == p
    # refused where the argument does not apply: budget >= p - 1, enum mode, or classes covering 2 times mod p
    for k, N, p, env in [(10, 221, 13, dict(JF_MODE="enum")), (7, 143, 11, dict(JF_MODE="count")),
                         (5, 221, 13, dict(JF_MODE="tau", JF_BUDGET=5)), (12, 221, 13, dict(JF_MODE="tau", JF_BUDGET=12))]:
        e = dict(os.environ, JF_SINGLE=str(p), **{a: str(b) for a, b in env.items()})
        r = subprocess.run([os.path.join(B, "jfast"), str(k), str(N)], capture_output=True, text=True, env=e)
        assert r.returncode == 2


def test_tau_check(tmp_path):
    sys.path.insert(0, HERE)
    import tau_check
    row = dict(k=17, N=437, mode="tau", nsh=2, depth=5, budget=15, single=19, sb=1, dual=1, nodes=5, leaves=0, seconds=1)
    f = tmp_path / "t.jsonl"
    f.write_text(json.dumps(dict(row, shard=0)) + "\n" + json.dumps(dict(row, shard=1)) + "\n")
    assert tau_check.check(str(f))[0].startswith("PROVED")
    f.write_text(json.dumps(dict(row, shard=0)) + "\n")                      # negative: a shard is missing
    assert tau_check.check(str(f))[0].startswith("INCOMPLETE")
    f.write_text(json.dumps(dict(row, shard=0)) + "\n" + json.dumps(dict(row, shard=1, leaves=3)) + "\n")
    assert tau_check.check(str(f))[0] == "COVERS FOUND"                      # negative: a cover exists
    f.write_text(json.dumps(dict(row, shard=0)) + "\n" + json.dumps(dict(row, shard=1, budget=14)) + "\n")
    assert tau_check.check(str(f))[0] == "INCONSISTENT"


def test_shards_partition(B):
    for k, N, nsh, d in [(7, 143, 5, 3), (10, 17, 3, 2), (8, 143, 7, 4)]:
        full, _ = jfast(B, k, N)
        parts = []
        for i in range(nsh):
            parts += jfast(B, k, N, JF_NSH=nsh, JF_SHARD=i, JF_DEPTH=d)[0]
        assert sorted(parts) == sorted(full)


def test_knuth_and_strat_estimates(B):
    """Knuth / stratified estimates at k = 8, N = 143 against the exact counts."""
    full, r = jfast(B, 8, 143)
    s = summary(r)
    kn = json.loads(jfast(B, 8, 143, JF_MODE="knuth", JF_SAMPLES=200000, JF_SEED=1)[1].stdout)
    assert abs(kn["nodes"] - s["nodes"]) < 6 * kn["nodes_se"] + 1
    assert abs(kn["leaves"] - s["leaves"]) < 6 * kn["leaves_se"] + 1
    lines, r2 = jfast(B, 8, 143, JF_MODE="strat", JF_PDEPTH=3, JF_SAMPLES=3000, JF_SEED=2)
    st = json.loads(r2.stderr.strip().splitlines()[-1])
    assert set(lines) <= set(full)
    assert abs(st["orbits"] - s["orbits"]) < 6 * st["orbits_se"] + 1
    assert abs(st["nodes"] - s["nodes"]) < 6 * st["nodes_se"] + 1
    # JF_ALL=1 prints every base found (with class 1), each in the orbit of a canonical one
    allb, _ = jfast(B, 8, 143, JF_MODE="strat", JF_PDEPTH=3, JF_SAMPLES=300, JF_SEED=2, JF_ALL=1)
    assert allb and all(covers(M, 8, 143) and canon(M, 143) in set(full) for M in allb)
    assert any(canon(M, 143) != M for M in allb)


def test_negative_control_broken_enumerator(B):
    """-DBROKEN_FORBID loses covers: the count must differ from brute force somewhere."""
    bad = 0
    for k, N in [(7, 17), (10, 13), (5, 91), (7, 19)]:
        ref = bf(B, k, N)
        _, r = jfast(B, k, N, binary="jfast_broken")
        bad += summary(r)["multisets"] != ref["total"]
    assert bad > 0


def test_negative_control_checker():
    """The Python checker rejects a non-covering and a non-canonical multiset."""
    M = (1, 2, 3, 4, 5, 6, 7)                 # tight base at k = 7, N = 143
    assert covers(M, 7, 143) and canon(M, 143) == M
    assert not covers((1, 2, 3, 4, 5, 6, 8), 7, 143)
    M2 = tuple(sorted(fold(2 * w, 143) for w in M))
    assert covers(M2, 7, 143) and canon(M2, 143) != M2


def test_tight_base_437(B):
    """(1..17) is a joint base at N = 437 = 19*23; it closes at level 18 (chain 3,2,3).
    A base with a witness on (1/437)Z is flagged (negative control)."""
    M = tuple(range(1, 18))
    assert covers(M, 17, 437)
    assert not covers(tuple(range(1, 17)) + (18,), 17, 437)
    def xc(base, chain):
        r = subprocess.run([os.path.join(B, "xcasc"), "17", "437", chain], input=" ".join(map(str, base)) + "\n",
                           capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    j = xc(M, "3,2,3")
    assert j["lvl1_witness"] == 0 and j["empty_at"] == 18
    assert xc(M, "2")["empty_at"] is None
    assert xc(tuple(range(1, 17)) + (18,), "2")["lvl1_witness"] == 1


def test_joint_reduction_lemma_JR(B):
    """Every joint base at N = p q reduces to a level-one cover at p and at q."""
    for k, p, q in [(7, 11, 13), (5, 7, 13), (6, 11, 13), (5, 13, 17)]:
        lines, _ = jfast(B, k, p * q)
        assert lines
        for M in lines:
            for r in (p, q):
                assert covers(tuple(fold(w, r) for w in M), k, r)


if __name__ == "__main__":
    sys.exit(pytest.main(["-q", __file__]))
