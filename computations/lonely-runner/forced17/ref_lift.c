/* ref_lift.c -- independent re-implementation of one lifting step, for
 * checking lift3.c.  Same mathematics (see notes/lonely-runner/forced-divisor17.md
 * and the header of lift3.c), deliberately different code:
 *   - enumeration: item sets S = {y_1 < y_2 < ...} are generated in
 *     increasing order of the classes (lexicographic subset enumeration),
 *     not by branching on a time with forbidden lists;
 *   - pruning only by the three monotone necessary conditions
 *       (privacy)   each chosen item kills a new time that no other chosen
 *                   item kills,
 *       (reach)     every uncovered new time has a killer larger than the
 *                   last chosen item,
 *       (budget)    an optimistic bound inside the tree, the exact test at
 *                   the leaves (both monotone in S, so the leaves are exactly
 *                   the privacy-minimal budget-feasible covers);
 *   - exact budget: maximum matching count and maximum matching weight are
 *     computed separately by a dynamic programme over subsets of items;
 *   - reduction: cover counts recomputed from scratch for every element;
 *   - canonical form: minimum over the full orbit of units u mod L
 *     (1 <= u <= L/2), no shortcut.
 * Output: children at M' = qM, one per line, in full-orbit canonical form.
 * Usage: ref_lift p E M q [part nparts] < parents > children
 *        ref_lift canon p < nodes > nodes_in_full_orbit_canonical_form
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define K 17
#define MAXN (2 * K + 2)

static int p, E, M0, q, M, H;

static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static int lcm(int a, int b) { return a / gcd(a, b) * b; }
static int sym(long long x, int m) { x %= m; if (x < 0) x += m; return (int)(2 * x <= m ? x : m - x); }
static int vexp(int m) { int e = 0; while (m % p == 0) { m /= p; e++; } return e; }
static int val(int x, int m) {           /* min(v_p(x mod m), v_p(m), E) */
    int cap = vexp(m), e = 0;
    x %= m;
    if (x == 0) return cap < E ? cap : E;
    while (e < cap && x % p == 0) { x /= p; e++; }
    return e < E ? e : E;
}
static int kills(int x, int m, int s, int D) {
    if (m % D) return 0;
    int r = (int)(((long long)x * s) % D);
    if (2 * r > D) r = D - r;
    return 18 * r < D;
}

/* all times of M (D | M) */
static int nT, *Ts, *TD, *isnew, nNew, *newT;
static void make_times(void) {
    Ts = malloc(sizeof(int) * (M + 1)); TD = malloc(sizeof(int) * (M + 1)); isnew = malloc(sizeof(int) * (M + 1));
    nT = 0;
    for (int D = 2; D <= M; D++) if (M % D == 0)
        for (int s = 1; 2 * s <= D; s++) if (gcd(s, D) == 1) { Ts[nT] = s; TD[nT] = D; isnew[nT] = (M0 % D != 0); nT++; }
}

/* ---------- canonical form ---------- */
typedef struct { int n; int x[MAXN], m[MAXN]; } node;
static int cmp_pair(const void *a, const void *b) {
    const int *u = a, *v = b;
    if (u[1] != v[1]) return u[1] - v[1];
    return u[0] - v[0];
}
static void canon(node *c) {
    int L = 1;
    for (int i = 0; i < c->n; i++) L = lcm(L, c->m[i]);
    int best[2 * MAXN], cur[2 * MAXN], have = 0;
    for (int u = 1; u == 1 || 2 * u <= L; u++) {
        if (gcd(u, L) != 1) continue;
        for (int i = 0; i < c->n; i++) { cur[2 * i] = sym((long long)u * c->x[i], c->m[i]); cur[2 * i + 1] = c->m[i]; }
        qsort(cur, c->n, 2 * sizeof(int), cmp_pair);
        int less = !have;
        for (int i = 0; i < 2 * c->n && have; i++) if (cur[i] != best[i]) { less = cur[i] < best[i]; break; }
        if (less) { memcpy(best, cur, sizeof(int) * 2 * c->n); have = 1; }
    }
    for (int i = 0; i < c->n; i++) { c->x[i] = best[2 * i]; c->m[i] = best[2 * i + 1]; }
}
static void print_node(const node *c) {
    printf("%d", c->n);
    for (int i = 0; i < c->n; i++) printf(" %d %d", c->x[i], c->m[i]);
    printf("\n");
}
static int read_node(node *c) {
    static char line[1 << 15];
    while (fgets(line, sizeof line, stdin)) {
        char *s = line, *e;
        long n = strtol(s, &e, 10);
        if (e == s) continue;
        s = e; c->n = (int)n;
        for (int i = 0; i < n; i++) { c->x[i] = (int)strtol(s, &s, 10); c->m[i] = (int)strtol(s, &s, 10); }
        return 1;
    }
    return 0;
}

