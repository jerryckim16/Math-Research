"""Tests for computations/lonely-runner/level5 (notes/lonely-runner/level5.md).

1. qlift (prime-level retained-lift test) equals the Lemma M reference
   enumfree/slices.py on every covering base of small cases, and every lift it
   prints is re-verified from the definition.
2. In "all" mode its leaves describe exactly the set of retained lifts (brute
   force over Z_q^k).
3. Lemma Q (settled criterion at a prime level) equals the general test.
4. Negative controls: builds without the side condition, or never branching on
   the residue q-1, are caught.
5. The census pipeline (covergen -> expand -> qlift) reproduces the orbit
   counts of enumfree17.md at (7, 37) and the two orbits at (9, 59, 5).
6. The stored p = 251 record: of the 60,760 bases of F_{2,3}(251) only the
   tight orbit has a retained 5-lift; a sample is re-run, and compared with
   the earlier tier-2 record made with xcasc.
7. height.py: CRT and the height of the tight orbit; the lonely-time test.
"""
import gzip
import itertools
import json
import os
import random
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(LR, "enumfree"))
import census  # noqa: E402
import height  # noqa: E402
import slices  # noqa: E402
from expand_leaves import covering_bases  # noqa: E402

BUILD = census.BUILD


def _cc(out, *flags):
    exe = os.path.join(BUILD, out)
    subprocess.run(["cc", "-O2", "-march=native", *flags, "-o", exe, os.path.join(HERE, "qlift.c")], check=True)
    return out


@pytest.fixture(scope="module", autouse=True)
def bins():
    census.build()
    return {"noside": _cc("qlift_noside", "-DNOSIDE"), "droplast": _cc("qlift_droplast", "-DDROPLAST"),
            "noforbid": _cc("qlift_noforbid", "-DNOFORBID")}


def text(bases):
    return "".join(" ".join(map(str, b)) + "\n" for b in bases)


def is_retained(base, e, k, p, q):
    """Definition (Lemma M), independent of qlift: every (a, s), s != 0, blocked; not settled."""
    qp = q * p
    for s in range(1, q):
        for a in range(p):
            if not any((k + 1) * min((q * a * v + p * s * r) % qp, qp - (q * a * v + p * s * r) % qp) < qp
                       for v, r in zip(base, e)):
                return False
    return not slices.settled(list(e), k, q)


TALLY = {}
CASES = [(5, 23, 2), (5, 23, 3), (7, 29, 2), (7, 29, 3), (7, 37, 3), (7, 31, 2), (9, 23, 5), (9, 29, 5), (9, 29, 3)]


@pytest.mark.parametrize("k,p,q", CASES)
def test_qlift_equals_lemma_m(k, p, q):
    bases = covering_bases(k, p)
    random.Random(k * 1000 + p + q).shuffle(bases)
    bases = bases[:250]
    res = census.qlift(k, p, q, text(bases))
    npos = 0
    for b, e in res:
        ref = slices.has_retained_lift(list(b), k, p, q)
        assert (e is not None) == ref, (b, e)
        if e is not None:
            npos += 1
            assert is_retained(b, e, k, p, q), (b, e)
    assert npos > 0
    TALLY[(k, p, q)] = (npos, len(res))


def test_both_outcomes_occur():
    # the comparison above is not vacuous: in at least five cases some bases have a retained lift and some do not
    assert len(TALLY) == len(CASES)
    assert sum(1 for n, m in TALLY.values() if 0 < n < m) >= 5, TALLY


def parse_leaves(out, q):
    """The set of residue vectors described by the "L" lines of qlift ... all."""
    got = set()
    for ln in out.splitlines():
        if not ln.startswith("L"):
            continue
        doms = []
        for tok in ln.split()[1:]:
            _, r = tok.split(":")
            doms.append([x for x in range(q) if int(r[1:]) >> x & 1] if r[0] == "m" else [int(r)])
        for e in itertools.product(*doms):
            got.add(e)
    return got


