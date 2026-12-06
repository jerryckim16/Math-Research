"""Merge and check the per-subtree logs of the second pass (pass2.c).

Usage: python3 merge_pass2.py A|B|C
Reads results/pass2_<case>.part*.done (lines "subtree level81-nodes kept
feasible search-nodes"), checks that every level-27 subtree occurs exactly
once, that the level-81 total equals the count of count81.c (an independent
enumeration), that case C keeps at least 1/27 of its nodes (27 units act) and
that no node is feasible.  Writes results/pass2_<case>.done.txt.gz.
"""
import gzip
import hashlib
import os
import sys

from merge_done import merge

HERE = os.path.dirname(os.path.abspath(__file__))
# case: (level-27 subtrees, cover-only level-81 nodes from count81.c)
EXPECT = {"A": (6435, 109218510), "B": (9009, 259506531), "C": (735471, 515266974)}


def check(case):
    nsub, n81 = EXPECT[case]
    sums, text = merge("pass2_" + case, nsub)
    if sums[1] != n81:
        raise SystemExit(f"case {case}: level-81 nodes {sums[1]}, expected {n81}")
    if case != "C" and sums[2] != sums[1]:
        raise SystemExit(f"case {case}: kept {sums[2]} differs from enumerated {sums[1]}")
    if case == "C" and 27 * sums[2] < sums[1]:
        raise SystemExit(f"case C: kept {sums[2]} is less than 1/27 of {sums[1]}")
    if sums[3] != 0:
        raise SystemExit(f"case {case}: {sums[3]} feasible nodes")
    return sums, text


if __name__ == "__main__":
    case = sys.argv[1]
    sums, text = check(case)
    out = os.path.join(HERE, "results", "pass2_" + case + ".done.txt.gz")
    with gzip.GzipFile(out, "wb", mtime=0) as g:
        g.write(text.encode())
    print(f"pass2 case {case}: {EXPECT[case][0]} subtrees, level-81 nodes {sums[1]}, kept {sums[2]}, "
          f"feasible {sums[3]}, search nodes {sums[4]}")
    print("sha256 of the merged log:", hashlib.sha256(text.encode()).hexdigest())
