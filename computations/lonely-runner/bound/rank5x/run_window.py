"""Driver: run windowc for (profile, a, g*) and re-check every surviving leaf
with the exact Python tests of window.leaf_test (rank, no line of support
<= 2, signed Riesz, greedy profile, saturated g).

usage: python3 run_window.py BINARY a GSTAR s_1 .. s_r
Prints one line: profile, a, g*, the C counters, the number of leaves, the
number admitted by the Python tests, and the admitted g values.
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import window as W  # noqa: E402
from run_census import endpoints, QD  # noqa: E402  (bound/rank4, on the path via window)


def parse_leaf(line, r):
    parts = line.split()
    d = int(parts[1])
    classes = []
    for tok in parts[2:]:
        col, k = tok.split(":")
        classes.append((tuple({"-": -1, "0": 0, "+": 1}[ch] for ch in col), int(k)))
    assert len(classes[0][0]) == r
    return d, classes


def run(binary, a, gstar, prof, n=17, env=None, check=True):
    """check=False: return the raw C leaf lines without the Python re-tests."""
    lo, hi = endpoints(n)
    e = dict(os.environ)
    e.update(env or {})
    p = subprocess.Popen([binary, str(n), str(lo.numerator), str(hi.numerator), str(QD), str(a), str(gstar)]
                         + [str(x) for x in prof], stdout=subprocess.PIPE, text=True, env=e)
    leaves, adm, summary, rej, raw = 0, [], None, {}, []
    for line in p.stdout:
        if line.startswith("L ") and not check:
            leaves += 1
            raw.append(line.strip())
        elif line.startswith("L "):
            leaves += 1
            d, classes = parse_leaf(line, len(prof))
            ok, info = W.leaf_test(classes, prof, n)
            if ok:
                assert info["a"] == a and info["raw"] == d
                adm.append(info)
            else:
                rej[info] = rej.get(info, 0) + 1
        elif line.startswith("SUMMARY"):
            summary = line.strip()
    assert p.wait() == 0 and summary is not None
    return {"summary": summary, "leaves": leaves, "admitted": adm, "rejected": rej, "raw": raw}


if __name__ == "__main__":
    binary, a, gstar = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    prof = tuple(int(x) for x in sys.argv[4:])
    t0 = time.time()
    res = run(binary, a, gstar, prof)
    gs = sorted({x["g"] for x in res["admitted"]})
    print(f"{res['summary']} | python: leaves={res['leaves']} admitted={len(res['admitted'])} "
          f"rejected={res['rejected']} g_admitted={gs} max_g={max(gs) if gs else None} time={time.time() - t0:.1f}s",
          flush=True)
