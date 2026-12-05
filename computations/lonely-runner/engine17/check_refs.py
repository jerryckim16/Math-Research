"""Compare engine17's orbit lists with at most 16 classes (k = 17) with the stored references.

References (silver/gates/results/summary.json):
  ours_capped16[p].sha256      SHA-256 of our earlier covergen.c lists (173, 179, 197, 211, 251, 269);
  pages[p].small_sha16         the first 16 hex digits of the SHA-256 printed on Silver's pages
                               (31 primes), and pages[p].small_orbit_sizes.
The new list is the output of run_compare.sh with KMAX=16 ENGINES=new, combined by combine_fp.py
(merged sorted canonical forms, duplicates kept).  Prints one JSON line per prime and writes
results/capped16_check.json.

Usage: python3 check_refs.py WORKDIR NSH p1 p2 ...
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import combine_fp  # noqa: E402


def main():
    work, nsh = sys.argv[1], int(sys.argv[2])
    ref = json.load(open(os.path.join(LR, "silver", "gates", "results", "summary.json")))
    outp = os.path.join(HERE, "results", "capped16_check.json")
    res = json.load(open(outp)) if os.path.exists(outp) else {}
    bad = 0
    for p in sys.argv[3:]:
        d = os.path.join(work, f"k17p{p}m16")
        c = combine_fp.combine(d, "new", nsh)
        if c["missing"]:
            print(p, "incomplete", c["missing"][:5])
            bad += 1
            continue
        r = {"p": int(p), "orbits": c["lines"], "sizes": c["sizes"], "sha256": c["canon_kept_sha256"], "nodes": c["nodes"],
             "seconds_sum_over_shards": c["seconds"], "one_line_per_reported_cover": c["lines"] == c["covers_reported"] == c["canon_kept_lines"]}
        ours = ref["ours_capped16"].get(p)
        if ours:
            r["equals_our_covergen_list_sha256"] = ours["sha256"] == r["sha256"] and {k: v for k, v in ours["sizes"].items()} == r["sizes"]
        his = ref["pages"].get(p, {})
        if his.get("small_sha16"):
            r["equals_silver_page_sha_prefix"] = r["sha256"].startswith(his["small_sha16"])
            r["equals_silver_page_sizes"] = {k: v for k, v in his["small_orbit_sizes"].items()} == r["sizes"]
        ok = r["one_line_per_reported_cover"] and all(v for k, v in r.items() if k.startswith("equals_"))
        r["ok"] = ok
        bad += not ok
        res[p] = r
        print(json.dumps(r))
    json.dump(res, open(outp, "w"), indent=1, sort_keys=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
