/* lift3.c -- one step M -> M' = qM of the lifting tree for forced divisors of
 * counterexamples to LRC(17) (17 speeds, 18 runners, threshold 1/18).
 * All code is ours; the mathematics is in notes/lonely-runner/forced-divisor17.md.
 *
 * NODES.  Fix a prime p and a target exponent E.  A node at modulus M is a
 * multiset of at most K = 17 *elements* (x mod m) with m | M and x a class in
 * [0, m/2] (standing for {x, -x}).  A *time* is a reduced fraction s/D with
 * D | M, D > 1, 1 <= s <= D/2, gcd(s, D) = 1.  Element (x mod m) kills s/D iff
 * D | m and 18 * |x s mod D|_sym < D.  A node must
 *   (cover) kill every time s/D with D | M;
 *   (val)   satisfy sum_i val(x_i mod m_i) < E, val(x mod m) =
 *           min(v_p(x), v_p(m), E)  (v_p(0) = infinity).
 * Meaning: the elements are reductions of distinct coordinates of v.
 *
 * INVARIANT.  Let v be a vector of 17 positive integers with no t in (1/M)Z
 * such that ||t v_i|| >= 1/18 for all i, and with sum_i min(v_p(v_i), E) < E.
 * Then for some stored node C at M and some unit u mod M, there is an injection
 * of the elements of uC into the coordinates of v with each element a
 * reduction of its coordinate.  Hence: if the node list at M is empty, then
 * p^E | prod v for every v with no lonely time in (1/M)Z, in particular for
 * every counterexample to LRC(17).  Neither primitivity nor LRC(m), m < 17,
 * is used.
 *
 * STEP (this program).  New times: those with D | M', D not dividing M.  For a
 * parent C, a depth-first search chooses a set S of *items*, classes mod M',
 * covering all new times: branch on an uncovered new time of fewest
 * candidates; candidates are the classes y killing it that are not forbidden;
 * child j forbids candidates 1..j-1 ("no coordinate of v is +-y mod M'").
 * Pruning (all necessary conditions for the S' below):
 *   - every item keeps a private new time (S' = a minimal subfamily of the
 *     classes of v's coordinates covering the new times; the search path that
 *     follows S' ends exactly at S');
 *   - with mu a maximum-weight matching between items and parent elements
 *     (item y may absorb parent (x mod m) iff y = +-x mod m; weight = val of
 *     the parent): |S| + |C| - |mu| <= 17 and val(S) + val(C) - w(mu) < E.
 * Child node: S together with the parent elements that no item of S lifts
 * (they occupy coordinates different from S's), then each element's precision
 * is lowered to the lcm of the denominators of the times it kills privately
 * and of p^min(v+1, v_p(m)) (keeps its valuation), elements with val 0 and no
 * private time are dropped, and the result is canonicalised under the units.
 *
 * Usage: lift3 p E M q [part nparts] < nodes_at_M > nodes_at_qM
 *   node lines: "n x1 m1 ... xn mn"; root (M = 1): "0".
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define K 17

static int P, E, M0, Q, M, H, W;
static int dropfree = 1, nocanon = 0;

static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a < 0 ? -a : a; }
static int lcm(int a, int b) { return a / gcd(a, b) * b; }
static int cls(long long x, long long m) { x %= m; if (x < 0) x += m; return (int)(x <= m - x ? x : m - x); }
static int vp(long long x, int cap) { if (x == 0) return cap; int e = 0; while (e < cap && x % P == 0) { x /= P; e++; } return e; }
static int inv_mod(int x, int m) {
    if (m == 1) return 1;
    long long a = x, b = m, u0 = 1, u1 = 0;
    while (b) { long long qq = a / b, t = a - qq * b; a = b; b = t; t = u0 - qq * u1; u0 = u1; u1 = t; }
    return cls(u0, m);
}
static int vpm(int m) { int e = 0; while (m % P == 0) { m /= P; e++; } return e; }
/* val of element (x mod m) */
static int valel(int x, int m) { int vm = vpm(m); int v = vp(x % m, vm); return v < E ? v : E; }

