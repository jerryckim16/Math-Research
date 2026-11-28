/* jointcov.c -- enumerate, WITHOUT enumerating level one, every level-one base
 * that has an extended-improper ("retained") lift to level L (mode F), or
 * both a retained lift to level 2 and one to level 3 (mode J, L = 6).
 * Notes: notes/lonely-runner/enumfree17.md, sections 1-2 (Lemma M, Lemma J).
 *
 * Usage: jointcov k p L MODE [NODECAP]
 *   MODE F : universe = all slices s in Z_L     (bases with a retained L-lift)
 *   MODE J : L must be 6; slices s in {2,3,4}   (retained 2-lift AND 3-lift)
 *   Output: lines "LEAF r  v_1:r_1 ... v_t:r_t"  (a covering item set T of size t
 *   and r = k - t free extra coordinates for which some residue choice passes
 *   the side conditions), then a final JSON summary line "# {...}".
 *
 * Model (Lemma M of the note).  An item is a pair (v, r): a folded class
 * v in [1, h] and a residue r in Z_L; it stands for a coordinate w with
 * w = v (mod p), w = r (mod L).  The universe is the set of grid times
 * (a, s) in Z_p x S, S the slice set, minus (0,0), folded by (a,s) ~ (-a,-s).
 * Item (v, r) blocks (a, s) iff (k+1) d_{Lp}(L a v + p s r) < L p, i.e.
 * || a v / p + s r / L || < 1/(k+1).  A tuple is witness-free on the slices S
 * iff its items block every element of the universe.  For S = Z_L this is
 * "no witness at level L"; for MODE J it is "no witness at level 2 and none at
 * level 3" for the projections r mod 2 and r mod 3.
 *
 * Side conditions (extended properness (b), (c)), checked on the residue
 * multiset: MODE F: gcd clause at L and Lemma S at every d | L, d >= 2.
 * MODE J: the same at level 2 for (r mod 2) and at level 3 for (r mod 3).
 *
 * Search.  A covering multiset S of items contains a covering set.  The DFS
 * branches on the uncovered element with the fewest allowed items; in the
 * i-th branch the first i-1 candidates are forbidden in that subtree.  So
 * every covering multiset S reaches exactly one leaf T (first-choice rule),
 * with T a subset of supp(S), and S = T + extras.  At the leaf we only test
 * whether SOME residues for the k - |T| extras satisfy the side conditions;
 * the extras' classes are unconstrained.  Root: by the unit action of Z_p
 * every base orbit has a member containing class 1, and by the global unit
 * action of Z_L on residues (Lemma B of midprimes17.md) the item of class 1
 * may be taken with r a minimal representative of its Z_L^* orbit.
 * Cuts (sound): an uncovered element with no allowed item; the k - |T|
 * largest gains of allowed items sum to less than the number uncovered.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

#define MAXK 24
#define MAXW 64          /* words per universe bitset (<= 4096 elements) */
#define MAXIW 64         /* words per item bitset */
static int k, p, h, L, mode;
static int nel, nW, nit, nIW;
static int elA[4096], elS[4096];
static uint64_t *IT;     /* IT[i*nW..]: elements blocked by item i */
static uint64_t *EC;     /* EC[e*nIW..]: items blocking element e */
static int itV[4096], itR[4096];
static unsigned long long nodes, leaves, NODECAP = ~0ULL; static int capped;
static int Tset[MAXK], tn, tmax;   /* tmax: most items in a leaf (env TMAX, default k) */

static int gcdi(int a, int b) { if (a < 0) a = -a; if (b < 0) b = -b; while (b) { int t = a % b; a = b; b = t; } return a; }
static int popc(uint64_t x) { return __builtin_popcountll(x); }
static long cdiv(long a, long b) { return (a + b - 1) / b; }

/* extended properness (b)/(c) at level l for residues e[0..n-1] mod l: returns 1 if settled */
static int settled(const int *e, int n, int l) {
    for (int i = 0; i < n; i++) { int g = l; for (int j = 0; j < n && g > 1; j++) if (j != i) g = gcdi(g, e[j]); if (g > 1) return 1; }
    for (int d = 2; d <= l; d++) if (l % d == 0) {
        int ne = 0; long cost = 0;
        for (int i = 0; i < n; i++) if (e[i] % d) { int g = gcdi(e[i], d); ne++; cost += (long)g * cdiv(2L * d, (long)(k + 1) * g); }
        if (ne >= 2 && cost < d) return 1;
    }
    return 0;
}
static int side_ok(const int *r) {   /* r[0..k-1] residues mod L; 1 if retained by (b),(c) */
    int e[MAXK];
#ifdef NOSIDE   /* negative control for the tests: side conditions ignored (unsound) */
    return 1;
#endif
    if (mode == 'F') return !settled(r, k, L);
    for (int i = 0; i < k; i++) e[i] = r[i] % 2;
    if (settled(e, k, 2)) return 0;
    for (int i = 0; i < k; i++) e[i] = r[i] % 3;
    return !settled(e, k, 3);
}
/* is there a residue multiset for the 'nx' extras making the tuple pass? */
static int extras_ok(int *r, int t, int nx, int minr) {
    if (nx == 0) return side_ok(r);
    for (int x = minr; x < L; x++) { r[t] = x; if (extras_ok(r, t + 1, nx - 1, x)) return 1; }
    return 0;
}

