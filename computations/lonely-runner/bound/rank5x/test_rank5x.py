"""Tests for the window enumeration and the rank-5/6 assembly
(run: python3 -m pytest test_rank5x.py).  About 8 minutes.

The production windows of notes/lonely-runner/bound-rank5-deep.md section 4
take longer (log in data/cells_n17.txt, written by make_log.py) and are re-run here only for the
fast ones; RANK5X_FULL=1 re-runs all of them.
"""
import json
import os
import subprocess
import sys
from collections import Counter
from fractions import Fraction as Fr

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_window as RW  # noqa: E402
import window as W  # noqa: E402
import assemble5 as AS  # noqa: E402
from run_census import endpoints, QD  # noqa: E402

BOUND = os.path.dirname(HERE)


@pytest.fixture(scope="module")
def bins(tmp_path_factory):
    d = tmp_path_factory.mktemp("r5xbin")
    out = {}
    for name, src, extra in [("windowc", os.path.join(HERE, "windowc.c"), []),
                             ("sect4", os.path.join(BOUND, "rank4", "sect.c"), ["-DR=4"]),
                             ("sectj5", os.path.join(BOUND, "rank5", "sectj.c"), ["-DR=5"])]:
        path = str(d / name)
        subprocess.run(["gcc", "-O2"] + extra + ["-o", path, src], check=True)
        out[name] = path
    return out


def census_records(binary, n, prof, amax=None):
    lo, hi = endpoints(n)
    args = [binary, str(n), str(lo.numerator), str(hi.numerator), str(QD), "2"]
    if amax is not None:
        args.append(str(amax))
    out = subprocess.run(args + [str(x) for x in prof], capture_output=True, text=True, check=True).stdout
    recs = []
    for line in out.splitlines():
        if line.startswith("ADM"):
            f = dict(kv.split("=") for kv in line.split()[1:])
            recs.append((int(f["a"]), int(f["g"])))
    return recs


def window_pairs(binary, prof, a_range, gstar, n=17, env=None):
    pairs = Counter()
    for a in a_range:
        for x in RW.run(binary, a, gstar, prof, n, env)["admitted"]:
            pairs[(x["a"], x["g"])] += 1
    return pairs


# ------------------------------------------------------------------ validation against the census
@pytest.mark.parametrize("prof", [(3, 3, 3, 3), (3, 3, 5, 5), (3, 3, 3, 5), (3, 5, 5, 5)])
def test_window_matches_rank4_census_n17(bins, prof):
    # with g* = 0 the window lists every admitted row space; the census lists every admitted
    # multiplicity vector: the sets of (a, g) must agree (bound-rank4.md section 4)
    cen = set(census_records(bins["sect4"], 17, prof))
    win = set(window_pairs(bins["windowc"], prof, range(5, 18), 0))
    assert win == cen


def test_window_matches_allikvere_n15_high_gram(bins):
    # Allikvere's 16 rank-4 classes with g >= 168 at n = 15 (rank4/data, pinned hash in bound-rank4.md)
    data = json.load(open(os.path.join(BOUND, "rank4", "data", "allikvere_n15_rank4_high_gram_classes.json")))
    his = sorted((sum(1 for col in c["columns"] if any(col)), c["gram"]) for c in data["classes"])
    ours = set()
    for prof in [(3, 3, 3, 7), (3, 3, 5, 5)]:
        ours |= set(window_pairs(bins["windowc"], prof, range(5, 16), 167, n=15))
    assert sorted(ours) == his and len(his) == 16


@pytest.mark.parametrize("prof,a", [((3, 3, 3, 3, 3), 6), ((3, 3, 3, 3, 5), 7), ((3, 3, 3, 5, 5), 7)])
def test_window_matches_rank5_census(bins, prof, a):
    cen = {(aa, g) for aa, g in census_records(bins["sectj5"], 17, prof, amax=a) if aa == a}
    win = set(window_pairs(bins["windowc"], prof, [a], 0))
    assert cen and win == cen


