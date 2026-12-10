"""Compare the shard records of two gate work directories (old and new pipeline).

usage: python3 -I compare_records.py [--other-generator] OLD/pP NEW/pP [WALL_OLD WALL_NEW] > record.json
For every shard finished in both: the generator's nodes and covers, the covers
by size, the bases, the 1% sample size and the closing-level histogram must be
equal, and both records must be ok.  With --other-generator (the new run used
engine17b.c) the node counts are not compared; both totals are recorded.  Prints one JSON object with the totals,
the per-shard seconds and (if given) the wall times of the two runs.  Exit 1
on any difference.
"""
import glob
import json
import os
import sys

KEYS = ("nodes", "minimal_covers", "covers_by_size", "bases", "sampled_1pct", "closed_hist")


def load(d):
    out = {}
    for f in glob.glob(os.path.join(d, "shard_*.json")):
        r = json.load(open(f))
        out[r["shard"]] = r
    return out


def main():
    keys = KEYS
    if sys.argv[1] == "--other-generator":
        keys = tuple(k for k in KEYS if k != "nodes")
        del sys.argv[1]
    a, b = load(sys.argv[1]), load(sys.argv[2])
    common = sorted(set(a) & set(b))
    diff = [i for i in common if any(a[i][k] != b[i][k] for k in keys) or not a[i]["ok"] or not b[i]["ok"]]
    hist, sizes = {}, {}
    for i in common:
        for lv, n in b[i]["closed_hist"].items():
            hist[lv] = hist.get(lv, 0) + n
        for c, n in b[i]["covers_by_size"].items():
            sizes[c] = sizes.get(c, 0) + n
    rec = {"old": sys.argv[1], "new": sys.argv[2], "nshards_depth": open(os.path.join(sys.argv[2], "nshards.txt")).read().split(),
           "shards": common, "only_old": sorted(set(a) - set(b)), "only_new": sorted(set(b) - set(a)),
           "different": diff, "identical": not diff and bool(common), "compared": list(keys),
           "generator_settings_new": open(os.path.join(sys.argv[2], "e17env.txt")).read().strip(),
           "totals": {"nodes_old": sum(a[i]["nodes"] for i in common), "nodes": sum(b[i]["nodes"] for i in common), "minimal_covers": sum(b[i]["minimal_covers"] for i in common),
                      "covers_by_size": dict(sorted(sizes.items(), key=lambda t: int(t[0]))),
                      "bases": sum(b[i]["bases"] for i in common),
                      "closed_hist": dict(sorted(hist.items(), key=lambda t: int(t[0]))),
                      "sampled_1pct": sum(b[i]["sampled_1pct"] for i in common),
                      "recheck_per_base_old": sum(a[i]["recheck"]["per_base"] for i in common),
                      "recheck_per_base_new": sum(b[i]["recheck"]["per_base"] for i in common)},
           "shard_seconds_old": {str(i): a[i]["seconds"] for i in common},
           "shard_seconds_new": {str(i): b[i]["seconds"] for i in common},
           "sum_seconds_old": sum(a[i]["seconds"] for i in common), "sum_seconds_new": sum(b[i]["seconds"] for i in common)}
    if len(sys.argv) > 4:
        rec["wall_seconds_old_4jobs"], rec["wall_seconds_new_4jobs"] = float(sys.argv[3]), float(sys.argv[4])
    print(json.dumps(rec, indent=1))
    sys.exit(1 if diff or not common else 0)


if __name__ == "__main__":
    main()
