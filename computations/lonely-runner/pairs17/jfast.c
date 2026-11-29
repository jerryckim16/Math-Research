/* jfast.c -- fast joint level-one enumerator at an odd modulus N (prime or
 * squarefree composite).  notes/lonely-runner/pairs17.md, section 3.
 *
 * Usage: jfast k N        (modes and options by environment, below)
 *
 * Objects.  Classes: folded units w of Z_N, 1 <= w <= (N-1)/2, gcd(w,N) = 1.
 * Times: ALL folded nonzero residues a, 1 <= a <= (N-1)/2 (also those with
 * gcd(a,N) > 1).  Class w covers time a iff (k+1) d_N(a w) < N.  A joint base
 * is a k-multiset of classes covering every time (no witness on (1/N)Z).
 * The folded unit group U = (Z_N)^x / {+-1} acts on joint bases.
 *
 * Output (JF_MODE=enum, default): exactly one representative per U-orbit of
 * joint bases, k sorted classes per line (input format of midp17/xcasc.c with
 * p := N).  Summary JSON on stderr.
 *
 * Method.
 *  - Class 1 is forced: every orbit contains a multiset with class 1
 *    (multiply by w_i^{-1}).
 *  - DFS on (A, F) = (chosen classes, forbidden classes).  Pick the uncovered
 *    time t with the fewest admissible (non-forbidden) covering classes
 *    c_1..c_m, ties broken in favour of times with gcd(t,N) > 1 (these are
 *    the level-one constraints at the prime factors, Lemma JR).  Child j
 *    adds c_j to A and c_1..c_{j-1} to F.  A covering set C with A <= C,
 *    C cap F empty, goes to exactly one child (its first candidate in C), so
 *    every covering set containing 1 reaches exactly one leaf (A, F) with A
 *    covering, A <= C, C cap F empty.
 *  - Leaf: every k-multiset M with A <= supp(M) <= complement(F) is generated
 *    exactly once (A plus a (k-|A|)-multiset of admissible classes).
 *  - M (which contains 1) is printed iff it is the lexicographic minimum of
 *    {sort(fold(w^{-1} M)) : w in M}.  These are exactly the orbit members
 *    containing 1, all of them are generated, so exactly one is printed per
 *    orbit.  No hash set: the output can be streamed and sharded.
 *  - Pruning (sound; r = k - |A| slots left):
 *      type bound: for each g = gcd(t,N), the number of uncovered times of
 *        type g is <= r * (max number of times of type g covered by a class);
 *      strong bound (JF_SB=1, default): the r largest values of
 *        |cov(c) & uncovered| over admissible c sum to >= |uncovered|;
 *      dual bound (JF_DUAL=j, default 1; 0 = off): weights y_t >= 0 on the
 *        uncovered times with sum_{t in cov(c)} y_t <= 1 for every admissible
 *        class c force r >= sum_t y_t, because r classes carry total load
 *        <= r and every uncovered time is in one of them.  First weights:
 *        y_t = 1 / max_{c covers t} |cov(c) & uncovered|.  Each further
 *        round divides y_t by the largest load among the classes covering
 *        t, which keeps all loads <= 1.  Floating point with a margin of
 *        1e-6 (the rounding error is below 1e-10).  Rounds j >= 2 cut more
 *        nodes but cost more time than they save at N = 437.
 * Environment:
 *   JF_MODE = enum | count | tau | knuth
 *      count: no output lines, only the summary (orbits, multisets = sum of
 *             orbit sizes |U|/|Stab| = number of ALL joint bases, leaves, nodes).
 *      tau:   no leaf expansion; "leaves" = number of DFS leaves (A, F) with
 *             A covering, |A| <= JF_BUDGET (default k; the threshold stays
 *             1/(k+1)).  0 leaves at budget b proves tau_joint(N) > b.
 *      knuth: JF_SAMPLES random root-to-leaf paths (seed JF_SEED); prints the
 *             Knuth estimates of DFS nodes, leaves and multisets containing 1
 *             (orbits are not estimated in this mode).  JF_BUDGET as in tau.
 *      strat: stratified version: each sample is a random prefix of depth
 *             JF_PDEPTH (Knuth weight w), and the whole subtree below it is
 *             enumerated.  Canonical bases found are printed (a weighted
 *             sample of the orbits); w * (count in subtree) is an unbiased
 *             estimate of each total, including the number of orbits.
 *             JF_ALL=1: print every joint base found that contains class 1,
 *             canonical or not (several lines can then be in one orbit).
 *   JF_NSH=n JF_SHARD=i JF_DEPTH=d: only the nodes at depth d (|A| = d) whose
 *      running index is i mod n are expanded; leaves of depth < d go to shard 0.
 *   JF_SINGLE=p (tau and knuth modes only): forbid every class other than 1
 *      that is +-1 mod p.  Sound when p | N, every class covers exactly one
 *      time of type N/p (then a cover contains every folded class mod p), and
 *      the budget is < p - 1 = 2 * #(folded classes mod p): by pigeonhole some
 *      folded class mod p contains exactly one element w0 of the cover, and
 *      w0^{-1} * cover contains 1 and no other class that is +-1 mod p.
 *      The program checks these conditions and refuses otherwise.
 *   JF_SB=0: switch the strong bound off.  JF_NODECAP: abort (exit 3).
 * -DBROKEN_FORBID: negative control for the tests (forbids c_j before
 * recursing into child j, which loses covers).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#ifndef W
#define W 8                    /* 64*W >= (N-1)/2 */
#endif
#define MAXT (64 * W)
#define MAXK 32
typedef struct { uint64_t w[W]; } bs;

