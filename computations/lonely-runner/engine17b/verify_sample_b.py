"""Independent re-check of closefam's level-3 verdicts and of the high closures.

usage: python3 -I verify_sample_b.py BIN_DIR k p SAMPLE_FILE LOG_FILE [L9_FILE]

SAMPLE_FILE: lines "V b_1 .. b_k" written by closefam (CF_SAMPLE); V = 2, 3, 9
or 0 (closed at level 2, 3, 9; open after closefam's last level).  The lines
with V = 9 or 0 are re-run here; those with V = 2 or 3 are re-checked in
batch by the caller.  LOG_FILE (may be missing): xcascq's JSON log of the bases it closed
at level >= 9 or not at all.  L9_FILE (optional): plain base lines that
closefam closed at level 9 (all of them, or every n-th; the caller decides).

For each base the chain 3,3,2,2 from level one is followed twice, with
xcascq (BIN_DIR/xcascq) and with cascade_verify (BIN_DIR/cv, different code),
as in gate251/verify_bases.py.  Required: both closing levels agree and are
not None; if closefam said 9 the level is 9; if closefam said 0 the level is
not 3 (and not 9 either, unless closefam gave up on that base, which the
caller checks through the counts).  Prints one JSON line; exit 1 on any
mismatch.
"""
import json
import os
import subprocess
import sys

CHAIN = [3, 3, 2, 2]


def cv_close(cv, k, p, base):
    reps, L = [base], 1
    for c in CHAIN:
        out = subprocess.run([cv, str(k), str(p), str(L), str(c), "ng"], input="\n".join(reps) + "\n",
                             capture_output=True, text=True, check=True).stdout
        reps = sorted(set(l.strip() for l in out.splitlines() if l.strip()))
        L *= c
        if not reps:
            return L
    return None


def main():
    bindir, k, p, smp, log = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
    l9 = sys.argv[6] if len(sys.argv) > 6 else None
    want = {}                                   # base -> closefam verdict (9, 0) or None (base logged by xcascq)
    for l in open(smp):
        f = l.split()
        if not f or f[0] in ("2", "3"):
            continue
        if f[0] not in ("9", "0") or len(f) != k + 1:
            print(json.dumps({"error": "bad sample line", "line": l}))
            sys.exit(1)
        want[" ".join(f[1:])] = int(f[0])
    if l9 and os.path.exists(l9):
        for l in open(l9):
            if l.strip():
                want[" ".join(l.split())] = 9
    if os.path.exists(log):
        for l in open(log):
            want.setdefault(" ".join(map(str, json.loads(l)["base"])), None)
    bases = sorted(want)
    if not bases:
        print(json.dumps({"n": 0, "agree": 0, "mismatch": [], "levels": {}}))
        return
    xo = subprocess.run([bindir + "/xcascq", str(k), str(p), "3,3,2,2"], input="\n".join(bases) + "\n",
                        capture_output=True, text=True, check=True).stdout.splitlines()
    xl = [json.loads(l)["empty_at"] for l in xo]
    assert len(xl) == len(bases)
    mism, levels = [], {}
    for b, x in zip(bases, xl):
        c = cv_close(bindir + "/cv", k, p, b)
        levels[str(c)] = levels.get(str(c), 0) + 1
        v = want[b]
        ok = c == x and c is not None and (v is None or (c == v if v in (3, 9) else c != 3))
        if not ok:
            mism.append({"base": b, "cascade_verify": c, "xcascq": x, "closefam": v})
    print(json.dumps({"n": len(bases), "agree": len(bases) - len(mism), "mismatch": mism, "levels": levels}))
    sys.exit(1 if mism else 0)


if __name__ == "__main__":
    main()
