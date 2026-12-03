"""Tests for the Silver gate audit tools (silver/gates), with negative controls.

Fast tests build our own C tools in a temp dir.  Tests that read Silver's evidence tarball run only when
SILVER_EVIDENCE points at an unpacked evidence_k17_final/ directory (it is never committed).

    python3 -m pytest -q test_silver_gates.py
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import parse_silver  # noqa: E402

EV = os.environ.get("SILVER_EVIDENCE", "")
FLAGS = dict(LRC_PRUNE="0", LRC_ORDERLY="1", LRC_IRR="2", LRC_ORDER="1", LRC_FINISH="1")


@pytest.fixture(scope="module")
def bins(tmp_path_factory):
    d = tmp_path_factory.mktemp("bin")
    for name, src, extra in (("covcheck", os.path.join(HERE, "covcheck.c"), []),
                             ("cover_canon", os.path.join(LR, "gate251", "cover_canon.c"), []),
                             ("cg1", os.path.join(LR, "covergen.c"), ["-DWFIX=1", "-lm"]),
                             ("cg2", os.path.join(LR, "covergen.c"), ["-DWFIX=2", "-lm"])):
        subprocess.run(["gcc", "-O2", "-o", str(d / name), src] + extra, check=True)
    return d


def run(cmd, inp="", env=None):
    e = dict(os.environ)
    e.update(env or {})
    return subprocess.run(cmd, input=inp, capture_output=True, text=True, env=e)


def covers(bins, p, kmax=None):
    env = dict(FLAGS)
    if kmax:
        env["LRC_KMAX"] = str(kmax)
    h = (p - 1) // 2
    cg = "cg1" if h + 1 <= 64 else "cg2"
    r = run([str(bins / cg), "17", str(p)], env=env)
    assert r.returncode == 0, r.stderr
    return [l for l in r.stdout.splitlines() if l.strip()]


def test_kmax_equals_filtered_full_run(bins):
    """LRC_KMAX=16 / 15 prints exactly the <= 16 / <= 15-class covers of the full orderly run (p = 79)."""
    full = covers(bins, 79)
    assert len(full) == 86309          # orbit count recorded in gate251.md 1.3 for p = 79
    for s in (16, 15, 14):
        cap = covers(bins, 79, s)
        assert sorted(cap) == sorted(l for l in full if len(l.split()) <= s)
    # negative control: an out-of-range LRC_KMAX is refused
    r = run([str(bins / "cg2"), "17", "79"], env=dict(FLAGS, LRC_KMAX="18"))
    assert r.returncode != 0


def test_covcheck_accepts_covers_and_rejects_controls(bins):
    p = 79
    rows = covers(bins, p)[:2000]
    r = run([str(bins / "covcheck"), "17", str(p)], "\n".join(rows) + "\n")
    assert r.returncode == 0 and " ok 2000 " in r.stdout
    row = list(map(int, rows[0].split()))
    h = (p - 1) // 2
    extra = next(x for x in range(1, h + 1) if x not in row)
    controls = {
        "not_cover": " ".join(map(str, row[:-1])),                 # a class dropped
        "not_minimal": " ".join(map(str, sorted(row + [extra]))),  # a redundant class added
        "bad_range": " ".join(map(str, row[:-1] + [h + 1])),
        "dup_class": " ".join(map(str, row + [row[0]])),
    }
    for what, line in controls.items():
        r = run([str(bins / "covcheck"), "17", str(p)], line + "\n")
        assert r.returncode == 1 and re.search(r"%s 1\b" % what, r.stdout), (what, r.stdout)


def test_canon_is_orbit_invariant_and_separates_orbits(bins):
    p = 79
    h = (p - 1) // 2
    rows = covers(bins, p)[:300]
    rng = random.Random(5)
    moved = []
    for l in rows:
        u = rng.randrange(1, p)
        moved.append(" ".join(map(str, sorted(min(u * x % p, p - u * x % p) for x in map(int, l.split())))))
    a = run([str(bins / "cover_canon"), str(p)], "\n".join(rows) + "\n").stdout.splitlines()
    b = run([str(bins / "cover_canon"), str(p)], "\n".join(moved) + "\n").stdout.splitlines()
    assert a == b
    assert len(set(a)) == len(a)       # orderly output: one cover per orbit
    # negative control: a different orbit (a class replaced) gets another canonical form
    r0 = list(map(int, rows[0].split()))
    other = " ".join(map(str, sorted(set(r0[:-1] + [next(x for x in range(h, 0, -1) if x not in r0)]))))
    c = run([str(bins / "cover_canon"), str(p)], other + "\n").stdout.strip()
    assert c not in a[:1]


def _fake_census_page():
    """A small self-consistent page in the check17r format (made-up numbers, q = 37, n = 18)."""
    return """CENSUS CERTIFICATE (claude_k17route), K = 17 speeds, prime q = 37   (n = 18 classes, m = 2)
