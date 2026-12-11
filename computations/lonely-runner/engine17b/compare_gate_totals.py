"""Compare a full gate run of run_gate_e17b.sh with a stored gate record whose shards do not line up
(gate251: 1024 covergen shards of depth 6; here 512 engine17 shards of depth 5).

usage: python3 -I compare_gate_totals.py STORED_RESULTS_DIR NEW_SUMMARY_DIR NEW_WORKDIR_pP P OUT.json
STORED_RESULTS_DIR: gate251/results (summary.json, level_ge9_bases.jsonl.gz);
NEW_SUMMARY_DIR: output of gate251/summarize.py on the new run (summary.json, level_ge9_bases.jsonl);
NEW_WORKDIR_pP: the work directory of the new run (l9_*.txt.gz: the level-9 closures of closefam).
Compares totals (bases, covers, covers by size, closing-level histogram) and the multiset of the bases that close at
level >= 9, as multisets of unit-orbit representatives (the two generators may pick other representatives of a cover).
Exit status 0 iff everything is equal.
"""
import glob
import gzip
import json
import os
import sys
from collections import Counter


def main():
    st, nw, wd, p, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
    h = (p - 1) // 2
    S, N = json.load(open(os.path.join(st, "summary.json"))), json.load(open(os.path.join(nw, "summary.json")))
    A = Counter(tuple(sorted(json.loads(l)["base"])) for l in gzip.open(os.path.join(st, "level_ge9_bases.jsonl.gz"), "rt"))
    B = Counter()
    for f in glob.glob(os.path.join(wd, "l9_*.txt.gz")):
        for l in gzip.open(f, "rt"):
            if l.strip():
                B[tuple(sorted(map(int, l.split())))] += 1
    for l in open(os.path.join(nw, "level_ge9_bases.jsonl")):
        B[tuple(sorted(json.loads(l)["base"]))] += 1

    def canon(b):
        return min(tuple(sorted(min(x * u % p, p - x * u % p) for x in b)) for u in range(1, h + 1))
    CA, CB = Counter(), Counter()
    for b, n in A.items():
        CA[canon(b)] += n
    for b, n in B.items():
        CB[canon(b)] += n
    rec = {"p": p, "shards_stored": S["nshards"], "shards_new": N["shards_ok"] if "shards_ok" in N else None,
           "bases": [S["totals"]["bases"], N["totals"]["bases"]], "minimal_covers": [S["totals"]["minimal_covers"], N["totals"]["minimal_covers"]],
           "covers_by_size": [S["covers_by_size"], N["covers_by_size"]], "closed_hist": [S["closed_hist"], N["closed_hist"]],
           "cpu_seconds_stored_new": [S["totals"]["seconds"], N["totals"]["seconds"]],
           "level_ge9": {"stored": sum(A.values()), "new": sum(B.values()), "distinct_stored": len(A), "distinct_new": len(B),
                         "identical_as_listed": A == B, "orbits_stored": len(CA), "orbits_new": len(CB), "identical_as_unit_orbits": CA == CB}}
    rec["equal"] = (rec["bases"][0] == rec["bases"][1] and rec["minimal_covers"][0] == rec["minimal_covers"][1]
                    and S["covers_by_size"] == N["covers_by_size"] and S["closed_hist"] == N["closed_hist"] and CA == CB)
    json.dump(rec, open(out, "w"), indent=1)
    print(json.dumps(rec))
    sys.exit(0 if rec["equal"] else 1)


if __name__ == "__main__":
    main()
