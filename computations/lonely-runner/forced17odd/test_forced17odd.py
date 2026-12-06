"""Tests for the odd-prime forced-divisor search
(notes/lonely-runner/forced-divisor17-odd.md).

Run:  python3 -m pytest computations/lonely-runner/forced17odd/test_forced17odd.py -q
The C programs are compiled into a temporary directory.  The long runs are
not repeated; their merged per-subtree logs in results/ are re-checked, and
small parts are recomputed and compared.  FORCED17ODD_SLOW=1 adds the
independent level-81 count (about 2 min).
"""
from __future__ import annotations

import gzip
import os
import re
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_witness as cw  # noqa: E402

RES = os.path.join(HERE, "results")
F17 = os.path.join(HERE, "..", "forced17")


@pytest.fixture(scope="module")
def bins(tmp_path_factory):
    d = tmp_path_factory.mktemp("bin")
    out = {}
    for name, src in (("digits", HERE), ("ref_digits", HERE), ("cover", HERE), ("count81", HERE), ("pass2", HERE), ("csp", F17)):
        exe = str(d / name)
        subprocess.run(["gcc", "-O2", "-o", exe, os.path.join(src, name + ".c")], check=True)
        out[name] = exe
    return out


def digits(bins, args, **env):
    e = dict(os.environ, **{k: str(v) for k, v in env.items()})
    r = subprocess.run([bins["digits"]] + [str(a) for a in args], capture_output=True, text=True, env=e)
    assert r.returncode == 0, r.stderr
    lines = r.stdout.splitlines()
    summary = [ln for ln in lines if ln.startswith("digits p=")][-1]
    counts = {int(b): int(n) for b, n in re.findall(r" L(\d+)=(\d+)", summary.split(" cover-only")[0])}
    nodes = [tuple(int(t) for t in ln.split(":")[1].split()) for ln in lines if ln.startswith("NODE")]
    splits = {int(ln.split(":")[0].split()[1]): ln.split(":")[1].strip() for ln in lines if ln.startswith("SPLIT")}
    return counts, nodes, splits, summary


def ref(bins, p, E, a, A, look, fixed, parents):
    r = subprocess.run([bins["ref_digits"], str(p), str(E), str(a), str(A), str(look)] + [str(f) for f in fixed],
                       input="".join(" ".join(map(str, y)) + "\n" for y in parents), capture_output=True, text=True, check=True)
    return sorted(set(tuple(int(t) for t in ln.split()) for ln in r.stdout.splitlines()))


ROOT = [tuple([0] * 17)]


def test_lcm_prime_powers_close(bins):
    """2^4, 3^2, 5, 7, 11, 13, 17 are forced on the grid (1/p^E)Z; one step less is not."""
    for p, E in ((2, 4), (3, 2), (5, 1), (7, 1), (11, 1), (13, 1), (17, 1)):
        counts, _, _, _ = digits(bins, [p, E, E], DIG_PRINT=0)
        assert counts[E] == 0
        counts, nodes, _, _ = digits(bins, [p, E + 1, E], DIG_PRINT=1)
        assert counts[E] > 0 and cw.survivor(list(nodes[0]), p, E + 1, p ** E)


def test_digits_matches_reference_low_levels(bins):
    """3^3 with the coordinate 9: both programs give the same node sets at 3, 9, 27."""
    level = ROOT
    for a, n in ((0, 2), (1, 36), (2, 6435)):
        level = ref(bins, 3, 3, a, 7, 1, [9], level)
        assert len(level) == n
    counts, nodes, _, _ = digits(bins, [3, 3, 3, 9], DIG_PRINT=10 ** 9, DIG_LOOK=1)
    # at the top level digits knows the fixed coordinate only mod 27; compare with look off there
    counts0, nodes0, _, _ = digits(bins, [3, 3, 3, 9], DIG_PRINT=10 ** 9)
    assert counts0[1] == 2 and counts0[2] == 36 and counts0[3] == 6435
    top = ref(bins, 3, 3, 2, 7, 0, [9], ref(bins, 3, 3, 1, 7, 1, [9], ref(bins, 3, 3, 0, 7, 1, [9], ROOT)))
    assert sorted(set((9 % 27,) + y[1:] for y in top)) == sorted(set(nodes0))


