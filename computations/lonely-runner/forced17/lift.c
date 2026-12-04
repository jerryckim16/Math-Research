/* lift.c -- level-by-level lifting of minimal covers ("survivor nodes").
 *
 * Part of the forced-divisor computation for LRC(17) (18 runners, threshold
 * 1/18); see notes/lonely-runner/forced-divisor17.md.  All code is ours.
 *
 * Objects.  M is the current modulus, p the prime of the target p^E.  A class
 * is r in [0, M/2] standing for {r, -r} mod M.  Class x kills time T (mod M)
 * iff 18 * |x T mod M|_sym < M.  val(x) = min(v_p(gcd(x, M)), E), with
 * gcd(0, M) = M.  A *node* at modulus M is a multiset C of at most 17 classes
 * such that every T in [0, M/2] is killed by some element of C, no element
 * can be removed keeping that property (minimal cover), sum val < E, and C is
 * *completable*: some multiset of 17 - |C| further gcd types g | M makes the
 * full gcd profile pass (V) sum val < E, (P) no prime of M divides all, and
 * (S) for every d | M, d >= 2: some coordinate is not divisible by d and
 * sum_{d not | x} gcd(x,d) * ceil(2d / (18 gcd(x,d))) >= d.
 *
 * Step.  Given the node list at M (one canonical representative per orbit of
 * the unit group of Z/M), and a prime q, write M' = qM.  For every survivor X
 * mod M' (a 17-multiset passing W, V, P, S mod M'), X mod M is a survivor mod
 * M and contains (up to a unit) a stored node C; this program enumerates, for
 * every C, all sets A' u B where A' lifts a subset of C (one lift per element
 * used) and B is a set of new classes, |C| + |B| <= 17, covering every T mod
 * M', by a depth-first search that branches on the killers of one uncovered T
 * (child j forbids killers 1..j-1).  The valuation budget counts every element
 * of C (lifted or not, unlifted ones at their valuation mod M, a lower bound)
 * plus B.  Each result is reduced to a minimal sub-cover, tested for
 * completability mod M', canonicalised (minimum over the unit group) and
 * printed.  The output, deduplicated, is the node list at M'.  If it is empty,
 * there is no survivor mod M', hence p^E | prod v for every primitive
 * counterexample (given LRC(m), m < 17, via the weighted shift lemma).
 *
 * Usage: lift p E M q [part nparts] < nodes_M > children_M'
 *   node lines: "n x1 x2 ... xn" (classes mod M, sorted).
 *   Root: M = 1 with the single node "1 0".
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define K 17
#define MAXM 70000
#define MAXW ((MAXM / 2 + 1 + 63) / 64)

static int P, E, M0, Q, M; /* M = Q * M0 */
static int H, W;           /* H = M/2, W = words for bitsets over T in [0,H] */
static uint64_t *killmask; /* (H+1) x W */
static int **killers;      /* per T: list of classes killing T */
static int *nkillers;
static int *valc;          /* val of class mod M */
static int *gcdc;          /* gcd(x, M) */
static int *inv;           /* inverse mod M for units, 0 otherwise */
static int ndiv, divs[512];
static int nprimes, primes[16];

static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a < 0 ? -a : a; }
static int ceil_div(int a, int b) { return (a + b - 1) / b; }
static int cls(long long x, int m) { x %= m; if (x < 0) x += m; return (int)(x <= m - x ? x : m - x); }
static int vpcap(int g, int p, int cap) { int e = 0; while (e < cap && g % p == 0) { g /= p; e++; } return e; }