@pytest.mark.parametrize("k,p,q", [(5, 23, 3), (7, 29, 3), (7, 31, 2), (6, 23, 5)])
def test_all_mode_lists_every_retained_lift(k, p, q):
    bases = covering_bases(k, p)
    random.Random(7).shuffle(bases)
    c = -(-2 * q // (k + 1))
    fmin = max(2, -(-q // c))
    for b in bases[:25]:
        out = subprocess.run([os.path.join(BUILD, "qlift"), str(k), str(p), str(q), "all"], input=text([b]),
                             capture_output=True, text=True, check=True).stdout
        got = {e for e in parse_leaves(out, q) if sum(1 for x in e if x) >= fmin}
        ref = {e for e in itertools.product(range(q), repeat=k) if is_retained(b, e, k, p, q)}
        assert got == ref, b


def test_lemma_q_settled_criterion():
    """For a prime q: unsettled iff |F| >= max(2, ceil(q / ceil(2q/(k+1))))."""
    rng = random.Random(1)
    for k in (5, 7, 9, 11, 13, 17):
        for q in (2, 3, 5, 7, 11, 13):
            c = -(-2 * q // (k + 1))
            fmin = max(2, -(-q // c))
            for _ in range(300):
                f = rng.randrange(0, k + 1)
                e = [rng.randrange(1, q) for _ in range(f)] + [0] * (k - f)
                rng.shuffle(e)
                assert slices.settled(e, k, q) == (f < fmin), (k, q, e)
    f = {q: max(2, -(-q // -(-2 * q // 18))) for q in (2, 3, 5, 7, 11, 13)}     # k = 17
    assert f == {2: 2, 3: 3, 5: 5, 7: 7, 11: 6, 13: 7}


def test_negative_control_no_side_condition(bins):
    # e = 0 is always witness-free, so without (ii) every base "has a retained lift"
    k, p, q = 7, 37, 3
    bases = covering_bases(k, p)[:300]
    good = [e is not None for _, e in census.qlift(k, p, q, text(bases))]
    bad = [e is not None for _, e in census.qlift(k, p, q, text(bases), exe=bins["noside"])]
    assert all(bad) and not all(good)


def test_negative_control_dropped_residue(bins):
    hit = 0
    for k, p, q in ((7, 37, 2), (7, 37, 3), (9, 29, 5)):
        bases = covering_bases(k, p)
        random.Random(3).shuffle(bases)
        bases = bases[:300]
        good = [e is not None for _, e in census.qlift(k, p, q, text(bases))]
        bad = [e is not None for _, e in census.qlift(k, p, q, text(bases), exe=bins["droplast"])]
        assert all(g or not b for g, b in zip(good, bad))      # the crippled build never invents a lift
        hit += good != bad
    assert hit >= 2                                            # and it misses lifts in at least two of the cases


def test_forbidding_does_not_change_the_answer(bins):
    k, p, q = 7, 37, 3
    bases = covering_bases(k, p)[:400]
    a = [e is not None for _, e in census.qlift(k, p, q, text(bases))]
    b = [e is not None for _, e in census.qlift(k, p, q, text(bases), exe=bins["noforbid"])]
    assert a == b


def test_census_matches_enumfree17_at_7_37():
    # enumfree17.md section 4: at (7, 37) there are 177 base orbits, 170 with a retained 2-lift, 49 with a 3-lift
    assert len(census.census(7, 2, 37)["orbits"]) == 170
    assert len(census.census(7, 3, 37)["orbits"]) == 49
    orbits = {census.canon(b, 37) for b in covering_bases(7, 37)}
    assert len(orbits) == 177


def test_census_k9_q5_p59():
    r = census.census(9, 5, 59)
    assert [list(o) for o in r["orbits"]] == [list(range(1, 10)), [1, 2, 3, 4, 5, 6, 7, 9, 16]]


def test_stored_census_files():
    for name in sorted(os.listdir(os.path.join(HERE, "results"))):
        if not name.startswith("census_"):
            continue
        for line in open(os.path.join(HERE, "results", name)):
            r = json.loads(line)
            k, q, p = r["k"], r["q"], r["p"]
            tight = list(range(1, k + 1))
            if p > k + 1 and q != k + 1:
                assert tight in r["orbits"], (k, q, p)            # Proposition A
            for key, (b, e) in list(r["example_lift"].items())[:5]:
                assert is_retained(b, e, k, p, q)


def test_p251_level5_record():
    path = os.path.join(HERE, "results", "p251_F23_level5.txt.gz")
    rows = [ln.split() for ln in gzip.open(path, "rt") if not ln.startswith("#")]
    assert len(rows) == 60760
    pos = [r for r in rows if r[17] == "1"]
    assert len(pos) == 1 and list(map(int, pos[0][:17])) == list(range(1, 18))
    e = list(map(int, pos[0][18:]))
    assert is_retained(list(range(1, 18)), e, 17, 251, 5)
    # the file lists exactly the distinct bases of the production level >= 9 record
    prod = set()
    for ln in gzip.open(os.path.join(LR, "gate251", "results", "level_ge9_bases.jsonl.gz"), "rt"):
        prod.add(tuple(sorted(json.loads(ln)["base"])))
    assert {tuple(map(int, r[:17])) for r in rows} == prod
    # agreement with the tier-2 record of enumfree17b.md (made with xcasc, different code)
    mine = {tuple(map(int, r[:17])): r[17] == "1" for r in rows}
    n = 0
    for ln in gzip.open(os.path.join(LR, "enumfree", "results", "p251_tier2_level5.jsonl.gz"), "rt"):
        r = json.loads(ln)
        b = tuple(sorted(r["base"]))
        assert mine[b] == (r["trace"][0][1] > 0)       # trace = [level, retained orbits, nodes]
        n += 1
    assert n == 739
    # re-run a sample
    sample = random.Random(5).sample(sorted(mine), 25) + [tuple(range(1, 18))]
    for b, e in census.qlift(17, 251, 5, text(sample)):
        assert (e is not None) == mine[b]


def test_tight_orbit_every_prime_level():
    # Proposition A at k = 17: (1..17) has a retained q-lift for q = 5, 7 (and 11, 13: slower, skipped)
    for p in (251, 313):
        for q in (5, 7):
            (b, e), = census.qlift(17, p, q, text([range(1, 18)]))
            assert e is not None and is_retained(b, e, 17, p, q)
            w = [height.crt(x, y, p, q) for x, y in zip(b, e)]
            assert height.height(w, q * p)[0] == 17


def test_height_and_crt():
    assert height.crt(3, 4, 251, 5) % 251 == 3 and height.crt(3, 4, 251, 5) % 5 == 4
    assert height.height([7 * x % 295 for x in range(1, 10)], 295) == (9, list(range(1, 10)))
    assert height.blocked(list(range(1, 10)), 9, 5 * 59)          # tight: lonely times j/10 are off the grid
    assert not height.blocked(list(range(1, 10)), 9, 10 * 59)     # ... and on it once 10 | level
    assert not height.blocked([1, 2, 3, 4, 5, 6, 7, 9, 16], 9, 19 * 5)   # ML = 2/19: lonely at 7/19


def _cc_low(out, *flags):
    exe = os.path.join(BUILD, out)
    subprocess.run(["cc", "-O2", "-march=native", *flags, "-o", exe, os.path.join(HERE, "lowheight.c")], check=True)
    return out


@pytest.mark.parametrize("k,p,H", [(7, 37, 18), (7, 37, 12), (7, 43, 15), (6, 29, 10), (8, 47, 14)])
def test_lowheight_equals_brute_force(k, p, H):
    import lowheight
    lowheight.build()
    ref = sorted(b for b in itertools.combinations_with_replacement(range(1, H + 1), k) if slices.covers(b, k, p))
    got, _, _ = lowheight.low_bases(k, p, H)
    assert got == ref
    assert len(ref) > 0


def test_lowheight_negative_control():
    import lowheight
    lowheight.build()
    bad_exe = _cc_low("lowheight_skipfirst", "-DSKIPFIRST")
    k, p, H = 7, 37, 18
    good, _, _ = lowheight.low_bases(k, p, H)
    bad, _, _ = lowheight.low_bases(k, p, H, exe=bad_exe)
    assert set(bad) < set(good)


def test_lowheight_record():
    path = os.path.join(HERE, "results", "lowheight.jsonl")
    recs = [json.loads(x) for x in open(path)]
    assert recs
    vstar = list(range(1, 16)) + [17, 32]
    for r in recs:
        # the survivors of level 5 are the tight orbit and, at 263 and 317, the orbit of v* (classes <= 32)
        want = [list(range(1, 18))]
        if r["p"] in (263, 317) and r["H"] >= 32:
            want = sorted(want + [list(census.canon(vstar, r["p"]))])
        assert r["survivor_orbits"] == want, (r["p"], r["H"])


# ---------------------------------------------------------------- near-tight integer tuples (Proposition A)

def test_lonely_intervals_exact():
    import nearlonely
    from fractions import Fraction
    sys.path.insert(0, LR)
    from lonely import max_loneliness
    # the tight tuple: L = { j/(k+1) : gcd(j, k+1) = 1 }, all single points
    for k in (5, 9, 17):
        iv = nearlonely.lonely_intervals(list(range(1, k + 1)))
        from math import gcd
        assert iv == [(Fraction(j, k + 1), Fraction(j, k + 1)) for j in range(1, k + 1) if gcd(j, k + 1) == 1]
    rng = random.Random(11)
    for _ in range(40):
        k = rng.choice((4, 5, 6, 7))
        v = rng.sample(range(1, 30), k)
        iv = nearlonely.lonely_intervals(v)
        ml = max_loneliness(v)[0]
        assert bool(iv) == (ml >= Fraction(1, k + 1))
        assert any(a < b for a, b in iv) == (ml > Fraction(1, k + 1))
        for N in (rng.randrange(20, 400), rng.randrange(400, 3000)):
            # misses_grid against the definition
            assert nearlonely.misses_grid(iv, N) == height.blocked(v, k, N), (v, N)


def test_near_tight_tuple_predicts_the_census():
    """(1,5,6,7,8,11,13,19,54): Proposition A predicts the primes at which it is in F_5; the census agrees,
    and qlift confirms the two predicted primes beyond the census range."""
    import nearlonely
    v = [1, 5, 6, 7, 8, 11, 13, 19, 54]
    base, lift = nearlonely.primes_for(v, 5, 170)
    assert [p for p in lift if p >= 59] == [67, 71, 97, 107, 137, 163]
    seen = {}
    for line in open(os.path.join(HERE, "results", "census_k9_q5.jsonl")):
        r = json.loads(line)
        seen[r["p"]] = {tuple(o) for o in r["orbits"]}
    for p in (67, 71, 97, 107):
        assert census.canon(v, p) in seen[p]
    for p in (137, 163):
        (b, e), = census.qlift(9, p, 5, text([v]))
        assert e is not None and is_retained(b, e, 9, p, 5)
    for p in (79, 83, 89, 101, 103, 109, 113):          # there the census has the tight orbit only
        assert seen[p] == {tuple(range(1, 10))}


def test_k17_non_tight_member_of_F5():
    """(1..15, 17, 32), ML = 2/35: a base at 263 and 317 with a retained 5-lift and no retained 3-lift."""
    import nearlonely
    v = list(range(1, 16)) + [17, 32]
    base, lift = nearlonely.primes_for(v, 5, 1021)
    assert [p for p in lift if p >= 251] == [263, 317]
    assert 251 not in base and 269 in base
    for p in (263, 317):
        (b, e), = census.qlift(17, p, 5, text([v]))
        assert e is not None and is_retained(b, e, 17, p, 5)
        (_, e3), = census.qlift(17, p, 3, text([v]))
        assert e3 is None
        assert census.canon(v, p) != tuple(range(1, 18))
    (_, e), = census.qlift(17, 269, 5, text([v]))
    assert e is None


@pytest.mark.parametrize("k,p,r", [(7, 37, 1), (7, 37, 2), (7, 43, 2), (6, 29, 2), (7, 37, 3), (7, 41, 3)])
def test_neighbours_equal_brute_force(k, p, r):
    import collections
    import neighbours
    tight = collections.Counter(range(1, k + 1))
    ref = sorted(b for b in covering_bases(k, p) if sum((collections.Counter(b) & tight).values()) >= k - r)
    assert neighbours.neighbours(k, p, r) == ref
    assert len(ref) > 1


def test_neighbour_records():
    for name, r in (("neighbours_r1.jsonl", 1), ("neighbours_r2.jsonl", 2), ("neighbours_r3.jsonl", 3)):
        path = os.path.join(HERE, "results", name)
        if not os.path.exists(path):
            continue
        for line in open(path):
            rec = json.loads(line)
            vstar = list(range(1, 16)) + [17, 32]
            want = [list(range(1, 18))] + ([vstar] if rec["p"] in (263, 317) else [])
            assert rec["with_5_lift"] == want, rec["p"]
            assert rec["with_2_3_5_lifts"] == [list(range(1, 18))], rec["p"]


def test_neartight_scan():
    import neartight_scan
    r = neartight_scan.scan(9, 1, 60, 59, 170)
    assert r["retained"]["5"] == {"59": 1, "61": 1, "71": 1}          # v_9 at 59 and 71, (1,2,3,5,..,9,30) at 61
    assert not r["retained"]["18"] and not r["retained"]["36"]
    rec = json.load(open(os.path.join(HERE, "results", "neartight_k17_r1.json")))
    assert rec["tuples"] == 17 * (510 - 17) and sum(rec["base"].values()) == 4732
    assert rec["retained"]["5"] == {"263": 1, "317": 1}
    assert all(not rec["retained"][l] for l in ("6", "9", "18", "30", "36"))
    assert [e[2] for e in rec["examples"] if e[1] == 5] == [list(range(1, 16)) + [17, 32]] * 2
