"""Cost model for the LRC(17) gate set with engine17 as level-one generator (heuristic).

Cost of a gate p = level one + cascade:
  level one, new  = N_new(p) * t_new(p)   N_new: stratified timed probes (results/rate_e17.txt) where run,
                                          else the plain Knuth estimate (results/knuth_e17_k17.txt) times the
                                          mean ratio stratified/plain; t_new = seconds per node of the timed
                                          probes, interpolated in p
  level one, old  = N_old(p) * t_old(p)   N_old: Knuth estimate of covergen's orderly tree
                                          (results/knuth_old_k17.txt where measured, else
                                          k17/knuth_k17.txt / ORDERLY_FACTOR); t_old from results/rate_old_k17.txt
  cascade         = bases(p) * CASC_US    bases: results/bases_k17.txt (our own counts where we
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

ORDERLY_FACTOR = 6.0    # knuth_k17.txt is the non-orderly tree; orderly is 5.9-6.7 times smaller (problem file, Approach 14)
CASC_US = 250.0         # expand + xcascq + re-checks per base: 282 us at p = 251, 223 us at p = 277 (production runs)


def rows(name):
    out = {}
    for l in open(os.path.join(HERE, "results", name)):
        if l.startswith("#") or not l.strip():
            continue
        a = l.split()
        out[int(a[0])] = a[1:]
    return out


def interp(tab):
    """piecewise-linear in p, constant outside the measured range"""
    xs = sorted(tab)

    def f(p):
        if p <= xs[0]:
            return tab[xs[0]]
        if p >= xs[-1]:
            return tab[xs[-1]]
        for a, b in zip(xs, xs[1:]):
            if a <= p <= b:
                return tab[a] + (tab[b] - tab[a]) * (p - a) / (b - a)
    return f


def load():
    kn_plain = {p: float(v[0]) for p, v in rows("knuth_e17_k17.txt").items()}
    timed = {p: (float(v[0]), float(v[1])) for p, v in rows("rate_e17.txt").items()}      # nodes, seconds
    kn_old_meas = {p: float(v[0]) for p, v in rows("knuth_old_k17.txt").items()}
    old_rate = {p: float(v[0]) for p, v in rows("rate_old_k17.txt").items()}
    kn_old_plain, tau = GS.load(17)
    bases = {p: (float(v[0]), float(v[1]), v[2]) for p, v in rows("bases_k17.txt").items()}
    return kn_plain, timed, kn_old_meas, old_rate, kn_old_plain, tau, bases


def main():
    targets = [float(x) for x in sys.argv[1:]]
    kn_plain, timed, kn_old_meas, old_rate, kn_old_plain, tau, bases = load()
    t_new = interp({p: sec / n for p, (n, sec) in timed.items()})
    t_old = interp({p: 1.0 / r for p, r in old_rate.items()})
    # the stratified timed estimates are larger than the plain Knuth estimates on average: correct the latter
    common = sorted(set(timed) & set(kn_plain))
    corr = math.exp(sum(math.log(timed[p][0] / kn_plain[p]) for p in common) / len(common))
    print("seconds per node, engine17: " + "  ".join(f"{p}:{timed[p][1] / timed[p][0] * 1e6:.2f}us" for p in sorted(timed)))
    print("seconds per node, covergen: " + "  ".join(f"{p}:{1e6 / old_rate[p]:.2f}us" for p in sorted(old_rate)))
    print(f"stratified / plain Knuth estimate of the engine17 tree, geometric mean over {len(common)} primes: {corr:.2f}")
    print("level-one CPU-h at the timed primes (old = Knuth nodes / rate, new = timed stratified probes) and ratio:")
    for p in sorted(timed):
        if p in kn_old_meas:
            o, n = kn_old_meas[p] * t_old(p) / 3600, timed[p][1] / 3600
            print(f"   {p:5d}  nodes old/new {kn_old_meas[p]:.2e}/{timed[p][0]:.2e} = {kn_old_meas[p] / timed[p][0]:5.0f}   CPU-h old/new {o:12,.0f}/{n:10,.1f} = {o / n:5.0f}")
    big = sorted(p for p in kn_plain if p >= 400)
    eb, ea = GS.fit(big, [kn_plain[p] * corr for p in big])
    ob = sorted(p for p in kn_old_plain if p >= 800)
    fb, fa = GS.fit(ob, [kn_old_plain[p] for p in ob])
    kn_new = dict(kn_plain)

    def n_new(p):
        if p in timed:
            return timed[p][0]
        return kn_plain[p] * corr if p in kn_plain else math.exp(ea) * p ** eb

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
        l1n = n_new(p) * t_new(p) / 3600
        l1o = n_old(p) * t_old(p) / 3600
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