/* ---------- reduction ---------- */
static int *cover;
static void count_cover(const node *c) {
    memset(cover, 0, sizeof(int) * nT);
    for (int i = 0; i < c->n; i++) if (c->m[i])
        for (int t = 0; t < nT; t++) if (kills(c->x[i], c->m[i], Ts[t], TD[t])) cover[t]++;
}
static void reduce(node *c) {
    /* order: precision descending, then x ascending */
    for (int i = 0; i < c->n; i++) for (int j = i + 1; j < c->n; j++)
        if (c->m[j] > c->m[i] || (c->m[j] == c->m[i] && c->x[j] < c->x[i])) {
            int t = c->x[i]; c->x[i] = c->x[j]; c->x[j] = t; t = c->m[i]; c->m[i] = c->m[j]; c->m[j] = t; }
    int changed = 1;
    while (changed) {
        changed = 0;
        for (int i = 0; i < c->n; i++) {
            if (!c->m[i]) continue;
            count_cover(c);
            int m = c->m[i], x = c->x[i], vm = vexp(m), v;
            { int y = x % m; v = 0; if (y == 0) v = vm; else while (v < vm && y % p == 0) { y /= p; v++; } }
            int keep = 1; for (int r = 0; r < (v + 1 < vm ? v + 1 : vm); r++) keep *= p;
            int need = keep, npriv = 0;
            for (int t = 0; t < nT; t++) if (cover[t] == 1 && kills(x, m, Ts[t], TD[t])) { npriv++; need = lcm(need, TD[t]); }
            if (npriv == 0 && v == 0) { c->m[i] = 0; changed = 1; continue; }
            if (need < m) { c->x[i] = sym(x, need); c->m[i] = need; changed = 1; }
        }
    }
    int k = 0;
    for (int i = 0; i < c->n; i++) if (c->m[i]) { c->x[k] = c->x[i]; c->m[k] = c->m[i]; k++; }
    c->n = k;
}

/* ---------- output set (open addressing on canonical nodes) ---------- */
static node *tab; static size_t tcap, tcnt;
static unsigned long long hnode(const node *c) {
    unsigned long long h = 0xcbf29ce484222325ULL + (unsigned)c->n;
    for (int i = 0; i < c->n; i++) { h = (h ^ (unsigned)c->x[i]) * 0x100000001b3ULL; h = (h ^ (unsigned)c->m[i]) * 0x100000001b3ULL; }
    return h;
}
static int same(const node *a, const node *b) {
    if (a->n != b->n) return 0;
    for (int i = 0; i < a->n; i++) if (a->x[i] != b->x[i] || a->m[i] != b->m[i]) return 0;
    return 1;
}
static void tab_add(const node *c);
static void tab_resize(void) {
    node *old = tab; size_t oc = tcap;
    tcap = tcap ? tcap * 2 : 4096; tab = calloc(tcap, sizeof(node)); tcnt = 0;
    for (size_t i = 0; i < oc; i++) if (old[i].n) tab_add(&old[i]);
    free(old);
}
static void tab_add(const node *c) {
    if (4 * (tcnt + 1) > 3 * tcap) tab_resize();
    size_t s = hnode(c) % tcap;
    while (tab[s].n) { if (same(&tab[s], c)) return; s = (s + 1) % tcap; }
    tab[s] = *c; tcnt++;
}

/* ---------- the step ---------- */
static node par;
static int parval;
static int nY, *Y;                 /* candidate classes y in [0, H] killing some new time, ascending */
static int **kl, *nkl;             /* per y: new times it kills */
static int *maxkiller;             /* per time: largest killer class (new times only) */
static int *cnt;                   /* per time: number of chosen items killing it */
static int S[K + 1], nS;
static int liftable[K + 1];        /* per chosen item: bitmask of parent elements it lifts */
static long long nodes, nleaves;

static int lifts(int y, int i) { return sym(y, par.m[i]) == par.x[i]; }