/* ---------------- times ---------------- */
static int ndiv, divs[1024];
static int ntimes, *tD, *tS, *toffD; /* all times of M' ; toffD[k] = first index of divisor k */
static int nnew;                      /* new times are indices [newlo, ntimes) */
static int newlo;
/* index of new times in a bitset: position j = idx - newlo */
static uint64_t *kmask;          /* (H+1) x W over new times */
static int **killedby, *nkilledby;
static int **killers, *nkillers; /* per new time j */
static int *valM;                /* val of class y mod M' */

static int kills_el(int x, int m, int D, int s) {
    if (m % D) return 0;
    long long r = ((long long)(x % D) * s) % D; if (D - r < r) r = D - r;
    return 18 * r < D;
}

/* ---------------- parent ---------------- */
static int np, px[K], pm[K], pval[K];
static int liftof[K + 1][K]; /* scratch */

/* ---------------- DFS state ---------------- */
static int items[K + 1], nitems;
static unsigned char *forb;
static int *cnt;                      /* unforbidden killers per new time */
static uint64_t *once_, *twice_;      /* (K+2) x W */
static long long dfsn, leaves;

static int islift(int y, int i) { return cls(y % pm[i], pm[i]) == px[i]; }

/* max-weight matching items <-> parents (weight = parent val); greedy over parents by weight
   with augmenting paths is optimal (transversal matroid). Returns matched count and weight. */
static int mt_item[K + 1], mt_par[K];
static int seen[K + 1];
static int aug(int i) { /* parent i */
    for (int j = 0; j < nitems; j++) if (!seen[j] && islift(items[j], i)) {
        seen[j] = 1;
        if (mt_item[j] < 0 || aug(mt_item[j])) { mt_item[j] = i; mt_par[i] = j; return 1; }
    }
    return 0;
}
static int porder[K];
static void matching(int *mcnt, int *mw) {
    for (int j = 0; j < nitems; j++) mt_item[j] = -1;
    for (int i = 0; i < np; i++) mt_par[i] = -1;
    int c = 0, w = 0;
    for (int a = 0; a < np; a++) {
        int i = porder[a];
        memset(seen, 0, sizeof seen);
        if (aug(i)) { c++; w += pval[i]; }
    }
    *mcnt = c; *mw = w;
}

/* ---------------- output hash set ---------------- */
typedef struct { uint32_t n; uint32_t e[2 * K]; } node_t;
static node_t *hs; static size_t hcap, hcnt;
static uint64_t nhash(const node_t *a) { uint64_t h = 1469598103934665603ULL ^ a->n;
    for (uint32_t i = 0; i < 2 * a->n; i++) { h ^= a->e[i]; h *= 1099511628211ULL; } return h; }
static void hs_grow(void);
static void hs_insert(const node_t *a) {
    if (2 * (hcnt + 1) > hcap) hs_grow();
    size_t s = nhash(a) & (hcap - 1);
    while (hs[s].n) { if (hs[s].n == a->n && !memcmp(hs[s].e, a->e, 8 * a->n)) return; s = (s + 1) & (hcap - 1); }
    hs[s] = *a; hcnt++;
}
static void hs_grow(void) { node_t *o = hs; size_t oc = hcap; hcap = hcap ? 2 * hcap : (1 << 16);
    hs = calloc(hcap, sizeof(node_t)); hcnt = 0; for (size_t i = 0; i < oc; i++) if (o[i].n) hs_insert(&o[i]); free(o); }

