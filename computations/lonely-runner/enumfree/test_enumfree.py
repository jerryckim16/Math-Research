"""Tests for computations/lonely-runner/enumfree (notes/lonely-runner/enumfree17.md).

1. jointcov (the level-one-free search) equals brute force: at small (k, p),
   the set of base orbits it reports equals the set obtained by enumerating
   every covering base and running midp17/xcasc.c on it.
2. Negative controls: a build without the side conditions, and a build that
   never branches on one residue, are both caught by the same comparison.
3. Lemma M2 / M3 (slice form of retention at levels 2 and 3) agree with
   xcasc on random bases.
4. The p = 251 records: the stored level-6 re-run of the production level >= 9
   bases has exactly one base with a retained 6-lift, the tight orbit; a
   sample of it is re-run here.
"""
import gzip
import json
import os
import random
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from expand_leaves import canon, covering_bases, expand, read_leaves  # noqa: E402
import slices  # noqa: E402

BUILD = os.path.join(HERE, "build")


def _cc(src, out, *flags):
    os.makedirs(BUILD, exist_ok=True)
    exe = os.path.join(BUILD, out)
    subprocess.run(["cc", "-O2", "-march=native", *flags, "-o", exe, src, "-lm"], check=True)
    return exe


@pytest.fixture(scope="module")
def bins():
    return {
        "jc": _cc(os.path.join(HERE, "jointcov.c"), "jointcov"),
        "noside": _cc(os.path.join(HERE, "jointcov.c"), "jointcov_noside", "-DNOSIDE"),
        "dropres": _cc(os.path.join(HERE, "jointcov.c"), "jointcov_dropres", "-DDROPRES"),
        "xcasc": _cc(os.path.join(LR, "midp17", "xcasc.c"), "xcasc"),
    }


def search_set(exe, k, p, L, mode, tmp_path):
    out = subprocess.run([exe, str(k), str(p), str(L), mode], capture_output=True, text=True, check=True).stdout
    f = tmp_path / "leaves.txt"
    f.write_text(out)
    assert '"capped": 0' in out.splitlines()[-1]
    return expand(read_leaves(str(f)), p)


def brute_set(xcasc, k, p, L, mode):
    orb = sorted(set(canon(b, p) for b in covering_bases(k, p)))
    inp = "\n".join(" ".join(map(str, b)) for b in orb) + "\n"

    def retained(chain):
        o = subprocess.run([xcasc, str(k), str(p), chain], input=inp, capture_output=True, text=True, check=True).stdout
        return [json.loads(l)["trace"][0][1] > 0 for l in o.splitlines()]

    if mode == "F":
        r = retained(str(L))
    else:
        r = [a and b for a, b in zip(retained("2"), retained("3"))]
    return set(o for o, x in zip(orb, r) if x), len(orb)


CASES = [(7, 29, 6, "F"), (7, 37, 2, "F"), (7, 37, 3, "F"), (7, 37, 6, "F"), (7, 37, 6, "J"),
         (7, 31, 4, "F"), (6, 23, 6, "F"), (5, 23, 6, "J"), (7, 43, 2, "F")]


@pytest.mark.parametrize("k,p,L,mode", CASES)
def test_search_equals_bruteforce(bins, tmp_path, k, p, L, mode):
    a = search_set(bins["jc"], k, p, L, mode, tmp_path)
    b, norb = brute_set(bins["xcasc"], k, p, L, mode)
    assert a == b
    assert norb > 0


def test_some_case_is_selective(bins):
    """The comparison is not vacuous: at (7,37,6,F) only 8 of 177 orbits are retained."""
    b, norb = brute_set(bins["xcasc"], 7, 37, 6, "F")
    assert (len(b), norb) == (8, 177)


@pytest.mark.parametrize("k,p,L,mode", [(7, 37, 3, "F"), (7, 37, 6, "F")])
def test_negative_control_noside(bins, tmp_path, k, p, L, mode):
    a = search_set(bins["noside"], k, p, L, mode, tmp_path)
    b, _ = brute_set(bins["xcasc"], k, p, L, mode)
    assert a != b and b < a


@pytest.mark.parametrize("k,p,L,mode", [(7, 37, 2, "F"), (7, 37, 3, "F"), (7, 37, 6, "J")])
def test_negative_control_dropres(bins, tmp_path, k, p, L, mode):
    a = search_set(bins["dropres"], k, p, L, mode, tmp_path)
    b, _ = brute_set(bins["xcasc"], k, p, L, mode)
    assert a != b and a < b


