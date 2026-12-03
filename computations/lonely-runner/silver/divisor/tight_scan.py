"""Exact scan of H(17, Q) for 1 <= Q <= Qmax, d in {2, 9}, by per-Q SAT.

For each Q, every m mod d that is witness-free at level d over Q (exact grid
clauses, tight_interval.grid_clauses) is enumerated; H(17, Q) holds iff all of
them are diagonal.  Output: one line per (Q, d) with the counts."""
import sys, time
from tight_interval import witness_free_set_sat, diagonal

def main(argv):
    lo, hi = int(argv[0]), int(argv[1])
    out = open(argv[2], "w")
    for Q in range(lo, hi + 1):
        for d in (2, 9):
            t = time.time()
            s = witness_free_set_sat(17, Q, d)
            diag = diagonal(17, d)
            nd = [m for m in s if m not in diag]
            out.write(f"{Q}\t{d}\t{len(s)}\t{len(nd)}\t{nd[0] if nd else '-'}\t{time.time()-t:.2f}\n")
            out.flush()

if __name__ == "__main__":
    main(sys.argv[1:])