/* ---------------- leaf ---------------- */
static int *tcount;
static int *invtab; /* inverse classes mod M' */
static void el_tcount(int x, int m, int sign, int onlynotdiv) {
    /* times with D | m (and, if onlynotdiv > 0, D not dividing onlynotdiv) */
    for (int k = 0; k < ndiv; k++) {
        int D = divs[k];
        if (D < 2 || m % D) continue;
        if (onlynotdiv && onlynotdiv % D == 0) continue;
        for (int t = toffD[k]; t < toffD[k + 1]; t++) if (kills_el(x, m, D, tS[t])) tcount[t] += sign;
    }
}
static int cmpe(const void *a, const void *b) {
    const uint32_t *x = a, *y = b;
    if (x[1] != y[1]) return x[1] < y[1] ? -1 : 1;
    return x[0] < y[0] ? -1 : x[0] > y[0];
}
static void canon_with(int u, const int *x, const int *m, int n, uint32_t *out) {
    for (int i = 0; i < n; i++) { out[2 * i] = (uint32_t)cls((long long)u * x[i], m[i]); out[2 * i + 1] = (uint32_t)m[i]; }
    qsort(out, n, 8, cmpe);
}
static int lexless(const uint32_t *a, const uint32_t *b, int n) {
    for (int i = 0; i < 2 * n; i++) if (a[i] != b[i]) return a[i] < b[i];
    return 0;
}
static void leaf(void) {
    leaves++;
    int n = 0, x[2 * K + 2], m[2 * K + 2];
    for (int i = 0; i < np; i++) {
        int lifted = 0;
        for (int j = 0; j < nitems; j++) if (islift(items[j], i)) { lifted = 1; break; }
        if (!lifted) { x[n] = px[i]; m[n] = pm[i]; n++; }
    }
    for (int j = 0; j < nitems; j++) { x[n] = items[j]; m[n] = M; n++; }
    /* deterministic order: precision desc, then x */
    for (int i = 1; i < n; i++) for (int j = i; j > 0 && (m[j - 1] < m[j] || (m[j - 1] == m[j] && x[j - 1] > x[j])); j--) {
        int t = x[j]; x[j] = x[j - 1]; x[j - 1] = t; t = m[j]; m[j] = m[j - 1]; m[j - 1] = t; }
    memset(tcount, 0, sizeof(int) * ntimes);
    for (int i = 0; i < n; i++) el_tcount(x[i], m[i], +1, 0);
    int changed = 1;
    while (changed) {
        changed = 0;
        for (int i = 0; i < n; i++) {
            if (!m[i]) continue;
            int vm = vpm(m[i]);
            int v = vp(x[i] % m[i], vm);
            int keep = 1; { int e = v + 1 < vm ? v + 1 : vm; for (int r = 0; r < e; r++) keep *= P; }
            int need = keep, anypriv = 0;
            for (int k = 0; k < ndiv; k++) {
                int D = divs[k];
                if (D < 2 || m[i] % D || need % D == 0) continue;
                for (int t = toffD[k]; t < toffD[k + 1]; t++)
                    if (tcount[t] == 1 && kills_el(x[i], m[i], D, tS[t])) { need = lcm(need, D); anypriv = 1; break; }
            }
            if (!anypriv) {
                /* private times with D | keep? check them too, for the drop rule */
                for (int k = 0; k < ndiv && !anypriv; k++) {
                    int D = divs[k];
                    if (D < 2 || m[i] % D) continue;
                    for (int t = toffD[k]; t < toffD[k + 1]; t++)
                        if (tcount[t] == 1 && kills_el(x[i], m[i], D, tS[t])) { anypriv = 1; break; }
                }
            }
            if (!anypriv && v == 0 && dropfree) { el_tcount(x[i], m[i], -1, 0); m[i] = 0; changed = 1; continue; }
            if (need < m[i]) {
                el_tcount(x[i], m[i], -1, need);
                x[i] = cls(x[i], need); m[i] = need; changed = 1;
            }
        }
    }
    { int k = 0; for (int i = 0; i < n; i++) if (m[i]) { x[k] = x[i]; m[k] = m[i]; k++; } n = k; }
    if (n == 0) { fprintf(stderr, "empty child?\n"); exit(4); }
    /* canonical form under units: min over orbit, restricted to u mapping a unit element of
       maximal precision L (= lcm of all precisions) to 1, if one exists */
    int L = 1; for (int i = 0; i < n; i++) L = lcm(L, m[i]);
    uint32_t best[2 * K + 2], tmp[2 * K + 2]; int have = 0, anyunit = 0;
    if (!nocanon) {
        for (int i = 0; i < n; i++) if (m[i] == L && gcd(x[i], L) == 1) {
            anyunit = 1;
            int u = inv_mod(x[i], L);
            canon_with(u, x, m, n, tmp);
            if (!have || lexless(tmp, best, n)) { memcpy(best, tmp, 8 * n); have = 1; }
        }
        if (!anyunit)
            for (int u = 1; 2 * u <= L || u == 1; u++) {
                if (gcd(u, L) != 1) continue;
                canon_with(u, x, m, n, tmp);
                if (!have || lexless(tmp, best, n)) { memcpy(best, tmp, 8 * n); have = 1; }
            }
    } else canon_with(1, x, m, n, best);
    node_t a; memset(&a, 0, sizeof a); a.n = n; memcpy(a.e, best, 8 * n);
    hs_insert(&a);
}

