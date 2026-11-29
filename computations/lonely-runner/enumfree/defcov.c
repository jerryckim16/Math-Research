/* defcov.c -- near-covers at level one: every set Z of at most S folded
 * classes, containing class 1, whose N-sets miss at most D folded times.
 * notes/lonely-runner/enumfree17b.md, section 2.
 *
 * Usage: defcov k p S D [NODECAP]          (env KNUTH=n: estimate the tree)
 *   Output: "NEAR t e  v_1 .. v_t | a_1 .. a_e" per leaf: a set T of t <= S
 *   classes missing exactly the e <= D times a_1..a_e, then a JSON summary.
 *
 * Search.  Branch on the uncovered time x with the fewest allowed classes.
 * Branches: each allowed class covering x (the i-th branch forbids the first
 * i-1 in its subtree), and, if the budget allows, a last branch in which x is
 * an exception (all its classes forbidden).  So every set Z with at most D
 * missed times reaches a leaf (T, E) along its own first-choice path: T is a
 * subset of Z, E is the set of times Z misses, and Z - T consists of allowed
 * classes, which add nothing (every non-exception time is covered by T, every
 * exception time has all its classes forbidden).  (Z may contain other
 * leaves too, reached along paths that forbid a class of Z.)  Cut: the S - |T| best gains must reach
 * (#uncovered) - (D - #exceptions).  Root: class 1 (unit action).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <alloca.h>

#define MAXK 24
#define MAXW 16
static int k, p, h, S, D;
static int nW;
static uint64_t IT[1024][MAXW], EC[1024][MAXW];
static unsigned long long nodes, leaves, NODECAP = ~0ULL; static int capped;
static int Tset[MAXK], tn, Eset[256], en;
/* PAIRS mode (env PAIRS=1): the exception set E must lie in D(x,y) = (N(x) & H(y)) | (N(y) & H(x))
 * for some pair of classes x < y (Corollary M2 with two odd coordinates). PW[a] = pairs whose D contains a. */
static int pairmode, npair, nPW; static uint64_t *PW; static int pairX[20000], pairY[20000];
static int knuth; static double kprod, kest; static unsigned long long rng = 88172645463325252ULL;
static unsigned long long xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static int popc(uint64_t x) { return __builtin_popcountll(x); }

static void leaf(void) {
    leaves++;
    if (knuth) return;
    printf("NEAR %d %d ", tn, en);
    for (int i = 0; i < tn; i++) printf(" %d", Tset[i]);
    printf(" |");
    for (int i = 0; i < en; i++) printf(" %d", Eset[i]);
    printf("\n");
}

