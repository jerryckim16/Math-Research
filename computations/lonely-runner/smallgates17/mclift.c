/* mclift.c -- lifting tree of minimal covers for the small gates q = 31, 53, 71
 * of LRC(17) (17 speeds, 18 runners, threshold 1/18).
 * All code is ours; the mathematics is in notes/lonely-runner/small-gates17.md.
 *
 * LEVELS.  N_j = q * 2^j.  A *class* mod N is y in [1, N/2] standing for {y,-y};
 * only classes with q not dividing y are used.  The *times* of N are
 * T = 1..floor(N/2) (t = T/N; t and -t are equivalent, t = 0 is excluded).
 * Class y kills T iff 18 * |yT mod N|_sym < N, i.e. ||yT/N|| < 1/18.
 * A *cover* at N is a set of at most 17 classes killing every time; C(N) is
 * the set of minimal covers (no proper subset is a cover).
 *
 * If v in Z^17 has no lonely time in (1/N)Z and q divides no v_i, then the
 * classes of the v_i mod N form a cover, so C(N) is never empty.  The gate
 * criterion is instead Lemma 2 of the note: the tree of OPEN nodes (not
 * closed by a witness, the shift lemma or the tight orbit) is empty at some
 * level ==> q | prod v_i for every counterexample.
 *
 * TREE.  For A' in C(2N), B = A' mod N is a cover at N.  Pi(A') is the set of
 * minimal subcovers C of B of maximal size and, among those, of smallest
 * canonical form canon(C) (canonical under the units mod N).  A' is a child of
 * every A in Pi(A').  Pi is equivariant: Pi(uA') = u Pi(A').  The program
 * visits one node per unit orbit: the children of a node are deduplicated by
 * their canonical forms.  Invariant (proved in the note): every orbit of
 * C(N_j) is visited exactly once.  So the per-level counts are the numbers of
 * unit orbits of C(N_j).
 *
 * CHILDREN of A (|A| = n, f = 17 - n free slots).  A' consists of lifts of
 * elements of A (class a mod N has the lifts a and N - a mod 2N), at least one
 * for each a, and of slot users: second lifts and extras (classes reducing
 * outside A).  A depth-first search covers the odd times of 2N: branch on an
 * uncovered odd time; candidate j is added and candidates 1..j are removed
 * from the available set (each cover is then reached exactly once).  When all
 * odd times are covered, every a without a lift receives one of its two lifts.
 *
 * Usage: mclift q j0 jmax dump [part nparts] < nodes_at_level_j0
 *   j0 = -1: start from the roots (all of C(q) up to units, generated here).
 *   dump = level whose nodes are printed ("n a1 ... an"), or -1.
 *   env MCLIFT_CHECK=1: brute-force check of every emitted child.
 *   env MCLIFT_NOPI=1:  drop the Pi test (every parent generates the child).
 *   env MCLIFT_NOSHIFT=1: no shift closure (all minimal covers; never ends).
 *   env MCLIFT_DUMPCLOSED=1: print the closed nodes of the dump level too.
 *   env MCLIFT_FERTILE=1: print the input nodes (level j0) that have a child.
 *
 * CLOSURE.  A node is *closed* (counted, not expanded, not printed) if the
 * shift test closed_at() below fires; see there.  This is the only place
 * where primitivity and LRC(m), m <= 16, enter.  A node is also closed by
 * the tight test tight_at() (needs H(17, N_j)); MCLIFT_NOTIGHT=1 disables it.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define K 17
#define MAXJ 12
typedef unsigned long long u64;
typedef struct { uint8_t n; uint16_t e[K]; } node_t;

static int q, jmax, dumplev, docheck, nopi, noshift, dumpclosed;
static long long nclosed[MAXJ + 2], ntight[MAXJ + 2]; static int notight, fertile, fertile_lev;
static long long cnt[MAXJ + 2], raw[MAXJ + 2], ndfs[MAXJ + 2], npi[MAXJ + 2], nties[MAXJ + 2];
static long long sizehist[MAXJ + 2][K + 1];

typedef struct {
    int N, H, W;      /* modulus, number of times, words per time bitset */
    u64 *km;          /* km[y*W..]: times killed by class y, y = 0..H */
    int *inv;         /* inverse class of a unit class, else 0 */
    /* as a child level (parent modulus Np = N/2 = H): */
    int HO, WO, CW;   /* odd times T = 2k+1 <= H; class bitset words (bits 0..H) */
    u64 *ko;          /* ko[y*WO..]: odd times killed by class y */
    u64 *killo;       /* killo[k*CW..]: valid classes killing odd time k */
    u64 *valid;       /* class bitset of valid classes */
    node_t *buf; size_t bcap;   /* children buffer */
} level_t;
static level_t L[MAXJ + 2];

