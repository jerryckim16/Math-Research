"""Scaling ladder: full level one at (k, p), the hard part, and the gate verdict.

For each (k, p):
  covergen (orderly) | expand | hardpart k p 2,3,5 2      (exact, every base)
then the bases with retained lifts at 2, 3 and 5 ("hard") are reduced to unit
orbits, their heights are computed, and the extended cascade (gate251/xcascq)
is run on them along a chain through a multiple of k+1.

A base outside F_q closes at level q (Lemma J, enumfree17.md), so p is a gate
(Remark L, midprimes17.md) iff every hard orbit closes in the cascade.  The
verdict "gate: false" only says that some hard base did not close within the
chain and the caps used here.

Env: QLIST (2,3,5), CAP (retained-set cap), CASC_TIMEOUT (s), NO_CASCADE=1, JOBS (4).

Usage: python3 ladder.py WORKDIR OUT.jsonl K P [K P ...]     (4 jobs in parallel)
       python3 ladder.py WORKDIR OUT.jsonl K LO-HI            (all primes in a range)
"""
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)

# lift chains for the cascade on the hard bases: through k+1 and 2(k+1)
CHAINS = {4: "5,2", 5: "2,3,2", 6: "7,2", 7: "2,2,2,2", 8: "3,3,2,2", 9: "2,5,2", 10: "11,2",
          11: "2,2,3,2", 12: "13,2", 13: "2,7,2", 14: "3,5,2", 15: "2,2,2,2,2", 16: "17,2",
          17: "3,3,2,2", 18: "19,2"}


def build(work):
    b = os.path.join(work, "bin")
    os.makedirs(b, exist_ok=True)
    jobs = [("cg", ["gcc", "-O2", "-march=native", "-o", b + "/cg", LR + "/covergen.c", "-lm"]),
            ("expand", ["gcc", "-O2", "-o", b + "/expand", LR + "/gate251/expand.c"]),
            ("xcascq", ["gcc", "-O2", "-o", b + "/xcascq", LR + "/gate251/xcascq.c"]),
            ("hardpart", ["gcc", "-O2", "-march=native", "-o", b + "/hardpart", HERE + "/hardpart.c"])]
    for name, cmd in jobs:
        if not os.path.exists(os.path.join(b, name)):
            subprocess.check_call(cmd)
    return b