static void dfs(const uint64_t *unc, const uint64_t *allow, const uint64_t *pairs) {
    if (capped) return;
    if (++nodes > NODECAP) { capped = 1; return; }
    if (knuth) kest += kprod;
    int nu = 0; for (int w = 0; w < nW; w++) nu += popc(unc[w]);
    if (nu == 0) { leaf(); return; }
    int left = S - tn, budget = D - en;
    if (left <= 0 && nu > budget) return;
    int best = -1, bc = 1 << 30;
    for (int w = 0; w < nW; w++) for (uint64_t x = unc[w]; x; x &= x - 1) {
        int e = w * 64 + __builtin_ctzll(x); int c = 0;
        for (int j = 0; j < nW; j++) c += popc(EC[e][j] & allow[j]);
        if (c < bc) { bc = c; best = e; if (c == 0) goto chosen; }
    }
chosen:
    if (left > 0) {   /* counting cut */
        int top[MAXK]; for (int i = 0; i < left; i++) top[i] = 0;
        for (int j = 0; j < nW; j++) for (uint64_t x = allow[j]; x; x &= x - 1) {
            int it = j * 64 + __builtin_ctzll(x); int g = 0;
            for (int w = 0; w < nW; w++) g += popc(IT[it][w] & unc[w]);
            if (g > top[left - 1]) { int q = left - 1; while (q > 0 && top[q - 1] < g) { top[q] = top[q - 1]; q--; } top[q] = g; }
        }
        long s = 0; for (int i = 0; i < left; i++) s += top[i];
        if (s < nu - budget) return;
    } else bc = 0;   /* no classes left: only exceptions */
    uint64_t nal[MAXW], nun[MAXW]; memcpy(nal, allow, sizeof(uint64_t) * nW);
    int cand[1024], nc = 0;
    if (left > 0) for (int j = 0; j < nW; j++) for (uint64_t x = EC[best][j] & allow[j]; x; x &= x - 1) cand[nc++] = j * 64 + __builtin_ctzll(x);
    int exc = budget > 0;   /* is the exception branch viable? */
    uint64_t *np = 0;
    if (exc && pairmode) { np = alloca(8 * nPW); int any = 0; for (int j = 0; j < nPW; j++) { np[j] = pairs[j] & PW[(size_t)best * nPW + j]; any |= np[j] != 0; } exc = any; }
#ifdef NOEXC   /* negative control for the tests: never take the exception branch (incomplete) */
    exc = 0;
#endif
    int nch = nc + exc;
    if (nch == 0) return;
    if (knuth) {
        int i = (int)(xr() % nch);
        for (int q = 0; q < i && q < nc; q++) nal[cand[q] / 64] &= ~(1ULL << (cand[q] & 63));
        kprod *= nch;
        if (i < nc) {
            for (int w = 0; w < nW; w++) nun[w] = unc[w] & ~IT[cand[i]][w];
            Tset[tn++] = cand[i]; dfs(nun, nal, pairs); tn--;
        } else {
            memcpy(nun, unc, sizeof(uint64_t) * nW); nun[best / 64] &= ~(1ULL << (best & 63));
            Eset[en++] = best; dfs(nun, nal, pairmode ? np : pairs); en--;
        }
        return;
    }
    for (int q = 0; q < nc; q++) {
        int it = cand[q];
        for (int w = 0; w < nW; w++) nun[w] = unc[w] & ~IT[it][w];
        Tset[tn++] = it; dfs(nun, nal, pairs); tn--;
        nal[it / 64] &= ~(1ULL << (it & 63));
        if (capped) return;
    }
    if (exc) {   /* x is an exception: every class covering it is forbidden (nal already) */
        memcpy(nun, unc, sizeof(uint64_t) * nW); nun[best / 64] &= ~(1ULL << (best & 63));
        Eset[en++] = best; dfs(nun, nal, pairmode ? np : pairs); en--;
    }
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: defcov k p S D [NODECAP]\n"); return 2; }
    k = atoi(argv[1]); p = atoi(argv[2]); S = atoi(argv[3]); D = atoi(argv[4]);
    if (argc > 5) NODECAP = strtoull(argv[5], 0, 10);
    h = (p - 1) / 2; nW = (h + 1 + 63) / 64;
    if (nW > MAXW || S > MAXK || D > 255) { fprintf(stderr, "too large\n"); return 2; }
    /* bit a (1..h) = time a; bit v (1..h) = class v */
    for (int v = 1; v <= h; v++) for (int a = 1; a <= h; a++) {
        long r = (long)a * v % p; long d = r < p - r ? r : p - r;
        if ((long)(k + 1) * d < p) { IT[v][a / 64] |= 1ULL << (a % 64); EC[a][v / 64] |= 1ULL << (v % 64); }
    }
    uint64_t *pairs0 = 0;
    if (getenv("PAIRS")) {
        pairmode = 1; npair = 0;
        static uint64_t Hm[1024][MAXW];
        for (int v = 1; v <= h; v++) for (int a = 1; a <= h; a++) {
            long r = 2L * a * v % (2L * p); long d = r - p; if (d < 0) d = -d;
            if ((long)(k + 1) * d < p) Hm[v][a / 64] |= 1ULL << (a % 64);   /* || a v / p - 1/2 || < 1/(k+1) */
        }
        if ((long)h * (h - 1) / 2 > 20000) { fprintf(stderr, "PAIRS: p too large\n"); return 2; }
        for (int x = 1; x <= h; x++) for (int y = x + 1; y <= h; y++) { pairX[npair] = x; pairY[npair] = y; npair++; }
        nPW = (npair + 63) / 64; PW = calloc((size_t)(h + 1) * nPW, 8); pairs0 = calloc(nPW, 8);
        for (int q = 0; q < npair; q++) {
            int x = pairX[q], y = pairY[q];
            for (int a = 1; a <= h; a++) {
                int w = a / 64; uint64_t b = 1ULL << (a % 64);
                if (((IT[x][w] & Hm[y][w]) | (IT[y][w] & Hm[x][w])) & b) PW[(size_t)a * nPW + q / 64] |= 1ULL << (q % 64);
            }
            pairs0[q / 64] |= 1ULL << (q % 64);
        }
    }
    uint64_t unc[MAXW] = {0}, allow[MAXW] = {0};
    for (int a = 1; a <= h; a++) unc[a / 64] |= 1ULL << (a % 64);
    for (int v = 1; v <= h; v++) allow[v / 64] |= 1ULL << (v % 64);
    uint64_t nun[MAXW]; for (int w = 0; w < nW; w++) nun[w] = unc[w] & ~IT[1][w];
    if (getenv("KNUTH")) {
        knuth = atoi(getenv("KNUTH")); if (getenv("SEED")) rng ^= strtoull(getenv("SEED"), 0, 10) * 0x9E3779B97F4A7C15ULL;
        double s1 = 0, s2 = 0;
        for (int q = 0; q < knuth; q++) { kest = 0; kprod = 1; tn = 0; en = 0; Tset[tn++] = 1; dfs(nun, allow, pairs0); s1 += kest; s2 += kest * kest; }
        double mu = s1 / knuth, var = s2 / knuth - mu * mu;
        printf("# {\"k\": %d, \"p\": %d, \"S\": %d, \"D\": %d, \"knuth\": %d, \"estimate\": %.4e, \"stderr\": %.2e}\n", k, p, S, D, knuth, mu, var > 0 ? sqrt(var / knuth) : 0.0);
        return 0;
    }
    Tset[tn++] = 1; dfs(nun, allow, pairs0);
    printf("# {\"k\": %d, \"p\": %d, \"S\": %d, \"D\": %d, \"nodes\": %llu, \"leaves\": %llu, \"capped\": %d}\n", k, p, S, D, nodes, leaves, capped);
    return 0;
}