static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static inline int cls(long long x, int N) { x %= N; if (x < 0) x += N; return (int)(2 * x <= N ? x : N - x); }
static int kills(int y, int T, int N) { int r = (int)(((long long)y * T) % N); if (N - r < r) r = N - r; return 18 * r < N; }

static void init_level(int j) {
    level_t *l = &L[j];
    int N = q << j; l->N = N; l->H = N / 2; l->W = (l->H + 63) / 64;
    l->km = calloc((size_t)(l->H + 1) * l->W, 8);
    for (int y = 1; y <= l->H; y++) for (int T = 1; T <= l->H; T++)
        if (kills(y, T, N)) l->km[(size_t)y * l->W + ((T - 1) >> 6)] |= 1ULL << ((T - 1) & 63);
    l->inv = calloc(l->H + 1, sizeof(int));
    for (int y = 1; y <= l->H; y++) if (gcd(y, N) == 1)
        for (int z = 1; z <= l->H; z++) if (cls((long long)y * z, N) == 1) { l->inv[y] = z; break; }
    l->HO = (l->H + 1) / 2; l->WO = (l->HO + 63) / 64; l->CW = (l->H + 64) / 64;
    l->ko = calloc((size_t)(l->H + 1) * l->WO, 8);
    l->killo = calloc((size_t)l->HO * l->CW, 8);
    l->valid = calloc(l->CW, 8);
    for (int y = 1; y <= l->H; y++) {
        if (y % q == 0) continue;
        l->valid[y >> 6] |= 1ULL << (y & 63);
        for (int k = 0; k < l->HO; k++) if (kills(y, 2 * k + 1, N)) {
            l->ko[(size_t)y * l->WO + (k >> 6)] |= 1ULL << (k & 63);
            l->killo[(size_t)k * l->CW + (y >> 6)] |= 1ULL << (y & 63);
        }
    }
    l->bcap = 64; l->buf = malloc(l->bcap * sizeof(node_t));
}

/* ---------- canonical form under the units mod N ---------- */
static void sort16(uint16_t *a, int n) {
    for (int i = 1; i < n; i++) { uint16_t x = a[i]; int j = i; while (j > 0 && a[j - 1] > x) { a[j] = a[j - 1]; j--; } a[j] = x; }
}
static int lexcmp(const uint16_t *a, const uint16_t *b, int n) {
    for (int i = 0; i < n; i++) if (a[i] != b[i]) return a[i] < b[i] ? -1 : 1;
    return 0;
}
/* canon: lexicographic minimum of sorted(u*A) over the units u = a^{-1}, a a
   unit element of A; if A has no unit element, over all units u. */
static void canon(int j, const uint16_t *a, int n, uint16_t *out) {
    level_t *l = &L[j]; int N = l->N, have = 0; uint16_t t[K + 1];
    for (int i = 0; i < n; i++) {
        int u = l->inv[a[i]]; if (!u) continue;
        for (int k = 0; k < n; k++) t[k] = (uint16_t)cls((long long)u * a[k], N);
        sort16(t, n);
        if (!have || lexcmp(t, out, n) < 0) { memcpy(out, t, 2 * n); have = 1; }
    }
    if (have) return;
    for (int u = 1; u <= l->H; u++) {
        if (!l->inv[u]) continue;
        for (int k = 0; k < n; k++) t[k] = (uint16_t)cls((long long)u * a[k], N);
        sort16(t, n);
        if (!have || lexcmp(t, out, n) < 0) { memcpy(out, t, 2 * n); have = 1; }
    }
}

