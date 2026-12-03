"""Parse Silver's K = 17 gate certificate pages (read as DATA, never executed).

Census packages (routes census-a / census-b): CERT_<q>.txt, the one-page output of his check17r*.py.
Clean packages: summary_<q>.txt (first line 'K17GATE K=17 q=... VERDICT=...'), from assemble17.sh.

Everything here is plain text parsing plus arithmetic identities on the numbers the pages state.
Nothing from the certificate tarball is run.

usage:
  python3 -I parse_silver.py census CERT_q.txt          -> JSON summary of one census page
  python3 -I parse_silver.py clean summary_q.txt        -> JSON summary of one clean summary
"""
import json
import re
import sys
from math import comb


def _sizes(s):
    return {int(a): int(b) for a, b in re.findall(r"(\d+):\s*(\d+)", s)}


def _levels(s):
    return {int(a): (int(b), int(c), int(d))
            for a, b, c, d in re.findall(r"L(\d+)\[(?:wf=\d+ )?improper=(\d+) closed=(\d+) tight=(\d+)\]", s)}


def parse_census(text):
    """Return the numbers of a census certificate page and the list of internal-consistency failures."""
    r = {"route": "census", "fail": []}
    m = re.search(r"prime q = (\d+)\s+\(n = (\d+) classes, m = (\d+)\)", text)
    r["q"], r["n"], r["m"] = map(int, m.groups())
    q, n = r["q"], r["n"]
    if n != (q - 1) // 2:
        r["fail"].append("n != (q-1)/2")
    m = re.search(r"plan: (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)", text)
    r["plan"] = list(m.groups())
    passes = {}
    for name in ("A", "B"):
        blk = re.search(r"   pass %s: .*?(?=\n   pass |\n   A against B)" % name, text, re.S).group(0)
        g = {}
        g["bad_shards"] = int(re.search(r"shards failing a check: (\d+)", blk).group(1))
        t = re.search(r"tasks (\d+)/(\d+); nodes (\d+)", blk)
        g["tasks_run"], g["tasks_total"], g["nodes"] = map(int, t.groups())
        e = re.search(r"rows emitted = received: (\d+)\s+bytes (\d+)\s+checksum (\w+)\s+by size: ([0-9: ]+)", blk)
        g["rows"], g["bytes"], g["checksum"], g["sizes"] = int(e.group(1)), int(e.group(2)), e.group(3), _sizes(e.group(4))
        f0 = re.search(r"f = 0: (\d+) rows\s+(.*)", blk)
        f1 = re.search(r"f = 1: (\d+) rows \(= (\d+) x (\d+)\)\s+(.*)", blk)
        g["f0_rows"], g["f0_levels"] = int(f0.group(1)), _levels(f0.group(2))
        g["f1_rows"], g["f1_mult"], g["f1_s16"], g["f1_levels"] = int(f1.group(1)), int(f1.group(2)), int(f1.group(3)), _levels(f1.group(4))
        g["open0"] = "OPEN = 0" in f0.group(2) and "OPEN = 0" in f1.group(4)
        passes[name] = g
        # identities stated by the page
        if sum(g["sizes"].values()) != g["rows"]:
            r["fail"].append("pass %s: sizes do not add up to rows" % name)
        if g["f0_rows"] != g["sizes"].get(17, 0):
            r["fail"].append("pass %s: f=0 rows != 17-class rows" % name)
        if g["f1_rows"] != n * g["sizes"].get(16, 0) or g["f1_mult"] != n or g["f1_s16"] != g["sizes"].get(16, 0):
            r["fail"].append("pass %s: f=1 rows != n x 16-class rows" % name)
        if g["tasks_run"] != g["tasks_total"] or g["bad_shards"] != 0 or not g["open0"]:
            r["fail"].append("pass %s: incomplete, failing shards or OPEN" % name)
        for lv in (g["f0_levels"], g["f1_levels"]):
            for L, (imp, clo, tig) in lv.items():
                if clo + tig > imp:
                    r["fail"].append("pass %s: closed + tight > improper at L%d" % (name, L))
    r["passA"], r["passB"] = passes["A"], passes["B"]
    keyAB = lambda g: (g["rows"], g["bytes"], g["checksum"], g["sizes"], g["f0_rows"], g["f1_rows"], g["f0_levels"], g["f1_levels"], g["nodes"])
    if keyAB(passes["A"]) != keyAB(passes["B"]):
        r["fail"].append("passes A and B differ")
    if "A against B identical in all" not in text or "YES" not in re.search(r"A against B identical.*", text).group(0):
        r["fail"].append("page does not state A = B")
    # section 3: orbits on <= 16 classes
    fr = re.search(r"full run, kept rows of pass A: (\d+) rows -> (\d+) orbits \{([^}]*)\} sha256 (\w+)", text)
    r["small_rows"], r["small_orbits"], r["small_orbit_sizes"], r["small_sha16"] = int(fr.group(1)), int(fr.group(2)), _sizes(fr.group(3)), fr.group(4)
    if sum(r["small_orbit_sizes"].values()) != r["small_orbits"]:
        r["fail"].append("orbit sizes do not add up")
    if r["small_rows"] != sum(v for s, v in passes["A"]["sizes"].items() if s <= 16):
        r["fail"].append("kept rows != rows of size <= 16")
    c16 = re.search(r"capped sbdd2c 16 q den=18: (\d+) rows \(nodes (\d+)\) -> (\d+) orbits sha256 (\w+)", text)
    ind = re.search(r"independent search \((.*)\): (\d+) orbits sha256 (\w+)", text)
    r["cap16_orbits"], r["cap16_sha16"] = int(c16.group(3)), c16.group(4)
    r["ind_name"], r["ind_orbits"], r["ind_sha16"] = ind.group(1), int(ind.group(2)), ind.group(3)
    if not (r["cap16_orbits"] == r["ind_orbits"] == r["small_orbits"] and r["cap16_sha16"] == r["ind_sha16"] == r["small_sha16"]):
        r["fail"].append("the three <= 16 orbit sets differ on the page")
    r["tau"] = int(re.search(r"least cover size tau_17\(%d\) = (\d+)" % q, text).group(1))
    if r["tau"] != min(r["small_orbit_sizes"]):
        r["fail"].append("tau != least orbit size")
    # section 4: families
    fams = {}
    for m_ in re.finditer(r"s = (\d+) \(f = (\d+)\): (\d+) orbits, U = (\d+) x C\((\d+),(\d+)\) = (\d+) rows, (\d+) shards per tester; (.*?); OPEN = 0; testers agree: (\w+)", text):
        s, f, N, N2, a, b, U, ks, lv, agree = m_.groups()
        s, f, N, N2, a, b, U = map(int, (s, f, N, N2, a, b, U))
        fams[s] = dict(f=f, orbits=N, U=U, shards=int(ks), levels=_levels(lv), agree=agree)
        if not (f == 17 - s and N == N2 and a == n + f - 1 and b == f and U == N * comb(a, b) and agree == "YES"):
            r["fail"].append("family s=%d: U arithmetic or agreement" % s)
        if N != r["small_orbit_sizes"].get(s):
            r["fail"].append("family s=%d: orbits != section-3 orbits of size s" % s)
    r["families"] = fams
    if sorted(fams) != sorted(s for s in r["small_orbit_sizes"] if s <= 15):
        r["fail"].append("families != cover sizes <= 15")
    tot = re.search(r"TOTAL rows tested by each of the two implementations: f=0 (\d+) \+ f=1 (\d+) \+ f>=2 (\d+) = (\d+) ; OPEN = 0", text)
    t0, t1, t2, tt = map(int, tot.groups())
    r["total_rows"] = tt
    if not (t0 == passes["A"]["f0_rows"] and t1 == passes["A"]["f1_rows"] and t2 == sum(v["U"] for v in fams.values()) and tt == t0 + t1 + t2):
        r["fail"].append("TOTAL line arithmetic")
    v = re.search(r"VERDICT K=17 q=(\d+) : (.*)", text)
    r["verdict"] = v.group(2)
    if int(v.group(1)) != q or not v.group(2).startswith("CERTIFIED"):
        r["fail"].append("verdict")
    return r