/* ---------------- completability of a gcd profile mod M ---------------- */
static int cost_tab_d[512];
static int prof_ok(const int *g, int n) {
    for (int i = 0; i < nprimes; i++) {
        int l = primes[i], all = 1;
        for (int j = 0; j < n; j++) if (g[j] % l) { all = 0; break; }
        if (all) return 0;
    }
    for (int k = 0; k < ndiv; k++) {
        int d = divs[k];
        if (d < 2) continue;
        int c = 0, ne = 0;
        for (int j = 0; j < n; j++) if (g[j] % d) {
            ne = 1; int gg = gcd(g[j], d); c += gg * ceil_div(2 * d, 18 * gg);
        }
        if (!ne || c < d) return 0;
    }
    (void)cost_tab_d;
    return 1;
}
static int cprof[K + 1], cn;
static long long comp_nodes;
static int comp_rec(int start, int left, int budget) {
    if (++comp_nodes > 50000000LL) { fprintf(stderr, "completion search limit\n"); exit(3); }
    if (left == 0) return prof_ok(cprof, cn);
    for (int k = start; k < ndiv; k++) {
        int v = vpcap(divs[k], P, E);
        if (v > budget) continue;
        cprof[cn++] = divs[k];
        int r = comp_rec(k, left - 1, budget - v);
        cn--;
        if (r) return 1;
    }
    return 0;
}
/* simple memo: hash of sorted profile -> result */
#define CMEMO (1 << 20)
static uint64_t cm_key[CMEMO]; static signed char cm_val[CMEMO];
static int cm_prof[CMEMO][K + 1];
static int completable(const int *types, int n) {
    int t[K + 1];
    memcpy(t, types, n * sizeof(int));
    for (int i = 1; i < n; i++) for (int j = i; j > 0 && t[j - 1] > t[j]; j--) { int z = t[j]; t[j] = t[j - 1]; t[j - 1] = z; }
    uint64_t h = 1469598103934665603ULL;
    for (int i = 0; i < n; i++) { h ^= (uint64_t)t[i] + 0x9e37; h *= 1099511628211ULL; }
    h ^= (uint64_t)n; if (!h) h = 1;
    uint64_t s = h & (CMEMO - 1);
    while (cm_key[s]) {
        if (cm_key[s] == h && cm_prof[s][0] == n && !memcmp(cm_prof[s] + 1, t, n * sizeof(int))) return cm_val[s];
        s = (s + 1) & (CMEMO - 1);
    }
    int base = 0;
    for (int i = 0; i < n; i++) base += vpcap(t[i], P, E);
    int res;
    if (base >= E) res = 0;
    else {
        memcpy(cprof, t, n * sizeof(int)); cn = n;
        for (int i = n; i < K; i++) cprof[i] = 1;
        if (prof_ok(cprof, K)) res = 1;
        else { cn = n; comp_nodes = 0; res = comp_rec(0, K - n, E - 1 - base); }
    }
    static long long cm_used = 0;
    if (cm_used < CMEMO / 2) { cm_key[s] = h; cm_val[s] = (signed char)res; cm_prof[s][0] = n; memcpy(cm_prof[s] + 1, t, n * sizeof(int)); cm_used++; }
    return res;
}

/* ---------------- canonical form under the unit group ---------------- */
static int nunits, *units;
static int cmpint(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }
static void canon(const int *c, int n, int *out) {
    int best[K + 1], tmp[K + 1], have = 0;
    int anyunit = 0;
    for (int i = 0; i < n; i++) if (inv[c[i]]) { anyunit = 1; break; }
    int cnt = anyunit ? n : nunits;
    for (int a = 0; a < cnt; a++) {
        int u;
        if (anyunit) { if (!inv[c[a]]) continue; u = inv[c[a]]; }
        else u = units[a];
        for (int i = 0; i < n; i++) tmp[i] = cls((long long)u * c[i], M);
        qsort(tmp, n, sizeof(int), cmpint);
        int better = !have;
        if (have) for (int i = 0; i < n; i++) { if (tmp[i] != best[i]) { better = tmp[i] < best[i]; break; } }
        if (better) { memcpy(best, tmp, n * sizeof(int)); have = 1; }
    }
    memcpy(out, best, n * sizeof(int));
}