/* ---------- brute-force checks ---------- */
static int is_cover(int j, const uint16_t *a, int n, int skip) {
    level_t *l = &L[j];
    for (int T = 1; T <= l->H; T++) {
        int ok = 0;
        for (int i = 0; i < n && !ok; i++) if (i != skip && kills(a[i], T, l->N)) ok = 1;
        if (!ok) return 0;
    }
    return 1;
}
static int is_minimal_cover(int j, const uint16_t *a, int n) {
    if (n > K || !is_cover(j, a, n, -1)) return 0;
    for (int i = 0; i < n; i++) { if (a[i] % q == 0 || a[i] < 1 || a[i] > L[j].H) return 0; if (is_cover(j, a, n, i)) return 0; }
    for (int i = 0; i < n; i++) for (int k = 0; k < i; k++) if (a[i] == a[k]) return 0;
    return 1;
}

/* ---------- child enumeration ---------- */
#define WMAX 128  /* words: enough for N_j <= 16000 */
typedef struct {
    u64 cov[WMAX / 2 + 1], tw[WMAX / 2 + 1]; /* odd times covered >= 1, >= 2 */
    u64 R[WMAX + 1], fl[WMAX + 1];           /* available classes; lifts of elements without a lift */
    u64 evx[WMAX / 2 + 1];                   /* times of N killed by the extras' reductions */
    int ns; uint16_t it[K + 2];
    int8_t nl[K];
    int used, nx; uint16_t X[K];
} frame_t;

/* context of the current parent */
static int cj;                 /* parent level */
static level_t *lp, *lc;       /* parent, child level */
static int pn, pf; static const uint16_t *pa;
static uint16_t ly[K][2];
static int16_t *owner[MAXJ + 2];
static u64 *privA;             /* pn x W: private times of a within A */
static u64 *liftmask;

static void fcopy(frame_t *d, const frame_t *s) {
    int WO = lc->WO, CW = lc->CW, W = lp->W;
    memcpy(d->cov, s->cov, 8 * WO); memcpy(d->tw, s->tw, 8 * WO);
    memcpy(d->R, s->R, 8 * CW); memcpy(d->fl, s->fl, 8 * CW);
    memcpy(d->evx, s->evx, 8 * W);
    d->ns = s->ns; memcpy(d->it, s->it, sizeof d->it); memcpy(d->nl, s->nl, sizeof d->nl);
    d->used = s->used; d->nx = s->nx; memcpy(d->X, s->X, sizeof d->X);
}
#define CLR(B, y) ((B)[(y) >> 6] &= ~(1ULL << ((y) & 63)))
#define TST(B, y) (((B)[(y) >> 6] >> ((y) & 63)) & 1)

static void exhausted(frame_t *F) {
    for (int w = 0; w < lc->CW; w++) F->R[w] &= liftmask[w];
    for (int a = 0; a < pn; a++) if (F->nl[a]) { CLR(F->R, ly[a][0]); CLR(F->R, ly[a][1]); }
}
/* returns the reduction x if y is an extra, else 0 */
static int add_item(frame_t *F, int y) {
    const u64 *k = lc->ko + (size_t)y * lc->WO;
    for (int w = 0; w < lc->WO; w++) { F->tw[w] |= F->cov[w] & k[w]; F->cov[w] |= k[w]; }
    F->it[F->ns++] = (uint16_t)y; CLR(F->R, y);
    int a = owner[cj][y], x = 0;
    if (a >= 0) {
        if (F->nl[a] == 0) {
            F->nl[a] = 1; CLR(F->fl, ly[a][0]); CLR(F->fl, ly[a][1]);
            if (F->used == pf) { CLR(F->R, ly[a][0]); CLR(F->R, ly[a][1]); }
        } else { F->nl[a] = 2; F->used++; if (F->used == pf) exhausted(F); }
    } else {
        x = cls(y, lp->N);
        const u64 *kx = lp->km + (size_t)x * lp->W;
        for (int w = 0; w < lp->W; w++) F->evx[w] |= kx[w];
        int dup = 0; for (int i = 0; i < F->nx; i++) if (F->X[i] == x) dup = 1;
        if (!dup) F->X[F->nx++] = (uint16_t)x; else x = 0;
        F->used++; if (F->used == pf) exhausted(F);
    }
    return x;
}

/* Pi test after adding the extra reduction x (the last of F->X): no minimal
   subcover C of B = A + X containing x may be larger than A, or of the same
   size with a smaller canonical form.  Returns 1 if A is still admissible. */