@pytest.mark.parametrize("k,p,l", [(7, 37, 2), (7, 37, 3), (8, 41, 2), (8, 41, 3), (17, 251, 2), (17, 251, 3)])
def test_lemma_m_slices_vs_xcasc(bins, k, p, l):
    """Lemma M2/M3: a base has a retained l-lift iff the slice test finds one."""
    rng = random.Random(1000 * p + l)
    if p == 251:
        recs = [json.loads(x) for x in gzip.open(os.path.join(HERE, "results", "p251_ge9_level6.jsonl.gz"), "rt")]
        bases = [tuple(r["base"]) for r in rng.sample(recs, 15)]
        sampled = [json.loads(x) for x in gzip.open(os.path.join(LR, "midp17", "results", "ad2_p251.jsonl.gz"), "rt")]
        bases += [tuple(r["base"]) for r in rng.sample(sampled, 25)]   # ladder samples (midprimes17.md section 3)
        assert all(slices.covers(b, k, p) for b in bases)
    else:
        bases = rng.sample(covering_bases(k, p), 60)
    inp = "\n".join(" ".join(map(str, b)) for b in bases) + "\n"
    o = subprocess.run([bins["xcasc"], str(k), str(p), str(l)], input=inp, capture_output=True, text=True, check=True).stdout
    xc = [json.loads(x)["trace"][0][1] > 0 for x in o.splitlines()]
    mine = [slices.has_retained_lift(b, k, p, l) for b in bases]
    assert xc == mine
    assert any(xc) and not all(xc)


def test_p251_level6_records(bins):
    recs = [json.loads(x) for x in gzip.open(os.path.join(HERE, "results", "p251_ge9_level6.jsonl.gz"), "rt")]
    assert len(recs) == 60760
    open6 = [r for r in recs if r["empty_at"] is None]
    assert [r["base"] for r in open6] == [list(range(1, 18))]
    assert all(r["empty_at"] == 6 for r in recs if r["empty_at"] is not None)
    rng = random.Random(7)
    sample = rng.sample(recs, 100) + open6
    inp = "\n".join(" ".join(map(str, r["base"])) for r in sample) + "\n"
    o = subprocess.run([bins["xcasc"], "17", "251", "2,3"], input=inp, capture_output=True, text=True, check=True).stdout
    got = [json.loads(x)["empty_at"] for x in o.splitlines()]
    assert got == [r["empty_at"] for r in sample]


def test_tau_cover_bases_have_retained_2lift(bins):
    """Proposition T: a base containing a cover of size k-2 has a retained 2-lift (Lemma TF, f = 2)."""
    stored = os.path.join(HERE, "results", "p251_cover15_orbits.txt")
    cov = list(map(int, open(stored).readline().split()))
    assert len(cov) == 15 and slices.covers(cov, 17, 251)
    rng = random.Random(3)
    bases = [sorted(cov + [rng.randint(1, 125), rng.randint(1, 125)]) for _ in range(30)]
    inp = "\n".join(" ".join(map(str, b)) for b in bases) + "\n"
    o = subprocess.run([bins["xcasc"], "17", "251", "2"], input=inp, capture_output=True, text=True, check=True).stdout
    assert all(json.loads(x)["trace"][0][1] > 0 for x in o.splitlines())


@pytest.mark.parametrize("k,p", [(7, 37), (7, 43), (8, 47)])
def test_tmax_cover_enumeration(bins, tmp_path, k, p):
    """TMAX=s at level 1 lists every orbit of covers by s classes (s = the covering number)."""
    import itertools
    h = (p - 1) // 2
    s0 = next(s for s in range(1, h + 1)
              if any(slices.covers(c, k, p) for c in itertools.combinations(range(1, h + 1), s)))
    brute = set(canon(c, p) for c in itertools.combinations(range(1, h + 1), s0) if slices.covers(c, k, p))
    env = dict(os.environ, TMAX=str(s0))
    out = subprocess.run([bins["jc"], str(k), str(p), "1", "F"], capture_output=True, text=True, check=True, env=env).stdout
    f = tmp_path / "c.txt"
    f.write_text(out)
    got = set(canon(c, p) for r, c in read_leaves(str(f)))
    assert got == brute and len(brute) > 0


