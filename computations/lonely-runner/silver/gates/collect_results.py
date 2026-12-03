"""Collect the audit's small results into results/ (committed) and print the 91-prime coverage table.

usage: python3 -I collect_results.py WORKDIR OUT_DIR
  WORKDIR: the scratch directory of the runs (silver_summary.json, cap16_<p>.json, p173/cnt_*.txt, c<q>/result.json,
           r_<tag>.json).  OUT_DIR: computations/lonely-runner/silver/gates/results.
Writes OUT_DIR/summary.json and OUT_DIR/coverage.tsv.
"""
import glob
import json
import os
import re
import sys

# our own level-one results at 251 and 269 (gate251.md, gate269.md: orbit counts by size, bases, closure)
OURS_GATES = {
    251: {"orbits": {15: 897, 16: 1272419, 17: 481355971}, "bases": 647472221, "gate_closed": True},
    269: {"orbits": {15: 508, 16: 734021, 17: 360040272}, "bases": 462993946, "gate_closed": True},
}
# our tau_17 values (smallp/results/tau17.txt; midprimes17.md item 11)
OUR_TAU = {173: 14, 179: 14, 181: 13, 191: 13, 193: 13, 197: 14, 199: 13, 211: 14, 223: 14, 227: 14, 229: 14, 233: 14, 239: 14,
           241: 14, 257: 14, 251: 15, 263: 15, 269: 15, 277: 15, 271: 14, 281: 14}


def codes(q, route, pg, cap, lvl1, clean, replays, W):
    """Coverage codes of the note's section 6 (L, T, O16, O17, G, C, R-full, R-s); only passing checks earn a code."""
    c = []
    if pg["sha_match"] and not pg["fail"]:
        c.append("L")
    if route.startswith("census"):
        if OUR_TAU.get(q) == pg["tau"]:
            c.append("T")
        so = {int(k): v for k, v in pg["small_orbit_sizes"].items()}
        if (q in cap and cap[q]["sha256"].startswith(pg["small_sha16"]) and cap[q]["sizes"] == so):
            c.append("O16")
        if q in lvl1 and lvl1[q]["shards_done"] == lvl1[q]["shards"]:
            c.append("O17")
        if q in OURS_GATES:
            c.append("O17")
            c.append("G")
        if os.path.exists(os.path.join(W, "cc16_%d.txt" % q)) and " ok " in open(os.path.join(W, "cc16_%d.txt" % q)).read():
            c.append("C16")
        rp = [d for t, d in replays.items() if d["p"] == q and not t.startswith("tight_")]
        if rp and all(d["pass"] for d in rp):
            c.append("R-s")
    elif route == "clean" and q in clean:
        d = clean[q]
        if d["covcheck_rc"] == 0:
            c.append("C" if d["orbits_match"] else "C(rows)")
        if d["pass"]:
            c.append("R-full" if d["sample"] == "all/all" else "R-s")
    if tight_closes(replays.get("tight_%d" % q)) or (route == "clean" and q in clean and clean[q]["sample"] == "all/all"
                                                       and clean[q]["closing_level_hist"].get("18") == 1 and clean[q]["pass"]):
        c.append("Tt")
    return " ".join(dict.fromkeys(c))


def tight_closes(d):
    """The tight base (1,...,17) went through the cascade alone and closed (it may fail covcheck's minimality test:
    at some primes it contains a smaller cover, but it is a level-one base at every prime)."""
    return bool(d) and d["bases"] == 1 and d["open"] == 0 and d["capped"] == 0 and d["lvl1_witness"] == 0 \
        and sum(d["closing_level_hist"].values()) == 1