static int pb_n, pb_x; static uint16_t pb_e[2 * K]; static const u64 *pb_k[2 * K];
static int pi_bad;
static void pi_rec(int i, uint32_t present) {
    if (pi_bad) return;
    int W = lp->W;
    if (i == pb_n) {
        /* minimal? */
        int m = 0; uint16_t c[2 * K];
        for (int e = 0; e < pb_n; e++) if ((present >> e) & 1) {
            int priv = 0;
            for (int w = 0; w < W && !priv; w++) {
                u64 o = 0; for (int g = 0; g < pb_n; g++) if (g != e && ((present >> g) & 1)) o |= pb_k[g][w];
                if (pb_k[e][w] & ~o) priv = 1;
            }
            if (!priv) return;
            c[m++] = pb_e[e];
        }
        if (m > pn) { pi_bad = 1; return; }
        if (m == pn) {
            uint16_t cc[K + 1]; canon(cj, c, m, cc);
            int r = lexcmp(cc, pa, pn);
            if (r < 0) pi_bad = 1; else if (r == 0) nties[cj + 1]++;
        }
        return;
    }
    if (i != pb_x) {
        /* delete i if the rest still covers */
        uint32_t p2 = present & ~(1u << i); int ok = 1;
        for (int w = 0; w < W && ok; w++) {
            u64 o = 0; for (int g = 0; g < pb_n; g++) if ((p2 >> g) & 1) o |= pb_k[g][w];
            u64 full = (w == W - 1 && (lp->H & 63)) ? ((1ULL << (lp->H & 63)) - 1) : ~0ULL;
            if (o != full) ok = 0;
        }
        if (ok) pi_rec(i + 1, p2);
    }
    pi_rec(i + 1, present);
}
static int pi_ok(const frame_t *F) {
    int W = lp->W;
    if (nopi) return 1;
    /* quick exit: if no a in A loses all its private times to X, every subcover
       containing an extra contains A, so it is not minimal */
    int any = 0;
    for (int a = 0; a < pn && !any; a++) {
        int priv = 0;
        for (int w = 0; w < W && !priv; w++) if (privA[(size_t)a * W + w] & ~F->evx[w]) priv = 1;
        if (!priv) any = 1;
    }
    if (!any) return 1;
    npi[cj + 1]++;
    pb_n = 0;
    for (int a = 0; a < pn; a++) { pb_e[pb_n] = pa[a]; pb_k[pb_n++] = lp->km + (size_t)pa[a] * W; }
    for (int i = 0; i < F->nx; i++) { pb_e[pb_n] = F->X[i]; pb_k[pb_n++] = lp->km + (size_t)F->X[i] * W; }
    pb_x = pb_n - 1; pi_bad = 0;
    pi_rec(0, (1u << pb_n) - 1);
    return !pi_bad;
}

static void emit(int jc, const uint16_t *a, int n) {
    level_t *l = &L[jc];
    static size_t used_[MAXJ + 2];
    (void)used_;
    if (docheck && !is_minimal_cover(jc, a, n)) { fprintf(stderr, "CHECK FAILED: child is not a minimal cover:"); for (int i = 0; i < n; i++) fprintf(stderr, " %d", a[i]); fprintf(stderr, " parent:"); for (int i = 0; i < pn; i++) fprintf(stderr, " %d", pa[i]); fprintf(stderr, " cover=%d\n", is_cover(jc, a, n, -1)); exit(3); }
    if (raw[jc] == (long long)l->bcap) { }
}
static size_t nbuf[MAXJ + 2];
static void push_child(int jc, const uint16_t *a, int n) {
    level_t *l = &L[jc];
    emit(jc, a, n);
    if (nbuf[jc] == l->bcap) { l->bcap *= 2; l->buf = realloc(l->buf, l->bcap * sizeof(node_t)); if (!l->buf) { fprintf(stderr, "oom\n"); exit(2); } }
    node_t *c = &l->buf[nbuf[jc]++]; memset(c, 0, sizeof *c); c->n = (uint8_t)n;
    canon(jc, a, n, c->e);
    raw[jc]++;
}

