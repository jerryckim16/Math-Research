"""Tests for engine17.c (level-one minimal-cover generator) and covhash.c.

Run: python3 -m pytest test_engine17.py   (4 to 6 min on 4 cores; builds into a temp dir)

What is checked (all exact comparisons of output sets):
  1. brute force (Python, all subsets) = engine17 with E17_D=-1 (every minimal
     cover containing the class 1) at small (k, p);
  2. E17_D=-1 output = covergen.c plain output (as sets of sorted covers);
  3. for D in 0..6 and several weight settings: exactly one cover per unit
     orbit of the D=-1 output (orbit sets equal, no orbit twice);
  4. the union of shards = the unsharded output, for several shard depths;
  5. E17_KMAX: the covers with at most KMAX classes of the full run;
  6. covhash's canonical form = gate251/cover_canon.c (which tries every unit);
  7. negative controls: dropping or duplicating a cover changes the fingerprint;
  8. the Knuth probe mode runs and is within a factor 2 of the exact node count;
  9. the gate pipeline with engine17 equals the covergen pipeline on a small gate,
     and reports a non-closing prime as failed;
 10. the AVX-512BW and the scalar code paths walk the same tree.
"""
import itertools
import os
import random
import re
import subprocess
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)
SMALL = [(5, 41), (7, 61), (8, 101), (9, 137), (10, 127), (14, 89)]


@pytest.fixture(scope="module")
def bins():
    d = tempfile.mkdtemp(prefix="e17test")
    out = {}
    for name, src, flags in [
        ("e17", os.path.join(HERE, "engine17.c"), ["-O2"]),
        ("e17w1", os.path.join(HERE, "engine17.c"), ["-O2", "-DWFIX=1"]),
        ("e17native", os.path.join(HERE, "engine17.c"), ["-O3", "-march=native"]),        # AVX-512BW paths where available
        ("e17scalar", os.path.join(HERE, "engine17.c"), ["-O3", "-march=native", "-mno-avx512f", "-mno-avx512bw"]),
        ("covhash", os.path.join(HERE, "covhash.c"), ["-O2"]),
        ("cg", os.path.join(LR, "covergen.c"), ["-O2"]),
        ("canon", os.path.join(LR, "gate251", "cover_canon.c"), ["-O2"]),
    ]:
        out[name] = os.path.join(d, name)
        subprocess.run(["gcc"] + flags + ["-o", out[name], src, "-lm"], check=True)
    return out