/* max count and max weight of a matching items <-> parent elements (item j may take
   parent i iff it lifts it; weight = val of the parent), computed separately by a
   DP over parents whose state is the set of items already used; the table is
   copied per parent so that each parent is used at most once */
static void exact_matching(int *bc, int *bw) {
    int full = 1 << nS;
    static int dc[1 << K], dw[1 << K], nc[1 << K], nw[1 << K];
    for (int s = 0; s < full; s++) { dc[s] = -1; dw[s] = -1; }
    dc[0] = 0; dw[0] = 0;
    for (int i = 0; i < par.n; i++) {
        int vi = val(par.x[i], par.m[i]);
        memcpy(nc, dc, sizeof(int) * full); memcpy(nw, dw, sizeof(int) * full);
        for (int s = 0; s < full; s++) if (dc[s] >= 0) for (int j = 0; j < nS; j++)
            if (!((s >> j) & 1) && ((liftable[j] >> i) & 1)) {
                int t = s | (1 << j);
                if (dc[s] + 1 > nc[t]) nc[t] = dc[s] + 1;
                if (dw[s] + vi > nw[t]) nw[t] = dw[s] + vi;
            }
        memcpy(dc, nc, sizeof(int) * full); memcpy(dw, nw, sizeof(int) * full);
    }
    *bc = 0; *bw = 0;
    for (int s = 0; s < full; s++) { if (dc[s] > *bc) *bc = dc[s]; if (dw[s] > *bw) *bw = dw[s]; }
}

static int items_val(void) { int v = 0; for (int j = 0; j < nS; j++) v += val(S[j], M); return v; }

static int budget_optimistic(void) {
    /* upper bounds: count <= min(nS, #parents liftable by some item); weight <= sum over
       items of the largest val of a parent it lifts, and <= parval */
    int any = 0, wsum = 0;
    for (int j = 0; j < nS; j++) {
        any |= liftable[j];
        int best = 0;
        for (int i = 0; i < par.n; i++) if ((liftable[j] >> i) & 1) { int v = val(par.x[i], par.m[i]); if (v > best) best = v; }
        wsum += best;
    }
    int cmax = __builtin_popcount(any); if (cmax > nS) cmax = nS;
    int wmax = wsum < parval ? wsum : parval;
    return nS + par.n - cmax <= K && items_val() + parval - wmax < E;
}
static int budget_exact(void) {
    int c, w;
    exact_matching(&c, &w);
    return nS + par.n - c <= K && items_val() + parval - w < E;
}

static void emit(void) {
    node c; c.n = 0;
    for (int i = 0; i < par.n; i++) {
        int lifted = 0;
        for (int j = 0; j < nS; j++) if (lifts(S[j], i)) lifted = 1;
        if (!lifted) { c.x[c.n] = par.x[i]; c.m[c.n] = par.m[i]; c.n++; }
    }
    for (int j = 0; j < nS; j++) { c.x[c.n] = S[j]; c.m[c.n] = M; c.n++; }
    reduce(&c);
    canon(&c);
    tab_add(&c);
}

static int private_ok(void) {
    for (int j = 0; j < nS; j++) {
        int y = S[j], ok = 0;
        for (int a = 0; a < nkl[y] && !ok; a++) if (cnt[kl[y][a]] == 1) ok = 1;
        if (!ok) return 0;
    }
    return 1;
}

static void rec(int start) {
    nodes++;
    for (int a = start; a < nY; a++) {
        int y = Y[a];
        int newcover = 0;
        for (int b = 0; b < nkl[y]; b++) if (cnt[kl[y][b]] == 0) { newcover = 1; break; }
        if (!newcover) continue;                       /* y would have no private time */
        if (nS == K) break;
        S[nS] = y; liftable[nS] = 0;
        for (int i = 0; i < par.n; i++) if (lifts(y, i)) liftable[nS] |= 1 << i;
        nS++;
        for (int b = 0; b < nkl[y]; b++) cnt[kl[y][b]]++;
        if (private_ok() && budget_optimistic()) {
            int uncovered = 0, reach = 1;
            for (int a2 = 0; a2 < nNew; a2++) { int t = newT[a2]; if (cnt[t] == 0) { uncovered = 1; if (maxkiller[t] <= y) { reach = 0; break; } } }
            if (!uncovered) { if (budget_exact()) { nleaves++; emit(); } }
            else if (reach) rec(a + 1);
        }
        for (int b = 0; b < nkl[y]; b++) cnt[kl[y][b]]--;
        nS--;
    }
}