static void dfs(frame_t *F) {
    int WO = lc->WO, CW = lc->CW, W = lp->W;
    ndfs[cj + 1]++;
    /* forced lifts: an element without a lift and with one lift unavailable */
    for (int changed = 1; changed; ) {
        changed = 0;
        for (int a = 0; a < pn; a++) if (F->nl[a] == 0) {
            int b0 = (int)TST(F->R, ly[a][0]), b1 = (int)TST(F->R, ly[a][1]);
            if (!b0 && !b1) return;
            if (b0 != b1) { add_item(F, b0 ? ly[a][0] : ly[a][1]); changed = 1; }
        }
    }
    /* privacy: every item needs a private time in the final cover */
    for (int i = 0; i < F->ns; i++) {
        int y = F->it[i], ok = 0; const u64 *k = lc->ko + (size_t)y * WO;
        for (int w = 0; w < WO && !ok; w++) if (k[w] & ~F->tw[w]) ok = 1;
        if (ok) continue;
        int a = owner[cj][y];
        if (a >= 0 && F->nl[a] == 1)
            for (int w = 0; w < W && !ok; w++) if (privA[(size_t)a * W + w] & ~F->evx[w]) ok = 1;
        if (!ok) return;
    }
    /* choose an uncovered odd time: fewest free-lift candidates, then fewest candidates */
    int best = -1, b1 = 1 << 30, b2 = 1 << 30;
    u64 holes[WMAX / 2 + 1]; int nholes = 0;
    for (int w = 0; w < WO; w++) {
        holes[w] = 0;
        u64 unc = ~F->cov[w];
        if (w == WO - 1 && (lc->HO & 63)) unc &= (1ULL << (lc->HO & 63)) - 1;
        while (unc) {
            int b = __builtin_ctzll(unc); unc &= unc - 1; int k = w * 64 + b;
            const u64 *kk = lc->killo + (size_t)k * CW; int c1 = 0, c2 = 0;
            for (int z = 0; z < CW; z++) { u64 r = kk[z] & F->R[z]; c2 += __builtin_popcountll(r); c1 += __builtin_popcountll(r & F->fl[z]); }
            if (!c2) return;
            if (!c1) { holes[w] |= 1ULL << b; nholes++; }
            if (c1 < b1 || (c1 == b1 && c2 < b2)) { b1 = c1; b2 = c2; best = k; }
        }
    }
    if (best < 0) {
        /* all odd times covered: one lift for every element without a lift */
        int un[K], r = 0;
        for (int a = 0; a < pn; a++) if (F->nl[a] == 0) {
            int ok = 0;
            for (int w = 0; w < W && !ok; w++) if (privA[(size_t)a * W + w] & ~F->evx[w]) ok = 1;
            if (!ok) return;
            un[r++] = a;
        }
        uint16_t c[K + 2]; int n0 = F->ns;
        if (n0 + r > K) { fprintf(stderr, "internal: size\n"); exit(4); }
        memcpy(c, F->it, 2 * n0);
        for (int m = 0; m < (1 << r); m++) {
            /* the added lifts kill odd times too: re-check the privacy of the items */
            u64 cv[WMAX / 2 + 1], t2[WMAX / 2 + 1];
            memcpy(cv, F->cov, 8 * WO); memcpy(t2, F->tw, 8 * WO);
            for (int i = 0; i < r; i++) {
                c[n0 + i] = ly[un[i]][(m >> i) & 1];
                const u64 *k = lc->ko + (size_t)c[n0 + i] * WO;
                for (int w = 0; w < WO; w++) { t2[w] |= cv[w] & k[w]; cv[w] |= k[w]; }
            }
            int good = 1;
            for (int i = 0; i < n0 && good; i++) {
                int y = F->it[i], ok = 0; const u64 *k = lc->ko + (size_t)y * WO;
                for (int w = 0; w < WO && !ok; w++) if (k[w] & ~t2[w]) ok = 1;
                if (ok) continue;
                int a = owner[cj][y];
                if (a >= 0 && F->nl[a] == 1)
                    for (int w = 0; w < W && !ok; w++) if (privA[(size_t)a * W + w] & ~F->evx[w]) ok = 1;
                if (!ok) good = 0;
            }
            if (good) push_child(cj + 1, c, n0 + r);
        }
        return;
    }
    if (nholes && F->used >= pf) return;
    int slots = pf - F->used;
    /* candidates: free lifts first, then slot users */
    const u64 *kk = lc->killo + (size_t)best * CW;
    u64 Rcur[WMAX + 1]; memcpy(Rcur, F->R, 8 * CW);
    frame_t G;
    for (int pass = 0; pass < 2; pass++) {
        if (pass == 1 && slots <= 0) break;
        for (int z = 0; z < CW; z++) {
            u64 c = kk[z] & F->R[z] & (pass == 0 ? F->fl[z] : ~F->fl[z]);
            while (c) {
                int b = __builtin_ctzll(c); c &= c - 1; int y = z * 64 + b;
                CLR(Rcur, y);
                if (pass == 1 && slots == 1 && nholes) {
                    /* the last slot user must kill every hole */
                    const u64 *k = lc->ko + (size_t)y * WO; int ok = 1;
                    for (int w = 0; w < WO && ok; w++) if (holes[w] & ~k[w]) ok = 0;
                    if (!ok) continue;
                }
                fcopy(&G, F); memcpy(G.R, Rcur, 8 * CW);
                int x = add_item(&G, y);
                if (x && !pi_ok(&G)) continue;
                dfs(&G);
            }
        }
    }
}

