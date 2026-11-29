"""Theorem A with Lemma F / F' certificates (general-n-window.md, §3).

For alpha = a/b, the n where Theorem P (primepair.py) does not cover
v_n <= floor(alpha n) are listed (n <= L); those covered by the earlier
computed data (dense windows, Lemma C) are dropped; for every remaining n
and every M above the covered range up to floor(alpha n), a Lemma F
certificate (flat LP) or a Lemma F' tree (branch and bound) is searched
with denominators q <= 2n+2 first, then q <= qmul * n.  Certificates go
to certdir.

Usage: python3 windowA.py a b [certdir] [qmul] [max_nodes] [L]
Prints one line per (n, M) attempted and a final RESULT line.
"""
import os
import sys

import fraccert as fc
import primepair as pp

HERE = os.path.dirname(os.path.abspath(__file__))


def needed(a, b, L=20000, strict=False):
    """[(n, lo, hi)]: every M in (lo, hi] still needs a certificate."""
    small = pp.small_n_bounds()
    out = []
    for n, need, bp in pp.scan_alpha(a, b, L, strict=strict):
        lo = max(bp, small[n][0]) if n in small else bp
        if lo < need:
            out.append((n, lo, need))
    return out


def main(argv):
    a, b = int(argv[1]), int(argv[2])
    certdir = argv[3] if len(argv) > 3 else os.path.join(HERE, "certs")
    qmul = int(argv[4]) if len(argv) > 4 else 4
    max_nodes = int(argv[5]) if len(argv) > 5 else 64
    L = int(argv[6]) if len(argv) > 6 else 20000
    os.makedirs(certdir, exist_ok=True)
    todo = needed(a, b, L)
    open_cases = []
    for n, lo, hi in todo:
        Q = qmul * n
        for M in range(lo + 1, hi + 1):
            fpath = os.path.join(certdir, "F_%d_%d.txt" % (n, M))
            tpath = os.path.join(certdir, "T_%d_%d.txt" % (n, M))
            if os.path.exists(fpath) or os.path.exists(tpath):
                print("n=%d M=%d cached" % (n, M), flush=True)
                continue
            done = False
            for Qt in (2 * n + 2, Q):          # cheap family first
                val, beta, entries = fc.certificate(n, M, Qt)
                if beta is not None and beta > n - 1:
                    fc.write_cert(fpath, n, M, entries)
                    print("n=%d M=%d flat Q=%d LP=%.4f beta=%s" % (n, M, Qt, val, beta), flush=True)
                    done = True
                    break
            if done:
                continue
            ok, tree = fc.bnb(n, M, Q, max_nodes=max_nodes)
            if ok:
                fc.write_tree(tpath, n, M, tree)
                print("n=%d M=%d tree nodes=%d (LP=%.4f)" % (n, M, len(tree), val), flush=True)
            else:
                print("n=%d M=%d OPEN (LP=%s, nodes tried %d)" % (n, M, val, len(tree)), flush=True)
                open_cases.append((n, M))
    print("RESULT alpha=%d/%d qmul=%d needed=%d open=%s" % (a, b, qmul, sum(h - l for _, l, h in todo), open_cases))


if __name__ == "__main__":
    main(sys.argv)
