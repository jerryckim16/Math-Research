"""Merge and check the per-subtree logs of a split digits run.

Usage: python3 merge_done.py TAG NSUB [NLEVELS]
Reads results/TAG.part*.done (lines "idx csp L_{b+1} .. L_A c cover"), checks
that every subtree index 0..NSUB-1 occurs exactly once, prints the column
sums, and writes the sorted lines to results/TAG.done.txt.gz.
"""
import glob
import gzip
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def merge(tag, nsub):
    rows = {}
    for f in sorted(glob.glob(os.path.join(HERE, "results", tag + ".part*.done"))):
        for line in open(f):
            if not line.endswith("\n"):
                continue            # a line cut off by a kill; the subtree is redone
            t = line.split()
            idx = int(t[0])
            if idx in rows and rows[idx] != t:
                raise SystemExit(f"subtree {idx} logged twice with different counts")
            rows[idx] = t
    missing = [i for i in range(nsub) if i not in rows]
    extra = [i for i in rows if not 0 <= i < nsub]
    if missing or extra:
        raise SystemExit(f"{tag}: {len(missing)} subtrees missing (first {missing[:5]}), {len(extra)} out of range")
    ncol = len(rows[0])
    sums = [0] * ncol
    for t in rows.values():
        for j in range(1, ncol):
            if t[j] != "c":
                sums[j] += int(t[j])
    text = "".join(" ".join(rows[i]) + "\n" for i in range(nsub))
    return sums, text


if __name__ == "__main__":
    tag, nsub = sys.argv[1], int(sys.argv[2])
    sums, text = merge(tag, nsub)
    out = os.path.join(HERE, "results", tag + ".done.txt.gz")
    with gzip.GzipFile(out, "wb", mtime=0) as g:
        g.write(text.encode())
    print(f"{tag}: {nsub} subtrees, csp nodes {sums[1]}, level counts {sums[2:-2]}, cover-only {sums[-1]}")
    print("sha256 of the merged log:", hashlib.sha256(text.encode()).hexdigest())
