"""Tests for closefam.c, run_gate_e17b.sh and engine17b.c.

Run: python3 -m pytest test_engine17b.py   (about 4.5 min on 4 cores; builds into a temp dir)

What is checked (all exact comparisons):
  1. closefam's level-2 and level-3 verdicts = a Python brute force written
     from the definition of the extended cascade (every lift, every grid time,
     gcd clause, Lemma S), for every base of every cover family at small (k, p);
  2. closefam = expand | xcascq x2 | xcascq 3,3,2,2 on full small gates: the
     multiset of bases open at level 2, the closing level of each (3, 9 or
     passed on), and all counts;
  3. the same on real (17, 251) covers with 15 and 16 classes, and on 40 covers
     of (11, 97) with two free slots;
  4. the family search = closefam's explicit mode (every base on its own), on
     covers with up to 4 free slots and on artificial partly open families
     with 1, 2, 3 free slots;
  5. the sample written by closefam is expand's sample, with the right verdicts;
  6. negative controls: two deliberately wrong builds of closefam are detected
     (by comparisons 3 and 4); malformed input and non-covers give exit
     status 1;
  7. the gate pipeline run_gate_e17b.sh gives the totals of
     engine17/run_gate_e17.sh on a small gate, and reports a non-closing prime
     as failed;
  8. one sample shard of the real gate (17, 251): comparison 2; closefam's
     level 9 (k = 17 only) against the stored xcasc results for 3,900 sampled
     bases at eight primes; giving up at level 9 is safe;
  9. engine17b.c prints, shard by shard, the same set of covers as engine17.c,
     for every switch, and passes the weight self-check; with the switches off
     its output is byte-identical to engine17.c.
"""
import itertools
import json
import math
import os
import subprocess
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)


@pytest.fixture(scope="module")
def bins():
    d = tempfile.mkdtemp(prefix="e17btest")
    out = {}
    for name, src, flags in [
        ("e17", os.path.join(LR, "engine17", "engine17.c"), ["-O2", "-march=native"]),
        ("genb", os.path.join(HERE, "engine17b.c"), ["-O2", "-march=native"]),
        ("expand", os.path.join(LR, "gate251", "expand.c"), ["-O2"]),
        ("xcascq", os.path.join(LR, "gate251", "xcascq.c"), ["-O2"]),
        ("closefam", os.path.join(HERE, "closefam.c"), ["-O2", "-march=native"]),
        ("closefam_b1", os.path.join(HERE, "closefam.c"), ["-O2", "-DCF_BREAK=1"]),
        ("closefam_b2", os.path.join(HERE, "closefam.c"), ["-O2", "-DCF_BREAK=2"]),
    ]:
        out[name] = os.path.join(d, name)
        subprocess.run(["gcc", *flags, "-o", out[name], src, "-lm"], check=True)
    out["dir"] = d
    return out


def run(cmd, inp="", env=None, check=True):
    e = {k: v for k, v in os.environ.items() if not k.startswith(("E17", "CF_", "XC_", "EX_"))}
    e.update(env or {})
    return subprocess.run([str(c) for c in cmd], input=inp, capture_output=True, text=True, env=e, check=check)


def covers(bins, k, p, env=None, gen="e17"):
    return run([bins[gen], k, p], env=env).stdout


def norm(line):
    return " ".join(map(str, sorted(map(int, line.split()))))


def old_chain(bins, k, p, cov):
    """expand | xcascq x2, then xcascq 3,3,2,2 on the open bases.  Returns
    (number of bases, sorted list of (base, closing level or None) for the bases open at level 2)."""
    ex = run([bins["expand"], k, p], cov)
    nb = int(ex.stderr.split()[4])
    o1 = run([bins["xcascq"], k, p, 2], ex.stdout, {"XC_QUIET": "1"}).stdout
    lv = []
    if o1.strip():
        for l in run([bins["xcascq"], k, p, "3,3,2,2"], o1).stdout.splitlines():
            j = json.loads(l)
            lv.append((" ".join(map(str, j["base"])), j["empty_at"]))
    assert len(lv) == len(o1.splitlines())
    return nb, sorted(lv, key=str)