static int k, N, h, T, Wd;
static int cls[MAXT], inv[2 * MAXT + 2];
static bs cov[MAXT];
static int *tl[MAXT], tln[MAXT];          /* classes covering time index t */
static int *cl[MAXT], cln[MAXT];          /* time indices covered by class c */
static int ntype, typeg[8], typemax[8]; static bs typemask[8]; static int nonunit[MAXT];
static int cnt[MAXT]; static unsigned char forb[MAXT];
static int chosen[MAXK];
static unsigned long long nodes, leaves, orbits, total, nodecap = ~0ULL;
static int dual = 1, single = 0; static int bud, mode, sb = 1, shard = 0, nsh = 1, sdepth = 0; static unsigned long long shctr;
enum { ENUM, COUNT, TAU, KNUTH, STRAT };
static int pdepth = 0, printall = 0; static unsigned long long emits;

static int gcdi(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static int fold(long x) { x %= N; if (x < 0) x += N; return (int)(x <= h ? x : N - x); }
static int popc(const bs *a) { int s = 0; for (int i = 0; i < Wd; i++) s += __builtin_popcountll(a->w[i]); return s; }
static int popand(const bs *a, const bs *b) { int s = 0; for (int i = 0; i < Wd; i++) s += __builtin_popcountll(a->w[i] & b->w[i]); return s; }
static void isort(int *a, int n) { for (int i = 1; i < n; i++) { int x = a[i], j = i; while (j > 0 && a[j - 1] > x) { a[j] = a[j - 1]; j--; } a[j] = x; } }

/* M sorted, contains 1.  Returns 0 if not canonical, else |Stab(M)|. */
static int canon_stab(const int *M) {
    int t[MAXK], stab = 0;
    for (int i = 0; i < k; i++) {
        if (i > 0 && M[i] == M[i - 1]) continue;
        int u = inv[M[i]];
        for (int j = 0; j < k; j++) t[j] = fold((long)u * M[j]);
        isort(t, k);
        int c = 0; for (int j = 0; j < k; j++) if (t[j] != M[j]) { c = t[j] < M[j] ? -1 : 1; break; }
        if (c < 0) return 0;
        if (c == 0) stab++;
    }
    return stab;
}
static void emit(const int *Mi) {      /* Mi: k class indices */
    int M[MAXK]; for (int i = 0; i < k; i++) M[i] = cls[Mi[i]];
    isort(M, k);
    emits++;
    int st = canon_stab(M); if (!st && !printall) return;
    if (st) { orbits++; total += (unsigned)(T / st); }
    if (mode == ENUM || mode == STRAT) { char buf[8 * MAXK]; int n = 0; for (int i = 0; i < k; i++) n += sprintf(buf + n, "%d%c", M[i], i + 1 < k ? ' ' : '\n'); fwrite(buf, 1, n, stdout); }
}
static int fillbuf[MAXK];
static void fill(int s, int from) {     /* extras: non-decreasing admissible class indices */
    if (s == k) { emit(fillbuf); return; }
    for (int c = from; c < T; c++) if (!forb[c]) { fillbuf[s] = c; fill(s + 1, c); }
}
static void leaf(int s) {
    leaves++;
    if (mode == TAU) return;
    memcpy(fillbuf, chosen, sizeof(int) * s);
    fill(s, 0);
}
/* returns the branching time index, or -1 if the node is pruned */
static int pick(const bs *unc, int r) {
    for (int g = 0; g < ntype; g++) if (popand(unc, &typemask[g]) > r * typemax[g]) return -1;
    int best = -1, bc = 1 << 30;
    for (int wi = 0; wi < Wd; wi++) { uint64_t x = unc->w[wi]; while (x) { int t = wi * 64 + __builtin_ctzll(x); x &= x - 1;
        int c = 2 * cnt[t] - nonunit[t]; if (c < bc) { bc = c; best = t; } } }
    if (cnt[best] == 0) return -1;
    if (dual) { for (int wi = 0; wi < Wd; wi++) { uint64_t x = unc->w[wi]; while (x) { int t = wi * 64 + __builtin_ctzll(x); x &= x - 1; if (cnt[t] == 0) return -1; } } }
    if (sb) {
        int hist[MAXT + 1]; int mx = 0, n = popc(unc); memset(hist, 0, sizeof(int) * (h + 1));
        for (int c = 0; c < T; c++) if (!forb[c]) { int v = popand(unc, &cov[c]); hist[v]++; if (v > mx) mx = v; }
        int left = r, sum = 0;
        for (int v = mx; v > 0 && left > 0 && sum < n; v--) { int take = hist[v] < left ? hist[v] : left; sum += take * v; left -= take; }
        if (sum < n) return -1;
    }
    if (dual) {      /* LP-dual bound: y >= 0 on uncovered times with load(c) = sum_{t in cov(c)} y_t <= 1 for all admissible c forces r >= sum_t y_t */
        static int v[MAXT]; static double y[MAXT], ld[MAXT];
        for (int c = 0; c < T; c++) v[c] = forb[c] ? 0 : popand(unc, &cov[c]);
        double sum = 0;
        for (int wi = 0; wi < Wd; wi++) { uint64_t x = unc->w[wi]; while (x) { int t = wi * 64 + __builtin_ctzll(x); x &= x - 1;
            int m = 0; for (int i = 0; i < tln[t]; i++) { int c = tl[t][i]; if (v[c] > m) m = v[c]; }
            y[t] = 1.0 / m; sum += y[t]; } }           /* m >= 1 because cnt[t] > 0 for every uncovered t here */
        if (sum > r + 1e-6) return -1;
        for (int it = 1; it < dual; it++) {
            for (int c = 0; c < T; c++) { ld[c] = 0; if (v[c]) for (int i = 0; i < cln[c]; i++) { int t = cl[c][i]; if (unc->w[t >> 6] >> (t & 63) & 1) ld[c] += y[t]; } }
            sum = 0;
            for (int wi = 0; wi < Wd; wi++) { uint64_t x = unc->w[wi]; while (x) { int t = wi * 64 + __builtin_ctzll(x); x &= x - 1;
                double m = 0; for (int i = 0; i < tln[t]; i++) { int c = tl[t][i]; if (!forb[c] && ld[c] > m) m = ld[c]; }
                y[t] /= m; sum += y[t]; } }
            if (sum > r + 1e-6) return -1;
        }
    }
    return best;
}
static void forbid(int c) { forb[c] = 1; for (int i = 0; i < cln[c]; i++) cnt[cl[c][i]]--; }
static void unforbid(int c) { forb[c] = 0; for (int i = 0; i < cln[c]; i++) cnt[cl[c][i]]++; }

static void dfs(int s, const bs *unc) {
    if (sdepth && s == sdepth) { if ((int)(shctr++ % (unsigned)nsh) != shard) return; }
    nodes++;
    if (nodes > nodecap) { fprintf(stderr, "NODECAP\n"); exit(3); }
    int empty = 1; for (int i = 0; i < Wd; i++) if (unc->w[i]) { empty = 0; break; }
    if (empty) { if (sdepth && s < sdepth && shard != 0) return; leaf(s); return; }
    if (s == bud) return;
    int t = pick(unc, bud - s); if (t < 0) return;
    int cand[MAXT], m = 0;
    for (int i = 0; i < tln[t]; i++) if (!forb[tl[t][i]]) cand[m++] = tl[t][i];
    for (int j = 0; j < m; j++) {
        int c = cand[j]; bs nx;
#ifdef BROKEN_FORBID
        forbid(c);
#endif
        chosen[s] = c;
        for (int i = 0; i < Wd; i++) nx.w[i] = unc->w[i] & ~cov[c].w[i];
        dfs(s + 1, &nx);
#ifndef BROKEN_FORBID
        forbid(c);
#endif
    }
    for (int j = 0; j < m; j++) unforbid(cand[j]);
}

/* ---- Knuth estimator (unbiased for the DFS tree above) ---- */
static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static double lchoose(double n, int r) { double s = 0; for (int i = 1; i <= r; i++) s += __builtin_log((n - r + i) / i); return s; }
static void knuth(const bs *unc0, long samples) {
    double sn = 0, sn2 = 0, sl = 0, sl2 = 0, sm = 0, sm2 = 0, so = 0, so2 = 0; double dn[MAXK + 1] = {0};
    static int fl[MAXT * MAXK];
    for (long it = 0; it < samples; it++) {
        bs unc = *unc0; double wgt = 1, en = 0, el = 0, em = 0; int s = 1, nf = 0;
        for (;;) {
            en += wgt; dn[s] += wgt;
            int empty = 1; for (int i = 0; i < Wd; i++) if (unc.w[i]) { empty = 0; break; }
            if (empty) { el += wgt; int adm = 0; for (int c = 0; c < T; c++) adm += !forb[c];
                em += wgt * __builtin_exp(lchoose(adm + k - s - 1, k - s)); break; }
            if (s == bud) break;
            if (mode == STRAT && s == pdepth) {       /* exhaust the subtree below this random prefix */
                unsigned long long n0 = nodes, l0 = leaves, o0 = orbits, e0 = emits;
                dfs(s, &unc);
                en += wgt * (double)(nodes - n0 - 1); el += wgt * (double)(leaves - l0); em += wgt * (double)(emits - e0);
                so += wgt * (double)(orbits - o0); so2 += wgt * wgt * (double)(orbits - o0) * (double)(orbits - o0);
                fprintf(stderr, "{\"sample\": %ld, \"weight\": %.6g, \"sub_nodes\": %llu, \"sub_leaves\": %llu, \"sub_multisets_with_1\": %llu, \"sub_orbits\": %llu}\n", it, wgt, nodes - n0, leaves - l0, emits - e0, orbits - o0);
                break;
            }
            int t = pick(&unc, bud - s); if (t < 0) break;
            int cand[MAXT], m = 0;
            for (int i = 0; i < tln[t]; i++) if (!forb[tl[t][i]]) cand[m++] = tl[t][i];
            int j = (int)(rnd() % (unsigned)m);
            for (int i = 0; i < j; i++) { forbid(cand[i]); fl[nf++] = cand[i]; }
            chosen[s] = cand[j];
            for (int i = 0; i < Wd; i++) unc.w[i] &= ~cov[cand[j]].w[i];
            wgt *= m; s++;
        }
        while (nf) unforbid(fl[--nf]);
        sn += en; sn2 += en * en; sl += el; sl2 += el * el; sm += em; sm2 += em * em;
    }
    double n = (double)samples;
#define SE(a, b) __builtin_sqrt(((b) / n - ((a) / n) * ((a) / n)) / n)
    FILE *o = mode == STRAT ? stderr : stdout;
    fprintf(o, "{\"k\": %d, \"N\": %d, \"budget\": %d, \"prefix_depth\": %d, \"samples\": %ld, \"nodes\": %.4g, \"nodes_se\": %.3g, \"leaves\": %.4g, \"leaves_se\": %.3g, \"multisets_with_1\": %.4g, \"multisets_se\": %.3g, \"orbits\": %.4g, \"orbits_se\": %.3g, \"by_depth\": [",
           k, N, bud, pdepth, samples, sn / n, SE(sn, sn2), sl / n, SE(sl, sl2), sm / n, SE(sm, sm2), so / n, SE(so, so2));
    for (int s = 1; s <= k; s++) fprintf(o, "%s%.3g", s > 1 ? ", " : "", dn[s] / n);
    fprintf(o, "]}\n");
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: jfast k N\n"); return 2; }
    k = atoi(argv[1]); N = atoi(argv[2]); h = (N - 1) / 2; Wd = (h + 63) / 64;
    if (k < 1 || k >= MAXK || N % 2 == 0 || h > MAXT || N <= k + 1) { fprintf(stderr, "bad k or N (odd N, k+1 < N <= %d)\n", 2 * MAXT + 1); return 2; }
    const char *e = getenv("JF_MODE"); mode = ENUM;
    if (e) { if (!strcmp(e, "count")) mode = COUNT; else if (!strcmp(e, "tau")) mode = TAU; else if (!strcmp(e, "knuth")) mode = KNUTH; else if (!strcmp(e, "strat")) mode = STRAT; else if (strcmp(e, "enum")) { fprintf(stderr, "bad JF_MODE\n"); return 2; } }
    bud = k; if ((mode == TAU || mode == KNUTH) && getenv("JF_BUDGET")) { bud = atoi(getenv("JF_BUDGET")); if (bud < 1 || bud > k) { fprintf(stderr, "bad JF_BUDGET\n"); return 2; } }
    if (getenv("JF_SB")) sb = atoi(getenv("JF_SB"));
    if (getenv("JF_DUAL")) dual = atoi(getenv("JF_DUAL"));
    if (getenv("JF_NODECAP")) nodecap = strtoull(getenv("JF_NODECAP"), 0, 10);
    if (getenv("JF_NSH")) { nsh = atoi(getenv("JF_NSH")); shard = atoi(getenv("JF_SHARD") ? getenv("JF_SHARD") : "0"); sdepth = atoi(getenv("JF_DEPTH") ? getenv("JF_DEPTH") : "4");
        if (nsh < 1 || shard < 0 || shard >= nsh || sdepth < 2 || sdepth > k) { fprintf(stderr, "bad shard parameters\n"); return 2; } }
    T = 0; for (int w = 1; w <= h; w++) if (gcdi(w, N) == 1) cls[T++] = w;
    for (int w = 1; w < N; w++) if (gcdi(w, N) == 1) for (int u = 1; u < N; u++) if ((long)w * u % N == 1) { inv[w] = u; break; }
    for (int t = 0; t < h; t++) { tl[t] = malloc(sizeof(int) * T); tln[t] = 0; }
    ntype = 0;
    for (int t = 0; t < h; t++) { int g = gcdi(t + 1, N), a = -1; for (int i = 0; i < ntype; i++) if (typeg[i] == g) a = i;
        if (a < 0) { if (ntype == 8) { fprintf(stderr, "too many divisors\n"); return 2; } a = ntype++; typeg[a] = g; memset(&typemask[a], 0, sizeof(bs)); typemax[a] = 0; }
        typemask[a].w[t >> 6] |= 1ULL << (t & 63); nonunit[t] = g > 1; }
    for (int c = 0; c < T; c++) {
        memset(&cov[c], 0, sizeof(bs)); cl[c] = malloc(sizeof(int) * h); cln[c] = 0;
        for (int t = 0; t < h; t++) { int d = fold((long)(t + 1) * cls[c]); if ((long)(k + 1) * d < N) { cov[c].w[t >> 6] |= 1ULL << (t & 63); tl[t][tln[t]++] = c; cl[c][cln[c]++] = t; } }
        for (int g = 0; g < ntype; g++) { int v = popand(&cov[c], &typemask[g]); if (v > typemax[g]) typemax[g] = v; }
    }
    for (int t = 0; t < h; t++) cnt[t] = tln[t];
    bs unc; memset(&unc, 0, sizeof unc);
    for (int t = 0; t < h; t++) unc.w[t >> 6] |= 1ULL << (t & 63);
    for (int i = 0; i < Wd; i++) unc.w[i] &= ~cov[0].w[i];
    chosen[0] = 0;                       /* class 1 */
    if (getenv("JF_SINGLE")) {          /* tau/knuth only: WLOG class 1 is the only chosen class that is +-1 mod p */
        int p = atoi(getenv("JF_SINGLE")), ok = (mode == TAU || mode == KNUTH) && p > 2 && N % p == 0 && bud < p - 1;
        for (int g = 0; ok && g < ntype; g++) if (typeg[g] == N / p && typemax[g] != 1) ok = 0;
        if (!ok) { fprintf(stderr, "JF_SINGLE not valid here\n"); return 2; }
        single = p;
        for (int c = 1; c < T; c++) { int r = cls[c] % p; if (r == 1 || r == p - 1) forbid(c); }
    }
    if (mode == STRAT) { pdepth = getenv("JF_PDEPTH") ? atoi(getenv("JF_PDEPTH")) : 6; if (pdepth < 1 || pdepth > k) return 2; }
    if (mode == STRAT && getenv("JF_ALL")) printall = atoi(getenv("JF_ALL"));
    if (mode == KNUTH || mode == STRAT) {
        rs = 0x9E3779B97F4A7C15ULL ^ (getenv("JF_SEED") ? strtoull(getenv("JF_SEED"), 0, 10) * 0x2545F4914F6CDD1DULL : 0); for (int i = 0; i < 20; i++) rnd();
        knuth(&unc, getenv("JF_SAMPLES") ? atol(getenv("JF_SAMPLES")) : 100000); return 0;
    }
    dfs(1, &unc);
    fflush(stdout);
    fprintf(stderr, "{\"k\": %d, \"N\": %d, \"mode\": \"%s\", \"classes\": %d, \"times\": %d, \"orbits\": %llu, \"multisets\": %llu, \"leaves\": %llu, \"nodes\": %llu, \"shard\": %d, \"nsh\": %d, \"depth\": %d, \"budget\": %d, \"single\": %d, \"sb\": %d, \"dual\": %d}\n",
            k, N, mode == ENUM ? "enum" : mode == COUNT ? "count" : "tau", T, h, orbits, total, leaves, nodes, shard, nsh, sdepth, bud, single, sb, dual);
    return 0;
}
