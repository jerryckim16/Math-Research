/* lowheight.c -- every level-one base whose classes all lie in [1, H].
 * (notes/lonely-runner/level5.md, section 5.)
 *
 * Class v covers the folded time a (1 <= a <= h = (p-1)/2) iff
 * (k+1) d_p(a v) < p.  A k-multiset M of classes is a base iff its support
 * covers every time.  This program prints covering SETS T of at most k
 * classes of [1, H] such that every base M with classes in [1, H] contains
 * one of them:
 *
 *   DFS(T, U = uncovered times, A = allowed classes):
 *     U empty -> print T.   |T| = k -> stop.
 *     if (k - |T|) * max_{c in A} |cov(c) & U| < |U| -> stop.
 *     pick a in U with the fewest allowed coverers c_1 < ... < c_m;
 *     branch i: add c_i and remove c_1 .. c_{i-1} from A.
 *
 * Completeness: at each node on the path of M the chosen time is covered by
 * a class of supp(M); follow the first such candidate (the earlier ones are
 * not in supp(M), so forbidding them is consistent).  The gain bound cannot
 * cut this path, because supp(M) minus T has at most k - |T| classes, all
 * allowed, and they cover U.  The leaf reached is a set T inside supp(M).
 * So the bases with classes in [1, H] are exactly "T plus k - |T| classes of
 * [1, H]" over the printed T (lowheight.py expands and removes repeats).
 * There is NO unit normalisation: the unit action does not preserve [1, H].
 *
 * Usage: lowheight k p H      output: one T per line; stderr: node count
 * -DNOEXCL (negative control): candidates are never removed from A ... this
 *   only repeats leaves; -DSKIPFIRST: the first candidate is never taken
 *   (incomplete; caught by the tests).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define MAXH 1024
#define W ((MAXH + 63) / 64)
#define MAXC 512
static int k, p, h, H;
static uint64_t cov[MAXC][W];
static int T[64];
static long nodes, leaves;

static int pc(const uint64_t *a, const uint64_t *b) { int s = 0; for (int w = 0; w < W; w++) s += __builtin_popcountll(a[w] & b[w]); return s; }

static void rec(int n, const uint64_t *U, const unsigned char *A) {
    nodes++;
    int nu = 0;
    for (int w = 0; w < W; w++) nu += __builtin_popcountll(U[w]);
    if (nu == 0) { leaves++; for (int i = 0; i < n; i++) printf("%d%c", T[i], i + 1 < n ? ' ' : '\n'); return; }
    if (n == k) return;
    int mg = 0;
    for (int c = 1; c <= H; c++) if (A[c]) { int g = pc(cov[c], U); if (g > mg) mg = g; }
    if ((long)(k - n) * mg < nu) return;
    int best = -1, bestc = 1 << 30;
    for (int w = 0; w < W; w++) { uint64_t u = U[w]; while (u) {
        int a = w * 64 + __builtin_ctzll(u); u &= u - 1;
        int c2 = 0;
        for (int c = 1; c <= H; c++) if (A[c] && (cov[c][a / 64] >> (a % 64) & 1)) c2++;
        if (c2 < bestc) { bestc = c2; best = a; }
    } }
    if (bestc == 0) return;
    unsigned char B[MAXC];
    memcpy(B, A, H + 1);
    uint64_t V[W];
    int first = 1;
    for (int c = 1; c <= H; c++) if (A[c] && (cov[c][best / 64] >> (best % 64) & 1)) {
#ifdef SKIPFIRST
        if (first) { first = 0; B[c] = 0; continue; }
#endif
        first = 0;
        T[n] = c;
        for (int w = 0; w < W; w++) V[w] = U[w] & ~cov[c][w];
        unsigned char keep = B[c];
        B[c] = 0;                       /* a set: the class is not taken twice */
        rec(n + 1, V, B);
#ifdef NOEXCL
        B[c] = keep;
#else
        (void)keep;
#endif
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: lowheight k p H\n"); return 2; }
    k = atoi(argv[1]); p = atoi(argv[2]); H = atoi(argv[3]); h = (p - 1) / 2;
    if (H > h) H = h;
    if (h >= MAXH || H >= MAXC || k > 60) { fprintf(stderr, "too large\n"); return 2; }
    for (int c = 1; c <= H; c++) for (int a = 1; a <= h; a++) {
        long y = (long)a * c % p; long d = y < p - y ? y : p - y;
        if ((long)(k + 1) * d < p) cov[c][a / 64] |= 1ULL << (a % 64);
    }
    uint64_t U[W]; memset(U, 0, sizeof U);
    for (int a = 1; a <= h; a++) U[a / 64] |= 1ULL << (a % 64);
    unsigned char A[MAXC]; memset(A, 1, sizeof A);
    rec(0, U, A);
    fprintf(stderr, "LOWHEIGHT k %d p %d H %d nodes %ld leaves %ld\n", k, p, H, nodes, leaves);
    return 0;
}
