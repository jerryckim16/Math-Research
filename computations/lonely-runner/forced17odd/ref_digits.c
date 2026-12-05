/* ref_digits.c -- second, deliberately plain implementation of one level of
 * the digit search (digits.c), for cross-checks on samples.
 * See notes/lonely-runner/forced-divisor17-odd.md, section 4.
 *
 * Input: lines of 17 residues mod p^a (the first nfix are the fixed
 * coordinates).  Output: all children mod p^(a+1): digit vectors with
 *   cover(b), budget(b) and, if lookflag, look(b)   (b = a + 1),
 * as lines "y_1 .. y_17" (fixed first, the others sign-normalised and sorted).
 * Duplicates are possible; pipe through sort -u.
 *
 * Differences from digits.c: no bitsets, no CSP, no propagation, no capacity
 * formula.  Plain recursion over the coordinates in input order (equal
 * neighbours take digits in non-decreasing order; a free coordinate that is
 * 0 mod p^a takes a digit <= (p-1)/2); the only pruning is "an unkilled time that
 * no later coordinate can kill".  look(b) is evaluated from its definition on
 * complete digit vectors: cap_i(s) = max over the next digit e of the number
 * of lifts s + p^b m that (y_i + p^b e) kills at level b + 1 (for a fixed
 * coordinate: its true residue mod p^(b+1)).
 *
 * Usage: ref_digits p E a A lookflag [fixed residues mod p^A ...] < nodes
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define K 17
static int p, E, a, A, lookflag, nfix, nT;
static long long P0, P, P1, PA, fixv[K], y0[K], yy[K];
static long long *ts;
static char *canlater;      /* [i][t]: some coordinate >= i can kill t with some digit */
static int *killcnt;
static long long nout;
static int dig[K];

static int kills(long long y, long long s, long long D) { long long r = ((y % D) * (s % D)) % D; if (2 * r > D) r = D - r; return 18 * r < D; }
static int vpc(long long y, int lvl, long long Pl) { y %= Pl; if (y == 0) return lvl; int k = 0; while (y % p == 0) { y /= p; k++; } return k; }

static int cmp(const void *x, const void *z) { long long u = *(const long long *)x, v = *(const long long *)z; return (u > v) - (u < v); }
static void leaf(void) {
    int b = a + 1, val = 0;
    for (int i = 0; i < K; i++) { int v = vpc(yy[i], b, P); val += v < E ? v : E; }
    if (val >= E) return;
    if (lookflag) for (int t = 0; t < nT; t++) {
        int tot = 0;
        for (int i = 0; i < K; i++) {
            int best = 0;
            if (i < nfix && b < A) { for (int m = 0; m < p; m++) best += kills(fixv[i] % P1, ts[t] + P * m, P1); }
            else for (int e = 0; e < p; e++) { int c = 0; for (int m = 0; m < p; m++) c += kills(yy[i] + P * e, ts[t] + P * m, P1); if (c > best) best = c; }
            tot += best;
        }
        if (tot < p) return;
    }
    long long o[K];
    for (int i = 0; i < K; i++) {
        long long v = yy[i] % P;
        if (i >= nfix && v) {            /* sign: first nonzero digit <= (p-1)/2 */
            long long u = v; while (u % p == 0) u /= p;
            if (u % p > (p - 1) / 2) v = P - v;
        }
        o[i] = v;
    }
    qsort(o + nfix, K - nfix, sizeof(long long), cmp);
    for (int i = 0; i < K; i++) printf("%lld%c", o[i], i == K - 1 ? '\n' : ' ');
    nout++;
}
static void rec(int i) {
    if (i == K) { for (int t = 0; t < nT; t++) if (!killcnt[t]) return; leaf(); return; }
    for (int t = 0; t < nT; t++) if (!killcnt[t] && !canlater[(size_t)i * nT + t]) return;
    for (int d = 0; d < p; d++) {
        if (i < nfix && (fixv[i] / P0) % p != d) continue;
        if (i > nfix && y0[i] == y0[i - 1] && d < dig[i - 1]) continue;   /* equal coordinates: digits in order */
        if (i >= nfix && y0[i] == 0 && d > (p - 1) / 2) continue;         /* sign */
        dig[i] = d;
        yy[i] = y0[i] + P0 * d;
        for (int t = 0; t < nT; t++) if (kills(yy[i], ts[t], P)) killcnt[t]++;
        rec(i + 1);
        for (int t = 0; t < nT; t++) if (kills(yy[i], ts[t], P)) killcnt[t]--;
    }
}
int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: ref_digits p E a A lookflag [fixed...] < nodes\n"); return 1; }
    p = atoi(argv[1]); E = atoi(argv[2]); a = atoi(argv[3]); A = atoi(argv[4]); lookflag = atoi(argv[5]);
    P0 = 1; for (int i = 0; i < a; i++) P0 *= p; P = P0 * p; P1 = P * p; PA = 1; for (int i = 0; i < A; i++) PA *= p;
    for (int i = 6; i < argc; i++) { fixv[nfix] = ((atoll(argv[i]) % PA) + PA) % PA; nfix++; }
    ts = malloc(sizeof(long long) * (P / 2 + 2));
    for (long long s = 1; 2 * s <= P; s++) if (s % p) ts[nT++] = s;
    canlater = malloc((size_t)(K + 1) * nT); killcnt = calloc(nT, sizeof(int));
    char line[4096]; long long nin = 0;
    while (fgets(line, sizeof line, stdin)) {
        char *q = line, *e; int n = 0;
        for (; n < K; n++) { y0[n] = strtoll(q, &e, 10); if (e == q) break; q = e; }
        if (n < K) continue;
        nin++;
        memset(canlater + (size_t)K * nT, 0, nT);
        for (int i = K - 1; i >= 0; i--) for (int t = 0; t < nT; t++) {
            char c = canlater[(size_t)(i + 1) * nT + t];
            for (int d = 0; d < p && !c; d++) { if (i < nfix && (fixv[i] / P0) % p != d) continue; if (kills(y0[i] + P0 * d, ts[t], P)) c = 1; }
            canlater[(size_t)i * nT + t] = c;
        }
        memset(killcnt, 0, sizeof(int) * nT);
        rec(0);
    }
    fprintf(stderr, "ref_digits p=%d E=%d a=%d: parents %lld children (with repeats) %lld\n", p, E, a, nin, nout);
    return 0;
}
