"""Scan with Lemma F (general-n-window.md): for each n, starting above the
Lemma C bound M*(n), find the largest M_F(n) such that every M in
(M*(n), M_F(n)] has a Lemma F certificate, using denominators q <= Q(n).

Usage: python3 fracscan.py n_lo n_hi qmul [certdir] [max_nodes]
    Q(n) = 2n+2 if qmul == 2, else qmul*n.
Output per n: n M*(n) M_F(n) 2n-M_F(n) [first failing M and its LP value].
Certificates (if certdir given) are written as F_<n>_<M>.txt.
"""
import os
import sys

import fraccert as fc

HERE = os.path.dirname(os.path.abspath(__file__))


def mstar_table():
    d = {}
    for line in open(os.path.join(HERE, "..", "results", "matchcrit_scan_1_12000.txt")):
        n, m, _ = (int(x) for x in line.split())
        d[n] = m
    return d


def scan_n(n, mstar, qmul, certdir=None, mmax=None, max_nodes=0):
    """Consecutive M above mstar.  With max_nodes > 0, a failing flat LP is
    retried by branch and bound (Lemma F') with at most max_nodes nodes."""
    Q = 2 * n + 2 if qmul == 2 else qmul * n
    top = 2 * n if mmax is None else mmax
    M = mstar
    while M < top:
        val, b, entries = fc.certificate(n, M + 1, Q)
        if b is not None and b > n - 1:
            if certdir:
                fc.write_cert(os.path.join(certdir, "F_%d_%d.txt" % (n, M + 1)), n, M + 1, entries)
        else:
            ok = False
            if max_nodes:
                ok, tree = fc.bnb(n, M + 1, Q, max_nodes=max_nodes)
                if ok and certdir:
                    fc.write_tree(os.path.join(certdir, "T_%d_%d.txt" % (n, M + 1)), n, M + 1, tree)
            if not ok:
                return M, (M + 1, val)
        M += 1
    return M, None


def main(argv):
    lo, hi, qmul = int(argv[1]), int(argv[2]), int(argv[3])
    certdir = argv[4] if len(argv) > 4 and argv[4] != "-" else None
    max_nodes = int(argv[5]) if len(argv) > 5 else 0
    if certdir:
        os.makedirs(certdir, exist_ok=True)
    ms = mstar_table()
    for n in range(lo, hi + 1):
        MF, fail = scan_n(n, ms[n], qmul, certdir, max_nodes=max_nodes)
        extra = "" if fail is None else " fail M=%d LP=%s" % (fail[0], fail[1])
        print("%d %d %d %d%s" % (n, ms[n], MF, 2 * n - MF, extra), flush=True)


if __name__ == "__main__":
    main(sys.argv)
