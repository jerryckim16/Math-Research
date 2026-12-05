"""Combine the per-shard fingerprints written by run_compare.sh.

For each engine: totals of lines and sizes, the sum (mod 2^128) and xor of the
covhash fingerprints, nodes, seconds, and the SHA-256 of the merged sorted
canonical list of the covers kept (those with at most CANON classes; `sort -m`
of the per-shard sorted files, duplicates NOT removed, so a repeated orbit
changes the hash).  Prints JSON; exit status 1 if a shard is missing or the
engines disagree.

Usage: python3 combine_fp.py DIR NSH [engine ...]
"""
import hashlib
import json
import os
import re
import subprocess
import sys


def combine(d, eng, nsh):
    tot = {"lines": 0, "sizes": {}, "sum": 0, "xor": 0, "nodes": 0, "seconds": 0, "covers_reported": 0, "missing": []}
    files = []
    for i in range(nsh):
        fp = os.path.join(d, f"{eng}.{i}.fp")
        if not os.path.exists(fp):
            tot["missing"].append(i)
            continue
        txt = open(fp).read()
        m = re.search(r"COVHASH p \d+ lines (\d+) sizes(.*?) sum ([0-9a-f]{32}) xor ([0-9a-f]{16})", txt)
        tot["lines"] += int(m.group(1))
        for tok in m.group(2).split():
            a, b = tok.split(":")
            tot["sizes"][a] = tot["sizes"].get(a, 0) + int(b)
        tot["sum"] = (tot["sum"] + int(m.group(3), 16)) % (1 << 128)
        tot["xor"] ^= int(m.group(4), 16)
        tot["seconds"] += int(re.search(r"seconds (\d+)", txt).group(1))
        err = open(os.path.join(d, f"{eng}.{i}.err")).read()
        tot["nodes"] += int(re.findall(r"nodes (\d+)", err)[-1])
        tot["covers_reported"] += int(re.findall(r"minimal_covers (\d+)", err)[-1])
        files.append(os.path.join(d, f"{eng}.{i}.canon"))
    tot["sum"] = "%032x" % tot["sum"]
    tot["xor"] = "%016x" % tot["xor"]
    if not tot["missing"] and files:
        hsh = hashlib.sha256()
        n = 0
        pr = subprocess.Popen(["sort", "-m"] + files, stdout=subprocess.PIPE, env=dict(os.environ, LC_ALL="C"))
        for chunk in iter(lambda: pr.stdout.read(1 << 20), b""):
            hsh.update(chunk)
            n += chunk.count(b"\n")
        pr.wait()
        tot["canon_kept_lines"] = n
        tot["canon_kept_sha256"] = hsh.hexdigest()
    return tot


def main():
    d, nsh = sys.argv[1], int(sys.argv[2])
    engs = sys.argv[3:] or ["old", "new"]
    res = {e: combine(d, e, nsh) for e in engs}
    keys = ["lines", "sizes", "sum", "xor", "canon_kept_lines", "canon_kept_sha256"]
    ok = all(not res[e]["missing"] and res[e]["lines"] == res[e]["covers_reported"] for e in engs)
    agree = all(res[e].get(k) == res[engs[0]].get(k) for e in engs for k in keys)
    res["all_shards_present_and_counts_consistent"] = ok
    res["engines_agree"] = agree if len(engs) > 1 else None
    print(json.dumps(res, indent=1, sort_keys=True))
    sys.exit(0 if ok and (agree or len(engs) == 1) else 1)


if __name__ == "__main__":
    main()
