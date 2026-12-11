"""Per-shard consistency checks and JSON record for run_gate_e17b.sh.

usage: python3 -I shard_check_b.py WORKDIR/pP SHARD SECONDS
Writes shard_<i>.json (same fields as gate251/shard_check.py, so
gate251/summarize.py reads it) and exits 0 only if every check passes:
  generator minimal_covers == covers read by closefam; no malformed line, no
  input that is not a level-one cover; covers by size sum to the covers;
  bases == sum over covers of C(h+k-1-c, k-c); closed at 2 + closed at 3 +
  closed at 9 + open == bases; open == bases entering xcascq 3,3,2,2;
  xcascq closes none of them at level 3, and at level 9 at most as many as
  closefam gave up on (closefam's levels are exact), leaves none open, caps
  none and sees no level-one witness; the list of level-9 closures has
  closed9 lines; the histogram adds up;
  re-check: no survivor (cascade_verify) and none open (xcascq) among the
  sampled bases closed at level 2, resp. 3, one step from level one; the
  sample has the expected size; cascade_verify read exactly the sampled bases ("reps N"); per-base
  chains agree (verify_sample_b.py).  The record carries the re-check policy (L9EVERY).
"""
import json
import os
import re
import sys
from math import comb


def kv(path, tag):
    line = [l for l in open(path).read().splitlines() if l.startswith(tag)]
    if not line:
        raise ValueError(f"{path}: no {tag} line")
    return line[-1]


def reps(path):
    """the `reps N` of cascade_verify's final stderr line (None if the program did not get that far)"""
    m = re.findall(r"^reps (\d+) ", open(path).read(), re.M)
    return int(m[-1]) if m else None


def xcsum(path):
    f = kv(path, "XCSUM").split()
    d = {f[i]: int(f[i + 1]) for i in range(1, 9, 2)}
    hist = {}
    if "hist" in f:
        for t in f[f.index("hist") + 1:]:
            a, b = t.split(":")
            hist[int(a)] = int(b)
    d["hist"] = hist
    return d