/* ---------------- DFS ---------------- */
static int nparel; /* total parent elements */
static int usebound = 0, usesym = 0; static long long nbound, npriv, nzero, nbudget;
static uint64_t *validw;
static int *plift[K], nplift[K];
static uint32_t *lmask; /* per class y: parents it lifts */
static int *stab, nstab, *stabs; static long long nsym;
static int cmp2(const void *a, const void *b) { const int *x = a, *y = b; return x[1] != y[1] ? x[1] - y[1] : x[0] - y[0]; }
static void compute_stab(void) {
    int base[2 * K], img[2 * K];
    for (int i = 0; i < np; i++) { base[2 * i] = px[i]; base[2 * i + 1] = pm[i]; }
    qsort(base, np, 8, cmp2);
    nstab = 0;
    for (int u = 1; u <= H || u == 1; u++) {
        if (gcd(u, M) != 1) continue;
        for (int i = 0; i < np; i++) { img[2 * i] = cls((long long)u * px[i], pm[i]); img[2 * i + 1] = pm[i]; }
        qsort(img, np, 8, cmp2);
        if (!memcmp(img, base, 8 * np)) stab[nstab++] = u;
    }
}
static long long maxdfs = 0;
static void dfs(int depth) {
    dfsn++;
    if (maxdfs && dfsn > maxdfs) {
        fprintf(stderr, "maxdfs reached: dfs %lld leaves %lld children %zu priv %lld zero %lld budget %lld\n", dfsn, leaves, hcnt, npriv, nzero, nbudget);
        exit(5);
    }
    uint64_t *on = once_ + (size_t)depth * W, *tw = twice_ + (size_t)depth * W;
    for (int j = 0; j < nitems; j++) {
        uint64_t *km = kmask + (size_t)items[j] * W; int ok = 0;
        for (int w = 0; w < W; w++) if (km[w] & on[w] & ~tw[w]) { ok = 1; break; }
        if (!ok) { npriv++; return; }
    }
    int bestT = -1, bestc = 1 << 30;
    int free_ = K - nitems - nparel;
    uint32_t Z = 0xFFFFFFFFu; /* parents that an added item can newly absorb (exact when free_ <= 0) */
    if (nitems && free_ <= 0) {
        int mc0, mw0; matching(&mc0, &mw0); free_ += mc0;
        if (free_ <= 0) {
            Z = 0;
            for (int i = 0; i < np; i++) if (mt_par[i] < 0) Z |= 1u << i;
            for (int changed = 1; changed; ) {
                changed = 0;
                for (int i = 0; i < np; i++) if (!((Z >> i) & 1) && mt_par[i] >= 0 && (lmask[items[mt_par[i]]] & Z)) { Z |= 1u << i; changed = 1; }
            }
        }
    }
    if (free_ <= 0) {
        /* only unforbidden lifts of parent elements in Z can still be added: count, per
           new time, those that kill it (same counts as scanning each time's killers,
           computed from the admissible items' kill lists instead) */
        static int *cz = NULL, *stamp = NULL, stampv = 0;
        if (!cz) { cz = calloc(nnew + 1, sizeof(int)); stamp = calloc(H + 1, sizeof(int)); }
        stampv++;
        for (int i = 0; i < np; i++) if ((Z >> i) & 1) for (int k = 0; k < nplift[i]; k++) {
            int y = plift[i][k];
            if (forb[y] || stamp[y] == stampv) continue;
            stamp[y] = stampv;
            for (int b = 0; b < nkilledby[y]; b++) cz[killedby[y][b]]++;
        }
        for (int w = 0; w < W && bestc; w++) {
            uint64_t unc = ~on[w];
            while (unc) {
                int bit = __builtin_ctzll(unc); unc &= unc - 1;
                int j = w * 64 + bit;
                if (j >= nnew) break;
                if (cz[j] < bestc) { bestc = cz[j]; bestT = j; if (!bestc) break; }
            }
        }
        memset(cz, 0, sizeof(int) * nnew);
        goto done;
    }
    for (int w = 0; w < W; w++) {
        uint64_t unc = ~on[w];
        while (unc) {
            int bit = __builtin_ctzll(unc); unc &= unc - 1;
            int j = w * 64 + bit;
            if (j >= nnew) break;
            int c = cnt[j];
            if (c < bestc) { bestc = c; bestT = j; if (!bestc) goto done; }
        }
    }
done:
    if (bestT < 0) { leaf(); return; }
    if (bestc == 0) { nzero++; return; }
    if (usebound) {
        /* capacity bound (LIFT_BOUND=1).  Further items split into those that absorb a
           parent element into the matching (at most a = #parent elements with an
           admissible lift killing an uncovered new time) and the others (at most
           f0 = K - nitems - nparel + mc new coordinates).  Every further item is an
           admissible class, so the uncovered new times (nu of them) can be killed
           only if  top_f0(coverage over all admissible y) + top_a(coverage over
           admissible y lifting some parent element) >= nu. */
        int nu = 0;
        static uint64_t U[4096];
        static int hall[4096], hlift[4096];
        for (int w = 0; w < W; w++) { U[w] = ~on[w] & validw[w]; nu += __builtin_popcountll(U[w]); }
        int cmaxall = 0;
        for (int y = 0; y <= H; y++) if (!forb[y]) {
            uint64_t *km = kmask + (size_t)y * W; int c = 0;
            for (int w = 0; w < W; w++) c += __builtin_popcountll(km[w] & U[w]);
            if (!c) continue;
            hall[c]++; if (lmask[y]) hlift[c]++;
            if (c > cmaxall) cmaxall = c;
        }
        int a = 0;
        for (int i = 0; i < np; i++) {
            int useful = 0;
            for (int k = 0; k < nplift[i] && !useful; k++) {
                int y = plift[i][k]; if (forb[y]) continue;
                uint64_t *km = kmask + (size_t)y * W;
                for (int w = 0; w < W; w++) if (km[w] & U[w]) { useful = 1; break; }
            }
            a += useful;
        }
        int mc = 0, mw = 0;
        if (nitems) matching(&mc, &mw);
        int f0 = K - nitems - nparel + mc; if (f0 < 0) f0 = 0;
        long tot = 0; int r0 = f0, r1 = a;
        for (int c = cmaxall; c >= 1; c--) {
            int t0 = hall[c] < r0 ? hall[c] : r0; tot += (long)t0 * c; r0 -= t0;
            int t1 = hlift[c] < r1 ? hlift[c] : r1; tot += (long)t1 * c; r1 -= t1;
            hall[c] = 0; hlift[c] = 0;
        }
        if (tot < nu) { nbound++; return; }
    }
    int s = bestT;
    int *fl = malloc(sizeof(int) * (nkillers[s] + 1)), nf = 0;
    /* root symmetry: units fixing the parent and the time s permute its killers;
       branch only on the smallest class of each orbit (others are still forbidden) */
    int nss = 0;
    if (depth == 0 && nstab > 1) {
        int D = tD[newlo + s], ts = tS[newlo + s];
        for (int k = 0; k < nstab; k++) if (cls((long long)stab[k] * ts, D) == ts) stabs[nss++] = stab[k];
    }
    for (int a = 0; a < nkillers[s]; a++) {
        int y = killers[s][a];
        if (forb[y]) continue;
        int skip = 0;
        for (int k = 0; k < nss && !skip; k++) if (cls((long long)stabs[k] * y, M) < y) skip = 1;
        if (skip) { nsym++; forb[y] = 1; fl[nf++] = y; for (int k = 0; k < nkilledby[y]; k++) cnt[killedby[y][k]]--; continue; }
        if (free_ <= 0 && !(lmask[y] & Z)) continue; /* would need an 18th coordinate */
        items[nitems++] = y;
        /* budget */
        int mc, mw, vs = 0;
        for (int j = 0; j < nitems; j++) vs += valM[items[j]];
        int ok = 1;
        if (nitems + nparel > K || vs >= E) {
            matching(&mc, &mw);
            if (nitems + nparel - mc > K) ok = 0;
            { int pv = 0; for (int i = 0; i < np; i++) pv += pval[i]; if (vs + pv - mw >= E) ok = 0; }
        } else {
            int pv = 0; for (int i = 0; i < np; i++) pv += pval[i];
            if (vs + pv >= E) { matching(&mc, &mw); if (vs + pv - mw >= E) ok = 0; }
        }
        if (!ok) nbudget++;
        if (ok) {
            uint64_t *km = kmask + (size_t)y * W, *on2 = once_ + (size_t)(depth + 1) * W, *tw2 = twice_ + (size_t)(depth + 1) * W;
            for (int w = 0; w < W; w++) { tw2[w] = tw[w] | (on[w] & km[w]); on2[w] = on[w] | km[w]; }
            dfs(depth + 1);
        }
        nitems--;
        forb[y] = 1; fl[nf++] = y;
        for (int k = 0; k < nkilledby[y]; k++) cnt[killedby[y][k]]--;
    }
    for (int a = nf - 1; a >= 0; a--) { int y = fl[a]; forb[y] = 0; for (int k = 0; k < nkilledby[y]; k++) cnt[killedby[y][k]]++; }
    free(fl);
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: lift3 p E M q [part nparts]\n"); return 1; }
    if (getenv("LIFT_KEEPFREE")) dropfree = 0;
    if (getenv("LIFT_NOCANON")) nocanon = 1;
    P = atoi(argv[1]); E = atoi(argv[2]); M0 = atoi(argv[3]); Q = atoi(argv[4]);
    int part = argc > 6 ? atoi(argv[5]) : 0, nparts = argc > 6 ? atoi(argv[6]) : 1;
    M = M0 * Q; H = M / 2;
    for (int d = 1; d <= M; d++) if (M % d == 0) divs[ndiv++] = d;
    /* times: old (D | M0) first, then new */
    toffD = malloc(sizeof(int) * (ndiv + 1));
    int cap = M + 2; tD = malloc(sizeof(int) * cap); tS = malloc(sizeof(int) * cap);
    /* order divisors: old ones first, keep toffD consistent with divs order */
    { int o[1024], k2 = 0; for (int k = 0; k < ndiv; k++) if (M0 % divs[k] == 0) o[k2++] = divs[k];
      for (int k = 0; k < ndiv; k++) if (M0 % divs[k]) o[k2++] = divs[k]; memcpy(divs, o, sizeof(int) * ndiv); }
    ntimes = 0; newlo = -1;
    for (int k = 0; k < ndiv; k++) {
        int D = divs[k]; toffD[k] = ntimes;
        if (M0 % D && newlo < 0) newlo = ntimes;
        if (D < 2) continue;
        for (int s = 1; 2 * s <= D; s++) if (gcd(s, D) == 1) { tD[ntimes] = D; tS[ntimes] = s; ntimes++; }
    }
    toffD[ndiv] = ntimes;
    if (newlo < 0) newlo = ntimes;
    nnew = ntimes - newlo;
    W = (nnew + 63) / 64; if (W == 0) W = 1;
    kmask = calloc((size_t)(H + 1) * W, 8);
    nkilledby = calloc(H + 1, sizeof(int)); killedby = calloc(H + 1, sizeof(int *));
    nkillers = calloc(nnew + 1, sizeof(int)); killers = calloc(nnew + 1, sizeof(int *));
    for (int y = 0; y <= H; y++) for (int j = 0; j < nnew; j++) {
        int t = newlo + j;
        if (kills_el(y, M, tD[t], tS[t])) { kmask[(size_t)y * W + (j >> 6)] |= 1ULL << (j & 63); nkilledby[y]++; nkillers[j]++; }
    }
    for (int y = 0; y <= H; y++) { killedby[y] = malloc(sizeof(int) * (nkilledby[y] + 1)); nkilledby[y] = 0; }
    for (int j = 0; j < nnew; j++) { killers[j] = malloc(sizeof(int) * (nkillers[j] + 1)); nkillers[j] = 0; }
    for (int y = 0; y <= H; y++) for (int j = 0; j < nnew; j++) if ((kmask[(size_t)y * W + (j >> 6)] >> (j & 63)) & 1) {
        killedby[y][nkilledby[y]++] = j; killers[j][nkillers[j]++] = y; }
    valM = malloc(sizeof(int) * (H + 1)); for (int y = 0; y <= H; y++) valM[y] = valel(y, M);
    invtab = calloc(H + 1, sizeof(int));
    for (int x = 1; x <= H; x++) if (gcd(x, M) == 1) {
        long long a = x, b = M, u0 = 1, u1 = 0;
        while (b) { long long qq = a / b, t = a - qq * b; a = b; b = t; t = u0 - qq * u1; u0 = u1; u1 = t; }
        invtab[x] = cls(u0, M);
    }
    if (M == 1) invtab[0] = 1;
    forb = calloc(H + 1, 1); cnt = calloc(nnew + 1, sizeof(int));
    once_ = calloc((size_t)(K + 3) * W, 8); twice_ = calloc((size_t)(K + 3) * W, 8);
    tcount = malloc(sizeof(int) * (ntimes + 1));
    if (getenv("LIFT_BOUND")) usebound = 1;
    if (getenv("LIFT_MAXDFS")) maxdfs = atoll(getenv("LIFT_MAXDFS"));
    lmask = calloc(H + 1, sizeof(uint32_t));
    stab = malloc(sizeof(int) * (H + 2)); stabs = malloc(sizeof(int) * (H + 2));
    if (getenv("LIFT_SYM")) usesym = 1;
    validw = calloc(W, 8); for (int j = 0; j < nnew; j++) validw[j >> 6] |= 1ULL << (j & 63);
    for (int i = 0; i < K; i++) plift[i] = malloc(sizeof(int) * (H + 1));
    hs_grow();

    static char line[16384]; long long idx = 0, npar = 0;
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '#' || line[0] == '\n') continue;
        if (idx++ % nparts != part) continue;
        npar++;
        if (getenv("LIFT_PROGRESS") && npar % atoi(getenv("LIFT_PROGRESS")) == 0) fprintf(stderr, "progress: parents %lld dfs %lld leaves %lld children %zu\n", npar, dfsn, leaves, hcnt);
        char *q = line; np = (int)strtol(q, &q, 10);
        for (int i = 0; i < np; i++) { px[i] = (int)strtol(q, &q, 10); pm[i] = (int)strtol(q, &q, 10); pval[i] = valel(px[i], pm[i]); }
        nparel = np;
        if (usesym) compute_stab(); else nstab = 1;
        memset(lmask, 0, sizeof(uint32_t) * (H + 1));
        for (int i = 0; i < np; i++) { nplift[i] = 0; for (int y = 0; y <= H; y++) if (islift(y, i)) { plift[i][nplift[i]++] = y; lmask[y] |= 1u << i; } }
        /* parents by val desc for the matching greedy */
        for (int i = 0; i < np; i++) porder[i] = i;
        for (int i = 1; i < np; i++) for (int j = i; j > 0 && pval[porder[j - 1]] < pval[porder[j]]; j--) { int t = porder[j]; porder[j] = porder[j - 1]; porder[j - 1] = t; }
        int pv = 0; for (int i = 0; i < np; i++) pv += pval[i];
        if (pv >= E) continue;
        for (int j = 0; j < nnew; j++) cnt[j] = nkillers[j];
        memset(once_, 0, 8 * W); memset(twice_, 0, 8 * W);
        nitems = 0;
        dfs(0);
    }
    fprintf(stderr, "lift3 p=%d E=%d M=%d->%d part %d/%d: parents %lld dfs %lld leaves %lld children %zu bound-cuts %lld priv %lld zero %lld budget %lld sym %lld\n",
            P, E, M0, M, part, nparts, npar, dfsn, leaves, hcnt, nbound, npriv, nzero, nbudget, nsym);
    for (size_t i = 0; i < hcap; i++) if (hs[i].n) {
        printf("%u", hs[i].n);
        for (uint32_t j = 0; j < hs[i].n; j++) printf(" %u %u", hs[i].e[2 * j], hs[i].e[2 * j + 1]);
        printf("\n");
    }
    return 0;
}
