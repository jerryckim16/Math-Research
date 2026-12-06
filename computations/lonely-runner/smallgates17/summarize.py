"""Sum the per-level statistics of a run of run_gate.sh.

usage: summarize.py dir jsplit NP
Levels up to jsplit are read from dir/L<jsplit>.log (the parts re-read only
the open nodes of level jsplit); deeper levels are summed over the part logs.
The search-node count of level jsplit + 1 comes from the parts.
"""
import re
import sys


def parse(path):
    out = {}
    wall = 0
    for line in open(path):
        m = re.match(r"level (\d+) N=(\d+) nodes (\d+) closed (\d+) tight (\d+) open (\d+) raw (\d+) dfs (\d+)", line)
        if m:
            j = int(m.group(1))
            out[j] = [int(x) for x in m.groups()[1:]]
        m = re.match(r"wall (\d+)", line)
        if m:
            wall = int(m.group(1))
    return out, wall


def main():
    d, js, NP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    tot = {}
    low, _ = parse(f"{d}/L{js}.log")
    for j, r in low.items():
        if j <= js:
            tot[j] = r
    cpu = 0
    for i in range(NP):
        lv, wall = parse(f"{d}/part{i}.log")
        cpu += wall
        for j, r in lv.items():
            if j <= js:
                continue
            if j not in tot:
                tot[j] = [r[0], 0, 0, 0, 0, 0, 0]
            for k in range(1, 7):
                tot[j][k] += r[k]
    print("level N nodes closed tight open dfs")
    for j in sorted(tot):
        N, nodes, closed, tight, opn, raw, dfs = tot[j]
        print(j, N, nodes, closed, tight, opn, dfs)
    print("parts wall seconds (sum):", cpu)
    last = max(tot)
    print("EMPTY at the last level" if tot[last][1] == 0 else "NOT EMPTY at the last level")


if __name__ == "__main__":
    main()