def test_p251_cover15_orbits_and_tier1_record():
    """The 897 orbits of 15-covers at 251 (gate251.md lists 897 covers of size 15), and the tier-1 record."""
    covs = [tuple(map(int, l.split())) for l in open(os.path.join(HERE, "results", "p251_cover15_orbits.txt"))]
    assert len(covs) == 897 == len(set(covs))
    rng = random.Random(11)
    for c in rng.sample(covs, 40):
        assert len(c) == 15 and slices.covers(c, 17, 251) and canon(c, 251) == c
    rec = json.loads(open(os.path.join(HERE, "results", "p251_tier1.txt")).readline())
    assert rec["equal"] and rec["cover15_orbits_processed"] == 897
    assert rec["tier1_orbits_found"] == rec["tier1_orbits_production_all"] == 59439


# ---------------------------------------------------------------------------
# enumfree17b.md: near-covers (defcov.c)

def _defcov_check(exe, k, p, S, D, pairs):
    import itertools
    h = (p - 1) // 2
    N = {v: frozenset(a for a in range(1, h + 1) if (k + 1) * min(a * v % p, p - a * v % p) < p) for v in range(1, h + 1)}
    Hs = {v: frozenset(a for a in range(1, h + 1) if (k + 1) * abs((2 * a * v) % (2 * p) - p) < p) for v in range(1, h + 1)}
    Ds = [(N[x] & Hs[y]) | (N[y] & Hs[x]) for x in range(1, h + 1) for y in range(x + 1, h + 1)]
    full = frozenset(range(1, h + 1))

    def U(Z):
        c = set()
        for v in Z:
            c |= N[v]
        return full - c

    def okE(E):
        return (not pairs) or any(E <= d for d in Ds)

    env = dict(os.environ)
    env.pop("PAIRS", None)
    if pairs:
        env["PAIRS"] = "1"
    out = subprocess.run([exe, str(k), str(p), str(S), str(D)], capture_output=True, text=True, check=True, env=env).stdout
    leaves = []
    for line in out.splitlines():
        if line.startswith("NEAR"):
            a, b = line.split("|")
            T = frozenset(map(int, a.split()[3:]))
            E = frozenset(map(int, b.split()))
            assert okE(E) and U(T) == E and 1 in T and len(T) <= S and len(E) <= D
            leaves.append((T, E))
    n = 0
    for s in range(1, S + 1):
        for Z in itertools.combinations(range(2, h + 1), s - 1):
            Z = frozenset((1,) + Z)
            u = U(Z)
            if len(u) <= D and okE(u):
                n += 1
                if not any(T <= Z and E == u for T, E in leaves):
                    return False, n
    return True, n


@pytest.fixture(scope="module")
def defbins():
    return {"dc": _cc(os.path.join(HERE, "defcov.c"), "defcov"),
            "noexc": _cc(os.path.join(HERE, "defcov.c"), "defcov_noexc", "-DNOEXC")}


@pytest.mark.parametrize("k,p,S,D,pairs", [(7, 37, 5, 2, False), (7, 37, 6, 4, False), (8, 47, 6, 3, False),
                                           (5, 31, 3, 5, False), (7, 37, 6, 4, True), (8, 47, 6, 3, True)])
def test_defcov_complete(defbins, k, p, S, D, pairs):
    ok, n = _defcov_check(defbins["dc"], k, p, S, D, pairs)
    assert ok and n > 0


def test_defcov_negative_control(defbins):
    ok, n = _defcov_check(defbins["noexc"], 7, 37, 6, 4, False)
    assert not ok


def test_p251_tier2_level5_record(bins):
    """enumfree17b.md section 4: of the 739 tier-2 bases at 251, only the tight orbit has a retained 5-lift."""
    recs = [json.loads(x) for x in gzip.open(os.path.join(HERE, "results", "p251_tier2_level5.jsonl.gz"), "rt")]
    assert len(recs) == 739 and not any(r["capped"] for r in recs)
    ret = [r["base"] for r in recs if r["trace"][0][1] > 0]
    assert ret == [list(range(1, 18))]
    rng = random.Random(5)
    sample = rng.sample([r for r in recs if r["trace"][0][1] == 0], 2) + [r for r in recs if r["trace"][0][1] > 0]
    inp = "\n".join(" ".join(map(str, r["base"])) for r in sample) + "\n"
    o = subprocess.run([bins["xcasc"], "17", "251", "5"], input=inp, capture_output=True, text=True, check=True).stdout
    assert [json.loads(x)["trace"][0][1] for x in o.splitlines()] == [r["trace"][0][1] for r in sample]
