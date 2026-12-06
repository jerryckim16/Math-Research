"""Tests for the small-gate lifting trees (notes/lonely-runner/small-gates17.md).

    python3 -m pytest computations/lonely-runner/smallgates17/test_smallgates17.py

About 2 min on one core.  The full trees are not re-run here (8, 31 and 20
CPU-min; see run_gate.sh); their summaries in results/ are checked for
consistency, and every ingredient is tested on small cases with negative
controls.
"""
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audit  # noqa: E402


@pytest.fixture(scope="session")
def bins(tmp_path_factory):
    d = tmp_path_factory.mktemp("bin")
    out = {}
    for name in ("mclift", "mcdirect"):
        exe = str(d / name)
        subprocess.run(["gcc", "-O2", "-w", "-o", exe, os.path.join(HERE, name + ".c")], check=True)
        out[name] = exe
    csp = str(d / "csp")
    subprocess.run(["gcc", "-O2", "-w", "-o", csp, os.path.join(HERE, "..", "forced17", "csp.c")], check=True)
    out["csp"] = csp
    return out


def run(cmd, stdin=None, env=None):
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, env=e)
    assert r.returncode == 0, r.stderr[-2000:]
    return r.stdout, r.stderr


def levels(stderr):
    out = {}
    for line in stderr.splitlines():
        t = line.split()
        if t and t[0] == "level":
            out[int(t[1])] = dict(nodes=int(t[4]), closed=int(t[6]), tight=int(t[8]), open=int(t[10]))
    return out


def lines(text):
    return sorted(x for x in text.splitlines() if x.strip())


def test_roots_agree_with_direct_enumeration(bins):
    # level 0: all minimal covers mod q up to units; Silver's and covergen's counts
    for q, n in ((31, 1), (53, 60), (71, 12801)):
        a, _ = run([bins["mclift"], str(q), "-1", "0", "0"])
        b, _ = run([bins["mcdirect"], str(q), str(q), "p"])
        assert lines(a) == lines(b) and len(lines(a)) == n


def test_level1_agrees_with_direct_enumeration(bins):
    # the lifted list at N = 62 equals the list of all minimal covers mod 62
    a, err = run([bins["mclift"], "31", "-1", "1", "1"], env={"MCLIFT_CHECK": "1"})
    b, _ = run([bins["mcdirect"], "31", "62", "p"])
    assert lines(a) == lines(b) and len(lines(a)) == 902
    assert levels(err)[1] == dict(nodes=902, closed=0, tight=0, open=902)


def test_children_are_minimal_covers_and_parent_rule(bins):
    # 40 parents at N = 62: every child is brute-force checked inside mclift
    # (MCLIFT_CHECK) and again here in Python; the list with the parent rule
    # Pi equals the list without it (every parent generates) after
    # deduplication, on the full step 62 -> 124 this is the note's check 3.
    par, _ = run([bins["mclift"], "31", "-1", "1", "1"])
    sample = "\n".join(lines(par)[::23]) + "\n"
    a, _ = run([bins["mclift"], "31", "1", "2", "2"], stdin=sample, env={"MCLIFT_CHECK": "1", "MCLIFT_NOPI": "1", "MCLIFT_DUMPCLOSED": "1"})
    b, _ = run([bins["mclift"], "31", "1", "2", "2"], stdin=sample, env={"MCLIFT_DUMPCLOSED": "1"})
    sa, sb = set(lines(a)), set(lines(b))
    assert sb <= sa and len(sb) > 1000
    for line in list(sb)[::500]:
        A = [int(x) for x in line.split()[1:]]
        assert audit.is_minimal_cover(A, 124, 31)


def test_full_parent_rule_on_53(bins):
    # q = 53, step 53 -> 106 from all 60 roots: with Pi every orbit once
    # (1,260,115 nodes, 1,260,092 open = Silver's count); without Pi the same
    # set of orbits
    a, err = run([bins["mclift"], "53", "-1", "1", "1"], env={"MCLIFT_DUMPCLOSED": "1"})
    lv = levels(err)[1]
    assert lv == dict(nodes=1260115, closed=23, tight=0, open=1260092)
    la = lines(a)
    assert len(la) == len(set(la)) == 1260115
    b, _ = run([bins["mclift"], "53", "-1", "1", "1"], env={"MCLIFT_DUMPCLOSED": "1", "MCLIFT_NOPI": "1"})
    assert set(lines(b)) == set(la)


def test_shift_closure_brute_force():
    # the type-based test in mclift.c against a brute force over residues
    f = os.path.join(HERE, "results", "gate31_L2_closed.txt")
    closed = list(audit.read(f))
    assert len(closed) == 716
    for A in closed:
        assert audit.is_minimal_cover(A, 124, 31)
        assert audit.admissible_completion(A, 124) is None
    # the node that a one-modulus test misses: 15 classes divisible by 4
    assert sum(1 for A in closed if all(a % 4 == 0 for a in A)) == 1
    # an open node has an admissible completion
    assert audit.admissible_completion(list(range(1, 18)), 124) is not None


