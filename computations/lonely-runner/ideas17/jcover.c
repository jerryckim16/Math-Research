/* jcover.c -- level one at a (possibly composite) odd modulus N, for joint
 * certificates.  notes/lonely-runner/new-ideas17.md, §5.
 *
 * Usage: jcover k N          (env JC_NODECAP=n: stop after n DFS nodes; the
 *                             output is then a PARTIAL, non-uniform sample)
 *   Enumerates every k-multiset of folded units of Z_N (classes in [1,(N-1)/2]
 *   coprime to N) whose classes cover every folded nonzero time a in
 *   [1,(N-1)/2], where class w covers a iff (k+1) d_N(a w) < N.  Equivalently:
 *   no witness on the grid (1/N)Z.  One representative per orbit of the unit
 *   group of Z_N (multiplication, then folding and sorting) is printed, as
 *   k classes per line (the input format of midp17/xcasc.c, with p := N).
 *   Summary (orbits, covering supports, nodes) to stderr.
 *
 * Method: class 1 is forced (every orbit has a representative containing it,
 * and canonical forms only need the k units w_i^{-1}).  DFS that picks the uncovered time with the fewest admissible
 * covering classes and branches on which class covers it, excluding the
 * earlier candidates in later branches (so every covering support is reached
 * in exactly one branch).  Once covered, the support C and forbidden set F
 * are fixed and all k-multisets M with C <= supp(M) <= complement(F) are
 * generated.  Each is canonicalised (lexicographic minimum over units) and
 * kept in a hash set.  Pruning: counting bound with the largest class size.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXT 4096
#define W 64
typedef struct { uint64_t w[W]; } bs;
static int k, N, h, T, U, Wd, maxsz;
static int cls[MAXT];
static bs cov[MAXT];
static int units[2 * MAXT], nu;
static int chosen[64], nch, forb[MAXT];
static unsigned long long nodes = 0, supports = 0, nodecap = ~0ULL;   /* env JC_NODECAP: stop early (PARTIAL output) */

