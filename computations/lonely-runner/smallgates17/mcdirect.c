/* mcdirect.c -- independent check for mclift.c: enumerate ALL minimal covers
 * at a single modulus N directly (no lifting, no parents), and print one
 * canonical form per unit orbit.
 *
 * Classes y in [1, N/2] with q not dividing y; times T = 1..floor(N/2);
 * y kills T iff 18 * |yT mod N|_sym < N.  A minimal cover is a set of at most
 * 17 classes killing every time such that no proper subset does.
 * The canonical form is the lexicographic minimum of sorted(u * A) over ALL
 * units u mod N (mclift.c uses a shortcut; the two agree whenever A contains
 * a unit, and mclift falls back to this definition otherwise).
 *
 * Search: branch on the first uncovered time with the fewest available
 * killers; candidate j is added and candidates 1..j are forbidden below it
 * and in later siblings, so every cover is reached exactly once; a branch is
 * cut when an element has lost all private times (it could never become
 * minimal).
 *
 * Usage: mcdirect q N [print]      -> stderr: counts; stdout: "n a1 ... an"
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define K 17
static int q, N, H, nunits, units[8192];
static long long ncov, ndfs;
typedef struct { uint8_t n; uint16_t e[K]; } node_t;
static node_t *hs; static size_t hcap, hcnt;
static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static int cls(long long x) { x %= N; if (x < 0) x += N; return (int)(2 * x <= N ? x : N - x); }
static uint64_t hash(const node_t *a) { uint64_t h = 1469598103934665603ULL ^ a->n; for (int i = 0; i < a->n; i++) { h ^= a->e[i]; h *= 1099511628211ULL; } return h; }
static void insert(const node_t *a);
static void grow(void) { node_t *o = hs; size_t oc = hcap; hcap = hcap ? 2 * hcap : 1 << 16; hs = calloc(hcap, sizeof(node_t)); hcnt = 0;
    for (size_t i = 0; i < oc; i++) if (o[i].n) insert(&o[i]); free(o); }
static void insert(const node_t *a) {
    if (2 * (hcnt + 1) > hcap) grow();
    size_t s = hash(a) & (hcap - 1);
    while (hs[s].n) { if (hs[s].n == a->n && !memcmp(hs[s].e, a->e, 2 * a->n)) return; s = (s + 1) & (hcap - 1); }
    hs[s] = *a; hcnt++;
}
static void leaf(const int *s, int n) {
    ncov++;
    node_t best; memset(&best, 0, sizeof best); best.n = (uint8_t)n; int have = 0; uint16_t t[K];
    for (int i = 0; i < nunits; i++) {
        for (int k = 0; k < n; k++) {           /* insertion sort of u * s */
            uint16_t x = (uint16_t)cls((long long)units[i] * s[k]); int j = k;
            while (j > 0 && t[j - 1] > x) { t[j] = t[j - 1]; j--; }
            t[j] = x;
        }
        int less = !have;
        if (have) for (int k = 0; k < n; k++) if (t[k] != best.e[k]) { less = t[k] < best.e[k]; break; }
        if (less) { memcpy(best.e, t, 2 * n); have = 1; }
    }
    insert(&best);
}
/* bitsets: time T <-> bit T-1 (W words); class y <-> bit y (CW words) */
typedef unsigned long long u64;
static int W, CW;
static u64 *kmT;        /* kmT[y*W..]: times killed by y */
static u64 *kmC;        /* kmC[T*CW..]: classes killing T */
static void dfs(int *s, int n, const u64 *cov, const u64 *tw, const u64 *avail) {
    ndfs++;
    for (int i = 0; i < n; i++) { int priv = 0; for (int w = 0; w < W && !priv; w++) if (kmT[(size_t)s[i] * W + w] & ~tw[w]) priv = 1; if (!priv) return; }
    int best = -1, bc = 1 << 30;
    for (int T = 1; T <= H; T++) if (!((cov[(T - 1) >> 6] >> ((T - 1) & 63)) & 1)) {
        int c = 0; for (int w = 0; w < CW; w++) c += __builtin_popcountll(kmC[(size_t)T * CW + w] & avail[w]);
        if (c < bc) { bc = c; best = T; }
    }
    if (best < 0) { leaf(s, n); return; }
    if (!bc || n == K) return;
    u64 av[CW], c2[W], t2[W];
    memcpy(av, avail, 8 * CW);
    for (int y = 1; y <= H; y++) if (((avail[y >> 6] >> (y & 63)) & 1) && ((kmC[(size_t)best * CW + (y >> 6)] >> (y & 63)) & 1)) {
        av[y >> 6] &= ~(1ULL << (y & 63));
        for (int w = 0; w < W; w++) { u64 k = kmT[(size_t)y * W + w]; t2[w] = tw[w] | (cov[w] & k); c2[w] = cov[w] | k; }
        s[n] = y; dfs(s, n + 1, c2, t2, av);
    }
}
static int cmpn(const void *a, const void *b) { const node_t *x = a, *y = b; if (x->n != y->n) return (int)x->n - (int)y->n;
    for (int i = 0; i < x->n; i++) if (x->e[i] != y->e[i]) return (int)x->e[i] - (int)y->e[i]; return 0; }
int main(int argc, char **argv) {
    if (argc < 3) return 1;
    q = atoi(argv[1]); N = atoi(argv[2]); H = N / 2;
    W = (H + 63) / 64; CW = (H + 64) / 64;
    kmT = calloc((size_t)(H + 1) * W, 8); kmC = calloc((size_t)(H + 1) * CW, 8);
    u64 avail[CW]; memset(avail, 0, sizeof avail);
    for (int y = 1; y <= H; y++) { if (y % q == 0) continue;
        avail[y >> 6] |= 1ULL << (y & 63);
        for (int T = 1; T <= H; T++) { int r = (int)(((long long)y * T) % N); if (N - r < r) r = N - r;
            if (18 * r < N) { kmT[(size_t)y * W + ((T - 1) >> 6)] |= 1ULL << ((T - 1) & 63); kmC[(size_t)T * CW + (y >> 6)] |= 1ULL << (y & 63); } } }
    for (int u = 1; u <= H; u++) if (gcd(u, N) == 1) units[nunits++] = u;
    grow();
    int s[K + 1]; u64 z[W]; memset(z, 0, sizeof z); dfs(s, 0, z, z, avail);
    fprintf(stderr, "mcdirect q=%d N=%d: minimal covers %lld orbits %zu dfs %lld\n", q, N, ncov, hcnt, ndfs);
    if (argc > 3) {
        node_t *v = malloc((hcnt + 1) * sizeof(node_t)); size_t m = 0;
        for (size_t i = 0; i < hcap; i++) if (hs[i].n) v[m++] = hs[i];
        qsort(v, m, sizeof(node_t), cmpn);
        for (size_t i = 0; i < m; i++) { printf("%d", v[i].n); for (int k = 0; k < v[i].n; k++) printf(" %d", v[i].e[k]); printf("\n"); }
    }
    return 0;
}