# ------------------------------------------------------------------ production windows (fast ones)
FAST = [((7, 7, 7, 7, 7, 7), 8, 103892), ((3, 5, 9, 9, 9), 10, 10164), ((3, 7, 7, 9, 9), 10, 10164),
        ((5, 5, 7, 7, 9), 10, 10164), ((5, 7, 7, 7, 9), 10, 10164), ((7, 7, 7, 7, 9), 10, 10164),
        ((7, 7, 7, 7, 9), 11, 15701)]


@pytest.mark.parametrize("prof,a,gstar", FAST)
def test_production_windows_fast(bins, prof, a, gstar):
    res = RW.run(bins["windowc"], a, gstar, prof)
    assert res["admitted"] == []


def test_production_cells_logged():
    """Every (profile, support) the assembly relies on is covered in the log
    data/cells_n17.txt, either by a window run (no admitted section) or by a
    complete census run of sectj at AMAX >= a (no admitted record of support a
    with g > g*)."""
    lines = open(os.path.join(HERE, "data", "cells_n17.txt")).read().splitlines()
    assert missing_cells(lines) == []
    # negative controls: dropping the census line of (7,7,7,7,7), or one window line, leaves a gap
    assert missing_cells([l for l in lines if "prof=7,7,7,7,7 amax=10" not in l]) == [((7, 7, 7, 7, 7), 10, 10164)]
    assert missing_cells([l for l in lines if not (l.startswith("WINDOW") and "prof=9,9,9,9,9,9" in l)]) == \
        [((9, 9, 9, 9, 9, 9), 10, 420488)]


def missing_cells(lines):
    covered = set()
    for line in lines:
        if line.startswith("WINDOW "):
            summ, py = line[7:].split("|")
            f = dict(kv.split("=") for kv in summ.split()[1:])
            assert f["shard"] == "0/1" and "admitted=0 " in py
            covered.add((tuple(int(x) for x in f["prof"].split(",")), int(f["a"]), int(f["gstar"])))
        elif line.startswith("CENSUS "):
            f = dict(kv.split("=") for kv in line.split()[1:] if "=" in kv)
            assert f["shard"] == "0/1"
            prof = tuple(int(x) for x in f["prof"].split(","))
            amax = int(f["amax"])
            recs = [tuple(map(int, r.split(":"))) for r in f["records"].split(",") if r] if f["records"] != "none" else []
            for (r, a), (gstar, _) in AS.WINDOWS.items():
                if len(prof) == r and a <= amax and not any(aa == a and g > gstar for aa, g in recs):
                    covered.add((prof, a, gstar))
    out = []
    for (r, a), (gstar, adm) in AS.WINDOWS.items():
        assert adm == []
        out += [(prof, a, gstar) for prof in AS.window_profiles(r, a, gstar) if (prof, a, gstar) not in covered]
    return out


@pytest.mark.skipif(not os.environ.get("RANK5X_FULL"), reason="long (hours); set RANK5X_FULL=1")
def test_production_windows_full(bins):
    """Re-run every WINDOW line of the log (census-covered cells are re-run with rank5/sectj.c)."""
    for line in open(os.path.join(HERE, "data", "cells_n17.txt")):
        if line.startswith("WINDOW "):
            f = dict(kv.split("=") for kv in line[7:].split("|")[0].split()[1:])
            prof = tuple(int(x) for x in f["prof"].split(","))
            assert RW.run(bins["windowc"], int(f["a"]), int(f["gstar"]), prof)["admitted"] == []