def parse_clean(text):
    r = {"route": "clean", "fail": []}
    l1 = text.splitlines()[0]
    m = re.match(r"K17GATE K=17 q=(\d+) VERDICT=(.*?) \| engine=(\S+) shards=(\d+) split=(\d+) rows=(\d+) nodes=(\d+) least_cover_size=(\d+) sizes=\[([^\]]*)\]", l1)
    if not m:
        r["fail"].append("unreadable first line")
        return r
    r["q"], r["verdict"], r["engine"] = int(m.group(1)), m.group(2), m.group(3)
    r["shards"], r["split"], r["rows"], r["nodes"], r["least"] = map(int, m.group(4, 5, 6, 7, 8))
    r["sizes"] = _sizes(m.group(9))
    if sum(r["sizes"].values()) != r["rows"]:
        r["fail"].append("sizes do not add up to rows")
    if min(r["sizes"]) != r["least"] or r["least"] < 16:
        r["fail"].append("least cover size")
    if not r["verdict"].startswith("CERTIFIED"):
        r["fail"].append("verdict")
    return r


if __name__ == "__main__":
    kind, path = sys.argv[1], sys.argv[2]
    text = open(path, errors="replace").read()
    out = parse_census(text) if kind == "census" else parse_clean(text)
    print(json.dumps(out, sort_keys=True))
