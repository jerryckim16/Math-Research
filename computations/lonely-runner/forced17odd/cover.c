/* cover.c -- exact search "is there v in S(Mt) containing the node C?", by
 * domain splitting.  See notes/lonely-runner/forced-divisor17-odd.md, section 2.
 *
 * S(Mt): v in Z^17 with no lonely time in (1/Mt)Z (threshold 1/18) and
 * sum_i min(v_p(v_i), E) < E.  Only v mod Mt up to sign matters, so the
 * unknowns are 17 classes in [0, Mt/2].  A node C is a list of elements
 * (x mod m), m | Mt; "v contains C" as in forced-divisor17.md, section 1.
 *
 * State: variables with domains (sets of classes); `pool` further coordinates,
 * not yet distinguished, with the common domain pooldom.  A time t is
 * *covered* when the domain of some variable lies inside kill(t).
 * Branching on an uncovered time t with option variables i_1 < ... < i_k
 * (those whose domain meets kill(t); the pool counts as one option, last):
 * child j:  dom(i_j) &= kill(t),  dom(i_l) &= ~kill(t) for l < j.
 * Pool option: a new variable with domain pooldom & kill(t) is opened; after
 * it, pooldom &= ~kill(t) is NOT applied (later pool coordinates may kill t
 * too, harmlessly); in the "no option kills" direction there is no child.
 * Completeness: in a solution, take the first option (in this order) holding
 * a coordinate that kills t; pool coordinates are interchangeable.
 *
 * Pruning (all necessary conditions): empty domain; valuation lower bound
 * >= E; a time with no option; optional counting bound (COVER_COUNT=1, the
 * default): per denominator D, the uncovered times of D need
 * sum over variables of max |kill-set within dom| >= #uncovered.
 *
 * Usage: cover p E Mt [part nparts] < nodes      (node "0" = root)
 * Env: COVER_SPLIT=d   split at branching depth d into subtrees; with
 *      part/nparts only subtrees idx % nparts == part are searched;
 *      COVER_DONE=file  append "idx nodes result" per finished subtree and
 *      skip those listed (resume);  COVER_MAXNODES=n  give up (exit 3).
 * Output: "FEAS <node>" + witness line, or "INFEAS <node>"; stats on stderr.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define K 17
#define NTH 18
#define MAXW 64          /* Mt <= 8190 */
#define MAXD 64

static int p, E, Mt, H, nT, WC, WT, nD;
static int *Ts, *TD, *Tdi;        /* time: numerator, denominator, denominator index */
static int Dval[MAXD], Dcnt[MAXD];
static uint64_t *killC;           /* per time: classes killing it (WC words) */
static int *valc;
static uint64_t valge[K + 3][MAXW];
static int use_count = 1;
static long long maxnodes = 0;

static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static int symc(long long x, int m) { x %= m; if (x < 0) x += m; return (int)(2 * x <= m ? x : m - x); }

typedef struct {
    int n;                       /* opened variables */
    uint64_t dom[K][MAXW];
    int pool;
    uint64_t pooldom[MAXW];
    uint64_t cov[(1 << 13) / 64 + 1];
} st_t;

static long long nodes, leaves;
static int minval(const uint64_t *d) {
    for (int k = 0; k <= E; k++)
        for (int i = 0; i < WC; i++) if (d[i] & valge[k][i] & ~valge[k + 1][i]) return k;
    return E + 1;
}
static int empty(const uint64_t *d) { for (int i = 0; i < WC; i++) if (d[i]) return 0; return 1; }
static inline int meets(const uint64_t *d, const uint64_t *k) { for (int i = 0; i < WC; i++) if (d[i] & k[i]) return 1; return 0; }
static inline int inside(const uint64_t *d, const uint64_t *k) { for (int i = 0; i < WC; i++) if (d[i] & ~k[i]) return 0; return 1; }

