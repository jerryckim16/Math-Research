/* csp.c -- direct feasibility test "does some v in S(Mt) contain the node C?"
 * for every node C of a list at modulus M (M | Mt).  Independent of lift3.c
 * and ref_lift.c: no item sets, no minimal covers, no reduction, no canonical
 * forms.  See notes/lonely-runner/forced-divisor17.md, section 2 and 3.
 *
 * S(Mt) = vectors v in Z^17 with no lonely time in (1/Mt)Z and
 * sum_i min(v_p(v_i), E) < E.  C = n elements (x_i mod m_i), m_i | M.
 * "v contains C": an injection i -> coordinate with v_coord = +-x_i mod m_i.
 * So v mod Mt is: one lift of each element (a class y = +-x_i mod m_i in
 * [0, Mt/2]) plus 17 - n free classes.  The CSP: choose these 17 classes so
 * that every time s/D (D | Mt) is killed by one of them (18 |ys mod D|_sym < D)
 * and sum of min(v_p(y), v_p(Mt), E) < E.  (For a class y mod Mt this is a
 * lower bound for min(v_p(v_coord), E), so the CSP is a relaxation-free
 * restatement: infeasible  <=>  no v in S(Mt) contains C.)
 *
 * Search: binary branching "X = y" / "X != y" on an option (variable or free
 * pool, class y) killing the uncovered time with the fewest options;
 * propagation: empty domain -> fail, singleton domain -> assign, valuation
 * slack removes classes of too large valuation from every domain, a time with
 * no option -> fail.
 *
 * Output: per parent "FEAS <line>" (with a witness) or nothing; summary on stderr.
 * If every parent is infeasible and the list at M is complete (Lemma 1), then
 * S(Mt) is empty, so p^E | prod v for every counterexample.
 * Usage: csp p E M Mt [part nparts] < nodes_at_M
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define K 17
#define MAXW 20          /* words for class / time bitsets: Mt <= 2048 */

static int p, E, M, Mt, H, nT, WC, WT;
static int *Ts, *TD;
static uint64_t *killT;   /* per class y: bitset over times it kills (WT words) */
static uint64_t *killC;   /* per time t: bitset over classes killing it (WC words) */
static int *valc;         /* val of class y mod Mt */
static uint64_t valge[K + 2][MAXW]; /* classes with val >= k */

static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static int symc(long long x, int m) { x %= m; if (x < 0) x += m; return (int)(2 * x <= m ? x : m - x); }
static int vexp(int m) { int e = 0; while (m % p == 0) { m /= p; e++; } return e; }

typedef struct {
    int n;                       /* parent variables 0..n-1 */
    int asg[K];                  /* assigned class or -1 */
    uint64_t dom[K][MAXW];
    int pool;                    /* free coordinates left */
    int npc, pcls[K];            /* classes given to free coordinates so far */
    uint64_t pooldom[MAXW];
    uint64_t cov[MAXW];          /* covered times */
    int valsum;                  /* val of assigned classes */
} st_t;