def test_digits_matches_reference_on_subtrees(bins):
    """Four level-27 subtrees: the same level-81 node sets (with look), and for the
    smallest one the same level-243 set, in both programs."""
    for part in (0, 1234, 4000, 6434):
        _, nodes, splits, _ = digits(bins, [3, 3, 5, 9], DIG_SPLIT=3, DIG_NPARTS=6435, DIG_PART=part,
                                     DIG_PRINTSPLIT=1, DIG_PRINT=10 ** 9, DIG_STAB=0, DIG_LOOK=1, DIG_MAXLEVEL=4)
        parent = tuple(int(t) for t in splits[part].split())
        r4 = ref(bins, 3, 3, 3, 7, 1, [9], [parent])
        assert sorted(set(nodes)) == r4, part
        if part == 0:
            assert len(r4) == 48
            r5 = ref(bins, 3, 3, 4, 7, 1, [9], r4)
            c5, n5, _, _ = digits(bins, [3, 3, 7, 9], DIG_SPLIT=3, DIG_NPARTS=6435, DIG_PART=0,
                                  DIG_PRINT=10 ** 9, DIG_STAB=0, DIG_MAXLEVEL=5)
            assert len(r5) == 2922 and sorted(set(n5)) == r5


def test_options_do_not_change_counts(bins):
    base = None
    for env in ({}, {"DIG_FASTCAP": 0}, {"DIG_TIGHT": 0}, {"DIG_CAPBRANCH": 0}, {"DIG_CAPBRANCH": 2}):
        counts, _, _, _ = digits(bins, [3, 4, 6, 9], DIG_SPLIT=3, DIG_NPARTS=15444, DIG_PART=5000, DIG_PRINT=0, **env)
        base = base or counts
        assert counts == base, env
    assert base[4] > 0 and base[6] == 0


def canon(v, M, p, nfix):
    out = []
    for x in v[nfix:]:
        x %= M
        u = x
        while u and u % p == 0:
            u //= p
        if u % p > (p - 1) // 2:
            x = (M - x) % M
        out.append(x)
    return tuple(v[:nfix]) + tuple(sorted(out))


def test_residual_symmetry_keeps_every_orbit(bins):
    """With DIG_STAB the level-243 nodes are a subset of those without, and they
    meet every orbit of the units u = 1 mod 27 fixing the coordinate 9 mod 243."""
    kw = dict(DIG_SPLIT=3, DIG_NPARTS=6435, DIG_PART=40, DIG_PRINT=10 ** 9)
    _, n0, _, _ = digits(bins, [3, 3, 5, 9], DIG_STAB=0, **kw)
    _, n1, _, _ = digits(bins, [3, 3, 5, 9], DIG_STAB=1, **kw)
    A0, A1 = set(n0), set(n1)
    assert A1 <= A0 and len(A1) < len(A0)
    M = 243
    units = [u for u in range(1, M) if (u - 1) % 27 == 0 and (9 * u - 9) % M == 0]
    assert len(units) == 9
    for v in A0:
        orbit = {canon((v[0],) + tuple(x * u % M for x in v[1:]), M, 3, 1) for u in units}
        assert orbit <= A0 and orbit & A1


def test_level243_nodes_are_survivors_and_match_csp(bins):
    """One subtree: every level-243 node is a brute-force survivor mod 243, and the
    level-81 nodes with a child are exactly those the older CSP calls feasible."""
    kw = dict(DIG_SPLIT=3, DIG_NPARTS=6435, DIG_PART=4, DIG_STAB=0, DIG_PRINT=10 ** 9)
    _, n4, _, _ = digits(bins, [3, 3, 4, 9], **kw)
    _, n5, _, _ = digits(bins, [3, 3, 5, 9], **kw)
    for v in n5[:40]:
        assert cw.survivor(list(v), 3, 3, 243)
    # the coordinate 9 is fixed mod 243 in digits, so it is given to csp to that precision
    inp = "".join("17 9 243 " + " ".join(f"{x} 81" for x in v[1:]) + "\n" for v in n4)
    r = subprocess.run([bins["csp"], "3", "3", "81", "243"], input=inp, capture_output=True, text=True, check=True)
    feas = set()
    for ln in r.stdout.splitlines():
        if ln.startswith("FEAS"):
            t = [int(x) for x in ln.split()[2:]]
            feas.add(tuple(t[0::2]))
    with_child = {canon(tuple([9] + [x % 81 for x in v[1:]]), 81, 3, 1) for v in n5}
    assert feas == with_child and 0 < len(feas) < len(n4)


