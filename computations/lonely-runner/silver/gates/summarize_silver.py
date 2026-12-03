"""Summarise Silver's K = 17 certificate tarball (evidence_k17_final/, read as DATA only) into small tables.

For every prime of data/k17_primes.tsv:
  - the sha256 of the file the ledger pins (CERT page, clean package .tgz, or small-prime manifest) against the tsv;
  - census pages (check17r format): parse_silver.parse_census, with its internal-consistency checks;
  - claude_cert17 pages (251, 269): parse_cert17 below;
  - clean packages: the summary line and the gatek2 summary, read from the .tgz in memory (tarfile; nothing unpacked
    or run), with arithmetic checks (sizes add up; LIFT-EXT rows = n x (K-1)-row orbits; disposal counts);
  - small primes: the manifest's status / open / rows lines.

usage: python3 -I summarize_silver.py EVIDENCE_DIR K17_PRIMES_TSV OUT_JSON
Prints a TSV (one line per prime) and writes the full JSON.
"""
import hashlib
import json
import os
import re
import sys
import tarfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_silver import parse_census, _sizes, _levels  # noqa: E402


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def parse_cert17(text):
    r = {"route": "cert17", "fail": []}
    m = re.search(r"prime q = (\d+)\s+\(n = (\d+) classes, m = (\d+), tau_17 = (\d+)", text)
    r["q"], r["n"], r["m"], r["tau"] = map(int, m.groups())
    n = r["n"]
    passes = []
    for blk in re.findall(r"   pass [AB]: .*?(?=\n   pass |\n   A against B)", text, re.S):
        g = {}
        e = re.search(r"rows emitted = rows received: (\d+)\s+bytes: (\d+)\s+order-independent checksum.*?: (\w+)", blk)
        g["rows"], g["bytes"], g["checksum"] = int(e.group(1)), int(e.group(2)), e.group(3)
        g["sizes"] = _sizes(re.search(r"rows by size: ([0-9: ]+)", blk).group(1))
        g["nodes"] = int(re.search(r"search nodes (\d+)", blk).group(1))
        f0 = re.search(r"f = 0 rows tested: (\d+) .*?\)\s+(.*)", blk)
        f1 = re.search(r"f = 1 rows tested: (\d+) \(= (\d+) x (\d+) 16-class rows\)\s+(.*)", blk)
        g["f0_rows"], g["f0_levels"] = int(f0.group(1)), _levels(f0.group(2))
        g["f1_rows"], g["f1_levels"] = int(f1.group(1)), _levels(f1.group(4))
        if sum(g["sizes"].values()) != g["rows"] or g["f0_rows"] != g["sizes"].get(17, 0) or g["f1_rows"] != n * g["sizes"].get(16, 0):
            r["fail"].append("pass arithmetic")
        if "OPEN = 0" not in f0.group(2) or "OPEN = 0" not in f1.group(4):
            r["fail"].append("OPEN")
        passes.append(g)
    if len(passes) != 2 or passes[0] != {**passes[1], "nodes": passes[0]["nodes"]}:
        r["fail"].append("passes A, B differ")
    r["passA"] = passes[0]
    fr = re.search(r"full run \(pass A\), rows with <= 16 classes: (\d+) rows -> (\d+) orbits, by size \{([^}]*)\}, sha256 of the sorted orbit list (\w+)", text)
    r["small_rows"], r["small_orbits"], r["small_orbit_sizes"], r["small_sha16"] = int(fr.group(1)), int(fr.group(2)), _sizes(fr.group(3)), fr.group(4)
    if sum(r["small_orbit_sizes"].values()) != r["small_orbits"] or r["small_rows"] != sum(v for s, v in r["passA"]["sizes"].items() if s <= 16):
        r["fail"].append("<= 16 arithmetic")
    if "the three sets are equal: YES" not in text:
        r["fail"].append("three <= 16 sets")
    u = re.search(r"U = (\d+) x C\((\d+),2\) = (\d+)", text)
    N, a, U = map(int, u.groups())
    if not (N == r["small_orbit_sizes"].get(15) and a == n + 1 and U == N * a * (a - 1) // 2):
        r["fail"].append("U arithmetic")
    r["families"] = {15: {"orbits": N, "U": U}}
    tot = re.search(r"TOTAL rows tested by each of the two implementations: f=0 (\d+) \+ f=1 (\d+) \+ f=2 (\d+) = (\d+) ; OPEN = 0", text)
    t0, t1, t2, tt = map(int, tot.groups())
    if not (t0 == r["passA"]["f0_rows"] and t1 == r["passA"]["f1_rows"] and t2 == U and tt == t0 + t1 + t2):
        r["fail"].append("TOTAL arithmetic")
    r["total_rows"] = tt
    v = re.search(r"VERDICT K=17 q=(\d+) : (.*)", text)
    r["verdict"] = v.group(2)
    if not v.group(2).startswith("CERTIFIED"):
        r["fail"].append("verdict")
    return r


def parse_clean_tgz(path, q):
    r = {"route": "clean", "fail": []}
    with tarfile.open(path, "r:gz") as t:
        names = set(t.getnames())
        rd = lambda n: t.extractfile(n).read().decode(errors="replace") if n in names else ""
        summ = rd("%d/summary_%d.txt" % (q, q))
        gate = rd("%d/gate/summary.txt" % q)
        r["covers_ok"] = rd("%d/covers.txt.ok" % q)
    l1 = summ.splitlines()[0] if summ else ""
    m = re.match(r"K17GATE K=17 q=(\d+) VERDICT=(.*?) \| (?:engine=(\S+) )?shards=(\d+) split=(\d+) rows=(\d+) nodes=(\d+) least_cover_size=(\d+) sizes=\[([^\]]*)\]", l1)
    if not m:
        r["fail"].append("summary line")
        return r
    r["q"], r["verdict"], r["engine"] = int(m.group(1)), m.group(2), m.group(3) or "sbdd2"
    r["shards"], r["split"], r["rows"], r["nodes"], r["least"] = map(int, m.group(4, 5, 6, 7, 8))
    r["sizes"] = _sizes(m.group(9))
    n = (q - 1) // 2
    if r["q"] != q or sum(r["sizes"].values()) != r["rows"] or min(r["sizes"]) != r["least"] or r["least"] < 16:
        r["fail"].append("summary arithmetic")
    if not r["verdict"].startswith("CERTIFIED CLEAN"):
        r["fail"].append("verdict")
    g = re.search(r"input covers by size: ([0-9: ]+) \| K-row orbits=(\d+)\s+\(K-1\)-row orbits=(\d+)", gate)
    r["orbits17"], r["orbits16"] = int(g.group(2)), int(g.group(3))
    if _sizes(g.group(1)) != r["sizes"]:
        r["fail"].append("gate read other sizes")
    lk = re.search(r"LIFT-K\s+rows (\d+) \(produced (\d+)\) level-2 survivors (\d+) persistent (\d+)", gate)
    le = re.search(r"LIFT-EXT rows (\d+) \(expected n\*rowsKm1 = (\d+)\) level-2 survivors (\d+) persistent (\d+)", gate)
    r["liftK"] = list(map(int, lk.groups()))
    r["liftExt"] = list(map(int, le.groups()))
    if not (r["liftK"][0] == r["liftK"][1] == r["orbits17"] and r["liftExt"][0] == r["liftExt"][1] == n * r["orbits16"]):
        r["fail"].append("lift row counts")
    c = re.search(r"CLASSIFY exit=0 persistent=(\d+) .*: tight=(\d+) \| cover=(\d+) tight=(\d+) other=(\d+)", gate)
    r["persistent"], r["persist_tight"], r["persist_cover"], r["persist_other"] = int(c.group(1)), int(c.group(4)), int(c.group(3)), int(c.group(5))
    if r["persistent"] != r["liftK"][3] + r["liftExt"][3] or r["persist_other"] != 0:
        r["fail"].append("persistent bookkeeping")
    tk = re.search(r"TIGHTK: .*OPEN=(\d+) rows_with_open=(\d+) RESULT PASS", gate)
    if not tk or tk.group(1) != "0":
        r["fail"].append("tightk")
    if "VERDICT K=17 q=%d : CLEAN" % q not in gate:
        r["fail"].append("gate verdict")
    return r


def main():
    ev, tsv, out = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = [l.rstrip("\n").split("\t") for l in open(tsv)][1:]
    res = []
    for q, route, status, h in rows:
        q = int(q)
        if route.startswith("census"):
            f = os.path.join(ev, "census", str(q), "CERT_%d.txt" % q)
            if not os.path.exists(f):
                f = os.path.join(ev, "cert17", "CERT_%d.txt" % q)
        elif route == "clean":
            f = os.path.join(ev, "clean", "k17_%d.tgz" % q)
        else:
            f = [os.path.join(ev, "small", x) for x in sorted(os.listdir(os.path.join(ev, "small"))) if x.startswith("small_%d_" % q) and x.endswith(".out.ok")][0]
        rec = {"q": q, "route": route, "status": status, "file": os.path.relpath(f, ev), "sha_match": sha(f) == h}
        if route.startswith("census"):
            text = open(f, errors="replace").read()
            rec.update(parse_cert17(text) if "cert17" in f else parse_census(text))
        elif route == "clean":
            rec.update(parse_clean_tgz(f, q))
        else:
            txt = open(f).read()
            kv = dict(l.split(" ", 1) for l in txt.splitlines() if " " in l)
            rec.update({"tree_status": kv.get("status"), "open": kv.get("open"), "qt": kv.get("qt"), "chain": kv.get("chain"), "fail": [] if (kv.get("status") == "COMPLETE" and kv.get("open") == "0") else ["manifest"]})
        rec["route"] = route
        res.append(rec)
        sz = rec.get("passA", {}).get("sizes") or rec.get("sizes") or {}
        print("%d\t%s\tsha=%s\tfail=%d\trows=%s\tsizes=%s" % (q, route, "ok" if rec["sha_match"] else "DIFF", len(rec["fail"]),
              rec.get("passA", {}).get("rows", rec.get("rows", "-")), ",".join("%s:%s" % kv for kv in sorted(sz.items()))))
    json.dump(res, open(out, "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