static int cmpnode(const void *a, const void *b) {
    const node_t *x = a, *y = b;
    if (x->n != y->n) return x->n < y->n ? -1 : 1;
    return lexcmp(x->e, y->e, x->n);
}

static void visit(int j, const node_t *A);

static size_t expand(int j, const node_t *A) {
    /* children of A (level j) into L[j+1].buf, deduplicated; then recurse */
    int jc = j + 1;
    cj = j; lp = &L[j]; lc = &L[jc];
    pn = A->n; pf = K - pn; pa = A->e;
    int W = lp->W, CW = lc->CW, WO = lc->WO, Np = lp->N;
    if (lc->CW > WMAX || lp->W > WMAX / 2) { fprintf(stderr, "level too large\n"); exit(2); }
    u64 *priv = malloc((size_t)pn * W * 8), *lm = calloc(CW, 8);
    privA = priv; liftmask = lm;
    for (int a = 0; a < pn; a++) for (int w = 0; w < W; w++) {
        u64 o = 0; for (int g = 0; g < pn; g++) if (g != a) o |= lp->km[(size_t)pa[g] * W + w];
        priv[(size_t)a * W + w] = lp->km[(size_t)pa[a] * W + w] & ~o;
    }
    frame_t F; memset(&F, 0, sizeof F);
    for (int a = 0; a < pn; a++) {
        ly[a][0] = pa[a]; ly[a][1] = (uint16_t)(Np - pa[a]);
        for (int b = 0; b < 2; b++) { int y = ly[a][b]; owner[j][y] = (int16_t)a; lm[y >> 6] |= 1ULL << (y & 63); }
    }
    memcpy(F.fl, lm, 8 * CW);
    for (int w = 0; w < CW; w++) F.R[w] = pf > 0 ? lc->valid[w] : lm[w];
    (void)WO;
    nbuf[jc] = 0;
    dfs(&F);
    for (int a = 0; a < pn; a++) { owner[j][ly[a][0]] = -1; owner[j][ly[a][1]] = -1; }
    free(priv); free(lm);
    /* deduplicate by canonical form */
    size_t nb = nbuf[jc];
    if (nb > 1) qsort(lc->buf, nb, sizeof(node_t), cmpnode);
    size_t u = 0;
    for (size_t i = 0; i < nb; i++) if (i == 0 || cmpnode(&lc->buf[i], &lc->buf[u - 1])) lc->buf[u++] = lc->buf[i];
    if (!u) return 0;
    /* recurse on a private copy (the buffer is reused below this level only) */
    node_t *mine = malloc(u * sizeof(node_t)); memcpy(mine, lc->buf, u * sizeof(node_t));
    for (size_t i = 0; i < u; i++) visit(jc, &mine[i]);
    free(mine);
    return u;
}

/* Shift closure.  Let d = 2^e, e = 1..j (d divides N_j), and
   cost_d(x) = g * ceil(2d / (18 g)) for g = gcd(x, d) < d, cost_d(x) = 0 if d | x.
   Let v in Z^17 have the classes of A at n distinct coordinates.  If
   sum_i cost_d(v_i) < d, then either d divides every v_i (v is not primitive)
   or Lemma NG applies (v has a lonely time, given LRC(m) for m <= 16).
   cost_d(v_i) depends only on min(v_2(v_i), j).  The node is *closed* if for
   every choice of these 2-adic types for the 17 - n free coordinates some
   d = 2^e has cost sum < d.  Returns 1 if closed. */
