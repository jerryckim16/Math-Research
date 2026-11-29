"""Collect the production runs into data/cells_n17.txt.

usage: python3 make_log.py OUT [window logs ...] -- [sectj census outputs ...]

Window logs hold lines printed by run_window.py ("SUMMARY ... | python: ...");
each becomes "WINDOW <line>".  A census output is the stdout of
rank5/sectj.c for one profile (TYPES, ADM, SUMMARY, ORBITSUM, MAXS lines); it
becomes one line
  CENSUS prof=.. amax=.. shard=.. records=a:g,a:g,...|none <SUMMARY fields>
listing the support and g of every admitted record.
"""
import sys


def census_line(path):
    recs, summ, orb = [], None, None
    for line in open(path):
        if line.startswith("ADM"):
            f = dict(kv.split("=") for kv in line.split()[1:])
            recs.append(f"{f['a']}:{f['g']}")
        elif line.startswith("SUMMARY"):
            summ = line.split(None, 1)[1].strip()
        elif line.startswith("ORBITSUM"):
            orb = line.split(None, 1)[1].strip()
    assert summ is not None and orb is not None, path       # run completed
    f = dict(kv.split("=") for kv in summ.split() if "=" in kv)
    amax = dict(kv.split("=") for kv in orb.split() if "=" in kv)["amax"]
    return (f"CENSUS prof={f['prof']} amax={amax} shard={f['shard']} records={','.join(recs) or 'none'} "
            f"| {summ} | {orb}")


def main():
    out = sys.argv[1]
    args = sys.argv[2:]
    k = args.index("--") if "--" in args else len(args)
    lines = []
    for path in args[:k]:
        for line in open(path):
            if line.startswith("SUMMARY") and "| python:" in line:
                lines.append("WINDOW " + line.strip())
    for path in args[k + 1:]:
        lines.append(census_line(path))
    with open(out, "w") as f:
        f.write("# production runs for notes/lonely-runner/bound-rank5-deep.md section 4 (n = 17)\n")
        for line in lines:
            f.write(line + "\n")


if __name__ == "__main__":
    main()