/* ---------------- output hash set ---------------- */
typedef struct { uint16_t n; uint16_t x[K]; } node_t;
static node_t *hs; static size_t hcap, hcnt;
static uint64_t nhash(const node_t *a) {
    uint64_t h = 1469598103934665603ULL ^ a->n;
    for (int i = 0; i < a->n; i++) { h ^= a->x[i]; h *= 1099511628211ULL; }
    return h;
}
static void hs_grow(void);
static int hs_insert(const node_t *a) {
    if (2 * (hcnt + 1) > hcap) hs_grow();
    size_t s = nhash(a) & (hcap - 1);
    while (hs[s].n) {
        if (hs[s].n == a->n && !memcmp(hs[s].x, a->x, a->n * sizeof(uint16_t))) return 0;
        s = (s + 1) & (hcap - 1);
    }
    hs[s] = *a; hcnt++;
    return 1;
}
static void hs_grow(void) {
    node_t *old = hs; size_t oc = hcap;
    hcap = hcap ? 2 * hcap : (1 << 16);
    hs = calloc(hcap, sizeof(node_t)); hcnt = 0;
    for (size_t i = 0; i < oc; i++) if (old[i].n) hs_insert(&old[i]);
    free(old);
}

/* ---------------- DFS ---------------- */
static int cn_parent, cpar[K + 1], cparval[K + 1];
static int lifts[K + 1][8], nlifts[K + 1];
static long long dfs_nodes, leaves, completable_leaves;

static int chosen[K + 1], nch;          /* chosen classes mod M (lifted or new) */
static int chosen_from[K + 1];          /* parent index or -1 for new */
static uint64_t cov[K + 2][MAXW];       /* coverage per depth */
static unsigned char forb_lift[K + 1][8];
static unsigned char *forb_new;
static int used_par[K + 1];

static int kills(int x, int T) { return (killmask[(size_t)x * W + (T >> 6)] >> (T & 63)) & 1; }

static void leaf(void) {
    leaves++;
    /* minimal sub-cover: drop elements, lowest val first, while coverage stays full */
    int keep[K + 1], nk = nch, ord[K + 1];
    for (int i = 0; i < nch; i++) { keep[i] = 1; ord[i] = i; }
    for (int i = 1; i < nch; i++) for (int j = i; j > 0 && valc[chosen[ord[j - 1]]] > valc[chosen[ord[j]]]; j--) { int z = ord[j]; ord[j] = ord[j - 1]; ord[j - 1] = z; }
    static int cntT[MAXM / 2 + 2];
    memset(cntT, 0, (H + 1) * sizeof(int));
    for (int i = 0; i < nch; i++) for (int T = 0; T <= H; T++) cntT[T] += kills(chosen[i], T);
    for (int a = 0; a < nch; a++) {
        int i = ord[a], x = chosen[i], ok = 1;
        for (int T = 0; T <= H; T++) if (cntT[T] == 1 && kills(x, T)) { ok = 0; break; }
        if (ok) { keep[i] = 0; nk--; for (int T = 0; T <= H; T++) cntT[T] -= kills(x, T); }
    }
    int c[K + 1], g[K + 1], n = 0, vs = 0;
    for (int i = 0; i < nch; i++) if (keep[i]) { c[n] = chosen[i]; g[n] = gcdc[chosen[i]]; vs += valc[chosen[i]]; n++; }
    if (vs >= E) return;
    if (!completable(g, n)) return;
    completable_leaves++;
    int cc[K + 1];
    canon(c, n, cc);
    node_t a; memset(&a, 0, sizeof a); a.n = (uint16_t)n;
    for (int i = 0; i < n; i++) a.x[i] = (uint16_t)cc[i];
    hs_insert(&a);
}