static int cost_d(int x, int d) { int g = gcd(x % d, d); if (g == d) return 0; return g * ((2 * d + 18 * g - 1) / (18 * g)); }
static int closed_at(int j, const node_t *A) {
    if (noshift || j == 0) return 0;
    int base[MAXJ + 2], f = K - A->n, t[K + 1];
    for (int e = 1; e <= j; e++) { base[e] = 0; for (int i = 0; i < A->n; i++) base[e] += cost_d(A->e[i], 1 << e); }
    /* free types t[0] <= t[1] <= ... in 0..j */
    for (int i = 0; i < f; i++) t[i] = 0;
    for (;;) {
        int ok = 1;
        for (int e = 1; e <= j && ok; e++) {
            int s = base[e];
            for (int i = 0; i < f; i++) if (t[i] < e) s += cost_d(1 << t[i], 1 << e);
            if (s < (1 << e)) ok = 0;
        }
        if (ok) return 0;          /* an admissible completion type exists: open */
        int i = f - 1;
        while (i >= 0 && t[i] == j) i--;
        if (i < 0) return 1;
        t[i]++; for (int k = i + 1; k < f; k++) t[k] = t[i];
    }
}
/* Tight closure.  If N_j >= 336 and A is a unit multiple of {1,...,17} mod N_j
   (canonical form (1,...,17)), then every v with these classes is a tight lift
   mod Q = N_j, and H(17, Q) excludes primitive counterexamples (Corollary 4 of
   silver-audit-divisor.md).  H(17, Q) is needed only for the moduli printed
   in the summary ("tight" > 0). */
static int tight_at(int j, const node_t *A) {
    if (notight || A->n != K || L[j].N < 336) return 0;
    for (int i = 0; i < K; i++) if (A->e[i] != i + 1) return 0;
    return 1;
}
static void visit(int j, const node_t *A) {
    cnt[j]++; sizehist[j][A->n]++;
    if (tight_at(j, A)) { ntight[j]++; return; }
    if (closed_at(j, A)) { nclosed[j]++; if (j == dumplev && dumpclosed) { printf("%d", A->n); for (int i = 0; i < A->n; i++) printf(" %d", A->e[i]); printf("\n"); } return; }
    if (j == dumplev) { printf("%d", A->n); for (int i = 0; i < A->n; i++) printf(" %d", A->e[i]); printf("\n"); }
    if (j < jmax) {
        size_t u = expand(j, A);
        if (fertile && j == fertile_lev && u) { printf("%d", A->n); for (int i = 0; i < A->n; i++) printf(" %d", A->e[i]); printf("\n"); }
    }
}