def new_chain(bins, k, p, cov, env=None, exe="closefam"):
    dump = os.path.join(bins["dir"], "dump.txt")
    r = run([bins[exe], k, p], cov, dict(env or {}, CF_DUMP2=dump))
    f = r.stderr.splitlines()[0].split()
    cnt = {name: int(f[f.index(name) + 1]) for name in ("covers", "bases", "closed2", "closed3", "open", "sampled", "bad", "notcover",
                                                        "level9", "closed9", "gaveup")}
    d = [(l.split(" ", 1)[1].strip(), int(l.split(" ", 1)[0])) for l in open(dump)]
    return cnt, sorted(d, key=str), sorted(norm(l) for l in r.stdout.splitlines())


def same(old, new):
    """closefam's verdict for a base open at level 2 is 3 or 9 iff xcascq's closing level is that (9 only when
    closefam's level 9 is on, i.e. k >= 17 and not CF_L9=0); everything else is passed on."""
    nb, lv = old
    cnt, dump, out = new
    done = (3, 9) if cnt["level9"] else (3,)
    v_of = lambda l: l if l in done else 0
    return (cnt["bases"] == nb and cnt["bad"] == 0 and cnt["notcover"] == 0 and cnt["gaveup"] == 0
            and [b for b, _ in dump] == [b for b, _ in lv]
            and sorted(dump, key=str) == sorted(((b, v_of(l)) for b, l in lv), key=str)
            and out == sorted(b for b, l in lv if l not in done)
            and cnt["closed2"] == nb - len(lv)
            and cnt["closed3"] == sum(1 for _, l in lv if l == 3)
            and cnt["closed9"] == sum(1 for _, l in lv if l == 9 and cnt["level9"])
            and cnt["open"] == sum(1 for _, l in lv if l not in done))