static void leaf(void) {
    int r[MAXK];
    for (int i = 0; i < tn; i++) r[i] = itR[Tset[i]];
    if (!extras_ok(r, tn, k - tn, 0)) return;
    leaves++;
    printf("LEAF %d", k - tn);
    for (int i = 0; i < tn; i++) printf(" %d:%d", itV[Tset[i]], itR[Tset[i]]);
    printf("\n");
}

static int knuth; static double kprod, kest; static unsigned long long rng = 88172645463325252ULL;
static unsigned long long xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static void dfs(uint64_t *unc, uint64_t *allow) {
    if (capped) return;
    if (knuth) kest += kprod;
    if (++nodes > NODECAP) { capped = 1; return; }
    int nu = 0; for (int w = 0; w < nW; w++) nu += popc(unc[w]);
    if (nu == 0) { leaf(); return; }
    int left = tmax - tn; if (left <= 0) return;
    /* fewest-candidates element */
    int best = -1, bc = 1 << 30;
    for (int w = 0; w < nW; w++) for (uint64_t x = unc[w]; x; x &= x - 1) {
        int e = w * 64 + __builtin_ctzll(x); const uint64_t *ec = EC + (size_t)e * nIW; int c = 0;
        for (int j = 0; j < nIW; j++) c += popc(ec[j] & allow[j]);
        if (c < bc) { bc = c; best = e; if (c == 0) return; }
    }
    /* counting bound: sum of the 'left' largest gains */
    int top[MAXK]; for (int i = 0; i < left; i++) top[i] = 0;
    for (int j = 0; j < nIW; j++) for (uint64_t x = allow[j]; x; x &= x - 1) {
        int it = j * 64 + __builtin_ctzll(x); const uint64_t *m = IT + (size_t)it * nW; int g = 0;
        for (int w = 0; w < nW; w++) g += popc(m[w] & unc[w]);
        if (g > top[left - 1]) { int q = left - 1; while (q > 0 && top[q - 1] < g) { top[q] = top[q - 1]; q--; } top[q] = g; }
    }
    long s = 0; for (int i = 0; i < left; i++) s += top[i];
    if (s < nu) return;
    uint64_t nal[MAXIW], nun[MAXW]; memcpy(nal, allow, sizeof(uint64_t) * nIW);
    const uint64_t *ec = EC + (size_t)best * nIW;
    if (knuth) {   /* Knuth's estimator: follow one uniformly random child */
        int cand[4096], nc = 0;
        for (int j = 0; j < nIW; j++) for (uint64_t x = ec[j] & allow[j]; x; x &= x - 1) cand[nc++] = j * 64 + __builtin_ctzll(x);
        int i = (int)(xr() % nc);
        for (int q = 0; q < i; q++) nal[cand[q] / 64] &= ~(1ULL << (cand[q] & 63));
        const uint64_t *m = IT + (size_t)cand[i] * nW;
        for (int w = 0; w < nW; w++) nun[w] = unc[w] & ~m[w];
        kprod *= nc; Tset[tn++] = cand[i]; dfs(nun, nal); tn--;
        return;
    }
    for (int j = 0; j < nIW; j++) for (uint64_t x = ec[j] & allow[j]; x; x &= x - 1) {
        int it = j * 64 + __builtin_ctzll(x); const uint64_t *m = IT + (size_t)it * nW;
        for (int w = 0; w < nW; w++) nun[w] = unc[w] & ~m[w];
#ifdef DROPRES   /* negative control for the tests: never branch on items with residue L-1 (incomplete) */
        if (itR[it] == L - 1) continue;
#endif
        Tset[tn++] = it; dfs(nun, nal); tn--;
        nal[j] &= ~(1ULL << (it & 63));
        if (capped) return;
    }
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: jointcov k p L F|J [NODECAP]\n"); return 2; }
    k = atoi(argv[1]); p = atoi(argv[2]); L = atoi(argv[3]); mode = argv[4][0];
    if (argc > 5) NODECAP = strtoull(argv[5], 0, 10);
    h = (p - 1) / 2; tmax = getenv("TMAX") ? atoi(getenv("TMAX")) : k; if (tmax > k) tmax = k;
    if (k > MAXK || (mode != 'F' && mode != 'J') || (mode == 'J' && L != 6)) { fprintf(stderr, "bad args\n"); return 2; }
    int inS[64] = {0};
    for (int s = 0; s < L; s++) inS[s] = (mode == 'F') ? 1 : (s == 0 || s == 2 || s == 3 || s == 4);
    /* folded universe: (a,s) ~ (-a,-s); keep the lexicographically smaller rep */
    nel = 0;
    for (int s = 0; s < L; s++) if (inS[s]) for (int a = 0; a < p; a++) {
        if (a == 0 && s == 0) continue;
        int a2 = (p - a) % p, s2 = (L - s) % L;
        if (s2 < s || (s2 == s && a2 < a)) continue;
        elA[nel] = a; elS[nel] = s; nel++;
    }
    nit = h * L; nW = (nel + 63) / 64; nIW = (nit + 63) / 64;
    if (nW > MAXW || nIW > MAXIW) { fprintf(stderr, "too large\n"); return 2; }
    IT = calloc((size_t)nit * nW, 8); EC = calloc((size_t)nel * nIW, 8);
    long Lp = (long)L * p;
    for (int v = 1; v <= h; v++) for (int r = 0; r < L; r++) {
        int it = (v - 1) * L + r; itV[it] = v; itR[it] = r;
        for (int e = 0; e < nel; e++) {
            long x = (((long)L * elA[e] % Lp) * v + (long)p * elS[e] * r) % Lp;
            long d = x < Lp - x ? x : Lp - x;
            if ((long)(k + 1) * d < Lp) { IT[(size_t)it * nW + e / 64] |= 1ULL << (e % 64); EC[(size_t)e * nIW + it / 64] |= 1ULL << (it % 64); }
        }
    }
    uint64_t unc[MAXW] = {0}, allow[MAXIW] = {0};
    for (int e = 0; e < nel; e++) unc[e / 64] |= 1ULL << (e % 64);
    if (getenv("SKIP")) {   /* drop the slice-0 times listed in SKIP (comma separated) from the universe */
        char *q = getenv("SKIP");
        while (*q) { int a = (int)strtol(q, &q, 10); for (int e = 0; e < nel; e++) if (elS[e] == 0 && elA[e] == a) unc[e / 64] &= ~(1ULL << (e % 64)); if (*q == ',') q++; else break; }
    }
    for (int it = 0; it < nit; it++) allow[it / 64] |= 1ULL << (it % 64);
    if (getenv("KNUTH")) {   /* estimate the tree size from KNUTH random probes per root branch */
        knuth = atoi(getenv("KNUTH")); if (getenv("SEED")) rng ^= strtoull(getenv("SEED"), 0, 10) * 0x9E3779B97F4A7C15ULL;
        double tot = 0, tot2 = 0; int nr = 0;
        for (int r = 0; r < L; r++) {
            int minimal = 1; for (int u = 1; u < L; u++) if (gcdi(u, L) == 1 && (u * r) % L < r) minimal = 0;
            if (!minimal) continue;
            double s1 = 0, s2 = 0;
            for (int q = 0; q < knuth; q++) {
                uint64_t nun[MAXW]; const uint64_t *m = IT + (size_t)r * nW;
                for (int w = 0; w < nW; w++) nun[w] = unc[w] & ~m[w];
                kest = 0; kprod = 1; tn = 0; Tset[tn++] = r; dfs(nun, allow); tn--;
                s1 += kest; s2 += kest * kest;
            }
            double mu = s1 / knuth, var = s2 / knuth - mu * mu;
            printf("# root r=%d estimate %.3e +- %.1e\n", r, mu, var > 0 ? sqrt(var / knuth) : 0.0);
            tot += mu; tot2 += var > 0 ? var / knuth : 0; nr++;
        }
        printf("# total estimate %.3e +- %.1e nodes\n", tot, sqrt(tot2));
        return 0;
    }
    /* root: item (1, r), r minimal in its orbit under the units of Z_L */
    for (int r = 0; r < L; r++) {
        int minimal = 1;
        for (int u = 1; u < L; u++) if (gcdi(u, L) == 1 && (u * r) % L < r) minimal = 0;
        if (!minimal) continue;
        int it = r; /* v = 1 */
        uint64_t nun[MAXW]; const uint64_t *m = IT + (size_t)it * nW;
        for (int w = 0; w < nW; w++) nun[w] = unc[w] & ~m[w];
        Tset[tn++] = it; dfs(nun, allow); tn--;
    }
    printf("# {\"k\": %d, \"p\": %d, \"L\": %d, \"mode\": \"%c\", \"elements\": %d, \"items\": %d, \"nodes\": %llu, \"leaves\": %llu, \"capped\": %d}\n",
           k, p, L, mode, nel, nit, nodes, leaves, capped);
    return 0;
}