/* ---------- roots: all minimal covers mod q, up to units ---------- */
static node_t *roots; static size_t nroots, rcap;
static void root_rec(u64 *cov, u64 *tw, u64 *R, uint16_t *s, int ns) {
    level_t *l = &L[0]; int W = l->W, CW = (l->H + 64) / 64;
    for (int i = 0; i < ns; i++) { const u64 *k = l->km + (size_t)s[i] * W; int ok = 0; for (int w = 0; w < W && !ok; w++) if (k[w] & ~tw[w]) ok = 1; if (!ok) return; }
    int best = -1, bc = 1 << 30;
    for (int T = 1; T <= l->H; T++) if (!((cov[(T - 1) >> 6] >> ((T - 1) & 63)) & 1)) {
        int c = 0; for (int y = 1; y <= l->H; y++) if (TST(R, y) && ((l->km[(size_t)y * W + ((T - 1) >> 6)] >> ((T - 1) & 63)) & 1)) c++;
        if (!c) return;
        if (c < bc) { bc = c; best = T; }
    }
    if (best < 0) {
        if (nroots == rcap) { rcap = rcap ? 2 * rcap : 1024; roots = realloc(roots, rcap * sizeof(node_t)); }
        node_t *c = &roots[nroots++]; memset(c, 0, sizeof *c); c->n = (uint8_t)ns; canon(0, s, ns, c->e);
        if (docheck && !is_minimal_cover(0, s, ns)) { fprintf(stderr, "CHECK FAILED (root)\n"); exit(3); }
        return;
    }
    if (ns == K) return;
    u64 R2[WMAX + 1], c2[WMAX], t2[WMAX]; memcpy(R2, R, 8 * CW);
    for (int y = 1; y <= l->H; y++) if (TST(R, y) && ((l->km[(size_t)y * W + ((best - 1) >> 6)] >> ((best - 1) & 63)) & 1)) {
        CLR(R2, y);
        const u64 *k = l->km + (size_t)y * W;
        for (int w = 0; w < W; w++) { t2[w] = tw[w] | (cov[w] & k[w]); c2[w] = cov[w] | k[w]; }
        s[ns] = (uint16_t)y;
        u64 R3[WMAX + 1]; memcpy(R3, R2, 8 * CW);
        root_rec(c2, t2, R3, s, ns + 1);
    }
}
static void gen_roots(void) {
    level_t *l = &L[0]; u64 cov[WMAX] = {0}, tw[WMAX] = {0}, R[WMAX + 1] = {0}; uint16_t s[K + 1];
    for (int y = 1; y <= l->H; y++) R[y >> 6] |= 1ULL << (y & 63);
    root_rec(cov, tw, R, s, 0);
    qsort(roots, nroots, sizeof(node_t), cmpnode);
    size_t u = 0;
    for (size_t i = 0; i < nroots; i++) if (i == 0 || cmpnode(&roots[i], &roots[u - 1])) roots[u++] = roots[i];
    raw[0] = (long long)nroots; nroots = u;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: mclift q j0 jmax dump [part nparts] < nodes\n"); return 1; }
    q = atoi(argv[1]); int j0 = atoi(argv[2]); jmax = atoi(argv[3]); dumplev = atoi(argv[4]);
    int part = argc > 6 ? atoi(argv[5]) : 0, nparts = argc > 6 ? atoi(argv[6]) : 1;
    docheck = getenv("MCLIFT_CHECK") != NULL; nopi = getenv("MCLIFT_NOPI") != NULL;
    noshift = getenv("MCLIFT_NOSHIFT") != NULL; notight = getenv("MCLIFT_NOTIGHT") != NULL;
    fertile = getenv("MCLIFT_FERTILE") != NULL; dumpclosed = getenv("MCLIFT_DUMPCLOSED") != NULL;
    if (jmax > MAXJ) return 1;
    for (int j = 0; j <= jmax; j++) { init_level(j); owner[j] = malloc(sizeof(int16_t) * (L[j].N + 2)); for (int y = 0; y < L[j].N + 2; y++) owner[j][y] = -1; }
    long long npar = 0;
    fertile_lev = j0 < 0 ? 0 : j0;
    if (j0 < 0) {
        gen_roots(); j0 = 0;
        for (size_t i = 0; i < nroots; i++) if ((long long)i % nparts == part) { npar++; visit(0, &roots[i]); }
    } else {
        static char line[4096]; long long idx = 0;
        while (fgets(line, sizeof line, stdin)) {
            if (line[0] == '#' || line[0] == '\n') continue;
            if (idx++ % nparts != part) continue;
            node_t A; memset(&A, 0, sizeof A); char *p = line; A.n = (uint8_t)strtol(p, &p, 10);
            uint16_t t[K]; for (int i = 0; i < A.n; i++) t[i] = (uint16_t)strtol(p, &p, 10);
            canon(j0, t, A.n, A.e);
            if (docheck && !is_minimal_cover(j0, A.e, A.n)) { fprintf(stderr, "CHECK FAILED: input node\n"); return 3; }
            npar++; visit(j0, &A);
        }
    }
    fprintf(stderr, "mclift q=%d j0=%d jmax=%d part %d/%d parents %lld%s%s\n", q, j0, jmax, part, nparts, npar, docheck ? " CHECK" : "", nopi ? " NOPI" : "");
    for (int j = j0; j <= jmax; j++) {
        fprintf(stderr, "level %d N=%d nodes %lld closed %lld tight %lld open %lld raw %lld dfs %lld pitests %lld ties %lld sizes", j, L[j].N, cnt[j], nclosed[j], ntight[j], cnt[j] - nclosed[j] - ntight[j], raw[j], ndfs[j], npi[j], nties[j]);
        for (int n = 1; n <= K; n++) if (sizehist[j][n]) fprintf(stderr, " %d:%lld", n, sizehist[j][n]);
        fprintf(stderr, "\n");
    }
    fprintf(stderr, "done\n");
    return 0;
}