# ---- 1. brute force from the definition ------------------------------------
def brute_open(k, p, L, base):
    """True iff some lift of the base to level L (from level one) is retained:
    no witness m in [1, Lp) with (k+1) d_{Lp}(m w_i) >= Lp for all i, not
    discarded by the gcd clause, not discarded by Lemma S at a divisor d >= 2 of L."""
    N = L * p
    good = {}
    for b in set(base):
        for e in range(L):
            w = next(x for x in range(N) if x % p == b and x % L == e)
            g = 0
            for m in range(1, N):
                r = m * w % N
                if (k + 1) * min(r, N - r) >= N:
                    g |= 1 << m
            good[b, e] = g
    divs = [d for d in range(2, L + 1) if L % d == 0]
    for es in itertools.product(range(L), repeat=k):
        acc = -1
        for b, e in zip(base, es):
            acc &= good[b, e]
            if not acc:
                break
        if acc:
            continue                             # a witness
        if any(math.gcd(L, *[es[j] for j in range(k) if j != i]) > 1 for i in range(k)):
            continue                             # gcd clause
        ng = False
        for d in divs:
            E = [e for e in es if e % d]
            cost = sum(math.gcd(e, d) * -(-2 * d // ((k + 1) * math.gcd(e, d))) for e in E)
            if len(E) >= 2 and cost < d:
                ng = True
        if not ng:
            return True
    return False


@pytest.mark.parametrize("k,p", [(5, 31), (5, 41), (6, 37), (7, 43), (7, 61)])
def test_closefam_equals_bruteforce_from_the_definition(bins, k, p):
    cov = covers(bins, k, p)
    h = (p - 1) // 2
    want = []
    for line in cov.splitlines():
        C = sorted(map(int, line.split()))
        for ext in itertools.combinations_with_replacement(range(1, h + 1), k - len(C)):
            base = sorted(C + list(ext))
            if brute_open(k, p, 2, base):
                want.append((" ".join(map(str, base)), 0 if brute_open(k, p, 3, base) else 3))
    cnt, dump, out = new_chain(bins, k, p, cov)
    assert dump == sorted(want, key=str)
    assert out == sorted(b for b, v in want if v == 0)
    assert len(want) > 0


# ---- 2, 3. against expand | xcascq ----------------------------------------
@pytest.mark.parametrize("k,p,kmax", [(7, 43, None), (7, 61, None), (8, 67, None), (8, 101, None), (9, 83, None),
                                      (10, 89, None), (11, 97, 9)])
def test_closefam_equals_expand_xcascq(bins, k, p, kmax):
    """Full small gates; (11, 97) with at most 9 classes: 40 covers with two free slots (families open as a whole)."""
    cov = covers(bins, k, p, {"E17_KMAX": str(kmax)} if kmax else None)
    old = old_chain(bins, k, p, cov)
    assert same(old, new_chain(bins, k, p, cov))
    assert len(old[1]) > 0                       # the comparison is not vacuous


def mixed_covers_251(bins, n16=150):
    """Real covers at (17, 251): one with 15 classes (its family is open at level 2 as a whole) and n16 with 16
    classes (families partly open: one free slot)."""
    c15 = covers(bins, 17, 251, {"E17_KMAX": "15", "E17_NSHARDS": "64", "E17_SHARD": "3", "E17_SHARD_DEPTH": "5"}).splitlines()
    c16 = [l for l in covers(bins, 17, 251, {"E17_KMAX": "16", "E17_NSHARDS": "40960", "E17_SHARD": "7", "E17_SHARD_DEPTH": "5"}).splitlines()
           if len(l.split()) == 16]
    assert len(c15) >= 1 and len(c16) >= n16
    return "\n".join(c15[:1] + c16[:n16]) + "\n"


def test_closefam_equals_expand_xcascq_k17_families(bins):
    cov = mixed_covers_251(bins)
    old = old_chain(bins, 17, 251, cov)
    new = new_chain(bins, 17, 251, cov)
    assert same(old, new)
    nb, lv = old
    assert 7875 < len(lv) < nb - 10000           # the 15-class family is open as a whole, the others mostly closed


# ---- 4. explicit mode -------------------------------------------------------
@pytest.mark.parametrize("k,p,kmax", [(8, 67, None), (9, 83, None), (12, 73, 10)])
def test_family_search_equals_explicit_mode(bins, k, p, kmax):
    """(12, 73) with at most 10 classes: covers with 2, 3 and 4 free slots."""
    cov = covers(bins, k, p, {"E17_KMAX": str(kmax)} if kmax else None)
    if kmax:
        assert {k - len(l.split()) for l in cov.splitlines()} == {2, 3, 4}
    a = new_chain(bins, k, p, cov, {"CF_EXPLICIT": "2"})          # the family search for every cover
    b = new_chain(bins, k, p, cov, {"CF_EXPLICIT": "1"})          # every base on its own
    c = new_chain(bins, k, p, cov)                                # default: family search up to two free slots
    assert a == b == c


def test_family_search_on_partly_open_families(bins):
    """Rule (F3) below the top call, with 1, 2 and 3 free slots, on families that are neither closed nor open as a whole.
    Real families with two or more free slots were always open as a whole, so the inputs here are artificial:
    17-class covers of (17, 251) with their last 1, 2 or 3 classes removed (CF_TEST_NOCOVERCHECK: these are not
    covers, so this compares the two searches on the constraint problem only)."""
    full = covers(bins, 17, 251, {"E17_NSHARDS": "40960", "E17_SHARD": "7", "E17_SHARD_DEPTH": "5"}).splitlines()
    full = [l for l in full if len(l.split()) == 17]
    env = {"CF_TEST_NOCOVERCHECK": "1", "CF_L9": "0"}
    for drop, n in ((1, 300), (2, 40), (3, 3)):
        cov = "\n".join(" ".join(l.split()[:17 - drop]) for l in full[:n]) + "\n"
        a = new_chain(bins, 17, 251, cov, dict(env, CF_EXPLICIT="2"))
        b = new_chain(bins, 17, 251, cov, dict(env, CF_EXPLICIT="1"))
        assert a == b, drop
        total = n * math.comb(125 + drop - 1, drop)
        assert a[0]["bases"] == total and 0 < len(a[1]) < total, drop      # partly open
        # the wrong build (odd half-classes forgotten in (F3)) differs
        assert new_chain(bins, 17, 251, cov, dict(env, CF_EXPLICIT="2"), exe="closefam_b2") != a, drop


# ---- 5. the sample ------------------------------------------------------------
@pytest.mark.parametrize("k,p,kmax,every", [(9, 83, None, 7), (10, 89, None, 100), (12, 73, 10, 13), (17, 251, None, 37)])
def test_sample_is_expands_sample_with_verdicts(bins, k, p, kmax, every):
    cov = mixed_covers_251(bins, 60) if k == 17 else covers(bins, k, p, {"E17_KMAX": str(kmax)} if kmax else None)
    s1, s2 = os.path.join(bins["dir"], "s1.txt"), os.path.join(bins["dir"], "s2.txt")
    run([bins["expand"], k, p], cov, {"EX_SAMPLE": s1, "EX_EVERY": str(every)})
    cnt, dump, _ = new_chain(bins, k, p, cov, {"CF_SAMPLE": s2, "CF_EVERY": str(every)})
    a = [l.strip() for l in open(s1)]
    b = [l.strip().split(" ", 1) for l in open(s2)]
    assert [x[1] for x in b] == a and len(a) == cnt["sampled"] == cnt["bases"] // every
    verdict = dict(dump)                         # base -> 3 or 0 for the bases open at level 2 (same verdict for repeats)
    assert all(int(v) == verdict.get(base, 2) for v, base in b)
    assert {v for v, _ in b} >= ({"3"} if kmax else {"2", "3"})


# ---- 6. negative controls --------------------------------------------------
def test_negative_controls(bins):
    cov = mixed_covers_251(bins, 100)
    old = old_chain(bins, 17, 251, cov)
    assert same(old, new_chain(bins, 17, 251, cov))
    assert not same(old, new_chain(bins, 17, 251, cov, exe="closefam_b1"))     # condition (2) dropped
    assert not same(old, new_chain(bins, 17, 251, cov, exe="closefam_b2"))     # odd half-classes forgotten in (F3)
    cov8 = covers(bins, 8, 67)
    old8 = old_chain(bins, 8, 67, cov8)
    assert not same(old8, new_chain(bins, 8, 67, cov8, exe="closefam_b1"))
    # a dropped cover changes the counts
    assert not same(old8, new_chain(bins, 8, 67, "".join(cov8.splitlines(True)[1:])))
    first = cov8.splitlines()[0].split()
    for bad in [" ".join(first[:-1]) + "\n",                  # not a cover (a minimal cover minus one class)
                " ".join(first + [first[0]]) + "\n",          # a class twice
                " ".join(first) + " 999\n",                   # class out of range
                " ".join(first) + " x\n",                     # junk
                " ".join(first)]:                             # truncated last line
        assert run([bins["closefam"], 8, 67], bad, check=False).returncode == 1
    assert run([bins["closefam"], 8, 67], cov8).returncode == 0


# ---- 7. the pipeline -------------------------------------------------------
def _gate(script, tmp, k, p, nsh, depth, extra=None):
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


def test_gate_pipeline_equals_engine17_pipeline(tmp_path):
    """(8, 67): run_gate_e17b.sh (generator a and b, two shardings) gives the totals of
    engine17/run_gate_e17.sh: covers by size, bases, closing-level histogram; every shard passes.
    (9, 83) does not close (the tight base stays open): both pipelines fail the same shard, and the
    shards that finish have the same records."""
    new = os.path.join(HERE, "run_gate_e17b.sh")
    old, fo, xo = _gate(os.path.join(LR, "engine17", "run_gate_e17.sh"), tmp_path / "old67", 8, 67, 4, 2)
    a, fa, xa = _gate(new, tmp_path / "a67", 8, 67, 4, 2)
    b, fb, xb = _gate(new, tmp_path / "b67", 8, 67, 3, 3, {"GEN": "b", "E17ENV": "E17B_HDEPTH=4"})
    assert not xo and not xa and not xb and len(fa) == 4 and len(fb) == 3
    assert all(r["ok"] for r in old + a + b)
    assert _tot(a) == _tot(old) and _tot(b) == _tot(old) and _tot(old)[2] > 0
    assert sum(r["recheck"]["per_base"] for r in a) > 0
    # per shard as well: same generator, same sharding
    assert [(r["bases"], r["closed_hist"]) for r in a] == [(r["bases"], r["closed_hist"]) for r in old]
    old, fo, xo = _gate(os.path.join(LR, "engine17", "run_gate_e17.sh"), tmp_path / "old83", 9, 83, 4, 2)
    a, fa, xa = _gate(new, tmp_path / "a83", 9, 83, 4, 2)
    assert xo == xa == "0 verify_failed\n" and sorted(fo) == sorted(fa) == ["1", "2", "3"]
    key = lambda recs: sorted((r["shard"], r["bases"], sorted(r["closed_hist"].items())) for r in recs if r["ok"])
    assert key(a) == key(old) and len(key(a)) == 3


def test_gate_pipeline_negative_control(tmp_path):
    """(7, 43) does not close (the tight orbit among others): reported as failed."""
    recs, fin, failed = _gate(os.path.join(HERE, "run_gate_e17b.sh"), tmp_path, 7, 43, 2, 2)
    assert failed and len(fin) < 2
    assert "verify_failed" in failed or "check_failed" in failed


# ---- 8. a sample shard of a real gate ----------------------------------------
def test_real_gate_sample_shard_k17_p251(bins):
    cov = covers(bins, 17, 251, {"E17_NSHARDS": "40960", "E17_SHARD": "7", "E17_SHARD_DEPTH": "5"})
    assert len(cov.splitlines()) > 10000
    old = old_chain(bins, 17, 251, cov)
    assert same(old, new_chain(bins, 17, 251, cov))
    assert len(old[1]) > 100


def test_level9_against_stored_xcasc_samples(bins):
    """k = 17: closefam's closing level (CF_BASES mode) for the sampled bases of midp17 (random base orbits with the
    stored result of xcasc's chain 3,3,2,2, written by other code long before closefam): a base that closefam does not
    close at level 2 gets 3 or 9 iff xcasc closed it there, and 0 iff xcasc closed it at 18 or 36 or not at all."""
    import gzip
    seen = set()
    for p in (97, 107, 127, 137, 157, 173, 199, 251):
        f = os.path.join(LR, "midp17", "results", f"sweep_casc_p{p}.jsonl")
        rows = [json.loads(l) for l in (gzip.open(f + ".gz", "rt") if os.path.exists(f + ".gz") else open(f))]
        inp = "".join(" ".join(map(str, r["base"])) + "\n" for r in rows)
        got = [int(l.split()[0]) for l in run([bins["closefam"], 17, p], inp, {"CF_BASES": "1"}).stdout.splitlines()]
        want = [r["empty_at"] if r["empty_at"] in (3, 9) else 0 for r in rows]
        assert len(got) == len(want)
        assert all(g == 2 or g == w or r["capped"] for g, w, r in zip(got, want, rows)), p     # capped: xcasc gave up, no reference
        seen |= set(zip(got, want))
        # with level 9 off, the level-9 closures are passed on instead
        got0 = [int(l.split()[0]) for l in run([bins["closefam"], 17, p], inp, {"CF_BASES": "1", "CF_L9": "0"}).stdout.splitlines()]
        assert all(a == b or (a == 9 and b == 0) for a, b in zip(got, got0))
    assert {(3, 3), (9, 9), (0, 0), (2, 3), (2, 9)} <= seen


def test_level9_gives_up_safely(bins):
    """A cap of one level-3 leaf: the base is passed on as open, never closed wrongly."""
    import gzip
    f = os.path.join(LR, "midp17", "results", "sweep_casc_p127.jsonl")
    rows = [json.loads(l) for l in (gzip.open(f + ".gz", "rt") if os.path.exists(f + ".gz") else open(f))][:60]
    inp = "".join(" ".join(map(str, r["base"])) + "\n" for r in rows)
    full = run([bins["closefam"], 17, 127], inp, {"CF_BASES": "1"})
    capped = run([bins["closefam"], 17, 127], inp, {"CF_BASES": "1", "CF_CUBECAP": "1"})
    a = [int(l.split()[0]) for l in full.stdout.splitlines()]
    b = [int(l.split()[0]) for l in capped.stdout.splitlines()]
    assert all(x == y or (x == 9 and y == 0) for x, y in zip(a, b)) and a != b
    assert " gaveup 0" in full.stderr and " gaveup 0" not in capped.stderr


def _sweep_rows(p, n):
    import gzip
    f = os.path.join(LR, "midp17", "results", f"sweep_casc_p{p}.jsonl")
    return [json.loads(l) for l in (gzip.open(f + ".gz", "rt") if os.path.exists(f + ".gz") else open(f))][:n]


def _covers_all_times(base, p, k=17):
    h = (p - 1) // 2
    return all(any((k + 1) * min(t * b % p, p - t * b % p) < p for b in base) for t in range(1, h + 1))


@pytest.mark.parametrize("p,n", [(139, 40), (127, 40), (89, 40)])
def test_level9_on_bases_with_repeated_classes(bins, p, n):
    """k = 17: level-one bases with REPEATED classes (made from sampled bases by replacing a class with a copy of another
    one wherever the result is still a level-one base): closefam (CF_BASES mode, levels 2, 3, 9) against xcascq's chain
    3,3,2,2 from level one.  A base that closefam does not close at level 2 gets 3 or 9 iff xcascq closed it there, and
    0 iff xcascq closed it at 18 or 36."""
    import random
    rnd = random.Random(p)
    bases = []
    for r in _sweep_rows(p, n):
        b = list(r["base"])
        for _ in range(60):
            j, i = rnd.randrange(17), rnd.randrange(17)
            c = b[:j] + [b[i]] + b[j + 1:]
            if i != j and _covers_all_times(c, p):
                b = c
        if len(set(b)) < 17:
            bases.append(sorted(b))
    assert len(bases) >= n // 2
    inp = "".join(" ".join(map(str, b)) + "\n" for b in bases)
    got = [int(l.split()[0]) for l in run([bins["closefam"], 17, p], inp, {"CF_BASES": "1"}).stdout.splitlines()]
    xs = [json.loads(l) for l in run([bins["xcascq"], 17, p, "3,3,2,2"], inp).stdout.splitlines()]
    assert len(got) == len(xs) == len(bases)
    seen = set()
    for g, x, b in zip(got, xs, bases):
        assert not x["capped"] and x["empty_at"] is not None, b
        w = x["empty_at"] if x["empty_at"] in (3, 9) else 0
        assert g == 2 or g == w, (b, g, x["empty_at"])
        seen.add((g, w))
    assert len(seen) >= 2


# ---- 8b. generator b against generator a on real k = 17 shards ----------------
@pytest.mark.parametrize("p,nsh,shard", [(251, 4096, 7), (359, 4096, 100)])
def test_generator_b_same_cover_set_real_shard_k17(bins, p, nsh, shard):
    """Depth-5 shard of a real gate: engine17 and engine17b (default settings, E17B_HDEPTH 6) print the same SET of covers
    (compared as sorted sets of sorted class lists, by count and SHA-256)."""
    import hashlib
    env = {"E17_NSHARDS": str(nsh), "E17_SHARD": str(shard), "E17_SHARD_DEPTH": "5"}
    a = sorted(norm(l) for l in covers(bins, 17, p, env).splitlines())
    b = sorted(norm(l) for l in covers(bins, 17, p, env, gen="genb").splitlines())
    h = lambda L: hashlib.sha256("\n".join(L).encode()).hexdigest()
    assert len(a) == len(b) > 500 and h(a) == h(b) and len(set(a)) == len(a)


# ---- 9. the experimental generator --------------------------------------------
SETTINGS = [{}, {"E17B_SIB": "2", "E17B_ANNEAL": "0"}, {"E17B_SIB": "1"}, {"E17B_SIB": "3"}, {"E17B_SIB": "0", "E17B_ANNEAL": "3"},
            {"E17B_SIB": "2", "E17B_ANNEAL": "2", "E17_WIT": "8"}, {"E17B_SIB": "2", "E17_WIT": "40", "E17_UPSH": "1", "E17_DNSH": "1"},
            {"E17B_SIB": "0", "E17B_BRULE": "1"}, {"E17B_SIB": "2", "E17B_BRULE": "1", "E17B_BALPHA": "2", "E17B_BBETA": "2"}]


@pytest.mark.parametrize("k,p", [(8, 101), (9, 137), (10, 127), (14, 89)])
def test_experimental_generator_same_covers_per_shard(bins, k, p):
    for sh in range(3):
        shard = {"E17_NSHARDS": "3", "E17_SHARD": str(sh), "E17_SHARD_DEPTH": "2"}
        ref = sorted(norm(l) for l in covers(bins, k, p, shard).splitlines())       # a cover = a set of classes
        assert ref
        for st in SETTINGS:
            got = covers(bins, k, p, dict(shard, E17B_HDEPTH="3", **st), gen="genb")
            assert sorted(norm(l) for l in got.splitlines()) == ref, (sh, st)       # (the classes may be selected in another order)
    # switches off: byte-identical output, in the same order
    assert covers(bins, k, p, {"E17B_SIB": "0", "E17B_ANNEAL": "0"}, gen="genb") == covers(bins, k, p)


def test_experimental_generator_weight_selfcheck(bins):
    for st in SETTINGS:
        r = run([bins["genb"], 10, 127], env=dict(st, E17_CHECK="1", E17B_HDEPTH="3"))
        assert r.stderr.strip().endswith("done") and "selfcheck" not in r.stderr
    assert run([bins["genb"], 10, 127], env={"E17B_HDEPTH": "2"}, check=False).returncode == 2


def test_gate_script_refuses_unsafe_settings(tmp_path):
    """L9EVERY=0 without L9ZERO_OK, GEN=b with DEPTH >= E17B_HDEPTH, and CF_TEST_NOCOVERCHECK in CFENV are refused
    before anything runs."""
    sh = os.path.join(HERE, "run_gate_e17b.sh")
    base = {"NSH": "2", "DEPTH": "2", "JOBS": "1"}
    for i, env in enumerate([{"L9EVERY": "0"}, {"GEN": "b", "DEPTH": "6"}, {"GEN": "b", "E17ENV": "E17B_HDEPTH=4", "DEPTH": "4"},
                             {"CFENV": "CF_TEST_NOCOVERCHECK=1"}, {"L9EVERY": "x"}]):
        r = run([sh, str(tmp_path / f"w{i}"), 67], env=dict(base, K="8", **env), check=False)
        assert r.returncode == 1 and not os.path.exists(tmp_path / f"w{i}" / "p67" / "times.txt"), (env, r.stdout, r.stderr)