/* ---- mode 2 (default): branch on a time, forbidding earlier siblings ----
   At a node, take the uncovered new time with the fewest admissible killers
   (recounted from scratch; ties -> smallest time index).  Child j adds its j-th
   admissible killer and forbids killers 1..j-1 inside that subtree, so every
   item set is reached at most once, and every privacy-minimal budget-feasible
   cover exactly once.  Exact matching *count* (Kuhn's augmenting paths) at every
   node, optimistic weight bound inside, exact DP at the leaves. */
static int **kt, *nkt, *adm;       /* per new time: its killers; number not forbidden */
static unsigned char *forb;
static int km_item[K + 1], km_vis[K + 1];
static int kuhn_try(int i, int *mpar) {      /* parent i looks for an item */
    for (int j = 0; j < nS; j++) if (((liftable[j] >> i) & 1) && !km_vis[j]) {
        km_vis[j] = 1;
        if (km_item[j] < 0 || kuhn_try(km_item[j], mpar)) { km_item[j] = i; return 1; }
    }
    return 0;
}
static int max_count(void) {
    int c = 0, dummy = 0;
    for (int j = 0; j < nS; j++) km_item[j] = -1;
    for (int i = 0; i < par.n; i++) { memset(km_vis, 0, sizeof km_vis); c += kuhn_try(i, &dummy); }
    return c;
}
static int budget_inside(void) {
    if (nS + par.n - max_count() > K) return 0;
    int wsum = 0;
    for (int j = 0; j < nS; j++) {
        int best = 0;
        for (int i = 0; i < par.n; i++) if ((liftable[j] >> i) & 1) { int v = val(par.x[i], par.m[i]); if (v > best) best = v; }
        wsum += best;
    }
    int wmax = wsum < parval ? wsum : parval;
    return items_val() + parval - wmax < E;
}
/* When no coordinate is spare (|S| + |C| - count == 17), an added item must raise
   the maximum matching count, or the count condition fails for it and for every
   superset.  Then only such items are admissible: they are found by trying each
   unforbidden lift of a parent element with Kuhn's algorithm, and the branching
   time is chosen by the number of admissible killers. */
static int **plist, *nplist, *stampA, stampv, *cntA;
static void rec_time(void) {
    nodes++;
    if (!private_ok()) return;
    int bt = -1, bc = 1 << 30;
    int tight = (nS + par.n - max_count() >= K);
    unsigned char *okA = NULL;                 /* admissible items at this node (tight mode) */
    if (tight) {
        okA = calloc(H + 1, 1);
        int c0 = max_count();
        stampv++;
        for (int a = 0; a < nNew; a++) cntA[newT[a]] = 0;
        for (int i = 0; i < par.n; i++) for (int k = 0; k < nplist[i]; k++) {
            int y = plist[i][k];
            if (forb[y] || stampA[y] == stampv || stampA[y] == -stampv) continue;
            int inS = 0;
            for (int j = 0; j < nS; j++) if (S[j] == y) inS = 1;
            if (inS) { stampA[y] = -stampv; continue; }
            S[nS] = y; liftable[nS] = 0;
            for (int i2 = 0; i2 < par.n; i2++) if (lifts(y, i2)) liftable[nS] |= 1 << i2;
            nS++;
            int up = max_count() > c0;
            nS--;
            stampA[y] = up ? stampv : -stampv;
            if (up) { okA[y] = 1; for (int c = 0; c < nkl[y]; c++) cntA[kl[y][c]]++; }
        }
    }
    for (int a = 0; a < nNew; a++) {
        int t = newT[a];
        if (cnt[t]) continue;
        int c = tight ? cntA[t] : adm[t];
        if (c < bc) { bc = c; bt = t; }
    }
    if (bt < 0) { free(okA); if (budget_exact()) { nleaves++; emit(); } return; }
    if (bc == 0) { free(okA); return; }
    int *fl = malloc(sizeof(int) * (nkt[bt] + 1)), nf = 0;
    for (int b = 0; b < nkt[bt]; b++) {
        int y = kt[bt][b];
        if (forb[y]) continue;
        if (tight && !okA[y]) continue;   /* would need an 18th coordinate */
        S[nS] = y; liftable[nS] = 0;
        for (int i = 0; i < par.n; i++) if (lifts(y, i)) liftable[nS] |= 1 << i;
        nS++;
        for (int c = 0; c < nkl[y]; c++) cnt[kl[y][c]]++;
        if (budget_inside()) rec_time();
        for (int c = 0; c < nkl[y]; c++) cnt[kl[y][c]]--;
        nS--;
        forb[y] = 1; fl[nf++] = y; for (int c = 0; c < nkl[y]; c++) adm[kl[y][c]]--;
    }
    for (int b = 0; b < nf; b++) { forb[fl[b]] = 0; for (int c = 0; c < nkl[fl[b]]; c++) adm[kl[fl[b]][c]]++; }
    free(fl); free(okA);
}