/* valuation propagation; 0 on contradiction */
static int valprop(st_t *s) {
    for (;;) {
        int lb = 0, mv[K], pv = 0;
        for (int i = 0; i < s->n; i++) { mv[i] = minval(s->dom[i]); if (mv[i] > E) return 0; lb += mv[i]; }
        if (s->pool > 0) { pv = minval(s->pooldom); if (pv > E) return 0; lb += s->pool * pv; }
        if (lb >= E) return 0;
        int slack = E - 1 - lb, ch = 0;
        for (int i = 0; i < s->n; i++) {
            int lim = mv[i] + slack + 1;
            if (lim <= E) for (int w = 0; w < WC; w++) { uint64_t o = s->dom[i][w]; s->dom[i][w] &= ~valge[lim][w]; ch |= (o != s->dom[i][w]); }
        }
        if (s->pool > 0 && pv + slack + 1 <= E) for (int w = 0; w < WC; w++) s->pooldom[w] &= ~valge[pv + slack + 1][w];
        if (!ch) return 1;
    }
}
static void recover(st_t *s, int i) {   /* mark times covered by variable i */
    for (int t = 0; t < nT; t++) {
        if ((s->cov[t >> 6] >> (t & 63)) & 1) continue;
        if (inside(s->dom[i], killC + (size_t)t * WC)) s->cov[t >> 6] |= 1ULL << (t & 63);
    }
}
/* counting bound: 0 if some denominator cannot be covered */
static int countok(const st_t *s) {
    int unc[MAXD]; memset(unc, 0, sizeof(int) * nD);
    int any = 0;
    for (int t = 0; t < nT; t++) if (!((s->cov[t >> 6] >> (t & 63)) & 1)) { unc[Tdi[t]]++; any = 1; }
    if (!any) return 1;
    /* per variable and denominator: number of uncovered times of that
       denominator that some class of its domain could kill (upper bound on its
       contribution: the max over classes is <= the count of times it meets;
       we use the cheap bound min(#times met, per-class maximum Dcnt)) */
    int cap[MAXD]; memset(cap, 0, sizeof(int) * nD);
    for (int i = 0; i < s->n + (s->pool > 0); i++) {
        const uint64_t *d = i < s->n ? s->dom[i] : s->pooldom;
        int mult = i < s->n ? 1 : s->pool;
        int met[MAXD]; memset(met, 0, sizeof(int) * nD);
        for (int t = 0; t < nT; t++) if (!((s->cov[t >> 6] >> (t & 63)) & 1) && meets(d, killC + (size_t)t * WC)) met[Tdi[t]]++;
        for (int j = 0; j < nD; j++) cap[j] += mult * (met[j] < Dcnt[j] ? met[j] : Dcnt[j]);
    }
    for (int j = 0; j < nD; j++) if (cap[j] < unc[j]) return 0;
    return 1;
}

static int splitdepth = -1, part = 0, nparts = 1;
static long long subidx;
static FILE *donef; static char *doneset; static long long donecap;
static st_t *found;

