/* bf.c -- brute force reference for jfast.c.  Usage: bf k N
 * Runs over ALL k-multisets of folded units of Z_N, with no symmetry and no
 * pruning, and tests coverage of every folded nonzero time from the
 * definition (class w covers time a iff (k+1) d_N(a w) < N).  Prints
 *   total   = number of covering k-multisets,
 *   orbits  = number of orbits under the folded unit group (canonical form:
 *             minimum over ALL units u of sort(fold(u M)); independent of
 *             jfast's "units w_i^{-1} only" shortcut),
 *   minsupp = least number of distinct classes in a covering multiset.
 * Feasible while C(T+k-1, k) is at most about 10^10.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int k, N, h, T, cls[4096], M[64], minsupp = 1 << 30;
static unsigned long long total, orbits;
static int gcdi(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static int fold(long x) { x %= N; return (int)(x <= h ? x : N - x); }
static int cmpi(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }
static void test(void) {
    for (int a = 1; a <= h; a++) { int ok = 0; for (int i = 0; i < k && !ok; i++) if ((long)(k + 1) * fold((long)a * M[i]) < N) ok = 1; if (!ok) return; }
    total++;
    int s = 1; for (int i = 1; i < k; i++) s += M[i] != M[i - 1]; if (s < minsupp) minsupp = s;
    int t[64];
    for (int c = 0; c < T; c++) { for (int j = 0; j < k; j++) t[j] = fold((long)cls[c] * M[j]); qsort(t, k, sizeof(int), cmpi);
        for (int j = 0; j < k; j++) if (t[j] != M[j]) { if (t[j] < M[j]) return; break; } }
    orbits++;
}
static void rec(int s, int from) { if (s == k) { test(); return; } for (int c = from; c < T; c++) { M[s] = cls[c]; rec(s + 1, c); } }
int main(int argc, char **argv) {
    if (argc < 3) return 2;
    k = atoi(argv[1]); N = atoi(argv[2]); h = (N - 1) / 2;
    for (int w = 1; w <= h; w++) if (gcdi(w, N) == 1) cls[T++] = w;
    rec(0, 0);
    printf("{\"k\": %d, \"N\": %d, \"total\": %llu, \"orbits\": %llu, \"minsupp\": %d}\n", k, N, total, orbits, total ? minsupp : -1);
    return 0;
}
