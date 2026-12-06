"""Brute-force check of the parent rule Pi (plain Python, from the definition).

usage: check_parent.py q N NODES_2N CLOSED_N [OPEN_N]

For every node A' in NODES_2N (minimal covers at 2N, canonical forms):
compute B = A' mod N, all minimal subcovers of B, and Pi(A') = those of the
largest size with the smallest canonical form.  Report how many have their
parent orbit in CLOSED_N (the closed nodes at N), in OPEN_N, or in neither.
Used for: the children that appear without the parent rule but not in the
tree must all have a closed parent.
"""
import sys

from check_tail import canon, minimal_subcovers


def load(path):
    return set(tuple(int(x) for x in line.split()[1:]) for line in open(path) if line.strip())


def main(argv):
    q, N = int(argv[0]), int(argv[1])
    closed = load(argv[3])
    opened = load(argv[4]) if len(argv) > 4 else None
    c = {"closed": 0, "open": 0, "neither": 0}
    for line in open(argv[2]):
        A = [int(x) for x in line.split()[1:]]
        if not A:
            continue
        B = sorted(set(min(a % N, N - a % N) for a in A))
        subs = minimal_subcovers(B, N)
        best = min((-len(C), canon(C, N)) for C in subs)[1]
        if best in closed:
            c["closed"] += 1
        elif opened is not None and best in opened:
            c["open"] += 1
        else:
            c["neither"] += 1
    print(f"q={q} N={N}: parent orbit closed: {c['closed']}, open: {c['open']}, other: {c['neither']}")


if __name__ == "__main__":
    main(sys.argv[1:])