def test_negative_control_and_last_step_31(bins):
    # the 306 open nodes at N = 992: genuine open minimal covers ...
    f = os.path.join(HERE, "results", "gate31_L5.txt")
    nodes = list(audit.read(f))
    assert len(nodes) == 306
    for A in nodes[::15]:
        assert len(A) == 17 and audit.is_minimal_cover(A, 992, 31)
        assert audit.admissible_completion(A, 992) is not None
        assert not audit.is_tight(A, 992) and not audit.is_tight([min(a % 496, 496 - a % 496) for a in A], 496)
    # ... none of which lifts to N = 1984: the direct CSP of forced17 (third
    # code path) on all 306, and a numpy brute force over all 2^17 lifts of one
    inp = "".join("17 " + " ".join(f"{a} 992" for a in A) + "\n" for A in nodes)
    out, err = run([bins["csp"], "31", "1", "992", "1984"], stdin=inp)
    assert "FEAS" not in out
    assert audit.witness_free_lifts(nodes[0], 992) == 0
    # control for the brute force: a fertile node at 496 does have such lifts
    fert = list(audit.read(os.path.join(HERE, "results", "gate31_L4_fertile.txt")))
    assert len(fert) == 94 and audit.witness_free_lifts(fert[0], 496) > 0
    # control for the CSP: the same nodes are feasible at their own modulus
    out, _ = run([bins["csp"], "31", "1", "992", "992"], stdin=inp)
    assert out.count("FEAS") == 306


def test_tight_orbit(bins):
    # the tight orbit {1..17} is a minimal cover at 496 and is closed there;
    # without the tight closure it has children at 992 (so the closure is needed)
    A = list(range(1, 18))
    assert audit.is_minimal_cover(A, 496, 31) and audit.is_tight(A, 496)
    inp = "17 " + " ".join(map(str, A)) + "\n"
    _, err = run([bins["mclift"], "31", "4", "5", "-1"], stdin=inp)
    lv = levels(err)
    assert lv[4]["tight"] == 1 and lv[5]["nodes"] == 0
    _, err = run([bins["mclift"], "31", "4", "5", "-1"], stdin=inp, env={"MCLIFT_NOTIGHT": "1"})
    assert levels(err)[5]["nodes"] >= 1
    # (1..17) has no lonely grid time mod 992: the cover survives
    assert audit.is_cover(A, 992)


def test_H17_at_the_three_moduli():
    # H(17, Q) at the tight-closure moduli: the audit's stored exact scan
    # (silver/divisor/results/tight_scan_300_1620.tsv: Q, d, witness-free,
    # non-diagonal), and a fresh run of its SAT enumeration if pysat is there
    div = os.path.join(HERE, "..", "silver", "divisor")
    rows = {}
    for line in open(os.path.join(div, "results", "tight_scan_300_1620.tsv")):
        t = line.split("\t")
        rows[int(t[0]), int(t[1])] = (int(t[2]), int(t[3]))
    for Q in (496, 424, 568):
        assert rows[Q, 2] == (2, 0) and rows[Q, 9] == (3, 0)
    assert rows[335, 2][1] > 0                      # the scan's negative control
    sys.path.insert(0, div)
    try:
        import pysat  # noqa: F401
        import tight_interval as ti
    except ImportError:
        return
    for Q in (496, 424, 568):
        for d in (2, 9):
            s = ti.witness_free_set_sat(17, Q, d)
            diag = ti.diagonal(17, d)
            assert s and all(m in diag for m in s)


def test_summaries():
    # the committed run summaries: empty last level, Silver's node counts
    silver = {
        31: [1, 902, 4159326, 27876765, 1011719, 306, 0],
        53: [60, 1260092, 61505518, 6800134, 716380, 1, 0],
        71: [12801, 30701574, 58630546, 1107242, 991, 0],
    }
    for q, want in silver.items():
        rows = {}
        text = open(os.path.join(HERE, "results", f"gate{q}_summary.txt")).read()
        for line in text.splitlines():
            t = line.split()
            if len(t) == 7 and t[0].isdigit():
                rows[int(t[0])] = [int(x) for x in t]
        assert "EMPTY at the last level" in text
        for j, w in enumerate(want):
            _, N, nodes, closed, tight, opn, _ = rows[j]
            assert N == q << j and nodes == closed + tight + opn
            assert opn + tight == w
        assert sum(r[4] for r in rows.values()) == 1          # one tight closure
        (jt,) = [j for j, r in rows.items() if r[4]]
        assert rows[jt][1] in (496, 424, 568) and rows[jt][1] >= 336
