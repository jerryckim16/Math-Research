"""Cost model for the LRC(17) gate set with engine17 as level-one generator (heuristic).

Cost of a gate p = level one + cascade:
  level one, new  = N_new(p) * t_new(p)          N_new: Knuth estimate of the engine17 tree
                                                 (results/knuth_e17_k17.txt, default settings);
                                                 t_new(p) = seconds per node, a straight line in p
                                                 fitted to the timed exact slices of results/rate_e17.txt
  level one, old  = N_old(p) / RATE_OLD          N_old: Knuth estimate of covergen's orderly tree
                                                 (results/knuth_old_k17.txt where measured, else
                                                 k17/knuth_k17.txt / ORDERLY_FACTOR), RATE_OLD nodes/s
  cascade         = bases(p) * CASC_US           bases: results/bases_k17.txt (our own counts where we
                                                 have them, else Silver's row totals read from his
                                                 pages, which over-count by his repeat factor);
                                                 for the mid primes below 173 the sampled cascade
                                                 model of midp17/gate_scenario.py is used instead.
Pool, as in midp17/gate_scenario.py: the mid-range primes whose every sampled base closed, and the
J-empty candidates p >= 313.  Greedy by (new total cost) / ln p until sum ln p > target.

Everything here is an estimate: Knuth estimates have standard errors of 10-40% per prime, the rate
is extrapolated beyond the timed primes, and nothing says that an unclosed gate closes.

Usage: python3 gate_cost.py TARGET [TARGET ...]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LR, "k17"))
sys.path.insert(0, os.path.join(LR, "midp17"))
import gate_set as GS  # noqa: E402

RATE_OLD = 2.1e6        # covergen orderly build, nodes/s (shard 233 at p = 277: 624.3M nodes in 297.5 CPU-s)
ORDERLY_FACTOR = 6.0    # knuth_k17.txt is the non-orderly tree; orderly is 5.9-6.7 times smaller (problem file, Approach 14)
CASC_US = 250.0         # expand + xcascq + re-checks per base: 282 us at p = 251, 223 us at p = 277 (production runs)
LEAF_US = 1.5           # engine17 per printed cover: canonical test, minimality test, printing (measured at p = 173)


def table(name, cols):
    out = {}
    path = os.path.join(HERE, "results", name)
    if not os.path.exists(path):
        return out
    for l in open(path):
        if l.startswith("#") or not l.strip():
            continue
        a = l.split()
        out[int(a[0])] = [float(x) if i < cols - 1 else x for i, x in enumerate(a[1:cols])] if cols else a[1:]
    return out


def linfit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - b * mx, b


def load():
    kn_new = {p: v[0] for p, v in table("knuth_e17_k17.txt", 4).items()}
    kn_old_meas = {p: v[0] for p, v in table("knuth_old_k17.txt", 4).items()}
    kn_old_plain, tau = GS.load(17)
    rate = table("rate_e17.txt", 4)        # p nodes seconds label
    a, b = linfit(list(rate), [v[1] / v[0] for v in rate.values()])
    bases = {}
    for l in open(os.path.join(HERE, "results", "bases_k17.txt")):
        if l.startswith("#") or not l.strip():
            continue
        f = l.split()
        bases[int(f[0])] = (float(f[1]), float(f[2]), f[3])     # bases, orbits, source
    return kn_new, kn_old_meas, kn_old_plain, tau, (a, b), bases


def main():
    targets = [float(x) for x in sys.argv[1:]]
    kn_new, kn_old_meas, kn_old_plain, tau, (ra, rb), bases = load()
    t_new = lambda p: max(ra + rb * p, 0.3e-6)
    print(f"rate fit: t_new(p) = {ra * 1e6:.3f} us + {rb * 1e6:.5f} us * p   (t_new(277) = {t_new(277) * 1e6:.2f} us, t_new(503) = {t_new(503) * 1e6:.2f} us, t_new(719) = {t_new(719) * 1e6:.2f} us)")
    # power laws for primes beyond the measured range
    big = sorted(p for p in kn_new if p >= 400)
    eb, ea = GS.fit(big, [kn_new[p] for p in big])
    ob = sorted(p for p in kn_old_plain if p >= 800)
    fb, fa = GS.fit(ob, [kn_old_plain[p] for p in ob])
    print(f"fit over {big[0]}..{big[-1]}: N_new ~ exp({ea:.2f}) p^{eb:.2f};   ratio N_old(orderly, measured) / N_new at the primes with both:")
    both = sorted(set(kn_old_meas) & set(kn_new))
    print("   " + "  ".join(f"{p}:{kn_old_meas[p] / kn_new[p]:.0f}" for p in both))

    def n_new(p):
        return kn_new[p] if p in kn_new else math.exp(ea) * p ** eb

    def n_old(p):
        if p in kn_old_meas:
            return kn_old_meas[p]
        return (kn_old_plain[p] if p in kn_old_plain else math.exp(fa) * p ** fb) / ORDERLY_FACTOR

    try:
        import gate_scenario
        sw = gate_scenario.sweep()
    except Exception as e:                      # the sweep data are optional
        print("no midp17 sweep data:", e)
        sw = {}

    def casc_h(p):
        if p in bases:
            return bases[p][0] * CASC_US * 1e-6 / 3600
        if p in sw:
            return sw[p]["orbits"] * (5e-6 + sw[p]["sec"]) / 3600
        return 0.0                               # p > 719: a handful of orbits (Silver's lists at 569..719 have 1..3949)

    def orbits(p):
        return bases[p][1] if p in bases else (sw[p]["orbits"] if p in sw else 0.0)

    pool = []
    for p in GS.primes(19, 1300):
        st = tau.get(p, "unscreened")
        if st.startswith("near-gcd"):
            if p not in sw and p not in bases:
                continue
            if p in sw and not sw[p]["closed"]:
                continue
            kind = "mid"
        elif p >= 313:
            kind = "J-empty candidate"
        else:
            continue
        l1n = (n_new(p) * t_new(p) + orbits(p) * LEAF_US * 1e-6) / 3600
        l1o = n_old(p) / RATE_OLD / 3600
        c = casc_h(p)
        pool.append(dict(p=p, kind=kind, l1_new=l1n, l1_old=l1o, casc=c, new=l1n + c, old=l1o + c, extrap=p not in kn_new))
    pool.sort(key=lambda d: d["new"] / math.log(d["p"]))
    for T in targets:
        s, chosen = 0.0, []
        for d in pool:
            if s > T:
                break
            s += math.log(d["p"])
            chosen.append(d)
        tot = lambda key: sum(d[key] for d in chosen)
        print(f"\ntarget {T:.6f}: {len(chosen)} gates, primes {min(d['p'] for d in chosen)}..{max(d['p'] for d in chosen)}, sum ln p = {s:.3f}"
              f" ({sum(1 for d in chosen if d['kind'] == 'mid')} mid-range, {sum(1 for d in chosen if d['extrap'])} with extrapolated tree size)")
        print(f"  level one, old generator : {tot('l1_old'):12,.0f} CPU-h")
        print(f"  level one, engine17      : {tot('l1_new'):12,.0f} CPU-h   (ratio {tot('l1_old') / tot('l1_new'):.1f})")
        print(f"  cascade                  : {tot('casc'):12,.0f} CPU-h")
        print(f"  total old / new          : {tot('old'):12,.0f} / {tot('new'):,.0f} CPU-h  ({tot('new') / 8766:,.1f} CPU-years; ratio {tot('old') / tot('new'):.1f})")
        bands = [(19, 172), (173, 311), (313, 401), (409, 503), (509, 601), (607, 719), (727, 839), (853, 1300)]
        for lo, hi in bands:
            sel = [d for d in chosen if lo <= d["p"] <= hi]
            if sel:
                print(f"    {lo:4d}-{hi:4d}: {len(sel):3d} gates  L1 old {sum(d['l1_old'] for d in sel):11,.0f}  L1 new {sum(d['l1_new'] for d in sel):11,.0f}  cascade {sum(d['casc'] for d in sel):11,.0f}")
        cheap = sorted(chosen, key=lambda d: d["new"])[:12]
        print("  cheapest (p: new total CPU-h): " + "  ".join(f"{d['p']}:{d['new']:.0f}" for d in cheap))
        print("  gates: " + " ".join(str(d["p"]) for d in sorted(chosen, key=lambda d: d["p"])))


if __name__ == "__main__":
    main()
