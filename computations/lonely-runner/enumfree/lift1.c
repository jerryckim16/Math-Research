/* lift1.c -- does a level-one base have a retained (extended-improper) lift to
 * level l?  Decided by Lemma M of notes/lonely-runner/enumfree17.md: a residue
 * vector e in Z_l^k is retained iff its coordinates block every folded grid
 * time (a, s), s != 0, and neither the gcd clause nor Lemma S at a divisor of l
 * settles e.  Same predicate as one step of midp17/xcasc.c from level 1, but
 * with a plain DFS over e (equal classes get non-decreasing residues) and a
 * suffix-union cut.  Independent code; compared with xcasc in the tests.
 *
 * Usage: lift1 k p l < bases       prints one line "0" or "1" per base
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define MAXK 24
#define MAXW 32
static int k, p, h, l, nel, nW;
static int elA[4096], elS[4096];
static int base[MAXK], e[MAXK];
static uint64_t M[MAXK][64][MAXW], SUF[MAXK + 1][MAXW], FULL[MAXW];
static int gcdi(int a, int b) { if (a < 0) a = -a; if (b < 0) b = -b; while (b) { int t = a % b; a = b; b = t; } return a; }

static int settled(void) {
    for (int i = 0; i < k; i++) { int g = l; for (int j = 0; j < k && g > 1; j++) if (j != i) g = gcdi(g, e[j]); if (g > 1) return 1; }
    for (int d = 2; d <= l; d++) if (l % d == 0) {
        int ne = 0; long cost = 0;
        for (int i = 0; i < k; i++) if (e[i] % d) { int g = gcdi(e[i], d); ne++; cost += (long)g * ((2L * d + (long)(k + 1) * g - 1) / ((long)(k + 1) * g)); }
        if (ne >= 2 && cost < d) return 1;
    }
    return 0;
}
static int rec(int i, const uint64_t *cur) {
    for (int w = 0; w < nW; w++) if ((cur[w] | SUF[i][w]) != FULL[w]) return 0;
    if (i == k) return !settled();
    int lo = (i > 0 && base[i] == base[i - 1]) ? e[i - 1] : 0;
    uint64_t nx[MAXW];
    for (int r = lo; r < l; r++) {
        e[i] = r;
        for (int w = 0; w < nW; w++) nx[w] = cur[w] | M[i][r][w];
        if (rec(i + 1, nx)) return 1;
    }
    return 0;
}
static int cmpi(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: lift1 k p l < bases\n"); return 2; }
    k = atoi(argv[1]); p = atoi(argv[2]); l = atoi(argv[3]); h = (p - 1) / 2;
    nel = 0;
    for (int s = 1; s < l; s++) for (int a = 0; a < p; a++) {
        int a2 = (p - a) % p, s2 = (l - s) % l;
        if (s2 < s || (s2 == s && a2 < a)) continue;
        elA[nel] = a; elS[nel] = s; nel++;
    }
    nW = (nel + 63) / 64;
    if (nW > MAXW || l > 64 || k > MAXK) { fprintf(stderr, "too large\n"); return 2; }
    memset(FULL, 0, sizeof FULL);
    for (int x = 0; x < nel; x++) FULL[x / 64] |= 1ULL << (x % 64);
    long lp = (long)l * p;
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        int n = 0; char *s = line, *q;
        for (;;) { long x = strtol(s, &q, 10); if (q == s) break; if (n < MAXK) { long r = ((x % p) + p) % p; base[n++] = (int)(r <= h ? r : p - r); } s = q; }
        if (n == 0) continue;
        if (n != k) { fprintf(stderr, "bad line\n"); return 2; }
        qsort(base, k, sizeof(int), cmpi);
        for (int i = 0; i < k; i++) for (int r = 0; r < l; r++) {
            memset(M[i][r], 0, sizeof(uint64_t) * nW);
            for (int x = 0; x < nel; x++) {
                long y = ((long)l * elA[x] % lp * base[i] + (long)p * elS[x] * r) % lp;
                long d = y < lp - y ? y : lp - y;
                if ((long)(k + 1) * d < lp) M[i][r][x / 64] |= 1ULL << (x % 64);
            }
        }
        memset(SUF[k], 0, sizeof SUF[k]);
        for (int i = k - 1; i >= 0; i--) for (int w = 0; w < nW; w++) { uint64_t u = SUF[i + 1][w]; for (int r = 0; r < l; r++) u |= M[i][r][w]; SUF[i][w] = u; }
        uint64_t z[MAXW] = {0};
        printf("%d\n", rec(0, z));
    }
    return 0;
}
