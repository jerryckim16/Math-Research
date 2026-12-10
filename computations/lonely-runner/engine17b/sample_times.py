"""closefam on the sampled bases of midp17 (random base orbits per prime), for the cost model.

usage: python3 -I sample_times.py CLOSEFAM_BINARY > results/cf_sample_times.txt
For every prime with a stored sweep (midp17/results/sweep_casc_p<P>.jsonl: 100-600 bases with the result and the
seconds of xcasc's chain 3,3,2,2) this runs closefam in CF_BASES mode on the same bases and prints, per prime:
  n; closefam's verdicts 2/3/9/0; mismatches against xcasc (a verdict 3 or 9 must be xcasc's closing level, a
  verdict 0 must be a base xcasc closed at 18 or 36 or not at all; rows where xcasc gave up at its node or size
  cap are not compared, and their number is printed last); closefam seconds per base (the start-up time of the
  program, measured on an empty input, is subtracted);
  xcasc seconds per base of the bases closefam passes on (verdict 0);
  xcasc seconds per base that an independent re-check of a sampled base costs on average, taken as 2 * (xcasc
  seconds) for the bases not closed at level 2 (xcascq and cascade_verify) and 1e-4 s for those closed at level 2;
  xcasc seconds per base of the bases xcasc closed at level >= 9 or not at all (the old pipeline re-ran every one
  of these with cascade_verify).
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LR, "midp17"))
import rio  # noqa: E402
import summarize as MS  # noqa: E402


def main():
    cf = sys.argv[1]
    print("# p n v2 v3 v9 v0 mismatch closefam_s_per_base passed_on_xcasc_s_per_base recheck_s_per_sampled_base ge9_xcasc_s_per_base xcasc_capped_rows")
    for p in sorted(MS.per_prime()):
        rows = [json.loads(l) for l in rio.opn(os.path.join(MS.R, f"sweep_casc_p{p}.jsonl"))]
        inp = "".join(" ".join(map(str, r["base"])) + "\n" for r in rows)
        t = time.time()
        subprocess.run([cf, "17", str(p)], input="", capture_output=True, text=True, env=dict(os.environ, CF_BASES="1"))
        t0 = time.time() - t
        t = time.time()
        out = subprocess.run([cf, "17", str(p)], input=inp, capture_output=True, text=True, env=dict(os.environ, CF_BASES="1"))
        dt = max(time.time() - t - t0, 0.0)
        got = [int(l.split()[0]) for l in out.stdout.splitlines()]
        if len(got) != len(rows):
            print(f"# {p}: closefam failed ({out.stderr.strip()[:80]})")
            continue
        want = [r["empty_at"] if r["empty_at"] in (3, 9) else 0 for r in rows]
        mism = sum(1 for g, w, r in zip(got, want, rows) if g != 2 and g != w and not r["capped"])
        ncap = sum(1 for r in rows if r["capped"])
        n = len(rows)
        rest = sum(r["sec"] for r, g in zip(rows, got) if g == 0) / n
        rechk = sum((2 * r["sec"] if g != 2 else 1e-4) for r, g in zip(rows, got)) / n
        ge9 = sum(r["sec"] for r in rows if not r["empty_at"] or r["empty_at"] >= 9) / n
        print(p, n, got.count(2), got.count(3), got.count(9), got.count(0), mism, f"{dt / n:.3e}", f"{rest:.3e}", f"{rechk:.3e}", f"{ge9:.3e}", ncap)


if __name__ == "__main__":
    main()