def main():
    D, i, secs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    P = lambda name: os.path.join(D, name)
    cg = open(P(f"cg{i}.err")).read()
    m = re.findall(r"minimal_covers (\d+)", cg)
    nodes = re.findall(r"^nodes (\d+)", cg, re.M)
    cf = kv(P(f"cf{i}.err"), "CLOSEFAM").split()
    cfd = {name: int(cf[cf.index(name) + 1]) for name in ("covers", "bases", "closed2", "closed3", "open", "sampled", "bad",
                                                         "notcover", "level9", "closed9", "gaveup")}
    nl9 = int(open(P(f"l9_{i}.n")).read().split()[0])
    sizes = {int(a): int(b) for a, b in (t.split(":") for t in kv(P(f"cf{i}.err"), "COVERSIZES").split()[1:])}
    h = (int(os.environ["P"]) - 1) // 2
    K = int(os.environ.get("K", "17"))
    expected_bases = sum(n * comb(h + K - 1 - c, K - c) for c, n in sizes.items())
    x2, xs2, xs3 = xcsum(P(f"x2_{i}.err")), xcsum(P(f"xs2_{i}.err")), xcsum(P(f"xs3_{i}.err"))
    cv2 = int(open(P(f"cv2_{i}.n")).read().split()[0])
    cv3 = int(open(P(f"cv3_{i}.n")).read().split()[0])
    reps2, reps3 = reps(P(f"cv2_{i}.err")), reps(P(f"cv3_{i}.err"))
    vb = json.load(open(P(f"vb_{i}.json")))
    nlog = sum(1 for _ in open(P(f"log{i}.json"))) if os.path.exists(P(f"log{i}.json")) else 0
    open2 = sum(1 for l in open(P(f"open2_{i}.txt")) if l.strip())
    smp = [l.split()[0] for l in open(P(f"smp{i}.txt")) if l.strip()]
    hist = {2: cfd["closed2"], 3: cfd["closed3"], 9: cfd["closed9"]}
    for a, b in x2["hist"].items():
        hist[a] = hist.get(a, 0) + b
    hist = {a: b for a, b in hist.items() if b}
    checks = {
        "covergen_finished": bool(m) and bool(nodes),
        "covers": bool(m) and int(m[-1]) == cfd["covers"],
        "closefam_no_bad_lines": cfd["bad"] == 0 and cfd["notcover"] == 0,
        "covers_by_size_total": sum(sizes.values()) == cfd["covers"],
        "bases_equal_binomial_formula": expected_bases == cfd["bases"],
        "levels_2_3_9_open_total": cfd["closed2"] + cfd["closed3"] + cfd["closed9"] + cfd["open"] == cfd["bases"],
        "open_into_stage2": cfd["open"] == x2["bases"],
        "stage2_none_at_level3": 3 not in x2["hist"],
        "stage2_level9_only_if_gaveup": cfd["level9"] == 0 or x2["hist"].get(9, 0) <= cfd["gaveup"],
        "level9_list_complete": nl9 == cfd["closed9"],
        "none_open": x2["open"] == 0 and open2 == 0,
        "none_capped": x2["capped"] == 0,
        "no_level1_witness": x2["lvl1_witness"] == 0 and xs2["lvl1_witness"] == 0 and xs3["lvl1_witness"] == 0,
        "histogram_total": sum(hist.values()) == cfd["bases"],
        "sample_size": len(smp) == cfd["sampled"] == cfd["bases"] // int(os.environ.get("EVERY", "100")),
        "recheck_level2_ran_on_sample": reps2 == smp.count("2"),
        "recheck_level3_ran_on_sample": reps3 == smp.count("3"),
        "recheck_level2_empty": cv2 == 0,
        "recheck_level2_xcascq": xs2["bases"] == smp.count("2") and xs2["open"] == 0 and xs2["capped"] == 0,
        "recheck_level3_empty": cv3 == 0,
        "recheck_level3_xcascq": xs3["bases"] == smp.count("3") and xs3["open"] == 0 and xs3["capped"] == 0,
        "recheck_per_base_agree": vb.get("agree") == vb.get("n") and not vb.get("mismatch") and "error" not in vb,
    }
    L9 = int(os.environ.get("L9EVERY", "1"))
    # the policy of run_gate_e17b.sh: the first 100 level-9 closures of the shard, then every L9EVERY-th (0: none)
    n9_expected = 0 if L9 == 0 else (min(nl9, 100) + (max(nl9 - 100, 0) // L9))
    policy = {"l9every": L9, "l9_rule": "first 100, then every n-th" if L9 else "none beyond the sample",
              "l9_closures": nl9, "l9_rechecked": n9_expected, "sample_every": int(os.environ.get("EVERY", "100"))}
    rec = {"shard": i, "seconds": secs, "nodes": int(nodes[-1]) if nodes else None,
           "minimal_covers": int(m[-1]) if m else None, "covers_by_size": {str(a): b for a, b in sorted(sizes.items())},
           "bases": cfd["bases"],
           "sampled_1pct": cfd["sampled"], "closed_hist": {str(a): b for a, b in sorted(hist.items())},
           "stage2_bases": x2["bases"], "logged_ge9_or_open": nlog,
           "closefam": {"closed2": cfd["closed2"], "closed3": cfd["closed3"], "closed9": cfd["closed9"], "open": cfd["open"],
                        "level9": cfd["level9"], "gaveup": cfd["gaveup"]},
           "recheck": {"level2_batch_survivors": cv2, "level2_xcascq_open": xs2["open"], "sample_closed2": smp.count("2"),
                       "level3_batch_survivors": cv3, "level3_xcascq_open": xs3["open"], "sample_closed3": smp.count("3"),
                       "per_base": vb.get("n", 0), "per_base_levels": vb.get("levels", {})}, "recheck_policy": policy, "checks": checks,
           "ok": all(checks.values())}
    json.dump(rec, open(P(f"shard_{i}.json"), "w"))
    if not rec["ok"]:
        print("SHARD", i, "FAILED", [k for k, v in checks.items() if not v], file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