int main(int argc, char **argv) {
    if (argc >= 3 && !strcmp(argv[1], "canon")) {
        p = atoi(argv[2]);
        node c;
        while (read_node(&c)) { canon(&c); print_node(&c); }
        return 0;
    }
    if (argc < 5) { fprintf(stderr, "usage: ref_lift p E M q [part nparts]\n"); return 1; }
    p = atoi(argv[1]); E = atoi(argv[2]); M0 = atoi(argv[3]); q = atoi(argv[4]);
    int part = argc >= 7 ? atoi(argv[5]) : 0, nparts = argc >= 7 ? atoi(argv[6]) : 1;
    M = M0 * q; H = M / 2;
    make_times();
    cover = malloc(sizeof(int) * (nT + 1)); cnt = calloc(nT + 1, sizeof(int));
    kl = malloc(sizeof(int *) * (H + 1)); nkl = calloc(H + 1, sizeof(int));
    maxkiller = malloc(sizeof(int) * (nT + 1));
    for (int t = 0; t < nT; t++) maxkiller[t] = -1;
    Y = malloc(sizeof(int) * (H + 1)); nY = 0;
    for (int y = 0; y <= H; y++) {
        kl[y] = malloc(sizeof(int) * (nT + 1));
        for (int t = 0; t < nT; t++) if (isnew[t] && kills(y, M, Ts[t], TD[t])) { kl[y][nkl[y]++] = t; maxkiller[t] = y; }
        if (nkl[y]) Y[nY++] = y;
    }
    newT = malloc(sizeof(int) * (nT + 1)); nNew = 0;
    for (int t = 0; t < nT; t++) if (isnew[t]) { newT[nNew++] = t; if (maxkiller[t] < 0) { fprintf(stderr, "time without killer\n"); return 2; } }
    kt = malloc(sizeof(int *) * (nT + 1)); nkt = calloc(nT + 1, sizeof(int));
    for (int t = 0; t < nT; t++) kt[t] = malloc(sizeof(int) * (H + 1));
    for (int y = 0; y <= H; y++) for (int b = 0; b < nkl[y]; b++) { int t = kl[y][b]; kt[t][nkt[t]++] = y; }
    forb = calloc(H + 1, 1); adm = malloc(sizeof(int) * (nT + 1)); for (int t = 0; t < nT; t++) adm[t] = nkt[t];
    int lexmode = getenv("REF_LEX") != NULL;
    plist = malloc(sizeof(int *) * K); nplist = calloc(K, sizeof(int));
    for (int i = 0; i < K; i++) plist[i] = malloc(sizeof(int) * (H + 1));
    stampA = calloc(H + 1, sizeof(int)); cntA = calloc(nT + 1, sizeof(int)); stampv = 0;
    long long idx = 0, npar = 0;
    while (read_node(&par)) {
        if (idx++ % nparts != part) continue;
        npar++;
        parval = 0;
        for (int i = 0; i < par.n; i++) parval += val(par.x[i], par.m[i]);
        if (parval >= E || par.n > K) { fprintf(stderr, "bad parent\n"); return 3; }
        nS = 0;
        for (int i = 0; i < par.n; i++) { nplist[i] = 0; for (int y = 0; y <= H; y++) if (lifts(y, i)) plist[i][nplist[i]++] = y; }
        if (lexmode) rec(0); else rec_time();
    }
    fprintf(stderr, "ref_lift p=%d E=%d M=%d->%d part %d/%d: parents %lld nodes %lld leaves %lld children %zu mode %s\n",
            p, E, M0, M, part, nparts, npar, nodes, nleaves, tcnt, lexmode ? "lex" : "time");
    for (size_t i = 0; i < tcap; i++) if (tab[i].n) print_node(&tab[i]);
    return 0;
}