/* valsum: sum over parents (lifted: new val; unlifted: old val) + new elements */
static void dfs(int depth, int valsum, int nnew) {
    dfs_nodes++;
    uint64_t *cv = cov[depth];
    /* choose uncovered T with fewest candidates */
    int bestT = -1, bestc = 1 << 30;
    int slots = K - cn_parent - nnew;
    for (int w = 0; w < W; w++) {
        uint64_t unc = ~cv[w];
        while (unc) {
            int b = __builtin_ctzll(unc); unc &= unc - 1;
            int T = w * 64 + b;
            if (T > H) break;
            int c = 0;
            for (int i = 0; i < cn_parent && c < bestc; i++) if (!used_par[i])
                for (int k = 0; k < nlifts[i]; k++)
                    if (!forb_lift[i][k] && kills(lifts[i][k], T) && valsum - cparval[i] + valc[lifts[i][k]] < E) c++;
            if (slots > 0)
                for (int j = 0; j < nkillers[T] && c < bestc; j++) {
                    int x = killers[T][j];
                    if (!forb_new[x] && valsum + valc[x] < E) c++;
                }
            if (c < bestc) { bestc = c; bestT = T; if (c == 0) goto chosenT; }
        }
    }
chosenT:
    if (bestT < 0) { leaf(); return; }
    if (bestc == 0) return;
    int T = bestT;
    /* undo lists for forbids */
    int fl_i[64], fl_k[64], nfl = 0; int fn[MAXM / 2 + 2]; int nfn = 0;
    (void)fn;
    int *fnew = malloc(sizeof(int) * (nkillers[T] + 1));
    for (int i = 0; i < cn_parent; i++) if (!used_par[i])
        for (int k = 0; k < nlifts[i]; k++) {
            int y = lifts[i][k];
            if (forb_lift[i][k] || !kills(y, T)) continue;
            int nv = valsum - cparval[i] + valc[y];
            if (nv >= E) continue;
            used_par[i] = 1; chosen[nch] = y; chosen_from[nch] = i; nch++;
            for (int w = 0; w < W; w++) cov[depth + 1][w] = cv[w] | killmask[(size_t)y * W + w];
            dfs(depth + 1, nv, nnew);
            nch--; used_par[i] = 0;
            forb_lift[i][k] = 1; fl_i[nfl] = i; fl_k[nfl] = k; nfl++;
        }
    if (slots > 0)
        for (int j = 0; j < nkillers[T]; j++) {
            int x = killers[T][j];
            if (forb_new[x] || valsum + valc[x] >= E) continue;
            chosen[nch] = x; chosen_from[nch] = -1; nch++;
            for (int w = 0; w < W; w++) cov[depth + 1][w] = cv[w] | killmask[(size_t)x * W + w];
            dfs(depth + 1, valsum + valc[x], nnew + 1);
            nch--;
            forb_new[x] = 1; fnew[nfn++] = x;
        }
    for (int a = 0; a < nfl; a++) forb_lift[fl_i[a]][fl_k[a]] = 0;
    for (int a = 0; a < nfn; a++) forb_new[fnew[a]] = 0;
    free(fnew);
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: lift p E M q [part nparts]\n"); return 1; }
    P = atoi(argv[1]); E = atoi(argv[2]); M0 = atoi(argv[3]); Q = atoi(argv[4]);
    int part = argc > 6 ? atoi(argv[5]) : 0, nparts = argc > 6 ? atoi(argv[6]) : 1;
    M = Q * M0;
    if (M > MAXM) { fprintf(stderr, "M too large\n"); return 1; }
    H = M / 2; W = (H + 1 + 63) / 64;
    killmask = calloc((size_t)(H + 1) * W, sizeof(uint64_t));
    nkillers = calloc(H + 1, sizeof(int));
    killers = calloc(H + 1, sizeof(int *));
    for (int x = 0; x <= H; x++)
        for (int T = 0; T <= H; T++) {
            long long r = ((long long)x * T) % M; if (M - r < r) r = M - r;
            if (18 * r < M) { killmask[(size_t)x * W + (T >> 6)] |= 1ULL << (T & 63); nkillers[T]++; }
        }
    for (int T = 0; T <= H; T++) { killers[T] = malloc(sizeof(int) * (nkillers[T] + 1)); nkillers[T] = 0; }
    for (int x = 0; x <= H; x++) for (int T = 0; T <= H; T++) if (kills(x, T)) killers[T][nkillers[T]++] = x;
    valc = malloc(sizeof(int) * (H + 1)); gcdc = malloc(sizeof(int) * (H + 1)); inv = calloc(M + 1, sizeof(int));
    for (int x = 0; x <= H; x++) { gcdc[x] = gcd(x, M); valc[x] = vpcap(gcdc[x], P, E); }
    units = malloc(sizeof(int) * (H + 1)); nunits = 0;
    for (int x = 0; x <= H; x++) if (gcd(x, M) == 1) units[nunits++] = x;
    for (int x = 1; x <= H; x++) if (gcd(x, M) == 1) {
        long long a = x, b = M, u0 = 1, u1 = 0;   /* extended Euclid */
        while (b) { long long qq = a / b, t = a - qq * b; a = b; b = t; t = u0 - qq * u1; u0 = u1; u1 = t; }
        inv[x] = cls(u0, M);
    }
    if (M == 1) inv[0] = 1;
    for (int d = 1; d <= M; d++) if (M % d == 0) divs[ndiv++] = d;
    { int m = M; for (int l = 2; l <= m; l++) if (m % l == 0) { primes[nprimes++] = l; while (m % l == 0) m /= l; } }
    forb_new = calloc(H + 1, 1);
    hcap = 0; hs = NULL; hcnt = 0; hs_grow();

    char line[4096]; long long idx = 0, nparents = 0;
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '#' || line[0] == '\n') continue;
        if (idx++ % nparts != part) continue;
        nparents++;
        char *s = line; int n = (int)strtol(s, &s, 10);
        cn_parent = n;
        int fixed = -1;
        for (int i = 0; i < n; i++) {
            int r = (int)strtol(s, &s, 10);
            cpar[i] = r; cparval[i] = vpcap(r == 0 ? M0 : gcd(r, M0), P, E);
            /* lifts of class r mod M0 to classes mod M */
            nlifts[i] = 0;
            for (int k = 0; k < Q; k++) {
                int y = cls((long long)r + (long long)k * M0, M), dup = 0;
                for (int j = 0; j < nlifts[i]; j++) if (lifts[i][j] == y) dup = 1;
                if (!dup) lifts[i][nlifts[i]++] = y;
            }
        }
        /* symmetry: if Q | M0, units 1 + k M0 fix C mod M0 and permute the
           lifts of any element coprime to Q transitively: fix one such lift. */
        if (M0 % Q == 0)
            for (int i = 0; i < n; i++) if (gcd(cpar[i], Q) == 1) { fixed = i; break; }
        if (fixed >= 0) { lifts[fixed][0] = cls(cpar[fixed], M); nlifts[fixed] = 1; }
        int vs = 0; for (int i = 0; i < n; i++) vs += cparval[i];
        memset(forb_lift, 0, sizeof forb_lift); memset(used_par, 0, sizeof used_par);
        memset(cov[0], 0, sizeof(uint64_t) * W);
        nch = 0;
        if (vs < E) dfs(0, vs, 0);
    }
    fprintf(stderr, "lift p=%d E=%d M=%d->%d part %d/%d: parents %lld dfs %lld leaves %lld completable %lld children %zu\n",
            P, E, M0, M, part, nparts, nparents, dfs_nodes, leaves, completable_leaves, hcnt);
    for (size_t i = 0; i < hcap; i++) if (hs[i].n) {
        printf("%d", hs[i].n);
        for (int j = 0; j < hs[i].n; j++) printf(" %d", hs[i].x[j]);
        printf("\n");
    }
    return 0;
}
