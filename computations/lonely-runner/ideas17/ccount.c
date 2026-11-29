/* ccount.c -- count covering multisets for first-order gates and for
 * "silent-runner" (higher-order) gates.  notes/lonely-runner/new-ideas17.md, §3.
 *
 * Usage: ccount k p mode [r]
 *   k     number of speeds (threshold 1/(k+1))
 *   p     odd prime > k+1
 *   mode  1 : first-order level one.  Types = folded classes c in [1,h],
 *             times = folded a in [1,h], c covers a iff (k+1) d_p(a c) < p.
 *             Multiset size r = k (default).
 *         j>=2 : order-j gate at level 2, with j-1 "silent" runners
 *             w = p (i.e. v_i = p m, m odd), which sit at 1/2 at every odd
 *             time of Z_{2p} and so cover none of them.  Types = w in Z_{2p},
 *             p !| w, folded w ~ -w (representatives 1..p-1, i.e. 2h types);
 *             times = odd a in Z_{2p}, folded (representatives 1,3,..,p);
 *             w covers a iff (k+1) d_{2p}(a w) < 2p.  Multiset size
 *             r = k-j+1 (default).
 *         0 : joint pair certificate at composite modulus N = p (pass N as
 *             p, e.g. 11*13): types = units w of Z_N folded by +-, times =
 *             all nonzero a in Z_N folded; w covers a iff (k+1) d_N(a w) < N.
 *             This is level one for "no speed divisible by any prime of N".
 *             Multiset size r = k.
 *   r     override the multiset size.
 * Output (one line, JSON): number of types and times, the least cover size
 * tau, the number of covering supports by size, and the number of covering
 * r-multisets (exact, as a decimal string; long double estimate too).
 *
 * Method: include/exclude DFS over the types in index order, cut when
 * (i) the budget is spent, (ii) the remaining capacity cannot cover what is
 * left, or (iii) some uncovered time is covered by no remaining type.  Once
 * everything is covered at support size s with types i..T-1 still free, the
 * extensions are counted in closed form: sum_t C(T-i,t) C(r-1,s+t-1).
 * This is exact (every covering support of size <= r is counted once).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXT 512
#define MAXW 8          /* up to 512 times */
typedef struct { uint64_t w[MAXW]; } bs;
typedef unsigned __int128 u128;

static int k, p, mode, r, T, U, W;
static bs cov[MAXT], suf[MAXT + 1], full;
static int sz[MAXT], maxsz;
static u128 binom[600][40];
static u128 total = 0;
static u128 supports[64];
static unsigned long long nodes = 0;

static int popc(const bs *a) { int s = 0; for (int i = 0; i < W; i++) s += __builtin_popcountll(a->w[i]); return s; }
static int dist(long x, long n) { x %= n; if (x < 0) x += n; return (int)(x < n - x ? x : n - x); }

static void dfs(int i, int s, const bs *unc) {
    nodes++;
    int n = popc(unc);
    if (n == 0) {
        /* free extension by types i..T-1 */
        int F = T - i;
        for (int t = 0; s + t <= r; t++) {
            if (t > F) break;
            u128 ways = binom[F][t];
            supports[s + t] += ways;
            total += ways * binom[r - 1][s + t - 1];
        }
        return;
    }
    if (i == T || s == r) return;
    if (n > (r - s) * maxsz) return;
    for (int q = 0; q < W; q++) if (unc->w[q] & ~suf[i].w[q]) return;
    /* include type i */
    bs u2;
    for (int q = 0; q < W; q++) u2.w[q] = unc->w[q] & ~cov[i].w[q];
    dfs(i + 1, s + 1, &u2);
    /* exclude type i */
    dfs(i + 1, s, unc);
}

static void print_u128(u128 x) {
    char buf[64]; int n = 0;
    if (x == 0) { printf("0"); return; }
    while (x) { buf[n++] = '0' + (int)(x % 10); x /= 10; }
    while (n) putchar(buf[--n]);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: ccount k p mode [r]\n"); return 1; }
    k = atoi(argv[1]); p = atoi(argv[2]); mode = atoi(argv[3]);
    r = (mode <= 1) ? k : k - mode + 1;
    if (argc > 4) r = atoi(argv[4]);
    int h = (p - 1) / 2;
    int types[MAXT], times[MAXT * 2];
    long N;
    if (mode == 0) {
        N = p; T = 0; U = 0;
        for (int w = 1; w <= p / 2; w++) { int a = w, b = p, t; while (b) { t = a % b; a = b; b = t; } if (a == 1) types[T++] = w; }
        for (int a = 1; a <= p / 2; a++) times[U++] = a;
    } else if (mode == 1) {
        N = p; T = h; U = h;
        for (int c = 1; c <= h; c++) types[c - 1] = c;
        for (int a = 1; a <= h; a++) times[a - 1] = a;
    } else {
        N = 2L * p; T = p - 1; U = (p + 1) / 2;
        for (int w = 1; w <= p - 1; w++) types[w - 1] = w;
        for (int i = 0; i < U; i++) times[i] = 2 * i + 1;
    }
    if (T > MAXT || U > 64 * MAXW) { fprintf(stderr, "too large\n"); return 1; }
    W = (U + 63) / 64;
    for (int n = 0; n < 600; n++) { binom[n][0] = 1; for (int j = 1; j < 40; j++) binom[n][j] = n ? binom[n - 1][j - 1] + (j <= n - 1 ? binom[n - 1][j] : 0) : 0; }
    memset(&full, 0, sizeof full);
    for (int a = 0; a < U; a++) full.w[a / 64] |= 1ULL << (a % 64);
    maxsz = 0;
    for (int t = 0; t < T; t++) {
        memset(&cov[t], 0, sizeof(bs));
        for (int a = 0; a < U; a++)
            if ((long)(k + 1) * dist((long)types[t] * times[a], N) < N) cov[t].w[a / 64] |= 1ULL << (a % 64);
        sz[t] = popc(&cov[t]);
        if (sz[t] > maxsz) maxsz = sz[t];
    }
    memset(&suf[T], 0, sizeof(bs));
    for (int t = T - 1; t >= 0; t--) for (int q = 0; q < W; q++) suf[t].w[q] = suf[t + 1].w[q] | cov[t].w[q];
    for (int q = 0; q < W; q++) if (full.w[q] & ~suf[0].w[q]) { /* some time never covered */ }
    dfs(0, 0, &full);
    int tau = -1;
    for (int s = 1; s <= r; s++) if (supports[s]) { tau = s; break; }
    printf("{\"k\": %d, \"p\": %d, \"mode\": %d, \"r\": %d, \"types\": %d, \"times\": %d, \"maxsz\": %d, \"tau\": %d, \"multisets\": \"", k, p, mode, r, T, U, maxsz, tau);
    print_u128(total);
    printf("\", \"multisets_f\": %.6Le, \"supports\": {", (long double)total);
    int first = 1;
    for (int s = 1; s <= r; s++) if (supports[s]) { printf("%s\"%d\": \"", first ? "" : ", ", s); print_u128(supports[s]); printf("\""); first = 0; }
    printf("}, \"nodes\": %llu}\n", nodes);
    return 0;
}