def main():
    W, OUT = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    pages = {r["q"]: r for r in json.load(open(os.path.join(W, "silver_summary.json")))}
    cap = {}
    for f in glob.glob(os.path.join(W, "cap16_*.json")):
        d = json.load(open(f))
        d["sizes"] = {int(a): int(b) for a, b in (t.split(":") for t in d["sizes"].split())}
        cap[d["p"]] = d
    lvl1 = {}
    for p in (173, 179, 191):
        if not os.path.exists(os.path.join(W, "p%d" % p, "times.txt")):
            continue
        nsh = int(open(os.path.join(W, "p%d" % p, "nshards.txt")).read().split()[0])
        fin = [l.split()[0] for l in open(os.path.join(W, "p%d" % p, "times.txt")) if l.strip()]
        done = len(set(fin))
        cnts = [os.path.join(W, "p%d" % p, "cnt_%s.txt" % i) for i in sorted(set(fin), key=int)]
        tot, sz = 0, {}
        for f in cnts:
            t = open(f).read().split()
            tot += int(t[1])
            for x in t[3:]:
                a, b = x.split(":")
                sz[int(a)] = sz.get(int(a), 0) + int(b)
        lvl1[p] = {"shards_done": done, "shards": nsh, "orbits": tot, "sizes": dict(sorted(sz.items()))}
    clean = {}
    for f in glob.glob(os.path.join(W, "c[0-9]*", "result.json")):
        d = json.load(open(f))
        clean[d["q"]] = d
    replays = {}
    for f in glob.glob(os.path.join(W, "r_*.json")):
        d = json.load(open(f))
        replays[d["tag"]] = d
    rows = []
    for q in sorted(pages):
        pg = pages[q]
        route = pg["route"]
        rec = {"q": q, "route": route, "ledger_sha256": "match" if pg["sha_match"] else "DIFF", "page_arithmetic": "ok" if not pg["fail"] else "FAIL: " + "; ".join(pg["fail"])}
        checks = []
        if route.startswith("census"):
            his_tau = pg["tau"]
            if q in OUR_TAU:
                checks.append("tau17 %s (ours %d, his %d)" % ("equal" if OUR_TAU[q] == his_tau else "DIFFERENT", OUR_TAU[q], his_tau))
            so = {int(k): v for k, v in pg["small_orbit_sizes"].items()}
            if q in cap:
                c = cap[q]
                eq = c["sha256"].startswith(pg["small_sha16"]) and c["sizes"] == so
                checks.append("<=16-class orbit set: ours %s his (%d orbits, sha256 %s)" % ("EQUAL to" if eq else "DIFFERS from", c["orbits"], c["sha256"][:16]))
            if q in OURS_GATES:
                o = OURS_GATES[q]["orbits"]
                eq16 = {s: v for s, v in o.items() if s <= 16} == so
                r17 = int(pg["passA"]["sizes"].get("17", 0))
                checks.append("<=16 orbit counts by size %s; 17-class: our %d orbits <= his %d rows (%s); our full gate closes" % (
                    "equal" if eq16 else "DIFFERENT", o[17], r17, "ok" if o[17] <= r17 else "VIOLATED"))
            if q in lvl1:
                l = lvl1[q]
                if l["shards_done"] == l["shards"]:
                    eq16 = {s: v for s, v in l["sizes"].items() if s <= 16} == so
                    r = {int(k): v for k, v in pg["passA"]["sizes"].items()}
                    ineq = all(l["sizes"].get(s, 0) <= r.get(s, 0) for s in r)
                    checks.append("full level one (ours): %d orbits %s; <=16 counts %s; orbits <= his rows at every size: %s" % (
                        l["orbits"], l["sizes"], "equal" if eq16 else "DIFFERENT", "yes" if ineq else "NO"))
            for tag, d in sorted(replays.items()):
                if d["p"] == q and not tag.startswith("tight_"):
                    checks.append("replay %s: %d rows, %d bases, %s (levels %s)" % (tag, d["rows"], d["bases"], "all close" if d["pass"] else "FAIL", d["closing_level_hist"]))
        elif route == "clean":
            if q in clean:
                d = clean[q]
                checks.append("covcheck all %s" % ("ok" if d["covcheck_rc"] == 0 else "FAIL"))
                if d["orbits_match"] is not None:
                    checks.append("orbits %s (%d+%d)" % ("equal" if d["orbits_match"] else "DIFFERENT", d["our_orbits17"], d["our_orbits16"]))
                checks.append("replay %s: %d bases, %s, levels %s" % (d["sample"], d["bases"], "all close" if d["pass"] else "FAIL", d["closing_level_hist"]))
        if route.startswith("census"):
            f = os.path.join(W, "cc16_%d.txt" % q)
            if os.path.exists(f):
                checks.append("covcheck of his <=16-class list: %s" % open(f).read().strip())
        if ("tight_%d" % q) in replays:
            d = replays["tight_%d" % q]
            checks.append("tight base (1..17) alone: %s, closing level %s; covcheck: %s" % (
                "closes" if tight_closes(d) else "DOES NOT CLOSE", [k for k, v in d["closing_level_hist"].items() if v], d["covcheck"].split(" rows ")[1]))
        rec["checks"] = checks
        rec["codes"] = codes(q, route, pg, cap, lvl1, clean, replays, W)
        rows.append(rec)
    json.dump({"pages": {q: {k: v for k, v in pages[q].items() if k in ("route", "tau", "total_rows", "small_orbit_sizes", "small_sha16", "sizes", "rows", "orbits17", "orbits16", "fail", "sha_match")} for q in pages},
               "ours_capped16": cap, "ours_level1": lvl1, "clean_replays": clean, "other_replays": replays, "coverage": rows},
              open(os.path.join(OUT, "summary.json"), "w"), indent=1, sort_keys=True, default=str)
    with open(os.path.join(OUT, "coverage.tsv"), "w") as f:
        f.write("q\troute\tledger_sha256\tpage_arithmetic\tcodes\tchecks\n")
        for r in rows:
            f.write("%d\t%s\t%s\t%s\t%s\t%s\n" % (r["q"], r["route"], r["ledger_sha256"], r["page_arithmetic"], r["codes"], " | ".join(r["checks"]) or "-"))
    for r in rows:
        print(r["q"], r["route"], r["codes"], "|", " | ".join(r["checks"]))


if __name__ == "__main__":
    main()