static long long nodes;
static int pc(const uint64_t *a, int w) { int c = 0; for (int i = 0; i < w; i++) c += __builtin_popcountll(a[i]); return c; }
static int firstbit(const uint64_t *a, int w) { for (int i = 0; i < w; i++) if (a[i]) return i * 64 + __builtin_ctzll(a[i]); return -1; }
static int minval(const uint64_t *d) {
    for (int k = 0; k <= E; k++) {
        /* any class with val == k? val >= k and not val >= k+1 */
        for (int i = 0; i < WC; i++) if (d[i] & valge[k][i] & ~valge[k + 1][i]) return k;
    }
    return E + 1;
}
static void assign(st_t *s, int i, int y) {      /* i < n: parent var; i == -1: pool */
    if (i >= 0) s->asg[i] = y; else { s->pool--; s->pcls[s->npc++] = y; }
    for (int w = 0; w < WT; w++) s->cov[w] |= killT[(size_t)y * WT + w];
    s->valsum += valc[y];
}
/* returns 0 on contradiction */
static int propagate(st_t *s) {
    for (int changed = 1; changed; ) {
        changed = 0;
        int lb = s->valsum, mv[K];
        for (int i = 0; i < s->n; i++) if (s->asg[i] < 0) { mv[i] = minval(s->dom[i]); if (mv[i] > E) return 0; lb += mv[i]; }
        int pv = 0;
        if (s->pool > 0) { pv = minval(s->pooldom); if (pv > E) return 0; lb += s->pool * pv; }
        if (lb >= E) return 0;
        int slack = E - 1 - lb;
        for (int i = 0; i < s->n; i++) if (s->asg[i] < 0) {
            int lim = mv[i] + slack + 1;            /* classes with val >= lim are impossible */
            if (lim <= E) for (int w = 0; w < WC; w++) s->dom[i][w] &= ~valge[lim][w];
            int c = pc(s->dom[i], WC);
            if (c == 0) return 0;
            if (c == 1) { assign(s, i, firstbit(s->dom[i], WC)); changed = 1; }
        }
        if (s->pool > 0 && pv + slack + 1 <= E) for (int w = 0; w < WC; w++) s->pooldom[w] &= ~valge[pv + slack + 1][w];
    }
    return 1;
}
static int solve(st_t *s) {
  for (;;) {
    nodes++;
    if (!propagate(s)) return 0;
    int bt = -1, bc = 1 << 30;
    for (int t = 0; t < nT; t++) {
        if ((s->cov[t >> 6] >> (t & 63)) & 1) continue;
        const uint64_t *kc = killC + (size_t)t * WC;
        int c = 0;
        for (int i = 0; i < s->n; i++) if (s->asg[i] < 0) for (int w = 0; w < WC; w++) c += __builtin_popcountll(s->dom[i][w] & kc[w]);
        if (s->pool > 0) for (int w = 0; w < WC; w++) c += __builtin_popcountll(s->pooldom[w] & kc[w]);
        if (c < bc) { bc = c; bt = t; if (!c) return 0; }
    }
    if (bt < 0) return 1;            /* all times covered; the rest takes min-val classes */
    /* first option of time bt: a parent variable if any, else the pool */
    const uint64_t *kc = killC + (size_t)bt * WC;
    int vi = -2, y = -1;
    for (int i = 0; i < s->n && vi == -2; i++) if (s->asg[i] < 0)
        for (int w = 0; w < WC; w++) if (s->dom[i][w] & kc[w]) { vi = i; y = w * 64 + __builtin_ctzll(s->dom[i][w] & kc[w]); break; }
    if (vi == -2) for (int w = 0; w < WC; w++) if (s->pooldom[w] & kc[w]) { vi = -1; y = w * 64 + __builtin_ctzll(s->pooldom[w] & kc[w]); break; }
    st_t s2 = *s;
    assign(&s2, vi, y);
    if (solve(&s2)) { *s = s2; return 1; }
    if (vi >= 0) s->dom[vi][y >> 6] &= ~(1ULL << (y & 63));
    else s->pooldom[y >> 6] &= ~(1ULL << (y & 63));
  }
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: csp p E M Mt [part nparts] < nodes\n"); return 1; }
    p = atoi(argv[1]); E = atoi(argv[2]); M = atoi(argv[3]); Mt = atoi(argv[4]);
    int part = argc >= 7 ? atoi(argv[5]) : 0, nparts = argc >= 7 ? atoi(argv[6]) : 1;
    if (Mt % M) { fprintf(stderr, "M must divide Mt\n"); return 1; }
    H = Mt / 2;
    WC = (H + 1 + 63) / 64;
    Ts = malloc(sizeof(int) * (Mt + 1)); TD = malloc(sizeof(int) * (Mt + 1)); nT = 0;
    for (int D = 2; D <= Mt; D++) if (Mt % D == 0)
        for (int s = 1; 2 * s <= D; s++) if (gcd(s, D) == 1) { Ts[nT] = s; TD[nT] = D; nT++; }
    WT = (nT + 63) / 64;
    if (WC > MAXW || WT > MAXW) { fprintf(stderr, "Mt too large\n"); return 1; }
    killT = calloc((size_t)(H + 1) * WT, 8); killC = calloc((size_t)nT * WC, 8);
    valc = malloc(sizeof(int) * (H + 1));
    int vM = vexp(Mt);
    for (int y = 0; y <= H; y++) {
        int v = 0, z = y; if (z == 0) v = vM; else while (v < vM && z % p == 0) { z /= p; v++; }
        valc[y] = v < E ? v : E;
        for (int k = 0; k <= valc[y]; k++) valge[k][y >> 6] |= 1ULL << (y & 63);
        for (int t = 0; t < nT; t++) {
            int r = (int)(((long long)y * Ts[t]) % TD[t]); if (2 * r > TD[t]) r = TD[t] - r;
            if (18 * r < TD[t]) { killT[(size_t)y * WT + (t >> 6)] |= 1ULL << (t & 63); killC[(size_t)t * WC + (y >> 6)] |= 1ULL << (y & 63); }
        }
    }
    static char line[1 << 15];
    long long idx = 0, npar = 0, nfeas = 0;
    while (fgets(line, sizeof line, stdin)) {
        char *q = line, *e;
        long n = strtol(q, &e, 10);
        if (e == q) continue;
        if (idx++ % nparts != part) continue;
        npar++;
        q = e;
        st_t s; memset(&s, 0, sizeof s);
        s.n = (int)n; s.pool = K - (int)n;
        if (s.pool < 0) { fprintf(stderr, "node too large\n"); return 2; }
        for (int w = 0; w < WC; w++) s.pooldom[w] = ~0ULL;
        s.pooldom[WC - 1] = (H + 1) % 64 ? (1ULL << ((H + 1) % 64)) - 1 : ~0ULL;
        for (int i = 0; i < n; i++) {
            int x = (int)strtol(q, &q, 10), m = (int)strtol(q, &q, 10);
            if (Mt % m) { fprintf(stderr, "precision does not divide Mt\n"); return 2; }
            s.asg[i] = -1;
            for (int y = 0; y <= H; y++) if (symc(y, m) == symc(x, m)) s.dom[i][y >> 6] |= 1ULL << (y & 63);
            /* times killed by every lift: those with D | m that (x mod m) kills */
            for (int t = 0; t < nT; t++) if (m % TD[t] == 0) {
                int r = (int)(((long long)x * Ts[t]) % TD[t]); if (2 * r > TD[t]) r = TD[t] - r;
                if (18 * r < TD[t]) s.cov[t >> 6] |= 1ULL << (t & 63);
            }
        }
        if (solve(&s)) {
            nfeas++;
            printf("FEAS %s", line + 0);
            /* complete the witness: unassigned variables and free coordinates take a
               class of minimal valuation in their domain */
            int X[K], nx = 0;
            for (int i = 0; i < s.n; i++) {
                int y = s.asg[i];
                if (y < 0) { int mv = minval(s.dom[i]); for (int z = 0; z <= H; z++) if (((s.dom[i][z >> 6] >> (z & 63)) & 1) && valc[z] == mv) { y = z; break; } }
                X[nx++] = y;
            }
            for (int j = 0; j < s.npc; j++) X[nx++] = s.pcls[j];
            if (s.pool > 0) { int mv = minval(s.pooldom), y = -1;
                for (int z = 0; z <= H; z++) if (((s.pooldom[z >> 6] >> (z & 63)) & 1) && valc[z] == mv) { y = z; break; }
                for (int j = 0; j < s.pool; j++) X[nx++] = y; }
            printf("  witness:");
            for (int j = 0; j < nx; j++) printf(" %d", X[j]);
            printf("\n");
        }
    }
    fprintf(stderr, "csp p=%d E=%d M=%d Mt=%d part %d/%d: parents %lld feasible %lld nodes %lld\n",
            p, E, M, Mt, part, nparts, npar, nfeas, nodes);
    return 0;
}
