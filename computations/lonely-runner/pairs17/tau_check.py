"""tau_check.py FILE -- check a run_tau.sh result file.

Prints PROVED if every shard 0..nsh-1 is present exactly once, all lines have
the same parameters, and every shard has 0 leaves: then no joint cover with at
most `budget` classes exists, i.e. tau_joint(N) > budget.  Otherwise prints
what is missing, or the number of leaves found.
"""
import json
import sys


def check(path):
    rows = [json.loads(l) for l in open(path) if l.strip()]
    if not rows:
        return "EMPTY", {}
    keys = ("k", "N", "mode", "nsh", "depth", "budget", "single", "sb", "dual")
    par = {a: rows[0][a] for a in keys}
    if any({a: r[a] for a in keys} != par for r in rows) or par["mode"] != "tau":
        return "INCONSISTENT", par
    shards = sorted(r["shard"] for r in rows)
    if shards != list(range(par["nsh"])):
        missing = sorted(set(range(par["nsh"])) - set(shards))
        return "INCOMPLETE missing=%s duplicates=%d" % (missing, len(shards) - len(set(shards))), par
    tot = dict(nodes=sum(r["nodes"] for r in rows), leaves=sum(r["leaves"] for r in rows),
               seconds=sum(r.get("seconds", 0) for r in rows))
    par.update(tot)
    return ("PROVED tau_joint(%d) > %d" % (par["N"], par["budget"])) if tot["leaves"] == 0 else "COVERS FOUND", par


if __name__ == "__main__":
    st, par = check(sys.argv[1])
    print(st, json.dumps(par))