def canon(base, p):
    """Least sorted folded tuple in the unit orbit of base."""
    best = None
    for u in range(1, (p - 1) // 2 + 1):
        t = tuple(sorted(min(u * x % p, p - u * x % p) for x in base))
        if best is None or t < best:
            best = t
    return best


def height(base, p):
    """Least max_i |u b_i| over units u (centred residues)."""
    return min(max(min(u * x % p, p - u * x % p) for x in base) for u in range(1, (p - 1) // 2 + 1))


def is_tight(c, k):
    return c == tuple(range(1, k + 1))


def run_one(args):
    work, k, p, qlist, cap = args
    b = os.path.join(work, "bin")
    d = os.path.join(work, "k%dp%d" % (k, p))
    os.makedirs(d, exist_ok=True)
    t0 = time.time()
    env = dict(os.environ, HP_DUMP=d + "/l1.txt", LRC_PRUNE="0", LRC_ORDERLY="1", LRC_IRR="2", LRC_ORDER="1", LRC_FINISH="1")
    cmd = ("set -o pipefail; %s/cg %d %d 2> %s/cg.err | %s/expand %d %d 2> %s/ex.err | "
           "%s/hardpart %d %d %s 2 2> %s/hp.err > %s/hard.txt"
           % (b, k, p, d, b, k, p, d, b, k, p, qlist, d, d))
    rc = subprocess.call(["bash", "-c", cmd], env=env)
    rec = {"k": k, "p": p, "qlist": qlist}
    if rc != 0:
        rec["error"] = "pipeline rc %d" % rc
        return rec
    cg = open(d + "/cg.err").read().split()
    rec["nodes"] = int(cg[cg.index("nodes") + 1])
    rec["minimal_covers"] = int(cg[cg.index("minimal_covers") + 1])
    ex = open(d + "/ex.err").read().split("\n")
    rec["covers_by_size"] = dict(x.split(":") for x in ex[1].split()[1:]) if len(ex) > 1 and ex[1] else {}
    rec["tau_upper"] = min(map(int, rec["covers_by_size"])) if rec["covers_by_size"] else None
    hp = open(d + "/hp.err").read().split()
    rec["bases_with_repeats"] = int(hp[hp.index("bases") + 1])
    m = {x.split(":")[0]: int(x.split(":")[1]) for x in hp if x.startswith("mask")}
    rec["in_F2"] = m["mask1"] + m["mask3"]
    rec["in_F3"] = m["mask2"] + m["mask3"]
    rec["in_F2F3"] = m["mask3"]
    rec["hard_with_repeats"] = int(hp[hp.index("hard") + 1])
    if rec["bases_with_repeats"] <= 300:
        l1 = sorted({canon(tuple(map(int, l.split())), p) for l in open(d + "/l1.txt") if l.strip()})
        rec["level_one_orbits"] = len(l1)
        rec["level_one_heights"] = sorted(height(o, p) for o in l1)
        if len(l1) <= 12:
            rec["level_one_list"] = [list(o) for o in l1]
    orbits = sorted({canon(tuple(map(int, l.split())), p) for l in open(d + "/hard.txt") if l.strip()})
    rec["hard_orbits"] = len(orbits)
    hs = sorted(height(o, p) for o in orbits)
    rec["hard_heights"] = hs if len(hs) <= 40 else {"min": hs[0], "median": hs[len(hs) // 2], "max": hs[-1]}
    rec["tight_in_hard"] = any(is_tight(o, k) for o in orbits)
    rec["hard_nontight"] = len(orbits) - int(rec["tight_in_hard"])
    if len(orbits) <= 12:
        rec["hard_list"] = [list(o) for o in orbits]
    # cascade on the hard orbits
    chain = CHAINS[k]
    with open(d + "/orb.txt", "w") as f:
        for o in orbits:
            f.write(" ".join(map(str, o)) + "\n")
    hist, nopen, ncap, timed_out = {}, 0, 0, False
    if orbits and os.environ.get("NO_CASCADE") != "1":
        env2 = dict(os.environ, XC_QUIET="1", XC_NODECAP=str(200000000))
        with open(d + "/orb.txt") as fin, open(d + "/open.txt", "w") as fout, open(d + "/xc.err", "w") as ferr:
            try:
                subprocess.call([b + "/xcascq", str(k), str(p), chain, str(cap)], stdin=fin, stdout=fout, stderr=ferr, env=env2,
                                timeout=float(os.environ.get("CASC_TIMEOUT", "3600")))
            except subprocess.TimeoutExpired:
                timed_out = True
        for line in open(d + "/xc.err"):
            if line.startswith("XCSUM"):
                w = line.split()
                nopen = int(w[w.index("open") + 1])
                ncap = int(w[w.index("capped") + 1])
                i = w.index("hist")
                hist = {x.split(":")[0]: int(x.split(":")[1]) for x in w[i + 1:]}
    rec["chain"] = chain
    rec["cascade_hist"] = hist
    rec["open"] = nopen
    rec["capped"] = ncap
    rec["gate"] = None if (timed_out or os.environ.get("NO_CASCADE") == "1") else (nopen == 0 and ncap == 0)   # None: cascade not finished
    rec["seconds"] = round(time.time() - t0, 2)
    for fn in ("hard.txt",):
        if os.path.getsize(d + "/" + fn) > 50_000_000:
            os.remove(d + "/" + fn)
    return rec


def primes(lo, hi):
    return [n for n in range(max(lo, 2), hi + 1) if all(n % d for d in range(2, int(n ** 0.5) + 1))]


def main(argv):
    work, out = argv[1], argv[2]
    build(work)
    jobs = []
    rest = argv[3:]
    qlist = os.environ.get("QLIST", "2,3,5")
    cap = int(os.environ.get("CAP", "200000"))
    for i in range(0, len(rest), 2):
        k = int(rest[i])
        if "-" in rest[i + 1]:
            lo, hi = map(int, rest[i + 1].split("-"))
            jobs += [(work, k, p, qlist, cap) for p in primes(lo, hi) if p > k + 1]
        else:
            jobs.append((work, k, int(rest[i + 1]), qlist, cap))
    with Pool(int(os.environ.get("JOBS", "4"))) as pool, open(out, "a") as f:
        for rec in pool.imap_unordered(run_one, jobs):
            f.write(json.dumps(rec) + "\n")
            f.flush()
            print(json.dumps({x: rec.get(x) for x in ("k", "p", "bases_with_repeats", "in_F2", "in_F3", "in_F2F3", "hard_orbits", "hard_nontight", "gate", "seconds", "error")}), flush=True)


if __name__ == "__main__":
    main(sys.argv)