def test_cover_program(bins):
    def run(p, E, M, node="0"):
        r = subprocess.run([bins["cover"], str(p), str(E), str(M)], input=node + "\n", capture_output=True, text=True, check=True)
        return r.stdout
    for p, E, M in ((3, 2, 9), (2, 4, 16), (5, 1, 5), (17, 1, 17)):
        assert run(p, E, M).startswith("INFEAS")
    for p, E, M in ((3, 3, 243), (5, 2, 125), (19, 1, 342), (23, 1, 414), (5, 2, 450)):
        out = run(p, E, M)
        assert out.startswith("FEAS")
        v = [int(t) for t in out.splitlines()[1].split(":")[1].split()]
        assert cw.survivor(v, p, E, M)


def test_tight_vector():
    """(1..17): the lonely times on (1/M)Z are exactly k/18 with gcd(k, 18) = 1."""
    v = list(range(1, 18))
    for M in (27, 243, 729, 125, 625, 343, 121, 169, 289, 361, 529, 1024, 30, 210):
        assert cw.witness_free(v, M)
    for M in (18, 36, 342, 414, 486):
        assert cw.lonely_times(v, M) == [k * M // 18 for k in (1, 5, 7, 11, 13, 17)]
    assert cw.valsum(v, 3, 7, 3 ** 7) == 6 and cw.valsum(v, 5, 4, 5 ** 4) == 3 and cw.valsum(v, 7, 3, 7 ** 3) == 2
    for p in (11, 13, 17):
        assert cw.valsum(v, p, 2, p * p) == 1
    for p in (19, 23):
        assert cw.valsum(v, p, 1, p) == 0


def test_committed_witnesses():
    """Every negative control in results/witnesses.txt is a brute-force survivor."""
    n = 0
    for line in open(os.path.join(RES, "witnesses.txt")):
        if line.startswith("#") or not line.strip():
            continue
        head, body = line.split(":")
        p, E, M = (int(t) for t in head.split())
        assert cw.survivor([int(t) for t in body.split()], p, E, M), line
        n += 1
    assert n >= 10


def merged(tag):
    rows = [ln.split() for ln in gzip.open(os.path.join(RES, tag + ".done.txt.gz"), "rt")]
    assert [int(r[0]) for r in rows] == list(range(len(rows)))
    return rows


def test_merged_log_3_3(bins):
    """The complete 3^3 run: 6435 subtrees, level-81 total as in count81.c, no node at 729."""
    rows = merged("e3_fix9_A6")
    assert len(rows) == 6435
    assert sum(int(r[2]) for r in rows) == 34834905
    assert sum(int(r[4]) for r in rows) == 0
    # recompute three subtrees
    for part in (7, 3000, 6000):
        counts, _, _, _ = digits(bins, [3, 3, 6, 9], DIG_SPLIT=3, DIG_NPARTS=6435, DIG_PART=part, DIG_PRINT=0)
        assert [counts[4], counts[5], counts[6]] == [int(t) for t in rows[part][2:5]]


@pytest.mark.skipif(not os.environ.get("FORCED17ODD_SLOW"), reason="about 2 min")
def test_count81(bins):
    r = subprocess.run([bins["count81"]], capture_output=True, text=True, check=True)
    assert "cover=109218510 with look=34834905" in r.stdout
    counts, _, _, _ = digits(bins, [3, 3, 4, 9], DIG_PRINT=0, DIG_LOOK=1)
    assert counts[4] == 34834905


def test_merged_logs_3_4(bins):
    """The two 3^4 runs: complete, no node at 729; level-81 total of the case-9 run
    as in count81.c mode 21; a few subtrees recomputed."""
    rows = merged("e4_fix27_A6")
    assert len(rows) == 144486 and sum(int(r[4]) for r in rows) == 0
    assert sum(int(r[2]) for r in rows) == 110583413 and sum(int(r[3]) for r in rows) == 13402045
    for part in (11, 70000, 144000):
        counts, _, _, _ = digits(bins, [3, 4, 6, 27], DIG_SPLIT=3, DIG_NPARTS=144486, DIG_PART=part, DIG_PRINT=0)
        assert [counts[4], counts[5], counts[6]] == [int(t) for t in rows[part][2:5]]
    rows = merged("e4_fix9v3_A6")
    assert len(rows) == 9009 and sum(int(r[4]) for r in rows) == 0
    assert sum(int(r[2]) for r in rows) == 87289044 and sum(int(r[3]) for r in rows) == 56959080
    for part in (5, 4000, 9000):
        counts, _, _, _ = digits(bins, [3, 4, 6, 9], DIG_SPLIT=3, DIG_NPARTS=9009, DIG_PART=part, DIG_PRINT=0,
                                 DIG_MINVAL=3, DIG_MINVALLEVEL=2)
        assert [counts[4], counts[5], counts[6]] == [int(t) for t in rows[part][2:5]]


def test_valuation_split_is_the_3_3_search(bins):
    """digits 3 4 . 9 = (valuation sum 3 part) + (digits 3 3 . 9), level by level."""
    full, _, _, _ = digits(bins, [3, 4, 4, 9], DIG_PRINT=0, DIG_MAXLEVEL=3)
    part3, _, _, _ = digits(bins, [3, 4, 4, 9], DIG_PRINT=0, DIG_MAXLEVEL=3, DIG_MINVAL=3, DIG_MINVALLEVEL=2)
    e3, _, _, _ = digits(bins, [3, 3, 4, 9], DIG_PRINT=0, DIG_MAXLEVEL=3)
    assert full[2] == part3[2] + e3[2] == 64 and full[3] == part3[3] + e3[3] == 15444


@pytest.mark.skipif(not os.environ.get("FORCED17ODD_SLOW"), reason="about 15 min")
def test_count81_3_4(bins):
    for mode, args, env, n in ((3, [3, 4, 6, 27], {}, 183026898), (21, [3, 4, 6, 9], {"DIG_MINVAL": 3, "DIG_MINVALLEVEL": 2}, 87289044)):
        r = subprocess.run([bins["count81"], str(mode)], capture_output=True, text=True, check=True)
        assert f"with look={n}" in r.stdout
        counts, _, _, _ = digits(bins, args, DIG_PRINT=0, DIG_STAB=0, DIG_MAXLEVEL=4, **env)
        assert counts[4] == n


# ---------- the independent second pass (pass2.c) ----------

def pass2(bins, case, sub, nsub, **env):
    e = dict(os.environ, **{k: str(v) for k, v in env.items()})
    r = subprocess.run([bins["pass2"], case, str(sub), str(nsub), os.devnull], capture_output=True, text=True, env=e, check=True)
    return r.stdout.splitlines()


def test_pass2_merged_logs():
    """The merged logs of the second pass are complete, reproduce the level-81 counts of
    count81.c, lose no orbit in case C, and contain no feasible node."""
    import gzip
    for case, nsub, n81 in (("A", 6435, 109218510), ("B", 9009, 259506531), ("C", 735471, 515266974)):
        rows = [ln.split() for ln in gzip.open(os.path.join(RES, f"pass2_{case}.done.txt.gz"), "rt")]
        assert [int(t[0]) for t in rows] == list(range(nsub))
        assert sum(int(t[1]) for t in rows) == n81
        assert sum(int(t[3]) for t in rows) == 0
        if case == "C":
            assert sum(int(t[5]) for t in rows) == n81
            assert 27 * sum(int(t[2]) for t in rows) == n81
        else:
            assert all(t[1] == t[2] for t in rows)


def test_pass2_subtrees_recomputed(bins):
    """A few subtrees of each case, recomputed with the committed source."""
    import gzip
    for case, nsub, subs in (("A", 6435, (45, 80)), ("B", 9009, (134, 493)), ("C", 735471, (13819, 13945))):
        rows = {int(ln.split()[0]): ln.split() for ln in gzip.open(os.path.join(RES, f"pass2_{case}.done.txt.gz"), "rt")}
        for sub in subs:
            out = pass2(bins, case, sub, nsub)[-1]
            m = re.search(r"level-81 nodes (\d+), kept (\d+), feasible (\d+), search nodes (\d+), orbit sum (\d+)", out)
            got = [str(sub)] + list(m.groups())
            assert got[:len(rows[sub])] == rows[sub]


def test_pass2_search_positive_control(bins):
    """Stage 3 of pass2.c asked for the times of denominator 243 only, against csp.c
    (target 243) on every level-81 node of one subtree: the same feasible set, not empty."""
    lines = [ln for ln in pass2(bins, "A", 45, 6435, PASS2_ONLY243=1, PASS2_PRINT=1) if ln.startswith("NODE")]
    assert len(lines) == 1407
    mine, inp = set(), []
    for ln in lines:
        head, res = ln.split(":")
        res = res.split()
        assert res[0] == "9"
        node = "17 9 243 " + " ".join(f"{x} 81" for x in res[1:])
        inp.append(node)
        if head == "NODE 1":
            mine.add(node)
    r = subprocess.run([bins["csp"], "3", "3", "81", "243"], input="\n".join(inp) + "\n", capture_output=True, text=True, check=True)
    theirs = {ln[5:].strip() for ln in r.stdout.splitlines() if ln.startswith("FEAS ")}
    assert mine == theirs and len(mine) == 276
