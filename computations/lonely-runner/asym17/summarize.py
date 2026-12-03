"""Per-k thresholds from the ladder records (ladder.py output).

For each k, over the primes p that were run:
  T_k        the level-one orbits that occur at EVERY prime of the top quarter of
             the range ("stable list"); each is checked to be an integer tuple with
             maximum loneliness exactly 1/(k+1) (exact rationals, lonely.max_loneliness)
  P_one      the largest prime whose level one is not exactly T_k.  Above P_one
             (within the range run) I(k,p,1) = T_k, computed exactly.
  P_F2F3     the largest prime with a base outside T_k that has retained 2- and 3-lifts
             (counted with repeats, so this is an upper bound when repeats occur)
  P_hard     the largest prime with an orbit outside T_k that has retained lifts
             at 2, 3 and 5
  P_gate     the largest prime that is not a gate under ladder.py's chain and caps

Usage: python3 summarize.py FILE.jsonl [FILE.jsonl ...]  > summary.json
"""
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from lonely import max_loneliness  # noqa: E402


def load(paths):
    recs = {}
    for path in paths:
        for line in open(path):
            r = json.loads(line)
            if "error" in r:
                raise SystemExit("error record: %s" % line)
            recs[(r["k"], r["p"])] = r
    return recs


def summarize(recs):
    out = {}
    for k in sorted({k for k, _ in recs}):
        ps = sorted(p for kk, p in recs if kk == k)
        top = ps[-max(1, len(ps) // 4):]
        stable = None
        for p in top:
            r = recs[(k, p)]
            if "level_one_list" not in r:
                stable = set()
                break
            s = {tuple(x) for x in r["level_one_list"]}
            stable = s if stable is None else stable & s
        stable = sorted(stable)
        ml = {str(list(t)): str(max_loneliness(list(t))[0]) for t in stable}
        all_tight = all(max_loneliness(list(t))[0] == Fraction(1, k + 1) for t in stable)
        nT = len(stable)

        def last(pred):
            xs = [p for p in ps if pred(recs[(k, p)])]
            return max(xs) if xs else None

        def not_rigid(r):
            if "level_one_list" not in r:
                return True
            return {tuple(x) for x in r["level_one_list"]} != set(stable)

        def extra_hard(r):
            if "hard_list" not in r:
                return True
            return any(tuple(x) not in stable for x in r["hard_list"])

        def nT_in(r, key):
            """How many orbits of T_k are counted in r[key] is unknown in general; use the
            hard list when present, else the trivial bound nT."""
            return nT

        out[k] = {
            "primes_run": [ps[0], ps[-1], len(ps)],
            "stable_list": [list(t) for t in stable],
            "stable_ML": ml,
            "stable_all_tight": all_tight,
            "P_gate": last(lambda r: not r["gate"]),
            "P_hard": last(extra_hard),
            "P_F2F3_upper": last(lambda r: r["in_F2F3"] > nT_in(r, "in_F2F3")),
            "P_one": last(not_rigid),
            "max_bases": max((recs[(k, p)]["bases_with_repeats"], p) for p in ps),
            "nodes_at_top": recs[(k, ps[-1])]["nodes"],
            "non_gates": [p for p in ps if not recs[(k, p)]["gate"]],
        }
    return out


if __name__ == "__main__":
    print(json.dumps(summarize(load(sys.argv[1:])), indent=1))
