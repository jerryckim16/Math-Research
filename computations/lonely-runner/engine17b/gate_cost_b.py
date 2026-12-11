"""Cost model for the LRC(17) gate set with the closefam pipeline (heuristic).

This is engine17/gate_cost.py with the cascade term replaced.  Level one
(engine17.c) is taken from gate_cost.py's inputs, unchanged, except in model D.

Per gate p: cost = level one + (number of bases) * (seconds per base).  Models:
  A  "flat" (engine17/gate_cost.py as published): 250 us per base; the sampled
     model of midp17/gate_scenario.py below 173.
  B  "sampled, old pipeline", where a sample exists (results/cf_sample_times.txt):
       ORBIT_US + mean xcasc seconds per base (the cheaper of chain 3,3,2,2 and x2
       then 3,3,2,2; midp17/summarize.py)
       + the re-checks of the old pipeline: 1% of the bases (recheck_s / 100) and
         every base closing at level >= 9 once more with cascade_verify (ge9_s);
     else as A.
  C  "sampled, closefam pipeline" (levels 2, 3, 9 in closefam), where a sample exists:
       ORBIT_US + closefam seconds per base (cf_s, measured on the sample in
       CF_BASES mode) + 2 * (xcasc seconds of the bases passed on: xcascq, and
       cascade_verify on every one of them) + recheck_s / EVERY;
     else CF_US per base.
  D  = C with level one divided by the measured time ratio engine17 / engine17b
     (results/gen_slices.txt: geometric mean of the slices of a prime, piecewise
     linear in p, constant outside the measured range).
The number of bases is results/bases_k17.txt of engine17 where present, else the
sampled orbit count.  The samples are 100-600 random base orbits per prime
(midp17), not bases of the pipeline (which repeats some orbits, and which never
visits the bases of a family that close at level 2), and the xcasc times were
taken on one core: B, C, D are estimates.  Only primes whose every sampled base
closed are in the pool; nothing says that a gate not yet run closes.

Gate sets: greedy by cost / ln p over the pool of gate_cost.py until sum ln p
exceeds the target, (i) from scratch and (ii) for the remaining work, with the
gates in DONE and RUNNING taken as given.

Re-check policy of the level-9 closures (the argument L9EVERY, default 1 = run_gate_e17b.sh's default): each closure
that closefam makes at level 9 is re-run with xcascq and with cascade_verify (every L9EVERY-th one; the "first 100 per
shard" floor is ignored here), at the sampled cost ge9_s per base for each program.  Model C was first computed with
L9EVERY=0 (no re-check beyond the sample), which is the setting behind the "66 times" figure of the note; 0 reproduces
that.  Models A, B and the level-one terms do not depend on it.

Usage: python3 gate_cost_b.py TARGET [EVERY [CF_US [L9EVERY]]]     (defaults 100, 12, 1)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)
for d in ("engine17", "k17", "midp17"):
    sys.path.insert(0, os.path.join(LR, d))
import gate_cost as GC  # noqa: E402
import gate_set as GS  # noqa: E402
import summarize as MS  # noqa: E402

DONE = [31, 53, 71, 251, 269, 277, 317, 353, 359]          # closed gates (problem file, 2026-12-10)
RUNNING = [337, 347, 349, 373, 409, 281, 313]              # being run by other sessions with the engine17 pipeline
ORBIT_US = 5.0                                             # as gate_scenario.py


def main():
    T = float(sys.argv[1])
    every = float(sys.argv[2]) if len(sys.argv) > 2 else 100.0
    cf_us = float(sys.argv[3]) if len(sys.argv) > 3 else 12.0
    l9every = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    kn_plain, timed, kn_old_meas, old_rate, kn_old_plain, tau, bases = GC.load()
    t_new = GC.interp({p: sec / n for p, (n, sec) in timed.items()})
    common = sorted(set(timed) & set(kn_plain))
    corr = math.exp(sum(math.log(timed[p][0] / kn_plain[p]) for p in common) / len(common))
    big = sorted(p for p in kn_plain if p >= 400)
    eb, ea = GS.fit(big, [kn_plain[p] * corr for p in big])

    def n_new(p):
        if p in timed:
            return timed[p][0]
        return kn_plain[p] * corr if p in kn_plain else math.exp(ea) * p ** eb

    sw = MS.per_prime()
    smp = {}                                     # p -> (cf_s, rest_s, recheck_s, ge9_s, mismatches) from sample_times.py
    for l in open(os.path.join(HERE, "results", "cf_sample_times.txt")):
        if l.startswith("#") or not l.strip():
            continue
        a = l.split()
        smp[int(a[0])] = (float(a[7]), float(a[8]), float(a[9]), float(a[10]), int(a[6]))
    assert all(v[4] == 0 for v in smp.values())

    def count(p):
        return bases[p][0] if p in bases else (sw[p]["orbits"] if p in sw else 0.0)

    def per_base(p, model):
        if model == "A":
            if p in bases:
                return GC.CASC_US * 1e-6
            return ORBIT_US * 1e-6 + sum(sw[p]["best"]) / len(sw[p]["best"]) if p in sw else 0.0
        if model == "B":
            if p in smp and p in sw:
                return ORBIT_US * 1e-6 + sum(sw[p]["best"]) / len(sw[p]["best"]) + smp[p][2] / 100 + smp[p][3]
            return GC.CASC_US * 1e-6
        if p in smp:
            return (ORBIT_US * 1e-6 + smp[p][0] + 2 * smp[p][1] + smp[p][2] / every
                    + (2 * smp[p][3] / l9every if l9every > 0 else 0.0))
        return cf_us * 1e-6

    def casc(p, model):
        return count(p) * per_base(p, model) / 3600

    ratio = {}
    f = os.path.join(HERE, "results", "gen_slices.txt")
    if os.path.exists(f):
        acc = {}
        for l in open(f):
            if l.startswith("#") or "ratio nodes" not in l:
                continue
            acc.setdefault(int(l.split()[0]), []).append(float(l.split()[-1]))
        ratio = {p: math.exp(sum(map(math.log, v)) / len(v)) for p, v in acc.items()}
    gen_ratio = GC.interp(ratio) if ratio else (lambda p: 1.0)
    print("time ratio engine17 / engine17b by prime: " + "  ".join(f"{p}:{r:.2f}" for p, r in sorted(ratio.items())))

    pool = []
    for p in GS.primes(19, 1300):
        st = tau.get(p, "unscreened")
        if st.startswith("near-gcd"):
            if p not in sw and p not in bases:
                continue
            if p in sw and not sw[p]["closed_all"]:
                continue
        elif p < 313:
            continue
        l1 = n_new(p) * t_new(p) / 3600
        pool.append(dict(p=p, l1=l1, A=l1 + casc(p, "A"), B=l1 + casc(p, "B"), C=l1 + casc(p, "C"),
                         D=l1 / gen_ratio(p) + casc(p, "C"), l1D=l1 / gen_ratio(p)))

    print(f"target {T}; re-check sample 1 in {every:g}; level-9 re-check 1 in {l9every:g} (0: none); CF_US = {cf_us} us per base where no sample exists; pool: {len(pool)} primes {pool[0]['p']}..{pool[-1]['p']}")
    print("per-gate cost (CPU-h): p  bases | level one, with engine17b | cascade A  B  C | us per base B  C")
    for d in pool:
        if d["p"] <= 421:
            print(f"   {d['p']:4d} {count(d['p']):9.2e} | {d['l1']:8.1f} {d['l1D']:8.1f} | {d['A'] - d['l1']:10.1f} {d['B'] - d['l1']:10.1f} {d['C'] - d['l1']:10.1f} |"
                  f" {per_base(d['p'], 'B') * 1e6:10.1f} {per_base(d['p'], 'C') * 1e6:10.1f}")

    def greedy(model, given):
        s = sum(math.log(p) for p in given)
        chosen = []
        for d in sorted((d for d in pool if d["p"] not in given), key=lambda d: d[model] / math.log(d["p"])):
            if s > T:
                break
            s += math.log(d["p"])
            chosen.append(d)
        return s, chosen

    for title, given in (("from scratch", []), ("remaining work (DONE and RUNNING given)", DONE + RUNNING)):
        print(f"\n== {title}; given sum ln p = {sum(math.log(p) for p in given):.3f}")
        res = {}
        for model in "ABCD":
            s, ch = greedy(model, given)
            res[model] = ch
            l1 = sum(d["l1D" if model == "D" else "l1"] for d in ch)
            tot = sum(d[model] for d in ch)
            print(f"  model {model}: {len(ch)} gates {min(d['p'] for d in ch)}..{max(d['p'] for d in ch)}, sum ln p {s:.3f}: level one {l1:10,.0f}  cascade {tot - l1:10,.0f}  total {tot:10,.0f} CPU-h")
            print("     gates: " + " ".join(str(d["p"]) for d in sorted(ch, key=lambda d: d["p"])))
        # the gate set chosen under B, costed under C, and vice versa
        print(f"  set chosen under B, costed with C: {sum(d['C'] for d in res['B']):,.0f} CPU-h;  set chosen under C, costed with B: {sum(d['B'] for d in res['C']):,.0f} CPU-h")
        print(f"  ratio B / C (each with its own best set): {sum(d['B'] for d in res['B']) / sum(d['C'] for d in res['C']):.2f};  A / C: {sum(d['A'] for d in res['A']) / sum(d['C'] for d in res['C']):.2f}"
              f";  B / D: {sum(d['B'] for d in res['B']) / sum(d['D'] for d in res['D']):.2f};  A / D: {sum(d['A'] for d in res['A']) / sum(d['D'] for d in res['D']):.2f}")
        bands = [(19, 172), (173, 311), (313, 401), (409, 503), (509, 601), (607, 719), (727, 1300)]
        for model in "BCD":
            print(f"  by band, model {model}: " + "; ".join(
                f"{lo}-{hi}: {len([d for d in res[model] if lo <= d['p'] <= hi])} gates {sum(d[model] for d in res[model] if lo <= d['p'] <= hi):,.0f}" for lo, hi in bands))


if __name__ == "__main__":
    main()