fixed parameters: LMAX = 64, QT = 336, relation 18*d_q(a c) < q; all arithmetic exact.  plan: 37 2 5 10 15:1 audcov:2:4
   pass A: orbit17f (orbit.cpp + front end); shards failing a check: 0; tasks 4/4; nodes 100
     rows emitted = received: 26  bytes 900  checksum 00000000000000aa  by size: 15:1 16:5 17:20
     f = 0: 20 rows  L2[improper=3 closed=0 tight=1]  OPEN = 0
     f = 1: 90 rows (= 18 x 5)  L2[improper=4 closed=1 tight=0]  OPEN = 0
   pass B: myrow17f (audit's myrow.cpp + front end), search run again; shards failing a check: 0; tasks 4/4; nodes 100
     rows emitted = received: 26  bytes 900  checksum 00000000000000aa  by size: 15:1 16:5 17:20
     f = 0: 20 rows  L2[improper=3 closed=0 tight=1]  OPEN = 0
     f = 1: 90 rows (= 18 x 5)  L2[improper=4 closed=1 tight=0]  OPEN = 0; 2^17 re-lifts 3, mismatches 0
   A against B identical in all 2 shards: YES
   full run, kept rows of pass A: 6 rows -> 5 orbits {15: 1, 16: 4} sha256 0123456789abcdef
   capped sbdd2c 16 q den=18: 6 rows (nodes 50) -> 5 orbits sha256 0123456789abcdef
   independent search (audcov q 16, 2 parts (TD=4), shares no code with sbdd2): 5 orbits sha256 0123456789abcdef
   least cover size tau_17(37) = 15; families f = 17 - s for s = [15]
   s = 15 (f = 2): 1 orbits, U = 1 x C(19,2) = 171 rows, 2 shards per tester; L2[improper=1 closed=0 tight=0]; OPEN = 0; testers agree: YES
TOTAL rows tested by each of the two implementations: f=0 20 + f=1 90 + f>=2 171 = 281 ; OPEN = 0
VERDICT K=17 q=37 : CERTIFIED (census route; conditional on H1-H6 above): q = 37 divides v_1...v_17
"""


def test_parse_census_consistency_and_controls():
    good = parse_silver.parse_census(_fake_census_page())
    assert good["fail"] == [] and good["total_rows"] == 281 and good["tau"] == 15
    bad_cases = [
        ("by size: 15:1 16:5 17:20", "by size: 15:1 16:5 17:21", 1),   # sizes no longer add up (pass A)
        ("f>=2 171 = 281", "f>=2 171 = 282", 1),                        # TOTAL arithmetic
        ("U = 1 x C(19,2) = 171", "U = 1 x C(19,2) = 170", 1),          # family U arithmetic
        ("-> 5 orbits sha256 0123456789abcdef\n   independent", "-> 5 orbits sha256 0123456789abcdee\n   independent", 1),
        ("tau_17(37) = 15", "tau_17(37) = 14", 1),
    ]
    for old, new, cnt in bad_cases:
        t = _fake_census_page().replace(old, new, cnt)
        assert t != _fake_census_page()
        r = parse_silver.parse_census(t)
        assert r["fail"], (old, new)


@pytest.mark.skipif(not EV, reason="set SILVER_EVIDENCE to the unpacked evidence_k17_final/")
def test_canon_reproduces_his_sha_on_337(bins, tmp_path):
    """Our canonicalisation of his capped15 rows at 337 gives the sha256 printed on his page (format check);
    negative control: dropping one row changes it."""
    import hashlib
    import tarfile
    with tarfile.open(os.path.join(EV, "census", "k17census_337.tgz")) as t:
        raw = t.extractfile("337/cov/capped15.txt.xz").read()
        page = t.extractfile("337/CERT_337.txt").read().decode()
    rows = subprocess.run(["xz", "-dc"], input=raw, capture_output=True, check=True).stdout.decode()
    want = re.search(r"capped sbdd2c 15 q den=18: \d+ rows -> \d+ orbits \{[^}]*\} sha256 (\w+)", page).group(1)
    def sha_of(text):
        c = run([str(bins / "cover_canon"), "337"], text).stdout
        return hashlib.sha256("".join(sorted(set(c.splitlines(True)))).encode()).hexdigest()
    assert sha_of(rows).startswith(want)
    assert not sha_of("".join(rows.splitlines(True)[1:])).startswith(want)


def test_replay_orbits_pass_and_fail(tmp_path):
    """Our pipeline closes the tight orbit at 719 (level 18); a non-minimal row is rejected."""
    if not shutil.which("gcc"):
        pytest.skip("no gcc")
    good = tmp_path / "good.txt"
    good.write_text("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17\n")
    r = subprocess.run(["bash", os.path.join(HERE, "replay_orbits.sh"), str(tmp_path), "719", str(good), "tight"], capture_output=True, text=True)
    out = json.load(open(tmp_path / "r_tight.json"))
    assert r.returncode == 0 and out["pass"] and out["closing_level_hist"].get("18") == 1
    bad = tmp_path / "bad.txt"
    bad.write_text("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 18\n")   # not a cover at 719
    r = subprocess.run(["bash", os.path.join(HERE, "replay_orbits.sh"), str(tmp_path), "719", str(bad), "bad"], capture_output=True, text=True)
    out = json.load(open(tmp_path / "r_bad.json"))
    assert r.returncode != 0 and not out["pass"]