static int dist(long x, long n) { x %= n; if (x < 0) x += n; return (int)(x < n - x ? x : n - x); }
static int gcdi(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static int bit(const bs *a, int i) { return (int)(a->w[i >> 6] >> (i & 63) & 1); }
static int popc(const bs *a) { int s = 0; for (int i = 0; i < Wd; i++) s += __builtin_popcountll(a->w[i]); return s; }

/* hash set of sorted k-tuples (uint16) */
typedef struct { uint16_t *keys; uint8_t *used; size_t cap, cnt; } hset;
static hset H;
static uint64_t hh(const uint16_t *t) { uint64_t x = 1469598103934665603ULL; for (int i = 0; i < k; i++) { x ^= t[i]; x *= 1099511628211ULL; } return x ^ (x >> 31); }
static void hs_init(hset *s, size_t cap) { s->cap = cap; s->cnt = 0; s->keys = malloc(cap * k * sizeof(uint16_t)); s->used = calloc(cap, 1); }
static int hs_add(hset *s, const uint16_t *t);
static void hs_grow(hset *s) { hset n; hs_init(&n, s->cap * 2); for (size_t i = 0; i < s->cap; i++) if (s->used[i]) hs_add(&n, s->keys + i * k); free(s->keys); free(s->used); *s = n; }
static int hs_add(hset *s, const uint16_t *t) {
    if (2 * (s->cnt + 1) > s->cap) hs_grow(s);
    size_t i = hh(t) & (s->cap - 1);
    while (s->used[i]) { if (!memcmp(s->keys + i * k, t, k * sizeof(uint16_t))) return 0; i = (i + 1) & (s->cap - 1); }
    s->used[i] = 1; memcpy(s->keys + i * k, t, k * sizeof(uint16_t)); s->cnt++; return 1;
}
static int cmpu16(const void *a, const void *b) { return (int)*(const uint16_t *)a - (int)*(const uint16_t *)b; }

static long inv_mod(long a, long n) { long t = 0, nt = 1, r = n, nr = a % n; while (nr) { long q = r / nr, x; x = t - q * nt; t = nt; nt = x; x = r - q * nr; r = nr; nr = x; } return t < 0 ? t + n : t; }
static void canon_add(const int *ms) {
    /* The orbit's lexicographic minimum starts with 1, so it is attained at a
     * unit u with u*ms[j] = +-1 for some j: try u = ms[j]^{-1} (folding takes
     * care of the sign). */
    uint16_t best[64], cur[64];
    int have = 0;
    for (int j = 0; j < k; j++) {
        if (j && ms[j] == ms[j - 1]) continue;
        long u = inv_mod(ms[j], N);
        for (int i = 0; i < k; i++) { long r = u * ms[i] % N; cur[i] = (uint16_t)(r <= h ? r : N - r); }
        qsort(cur, k, sizeof(uint16_t), cmpu16);
        int less = !have;   /* lexicographic compare on the values */
        if (have) for (int i = 0; i < k; i++) { if (cur[i] != best[i]) { less = cur[i] < best[i]; break; } }
        if (less) { memcpy(best, cur, k * sizeof(uint16_t)); have = 1; }
    }
    hs_add(&H, best);
}

/* fill the remaining slots: multisets over allowed types with every chosen type at least once */
static int ms[64];
static int allowed[MAXT], nall;
static void fill(int pos, int from) {
    if (pos == k) { canon_add(ms); return; }
    for (int j = from; j < nall; j++) { ms[pos] = allowed[j]; fill(pos + 1, j); }
}

static void dfs(const bs *unc) {
    nodes++;
    if (nodes > nodecap) return;
    int n = popc(unc);
    if (n == 0) {
        supports++;
        /* multisets: chosen classes once each, then k - nch more from the non-forbidden classes */
        for (int i = 0; i < nch; i++) ms[i] = cls[chosen[i]];
        nall = 0;
        for (int t = 0; t < T; t++) if (forb[t] != 1) allowed[nall++] = cls[t];   /* chosen (2) may repeat */
        fill(nch, 0);
        return;
    }
    if (nch == k) return;
    if (n > (k - nch) * maxsz) return;
    int bp = -1, bc = 1 << 30;
    for (int a = 0; a < U; a++) if (bit(unc, a)) {
        int c = 0;
        for (int t = 0; t < T; t++) if (!forb[t] && bit(&cov[t], a)) c++;
        if (c < bc) { bc = c; bp = a; if (c == 0) break; }
    }
    if (bc == 0) return;
    int cand[MAXT], nc = 0;
    for (int t = 0; t < T; t++) if (!forb[t] && bit(&cov[t], bp)) cand[nc++] = t;
    for (int i = 0; i < nc; i++) {
        int t = cand[i];
        bs u2; for (int q = 0; q < Wd; q++) u2.w[q] = unc->w[q] & ~cov[t].w[q];
        chosen[nch++] = t; forb[t] = 2;   /* 2 = chosen (not available as a new support element) */
        dfs(&u2);
        nch--; forb[t] = 1;               /* excluded in later branches */
    }
    for (int i = 0; i < nc; i++) forb[cand[i]] = 0;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: jcover k N\n"); return 1; }
    k = atoi(argv[1]); N = atoi(argv[2]); h = (N - 1) / 2;
    if (getenv("JC_NODECAP")) nodecap = strtoull(getenv("JC_NODECAP"), 0, 10);
    T = 0;
    for (int w = 1; w <= h; w++) if (gcdi(w, N) == 1) cls[T++] = w;
    U = h; Wd = (U + 63) / 64;
    if (T > MAXT || Wd > W) { fprintf(stderr, "N too large\n"); return 1; }
    maxsz = 0;
    for (int t = 0; t < T; t++) {
        memset(&cov[t], 0, sizeof(bs));
        for (int a = 1; a <= U; a++) if ((long)(k + 1) * dist((long)a * cls[t], N) < N) cov[t].w[(a - 1) >> 6] |= 1ULL << ((a - 1) & 63);
        int z = popc(&cov[t]); if (z > maxsz) maxsz = z;
    }
    nu = 0; for (int u = 1; u < N; u++) if (gcdi(u, N) == 1) units[nu++] = u;
    hs_init(&H, 1 << 12);
    bs full; memset(&full, 0, sizeof full);
    for (int a = 0; a < U; a++) full.w[a >> 6] |= 1ULL << (a & 63);
    /* forb[] doubles as "chosen" (2) / "excluded" (1); a chosen class may repeat in fill() */
    /* every orbit has a representative containing class 1: force it */
    nch = 0; chosen[nch++] = 0; forb[0] = 2;
    bs u0; for (int q = 0; q < Wd; q++) u0.w[q] = full.w[q] & ~cov[0].w[q];
    dfs(&u0);
    for (size_t i = 0; i < H.cap; i++) if (H.used[i]) {
        for (int j = 0; j < k; j++) printf("%d%c", H.keys[i * k + j], j + 1 < k ? ' ' : '\n');
    }
    fprintf(stderr, "{\"k\": %d, \"N\": %d, \"classes\": %d, \"times\": %d, \"orbits\": %zu, \"supports\": %llu, \"nodes\": %llu, \"partial\": %d}\n", k, N, T, U, H.cnt, supports, nodes, nodes > nodecap);
    return 0;
}
