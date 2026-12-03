"""Do the bases of the structured tail close early?  (asymptotic17.md, section 4.)

For every prime PMIN <= p <= PMAX and every one-entry modification
v(r, x) = ([k] minus {r}) + {x}, k < x <= XMAX, that is a level-one base at p
(Proposition A; pairs in the orbit of (1..k) are left out), decide with
hardpart whether v mod p has retained lifts at 2, at 3, and (if both) at 5.
A base without a retained q-lift closes at level q (Lemma J).

Usage: python3 tailclose.py WORKDIR K XMAX PMIN PMAX  -> JSON on stdout
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ladder  # noqa: E402
import nearbase  # noqa: E402


def pairs(k, xmax, pmin, pmax):
    """{p: [v, ...]} for the primes pmin <= p <= pmax."""
    primes = [p for p in range(max(pmin, k + 2), pmax + 1) if nearbase.is_prime(p)]
    out = {}
    for r in range(1, k + 1):
        for x in range(k + 1, xmax + 1):
            v = [i for i in range(1, k + 1) if i != r] + [x]
            iv = nearbase.lonely_intervals(v)
            if not iv:
                continue
            longest = max(b - a for a, b in iv)
            if longest == 0:
                continue
            for p in primes:
                if x % p and p * longest < 1 and nearbase.misses_grid(iv, p) and not nearbase.in_tight_orbit(v, p):
                    out.setdefault(p, []).append(v)
    return out


def main(argv):
    work, k, xmax, pmin, pmax = argv[1], int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5])
    b = ladder.build(work)
    byp = pairs(k, xmax, pmin, pmax)
    tot = {"pairs": 0, "in_F2": 0, "in_F3": 0, "in_F2F3": 0, "in_F2F3F5": 0}
    hard = []
    for p in sorted(byp):
        inp = "".join(" ".join(map(str, v)) + "\n" for v in byp[p])
        r = subprocess.run([b + "/hardpart", str(k), str(p), "2,3,5", "2"], input=inp.encode(),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode != 0:
            raise SystemExit("hardpart failed at p=%d: %s" % (p, r.stderr.decode()))
        w = r.stderr.decode().split()
        m = {x.split(":")[0]: int(x.split(":")[1]) for x in w if x.startswith("mask")}
        assert int(w[w.index("bases") + 1]) == len(byp[p])
        tot["pairs"] += len(byp[p])
        tot["in_F2"] += m["mask1"] + m["mask3"]
        tot["in_F3"] += m["mask2"] + m["mask3"]
        tot["in_F2F3"] += m["mask3"]
        for line in r.stdout.decode().splitlines():
            tot["in_F2F3F5"] += 1
            hard.append([p, list(map(int, line.split()))])
    print(json.dumps({"k": k, "xmax": xmax, "pmin": pmin, "pmax": pmax, "primes": len(byp), **tot,
                      "hard": hard[:50]}))


if __name__ == "__main__":
    main(sys.argv)