# ------------------------------------------------------------------ assembly
def test_assembly():
    base = AS.assemble(windows={})
    assert abs(float(base["target"]) - 641.293533) < 1e-6 and base["argmin"] == 5    # bound-rank4-exclusion.md
    old = AS.assemble(windows={}, deep4=False)                                         # bound-rank5.md
    assert abs(float(old["target"]) - 646.040584) < 1e-6 and old["argmin"] == 4
    res = AS.assemble()
    assert res["argmin"] == 6 and abs(float(res["J_min"]) - 64.372840) < 1e-5
    assert abs(float(res["target"]) - 634.881845) < 1e-6
    assert res["target"] < Fr(635412, 1000)
    by5 = res["by_support"][5]
    assert by5[10][0] == 10125 and by5[11][0] == 15435
    by6 = res["by_support"][6]
    assert by6[8][0] == 84035 and by6[10][0] == 413343


# ------------------------------------------------------------------ negative controls
def test_negative_controls(bins):
    # 1. the threshold is strict and has teeth: (3,3,5,5) at a = 6 admits g = 133 above 132, nothing above 133
    assert {x["g"] for x in RW.run(bins["windowc"], 6, 132, (3, 3, 5, 5))["admitted"]} == {133}
    assert RW.run(bins["windowc"], 6, 133, (3, 3, 5, 5))["admitted"] == []
    # 2. an invalid Fischer prune (prod (s_i - 1)) loses the g = 133 sections
    assert RW.run(bins["windowc"], 6, 100, (3, 3, 5, 5), env={"BREAK_FISCHER": "1"})["admitted"] == []
    # 3. without the section prunes the C leaves are a strict superset, the Python tests
    #    reject the extra ones, and the admitted (a, g) set is unchanged
    on = RW.run(bins["windowc"], 6, 100, (3, 3, 5, 5))
    off = RW.run(bins["windowc"], 6, 100, (3, 3, 5, 5), env={"NOSECT": "1"})
    assert off["leaves"] > on["leaves"] and off["rejected"]
    assert {(x["a"], x["g"]) for x in off["admitted"]} == {(x["a"], x["g"]) for x in on["admitted"]}
    # 4. without the row-sign quotient: more leaves, same admitted (a, g) set
    rs = RW.run(bins["windowc"], 6, 0, (3, 3, 3, 3), env={"ROWSIGN": "0"})
    r1 = RW.run(bins["windowc"], 6, 0, (3, 3, 3, 3))
    assert rs["leaves"] > r1["leaves"]
    assert {(x["a"], x["g"]) for x in rs["admitted"]} == {(x["a"], x["g"]) for x in r1["admitted"]}
    # 5. the Python enumerator (no section prunes) and the C one agree on the det window
    st = {}
    py = sum(1 for _ in W.enumerate_window((3, 3, 5, 5), 6, 100, st))
    c = RW.run(bins["windowc"], 6, 100, (3, 3, 5, 5), env={"NOSECT": "1", "ROWSIGN": "0"})
    assert py == c["leaves"] == 4664
    # 6. the prunes added for speed (Schur coordinate cut, tail Riesz bound) change no leaf, and
    #    the deliberately invalid "no tail" bound (BREAK_TAIL=1) loses every admitted section
    for prof, a in [((3, 3, 3, 3, 3), 6), ((3, 3, 3, 5, 5), 7), ((3, 3, 5, 5), 6)]:
        ref = RW.run(bins["windowc"], a, 0, prof, env={"NOTAIL": "1", "NOSCHUR": "1"}, check=False)
        new = RW.run(bins["windowc"], a, 0, prof, check=False)
        assert ref["leaves"] == new["leaves"] > 0 and ref["raw"] == new["raw"]
        assert RW.run(bins["windowc"], a, 0, prof, env={"BREAK_TAIL": "1"}, check=False)["leaves"] == 0
    # 7. the incremental determinant agrees with Bareiss at every node (CHECKDET exits 2 otherwise)
    RW.run(bins["windowc"], 10, 10164, (5, 5, 7, 7, 9), env={"CHECKDET": "1"})
    # 8. the assembly with a (fake) admitted g above g* moves the target back above the gate line
    fake = dict(AS.WINDOWS)
    fake[(6, 10)] = (420488, [531441])
    assert AS.assemble(windows=fake)["target"] > Fr(635412, 1000)
