"""Write results/bases_k17.txt: level-one orbits and bases per prime at k = 17, for the cost model.

Sources, in order of preference:
  ours        our own full level-one runs (gate251, gate269, gate277 summaries; 173 from silver/gates);
  silver_clean   Silver's complete level-one lists at his 57 "clean" primes, as counted by our
              audit (silver/gates/results/summary.json): orbits by size; bases = sum of
              C(h + 16 - c, 17 - c) over orbits;
  silver_rows    his census pages at the other primes: the total number of rows.  His 17-class rows
              repeat orbits (factor about 1.2-1.5), so this is an UPPER estimate of our bases.
Line: p bases orbits source
"""
import json
import os
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)


def bases(p, sizes):
    h = (p - 1) // 2
    return sum(n * comb(h + 16 - int(c), 17 - int(c)) for c, n in sizes.items())


def main():
    out = {}
    d = json.load(open(os.path.join(LR, "silver", "gates", "results", "summary.json")))
    for q, v in d["pages"].items():
        if "total_rows" in v:
            out[int(q)] = (v["total_rows"], v["total_rows"], "silver_rows")
    for q, v in d["clean_replays"].items():
        sz = {16: v["his_orbits16"], 17: v["his_orbits17"]}
        out[int(q)] = (bases(int(q), sz), sum(sz.values()), "silver_clean")
    s173 = d["ours_level1"]["173"]["sizes"]
    out[173] = (bases(173, s173), sum(s173.values()), "ours")
    for p, name in ((251, "gate251"), (269, "gate269"), (277, "gate277")):
        s = json.load(open(os.path.join(LR, name, "results", "summary.json")))
        out[p] = (s["totals"]["bases"], s["totals"]["minimal_covers"], "ours")
    for f in sorted(os.listdir(os.path.join(HERE, "results"))):       # gates closed with engine17
        if f.startswith("gate") and f.endswith("_summary.json"):
            s = json.load(open(os.path.join(HERE, "results", f)))
            out[int(f[4:].split("_")[0])] = (s["totals"]["bases"], s["totals"]["minimal_covers"], "ours")
    with open(os.path.join(HERE, "results", "bases_k17.txt"), "w") as fo:
        fo.write("# p bases orbits source   (see make_bases.py)\n")
        for p in sorted(out):
            fo.write("%d %d %d %s\n" % ((p,) + out[p]))
    print(len(out), "primes")


if __name__ == "__main__":
    main()
