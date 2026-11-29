/* tau2.c -- least cover for the first-order universe (mode 1) or the
 * order-2 level-2 universe with one silent runner (mode 2), optionally
 * restricted to "small-speed" types.  notes/lonely-runner/new-ideas17.md, §3.
 *
 * Usage: tau2 k p mode smax bound
 *   mode 1: types c in [1,h] (folded classes mod p), times a in [1,h].
 *   mode 2: types w in [1,p-1] (folded Z_{2p} minus pZ), times odd a in
 *           [1,p]; w covers a iff (k+1) d_{2p}(a w) < 2p.
 *   mode 0: composite modulus N = p (pass N): types = units of Z_N folded,
 *           times = nonzero a in [1, N/2] (joint certificate for all
 *           primes of N; new-ideas17.md §5).
 *   smax:   keep only types whose "speed" s <= smax, where s = w (mode 1,
 *           or w <= p/2 in mode 2: unshifted speed w) or s = p - w (mode 2,
 *           w > p/2: speed p-w with a half shift at odd times).
 *           smax >= p gives the full universe.
 *   bound:  search for covers of size < bound.
 * Exhaustive DFS branching on the uncovered time with fewest covering
 * types, with the counting bound.  Prints the least cover found below
 * `bound`, or "no cover below bound" (a proof, for the restricted universe).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define W 16
typedef struct { uint64_t w[W]; } bs;
static int k, p, mode, T, U, best, maxsz;
static bs cov[1200];
static int typ[1200], sel[64], bsel[64];
static long long nodes;
static int popc(const bs *a) { int s = 0; for (int i = 0; i < W; i++) s += __builtin_popcountll(a->w[i]); return s; }
static int dist(long x, long n) { x %= n; if (x < 0) x += n; return (int)(x < n - x ? x : n - x); }
static int bit(const bs *a, int i) { return (int)(a->w[i / 64] >> (i % 64) & 1); }

static void dfs(int s, bs unc) {
    nodes++;
    int n = popc(&unc);
    if (n == 0) {
        if (s < best) {
            best = s; memcpy(bsel, sel, sizeof sel);
            fprintf(stderr, "improved: cover of size %d after %lld nodes:", s, nodes);
            for (int i = 0; i < s; i++) fprintf(stderr, " %d", sel[i]);
            fprintf(stderr, "\n");
        }
        return;
    }
    if (s + (n + maxsz - 1) / maxsz >= best) return;
    int bp = -1, bc = 1 << 30;
    for (int a = 0; a < U; a++) if (bit(&unc, a)) {
        int c = 0;
        for (int t = 0; t < T; t++) c += bit(&cov[t], a);
        if (c < bc) { bc = c; bp = a; }
    }
    if (bc == 0) return;
    for (int t = 0; t < T; t++) if (bit(&cov[t], bp)) {
        bs u2;
        for (int i = 0; i < W; i++) u2.w[i] = unc.w[i] & ~cov[t].w[i];
        sel[s] = typ[t];
        dfs(s + 1, u2);
    }
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: tau2 k p mode smax bound\n"); return 1; }
    k = atoi(argv[1]); p = atoi(argv[2]); mode = atoi(argv[3]);
    int smax = atoi(argv[4]); best = atoi(argv[5]);
    long N; static int times[600];
    if (mode == 0) { N = p; U = p / 2; for (int a = 0; a < U; a++) times[a] = a + 1; }
    else if (mode == 1) { N = p; U = (p - 1) / 2; for (int a = 0; a < U; a++) times[a] = a + 1; }
    else { N = 2L * p; U = (p + 1) / 2; for (int a = 0; a < U; a++) times[a] = 2 * a + 1; }
    if (U > 64 * W) { fprintf(stderr, "p too large\n"); return 1; }
    int lim = mode == 0 ? p / 2 : mode == 1 ? (p - 1) / 2 : p - 1;
    T = 0;
    for (int w = 1; w <= lim; w++) {
        int s = w;
        if (mode == 0) { int a = w, b = p, t; while (b) { t = a % b; a = b; b = t; } if (a != 1) continue; }
        if (mode == 2 && w > p / 2) s = p - w;
        if (s > smax) continue;
        typ[T] = w; memset(&cov[T], 0, sizeof(bs));
        for (int a = 0; a < U; a++)
            if ((long)(k + 1) * dist((long)w * times[a], N) < N) cov[T].w[a / 64] |= 1ULL << (a % 64);
        T++;
    }
    maxsz = 0;
    for (int t = 0; t < T; t++) { int z = popc(&cov[t]); if (z > maxsz) maxsz = z; }
    bs full; memset(&full, 0, sizeof full);
    for (int a = 0; a < U; a++) full.w[a / 64] |= 1ULL << (a % 64);
    int b0 = best;
    dfs(0, full);
    printf("k=%d p=%d mode=%d smax=%d types=%d: ", k, p, mode, smax, T);
    if (best < b0) { printf("least cover %d:", best); for (int i = 0; i < best; i++) printf(" %d", bsel[i]); }
    else printf("no cover below %d", b0);
    printf("  nodes=%lld\n", nodes);
    return 0;
}