static int solve(st_t *s, int depth);
static int enter(st_t *s, int depth) {
    if (depth == splitdepth) {
        long long id = subidx++;
        if (id % nparts != part) return 0;
        if (doneset && id < donecap && doneset[id]) return 0;
        long long n0 = nodes;
        splitdepth = -2;
        int r = solve(s, depth);
        splitdepth = depth;
        if (donef) { fprintf(donef, "%lld %lld %d\n", id, nodes - n0, r); fflush(donef); }
        return r;
    }
    return solve(s, depth);
}
static int solve(st_t *s, int depth) {
    for (;;) {
        nodes++;
        if (maxnodes && nodes > maxnodes) { fprintf(stderr, "cover: node limit\n"); exit(3); }
        if (!valprop(s)) return 0;
        for (int i = 0; i < s->n; i++) if (empty(s->dom[i])) return 0;
        int bt = -1, bc = 1 << 30;
        for (int t = 0; t < nT; t++) {
            if ((s->cov[t >> 6] >> (t & 63)) & 1) continue;
            const uint64_t *kc = killC + (size_t)t * WC;
            int c = 0;
            for (int i = 0; i < s->n; i++) c += meets(s->dom[i], kc);
            if (s->pool > 0 && meets(s->pooldom, kc)) c++;
            if (c < bc) { bc = c; bt = t; if (c <= 1) break; }
        }
        if (bt < 0) { leaves++; *found = *s; return 1; }
        if (bc == 0) return 0;
        if (use_count && !countok(s)) return 0;
        const uint64_t *kc = killC + (size_t)bt * WC;
        if (bc == 1) {                               /* forced */
            int i;
            for (i = 0; i < s->n; i++) if (meets(s->dom[i], kc)) break;
            if (i == s->n) { s->n++; s->pool--; memcpy(s->dom[i], s->pooldom, 8 * WC); }
            for (int w = 0; w < WC; w++) s->dom[i][w] &= kc[w];
            recover(s, i);
            continue;
        }
        for (int i = 0; i < s->n; i++) {
            if (!meets(s->dom[i], kc)) continue;
            st_t *c = malloc(sizeof(st_t)); *c = *s;
            for (int w = 0; w < WC; w++) c->dom[i][w] &= kc[w];
            recover(c, i);
            int r = enter(c, depth + 1);
            free(c);
            if (r) return 1;
            for (int w = 0; w < WC; w++) s->dom[i][w] &= ~kc[w];
            if (empty(s->dom[i])) return 0;
        }
        if (s->pool > 0 && meets(s->pooldom, kc)) {
            int i = s->n++; s->pool--;
            for (int w = 0; w < WC; w++) s->dom[i][w] = s->pooldom[w] & kc[w];
            recover(s, i);
            depth++;
            if (depth == splitdepth) return enter(s, depth);
            continue;
        }
        return 0;
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: cover p E Mt [part nparts] < nodes\n"); return 1; }
    p = atoi(argv[1]); E = atoi(argv[2]); Mt = atoi(argv[3]);
    if (argc >= 6) { part = atoi(argv[4]); nparts = atoi(argv[5]); }
    if (getenv("COVER_COUNT")) use_count = atoi(getenv("COVER_COUNT"));
    if (getenv("COVER_SPLIT")) splitdepth = atoi(getenv("COVER_SPLIT"));
    if (getenv("COVER_MAXNODES")) maxnodes = atoll(getenv("COVER_MAXNODES"));
    if (getenv("COVER_DONE")) {
        donecap = 1 << 26; doneset = calloc(donecap, 1);
        FILE *f = fopen(getenv("COVER_DONE"), "r");
        if (f) { long long id, nn; int r; while (fscanf(f, "%lld %lld %d", &id, &nn, &r) == 3) if (id < donecap) doneset[id] = 1; fclose(f); }
        donef = fopen(getenv("COVER_DONE"), "a");
    }
    H = Mt / 2; WC = (H + 1 + 63) / 64;
    if (WC > MAXW || Mt >= (1 << 13)) { fprintf(stderr, "Mt too large\n"); return 1; }
    Ts = malloc(sizeof(int) * (Mt + 1)); TD = malloc(sizeof(int) * (Mt + 1)); Tdi = malloc(sizeof(int) * (Mt + 1));
    for (int D = 2; D <= Mt; D++) if (Mt % D == 0) {
        if (nD >= MAXD) { fprintf(stderr, "too many divisors\n"); return 1; }
        Dval[nD] = D;
        for (int s = 1; 2 * s <= D; s++) if (gcd(s, D) == 1) { Ts[nT] = s; TD[nT] = D; Tdi[nT] = nD; nT++; }
        nD++;
    }
    WT = (nT + 63) / 64;
    killC = calloc((size_t)nT * WC, 8); valc = malloc(sizeof(int) * (H + 1));
    int vM = 0; for (int m = Mt; m % p == 0; m /= p) vM++;
    for (int y = 0; y <= H; y++) {
        int v = 0, z = y; if (z == 0) v = vM; else while (v < vM && z % p == 0) { z /= p; v++; }
        valc[y] = v < E ? v : E;
        for (int k = 0; k <= valc[y]; k++) valge[k][y >> 6] |= 1ULL << (y & 63);
        int cnt[MAXD]; memset(cnt, 0, sizeof cnt);
        for (int t = 0; t < nT; t++) {
            int r = (int)(((long long)y * Ts[t]) % TD[t]); if (2 * r > TD[t]) r = TD[t] - r;
            if (NTH * r < TD[t]) { killC[(size_t)t * WC + (y >> 6)] |= 1ULL << (y & 63); cnt[Tdi[t]]++; }
        }
        for (int j = 0; j < nD; j++) if (cnt[j] > Dcnt[j]) Dcnt[j] = cnt[j];
    }
    static char line[1 << 15];
    st_t *s = malloc(sizeof(st_t)); found = malloc(sizeof(st_t));
    long long npar = 0, nfeas = 0;
    while (fgets(line, sizeof line, stdin)) {
        char *q = line, *e;
        long n = strtol(q, &e, 10);
        if (e == q) continue;
        npar++; q = e;
        memset(s, 0, sizeof *s);
        s->n = (int)n; s->pool = K - (int)n;
        if (s->pool < 0) { fprintf(stderr, "node too large\n"); return 2; }
        for (int y = 0; y <= H; y++) s->pooldom[y >> 6] |= 1ULL << (y & 63);
        for (int i = 0; i < n; i++) {
            int x = (int)strtol(q, &q, 10), m = (int)strtol(q, &q, 10);
            if (Mt % m) { fprintf(stderr, "precision does not divide Mt\n"); return 2; }
            for (int y = 0; y <= H; y++) if (symc(y, m) == symc(x, m)) s->dom[i][y >> 6] |= 1ULL << (y & 63);
        }
        for (int i = 0; i < n; i++) recover(s, i);
        subidx = 0;
        int r = enter(s, 0);
        line[strcspn(line, "\n")] = 0;
        if (r) {
            nfeas++;
            printf("FEAS %s\n  witness:", line);
            for (int i = 0; i < K; i++) {
                const uint64_t *d = i < found->n ? found->dom[i] : found->pooldom;
                int mv = minval(d), y = -1;
                for (int z = 0; z <= H; z++) if (((d[z >> 6] >> (z & 63)) & 1) && valc[z] == mv) { y = z; break; }
                printf(" %d", y);
            }
            printf("\n");
        } else printf("INFEAS %s (part %d/%d, split %d: %lld subtrees)\n", line, part, nparts, splitdepth, subidx);
        fflush(stdout);
    }
    fprintf(stderr, "cover p=%d E=%d Mt=%d part %d/%d: parents %lld feasible %lld nodes %lld\n", p, E, Mt, part, nparts, npar, nfeas, nodes);
    return 0;
}