def run(cmd, env=None, inp=None):
    e = dict(os.environ)
    for k in list(e):
        if k.startswith("E17_") or k.startswith("LRC_"):
            del e[k]
    e.update(env or {})
    r = subprocess.run(cmd, env=e, input=inp, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout, r.stderr


def covers(text):
    return [tuple(sorted(map(int, l.split()))) for l in text.splitlines() if l.strip()]


def fold(x, p):
    x %= p
    return min(x, p - x)


def canon(c, p):
    """Least sorted image over ALL units (independent of covhash's shortcut)."""
    return min(tuple(sorted(fold(u * s, p) for s in c)) for u in range(1, (p - 1) // 2 + 1))


def brute(k, p):
    h = (p - 1) // 2
    cov = [0] * (h + 1)
    for v in range(1, h + 1):
        for a in range(1, h + 1):
            if (k + 1) * fold(a * v, p) < p:
                cov[v] |= 1 << a
    full = sum(1 << a for a in range(1, h + 1))
    res = set()
    for n in range(1, k + 1):
        for rest in itertools.combinations(range(2, h + 1), n - 1):
            c = (1,) + rest
            u = 0
            for x in c:
                u |= cov[x]
            if u != full:
                continue
            if all(_union(cov, c, x) != full for x in c):   # minimal: no class can be dropped
                res.add(c)
    return res


def _union(cov, c, skip):
    u = 0
    for x in c:
        if x != skip:
            u |= cov[x]
    return u


def test_bruteforce_small(bins):
    for k, p in [(4, 31), (5, 41), (6, 43), (6, 53)]:
        want = brute(k, p)
        out, _ = run([bins["e17"], str(k), str(p)], {"E17_D": "-1"})
        got = covers(out)
        assert len(got) == len(set(got))
        assert set(got) == want, (k, p)
        # and one per orbit with the default settings
        out, _ = run([bins["e17"], str(k), str(p)])
        reps = covers(out)
        assert sorted(canon(c, p) for c in reps) == sorted({canon(c, p) for c in want}), (k, p)


def test_all_minimal_covers_equal_covergen_plain(bins):
    for k, p in SMALL:
        a, _ = run([bins["cg"], str(k), str(p)])
        for env in ({"E17_D": "-1"}, {"E17_D": "-1", "E17_WIT": "0", "E17_WTOP": "0"}, {"E17_D": "-1", "E17_WIT": "9", "E17_UPSH": "1", "E17_DNSH": "2"}):
            b, _ = run([bins["e17"], str(k), str(p)], env)
            ca, cb = covers(a), covers(b)
            assert len(cb) == len(set(cb))
            assert set(ca) == set(cb), (k, p, env)


def test_one_cover_per_orbit_all_depths(bins):
    for k, p in SMALL:
        full, _ = run([bins["e17"], str(k), str(p)], {"E17_D": "-1"})
        orbits = sorted({canon(c, p) for c in covers(full)}) if p < 100 else None
        ref = None
        for D in (0, 1, 2, 3, 6, 12):
            for env in ({}, {"E17_WIT": "0", "E17_WTOP": "0"}, {"E17_WIT": "7", "E17_WTOP": "50", "E17_DTOP": "6", "E17_UPSH": "1", "E17_DNSH": "0"}, {"E17_FWD": "0"}):
                e = dict(env, E17_D=str(D))
                out, err = run([bins["e17"], str(k), str(p)], e)
                _, fp = run([bins["covhash"], str(p), "canon"], inp=out)
                cs, _ = run([bins["covhash"], str(p), "canon"], inp=out)
                key = (sorted(cs.splitlines()), re.search(r"lines.*", fp).group(0))
                if ref is None:
                    ref = key
                    lines = sorted(tuple(map(int, l.split())) for l in cs.splitlines())
                    assert len(lines) == len(set(lines)), "an orbit printed twice"
                    if orbits is not None:
                        assert lines == orbits, (k, p)
                    else:  # orbit count from the D=-1 fingerprint lines
                        cf, _ = run([bins["covhash"], str(p), "canon"], inp=full)
                        assert sorted(set(cf.splitlines())) == sorted(cs.splitlines()), (k, p)
                assert key == ref, (k, p, D, env)
                assert int(re.search(r"minimal_covers (\d+)", err).group(1)) == len(ref[0])


def test_same_as_covergen_orderly(bins):
    """With D = 1 the canonical form is that of covergen's LRC_ORDERLY: identical covers."""
    for k, p in SMALL:
        a, _ = run([bins["cg"], str(k), str(p)], {"LRC_ORDERLY": "1", "LRC_IRR": "2", "LRC_ORDER": "1", "LRC_FINISH": "1"})
        b, _ = run([bins["e17"], str(k), str(p)], {"E17_D": "1"})
        assert sorted(covers(a)) == sorted(covers(b)), (k, p)


def test_sharding_union(bins):
    for k, p, depths in [(10, 127, (1, 2, 3, 5)), (14, 89, (2, 4, 6, 10))]:
        whole, _ = run([bins["e17"], str(k), str(p)])
        want = sorted(covers(whole))
        for sd in depths:
            for nsh in (3, 7):
                got = []
                for r in range(nsh):
                    out, _ = run([bins["e17"], str(k), str(p)], {"E17_NSHARDS": str(nsh), "E17_SHARD": str(r), "E17_SHARD_DEPTH": str(sd)})
                    got += covers(out)
                assert sorted(got) == want, (k, p, sd, nsh)


def test_kmax_and_wfix(bins):
    for k, p in [(10, 127), (14, 89)]:
        whole, _ = run([bins["e17"], str(k), str(p)], {"E17_D": "-1"})
        for kmax in (k - 1, k - 2):
            out, _ = run([bins["e17"], str(k), str(p)], {"E17_D": "-1", "E17_KMAX": str(kmax)})
            assert sorted(covers(out)) == sorted(c for c in covers(whole) if len(c) <= kmax)
            a, _ = run([bins["e17"], str(k), str(p)], {"E17_KMAX": str(kmax)})
            b, _ = run([bins["cg"], str(k), str(p)], {"LRC_KMAX": str(kmax), "LRC_ORDERLY": "1", "LRC_IRR": "2", "LRC_ORDER": "1", "LRC_FINISH": "1"})
            assert sorted(canon(c, p) for c in covers(a)) == sorted(canon(c, p) for c in covers(b))
    a, ea = run([bins["e17"], "10", "127"])
    b, eb = run([bins["e17w1"], "10", "127"])   # compile-time width: same tree, same output
    assert a == b and re.search(r"nodes \d+", ea).group(0) == re.search(r"nodes \d+", eb).group(0)


def test_covhash_canonical_form_and_controls(bins):
    k, p = 14, 89
    out, _ = run([bins["e17"], str(k), str(p)], {"E17_D": "-1", "E17_KMAX": "13"})
    a, _ = run([bins["canon"], str(p)], inp=out)
    b, fp = run([bins["covhash"], str(p), "canon"], inp=out)
    assert a == b                      # same canonical form as the all-units program
    lines = out.splitlines()
    random.seed(1)
    random.shuffle(lines)
    _, fp2 = run([bins["covhash"], str(p)], inp="\n".join(lines) + "\n")
    assert fp.split("sizes")[1] == fp2.split("sizes")[1]          # order independent
    _, fp3 = run([bins["covhash"], str(p)], inp="\n".join(lines[1:]) + "\n")
    _, fp4 = run([bins["covhash"], str(p)], inp="\n".join(lines + lines[:1]) + "\n")
    s = lambda t: re.search(r"sum (\w+) xor (\w+)", t).groups()
    assert s(fp3) != s(fp) and s(fp4) != s(fp)                    # a missing / repeated cover is seen
    b16, _ = run([bins["covhash"], str(p), "canon", "12"], inp=out)
    assert all(len(l.split()) <= 12 for l in b16.splitlines()) and len(b16.splitlines()) == sum(1 for l in lines if len(l.split()) <= 12)


def test_probe_mode(bins):
    _, err = run([bins["e17"], "14", "89"], {"E17_QUIET": "1"})
    exact = int(re.search(r"nodes (\d+)", err).group(1))
    _, perr = run([bins["e17"], "14", "89", "20000", "3"])
    est = float(re.search(r"knuth_estimate_nodes (\S+)", perr).group(1))
    assert exact / 2 < est < exact * 2


def _gate(script, tmp, k, p, nsh, depth, extra=None):
    import json
    env = dict(os.environ, K=str(k), NSH=str(nsh), DEPTH=str(depth), JOBS="2")
    env.update(extra or {})
    subprocess.run(["bash", script, str(tmp), str(p)], env=env, capture_output=True, text=True, check=True)
    D = os.path.join(str(tmp), f"p{p}")
    recs = [json.load(open(os.path.join(D, f"shard_{i}.json"))) for i in range(nsh) if os.path.exists(os.path.join(D, f"shard_{i}.json"))]
    fin = [l.split()[0] for l in open(os.path.join(D, "times.txt"))]
    failed = open(os.path.join(D, "failed.txt")).read() if os.path.exists(os.path.join(D, "failed.txt")) else ""
    return recs, fin, failed


def _tot(recs):
    h, s = {}, {}
    for r in recs:
        for a, n in r["closed_hist"].items():
            h[a] = h.get(a, 0) + n
        for a, n in r["covers_by_size"].items():
            s[a] = s.get(a, 0) + n
    return h, s, sum(r["bases"] for r in recs), sum(r["minimal_covers"] for r in recs)


def test_gate_pipeline_equals_covergen_pipeline(tmp_path):
    """(8, 67): the whole gate pipeline with engine17 (two settings, two
    shardings) gives the totals of gate251/run_gate251.sh (covergen): covers by
    size, bases, closing-level histogram; every shard passes every check."""
    old, fo, xo = _gate(os.path.join(LR, "gate251", "run_gate251.sh"), tmp_path / "old", 8, 67, 4, 2)
    a, fa, xa = _gate(os.path.join(HERE, "run_gate_e17.sh"), tmp_path / "a", 8, 67, 4, 2)
    b, fb, xb = _gate(os.path.join(HERE, "run_gate_e17.sh"), tmp_path / "b", 8, 67, 3, 4, {"E17ENV": "E17_D=3 E17_WIT=0"})
    assert not xo and not xa and not xb and len(fa) == 4 and len(fb) == 3
    assert all(r["ok"] for r in old + a + b)
    assert _tot(a) == _tot(old) and _tot(b) == _tot(old) and _tot(old)[2] > 0
    assert sum(r["recheck"]["per_base"] for r in a) > 0


def test_gate_pipeline_negative_control(tmp_path):
    """(7, 43) does not close (the tight orbit among others): reported as failed."""
    recs, fin, failed = _gate(os.path.join(HERE, "run_gate_e17.sh"), tmp_path, 7, 43, 2, 2)
    assert failed and len(fin) < 2
    assert "verify_failed" in failed or "check_failed" in failed


def test_vector_and_scalar_builds_same_tree(bins):
    """The AVX-512BW code paths (if the machine has them) and the scalar ones give the
    same output, node count, cut count and round count."""
    for k, p, env in [(10, 127, {}), (14, 89, {"E17_WIT": "9", "E17_UPSH": "1"}), (14, 113, {"E17_KMAX": "13", "E17_WIT": "6"}), (9, 137, {"E17_D": "4"})]:
        a, ea = run([bins["e17native"], str(k), str(p)], env)
        b, eb = run([bins["e17scalar"], str(k), str(p)], env)
        c, ec = run([bins["e17"], str(k), str(p)], env)
        key = lambda t: re.search(r"nodes \d+ leaves \d+ wprune \d+ rounds \d+ minimal_covers \d+", t).group(0)
        assert a == b == c and key(ea) == key(eb) == key(ec), (k, p)


def test_selfcheck_of_weight_state(bins):
    """E17_CHECK=1 recomputes the total weight and every gain from the adjacency lists at every
    bound evaluation (both builds); the run must finish and print the same covers."""
    for k, p, env in [(10, 127, {}), (14, 89, {"E17_WIT": "12", "E17_UPSH": "1", "E17_DNSH": "1"}), (9, 137, {"E17_WIT": "40", "E17_WTOP": "200", "E17_UPSH": "0"})]:
        ref, _ = run([bins["e17"], str(k), str(p)], env)
        for b in ("e17native", "e17scalar"):
            out, err = run([bins[b], str(k), str(p)], dict(env, E17_CHECK="1"))
            assert out == ref and " done" in err, (k, p, b)
