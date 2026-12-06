"""Cross-check of one tree step against the direct CSP of forced17 (csp.c).

usage: check_tail.py q N CSP_OUTPUT FERTILE_LIST CHILD_LIST OPEN_LIST

  CSP_OUTPUT    output of `csp q 1 N 2N` on the open nodes at N
                ("FEAS <node>" lines, each followed by "  witness: ...")
  FERTILE_LIST  output of `MCLIFT_NOPI=1 MCLIFT_FERTILE=1 mclift q j j+1 -1`
                on the same nodes: the nodes with at least one child when
                every parent generates
  CHILD_LIST    all nodes of the tree at 2N (open and closed)
  OPEN_LIST     the open nodes of the tree at N (the input of the two programs)

Checks, in plain Python:
  1. the CSP-feasible nodes are exactly the fertile nodes;
  2. every CSP witness (17 classes mod 2N) is witness-free on (1/2N)Z, has no
     class divisible by q, and reduces mod N onto a superset of its node;
  3. every minimal cover C inside a witness is, up to units, in CHILD_LIST,
     or its parent orbit Pi(C) (computed here by brute force) is not in
     OPEN_LIST.  The second case is legitimate: the tree only contains covers
     whose parent is an open node of the tree (Theorem 1 needs no more).
"""
import sys
from math import gcd

from audit import is_cover, kills


def canon(A, N):
    best = None
    for u in range(1, N):
        if gcd(u, N) == 1:
            t = tuple(sorted(min(u * a % N, N - u * a % N) for a in A))
            if best is None or t < best:
                best = t
    return best


def minimal_subcovers(W, N):
    """All minimal covers contained in the set W (brute force by deletion)."""
    W = sorted(set(W))
    T = range(1, N // 2 + 1)
    km = [frozenset(t for t in T if kills(y, t, N)) for y in W]
    full = frozenset(T)
    out = set()

    def rec(i, keep):
        if i == len(W):
            cov = [km[k] for k in keep]
            for a in range(len(keep)):
                rest = frozenset().union(*(cov[b] for b in range(len(keep)) if b != a)) if len(keep) > 1 else frozenset()
                if rest == full:
                    return
            out.add(tuple(W[k] for k in keep))
            return
        rest = frozenset().union(*([km[k] for k in keep] + [km[k] for k in range(i + 1, len(W))]))
        if rest == full:
            rec(i + 1, keep)
        rec(i + 1, keep + [i])

    rec(0, [])
    return out


def main(argv):
    q, N = int(argv[0]), int(argv[1])
    M = 2 * N
    feas, wit = [], []
    for line in open(argv[2]):
        t = line.split()
        if not t:
            continue
        if t[0] == "FEAS":
            n = int(t[1])
            feas.append(tuple(sorted(int(t[2 + 2 * i]) for i in range(n))))
            assert all(int(t[3 + 2 * i]) == N for i in range(n))
        elif t[0] == "witness:":
            wit.append([int(x) for x in t[1:]])
    assert len(feas) == len(wit)
    fertile = set(tuple(sorted(int(x) for x in line.split()[1:])) for line in open(argv[3]) if line.strip())
    children = set(tuple(int(x) for x in line.split()[1:]) for line in open(argv[4]) if line.strip())
    assert set(feas) == fertile, "CSP-feasible nodes differ from fertile nodes"
    opened = set(tuple(int(x) for x in line.split()[1:]) for line in open(argv[5]) if line.strip())
    ncov = nclosedparent = 0
    for A, W in zip(feas, wit):
        assert len(W) == 17 and all(w % q for w in W)
        Wc = [min(w % M, M - w % M) for w in W]
        assert is_cover(Wc, M)
        red = set(min(w % N, N - w % N) for w in W)
        assert set(A) <= red
        for C in minimal_subcovers(Wc, M):
            ncov += 1
            if canon(C, M) in children:
                continue
            B = sorted(set(min(c % N, N - c % N) for c in C))
            parent = min((-len(P), canon(P, N)) for P in minimal_subcovers(B, N))[1]
            assert parent not in opened, ("missing child", C)
            nclosedparent += 1
    print(f"q={q} N={N}->{M}: {len(feas)} CSP-feasible nodes = fertile nodes; "
          f"{len(wit)} witnesses verified; {ncov} minimal covers inside them: "
          f"{ncov - nclosedparent} in the tree, {nclosedparent} with a parent that is not an open tree node")


if __name__ == "__main__":
    main(sys.argv[1:])
