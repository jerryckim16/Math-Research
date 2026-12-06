/* digits.c -- exhaustive digit-by-digit search for S(p^A).
 * See notes/lonely-runner/forced-divisor17-odd.md, section 2.
 *
 * S(p^A): v in Z^17 with (W) no lonely time on (1/p^A)Z (threshold 1/18) and
 * (V) sum_i min(v_p(v_i), E) < E.  Only v mod p^A matters, coordinate signs
 * and order do not.  The search enumerates, level by level (b = 1..A), all
 * 17-multisets y mod p^b (canonical sign: first nonzero base-p digit of a
 * free coordinate is <= (p-1)/2; for p = 2, the digit after the first 1 is 0)
 * with
 *   cover(b):  every unit time s/p^b is killed: some i has 18|y_i s mods p^b| < p^b;
 *   budget(b): sum_i min(v_p(y_i mod p^b), b, E) < E;
 *   look(b):   (only if b < A, or always with DIG_LOOK=1) for every unit s mod
 *              p^b: sum_i cap_i(s) >= p, where cap_i(s) bounds the number of
 *              the p lifts of s to level b+1 that coordinate i can kill, over
 *              all lifts of y_i (exact for p <= 7).
 * All three are necessary for the reduction mod p^b of a v in S(p^A)
 * (look(b) for S(p^(b+1))).  Depth first; children of a node = digit vectors,
 * found by a small CSP (cspsolve) with bit-parallel propagation over times.
 * Coordinates equal mod p^(b-1) are interchangeable: their digits are taken
 * in non-decreasing order.
 *
 * Fixed coordinates (symmetry breaking / case split, justified in the note):
 * argv "fix" values f_1.. are residues mod p^A; coordinate j is y_j = f_j.
 *
 * Usage: digits p E A [f_1 f_2 ...]
 * Env: DIG_LOOK=1   apply look(A) too (then "no node at level A" proves
 *                   S(p^(A+1)) empty, not S(p^A));
 *      DIG_SPLIT=b DIG_PART=i DIG_NPARTS=n DIG_DONE=file: subtrees below the
 *                   level-b nodes; only idx % n == i; log / resume;
 *      DIG_NOLOOKLEVEL=b  at level b < A search with cover and budget only,
 *                   count and print these nodes ("COVER b:", elements of
 *                   S(p^b) containing the fixed coordinates), then filter by
 *                   look(b) exactly;
 *      DIG_TIGHT=0, DIG_CAPBRANCH=0|1|2  switch off / vary sound propagation
 *                   and branching rules (results must not change);
 *      DIG_MINVAL=m DIG_MINVALLEVEL=l  drop the level-l nodes with
 *                   sum_i min(v_p(y_i mod p^l), l, E) < m (case split: the
 *                   dropped part is the search with E = m);
 *      DIG_PRINTSPLIT=1  print every level-DIG_SPLIT node as "SPLIT idx: y";
 *      DIG_STOPFIRST=1  exit at the first node of level A (witness search);
 *      DIG_STAB=0   do not use the residual symmetry (see lift());
 *      DIG_UNITSONLY=1  every free coordinate is a unit (a case of (V));
 *      DIG_CANON=L  (p = 3, with DIG_UNITSONLY) the caller asserts that every
 *                   unit maps S(p^A) with the fixed coordinates to itself.
 *                   Then nodes of level b <= L are kept only if their sorted
 *                   list of free residues mod p^b is least among its images
 *                   under the units fixing the parent multiset mod p^(b-1),
 *                   and the residual-symmetry rule is used from position L on;
 *      DIG_STABFROM=a0  use it from digit position a0 on (see lift(); the
 *                   caller must justify it);
 *      DIG_MAXLEVEL=b  stop at level b < A and print its nodes (they satisfy
 *                   look(b), computed for the grid p^A);
 *      DIG_PRINT=n  print the first n nodes of level A (default 5);
 *      DIG_MAXCSP=n stop after n CSP nodes (exit 3).
 * Output: per level the number of nodes; nodes of level A are witnesses of
 * S(p^A) when DIG_LOOK is off (re-checked by check_witness.py).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define K 17
#define NTH 18
#define MAXP 32
#define MAXA 12
#define W 64                    /* words per time bitset: <= 4096 unit times per level */
#define BMAX 10                 /* capacity planes: 2^Bv > 18 p */
static int Bv;

static int p, E, A, LOOK = 0, nfix = 0, nprint = 5;
static long long pw[MAXA + 2], fixv[K];
static long long cnt[MAXA + 2], cntc[MAXA + 2], cspn, maxcsp, sub0[MAXA + 2], subc0[MAXA + 2];
static int nolook = -1, minval = 0, minvallev = -1;
static int splitb = -1, part = 0, nparts = 1;
static int fastcap, tightprop, capbranch = 1, printsplit, stopfirst, stab = 1, maxlevel = -1, stabfrom = 0, canon = 0, unitsonly = 0;
static long long subidx; static FILE *donef; static char *doneset; static long long donecap = 1 << 26;

typedef struct {
    int b, nT, w, look, lookcsp;
    int nstab; int stabu[243];  /* DIG_CANON: units fixing the parent multiset */
    long long y[K];             /* values mod p^(b-1) */
    int grp[K];                 /* group id; equal ids are interchangeable */
    uint64_t Kl[K][MAXP][W];    /* (i,d): times killed */
    uint64_t Cp[K][MAXP][BMAX][W]; /* (i,d): capacity, binary planes */
    uint64_t C1[K][MAXP][W], CF[K][MAXP][W];  /* p <= 7: capacity = 1 / = p (it is 0, 1 or p) */
    uint64_t all[W];
} lev_t;
static lev_t *lev[MAXA + 2];
static int *tl[MAXA + 2], ntl[MAXA + 2];

static int vp(long long y, int b) { if (y % pw[b] == 0) return b; int k = 0; while (y % p == 0) { y /= p; k++; } return k; }
static void lift(int a, const long long *y, const int *isfix);

static void emit(lev_t *L, const uint32_t *dom) {
    int b = L->b;
    long long y[K]; int isfix[K];
    for (int i = 0; i < K; i++) { y[i] = L->y[i] + pw[b - 1] * __builtin_ctz(dom[i]); isfix[i] = i < nfix; }
    /* sort the free coordinates */
    for (int i = nfix + 1; i < K; i++) { long long v = y[i]; int j = i; while (j > nfix && y[j - 1] > v) { y[j] = y[j - 1]; j--; } y[j] = v; }
    if (canon && b <= canon) {      /* least in its orbit, level by level */
        long long P = pw[b];
        for (int k = 0; k < L->nstab; k++) {
            long long u = L->stabu[k], img[K];
            int n = 0;
            for (int i = nfix; i < K; i++) img[n++] = (y[i] * u) % P;
            for (int i = 1; i < n; i++) { long long v = img[i]; int j = i; while (j > 0 && img[j - 1] > v) { img[j] = img[j - 1]; j--; } img[j] = v; }
            int c = 0;
            for (int i = 0; i < n && !c; i++) c = (img[i] > y[nfix + i]) - (img[i] < y[nfix + i]);
            if (c < 0) return;
        }
    }
    if (L->look && !L->lookcsp) {   /* cover-only node: count, print, then the exact look test */
        cntc[b]++;
        if (cntc[b] <= nprint) { printf("COVER %d:", b); for (int i = 0; i < K; i++) printf(" %lld", y[i]); printf("\n"); fflush(stdout); }
        for (int t = 0; t < L->nT; t++) {
            int c = 0;
            for (int i = 0; i < K; i++) { int d = __builtin_ctz(dom[i]);
                if (fastcap) c += (int)((L->C1[i][d][t >> 6] >> (t & 63)) & 1) + p * (int)((L->CF[i][d][t >> 6] >> (t & 63)) & 1);
                else for (int j = 0; j < Bv; j++) c += (int)((L->Cp[i][d][j][t >> 6] >> (t & 63)) & 1) << j; }
            if (c < p) return;
        }
    }
    if (b == minvallev) {           /* case split by valuation: keep only val >= minval */
        int val = 0;
        for (int i = 0; i < K; i++) { int v = vp(y[i], b); val += v < E ? v : E; }
        if (val < minval) return;
    }
    cnt[b]++;
    if (b == maxlevel && b < A) {
        if (cnt[b] <= nprint) { printf("NODE %d:", b); for (int i = 0; i < K; i++) printf(" %lld", y[i]); printf("\n"); }
        return;
    }
    if (b == A) {
        if (cnt[b] <= nprint) { printf("NODE %d:", b); for (int i = 0; i < K; i++) printf(" %lld", y[i]); printf("\n"); fflush(stdout); }
        if (stopfirst) { printf("digits: stopped at the first node of level %d (csp=%lld)\n", A, cspn); exit(0); }
        return;
    }
    if (b == splitb) {
        long long id = subidx++;
        if (printsplit) { printf("SPLIT %lld:", id); for (int i = 0; i < K; i++) printf(" %lld", y[i]); printf("\n"); }
        if (id % nparts != part) return;
        if (doneset && id < donecap && doneset[id]) return;
        long long c0 = cspn; memcpy(sub0, cnt, sizeof cnt); memcpy(subc0, cntc, sizeof cntc);
        lift(b, y, isfix);
        if (donef) {
            fprintf(donef, "%lld %lld", id, cspn - c0);
            for (int l = b + 1; l <= A; l++) fprintf(donef, " %lld", cnt[l] - sub0[l]);
            fprintf(donef, " c %lld", nolook > b ? cntc[nolook] - subc0[nolook] : 0);
            fprintf(donef, "\n"); fflush(donef);
        }
        return;
    }
    lift(b, y, isfix);
}

static void cspsolve(lev_t *L, uint32_t *dom) {
    const int w = L->w, lookg = L->lookcsp && !fastcap, lookf = L->lookcsp && fastcap;
    uint64_t o1[K][w], of[K][w], g[p + 3][w];
    uint64_t cov[w], c1[w], c2[w], c3[w], U[K][w], cpo[lookg ? K : 1][BMAX][w], pl[BMAX + 1][w];   /* VLAs: small frames */

    for (;;) {
        cspn++;
        if (maxcsp && cspn > maxcsp) { fprintf(stderr, "digits: CSP node limit\n"); exit(3); }
        /* order within groups: digits non-decreasing */
        for (int i = nfix + 1; i < K; i++) if (L->grp[i] == L->grp[i - 1]) {
            if (!dom[i - 1]) return;
            dom[i] &= ~((dom[i - 1] & -dom[i - 1]) - 1);
        }
        for (int i = K - 2; i >= nfix; i--) if (L->grp[i] == L->grp[i + 1]) {
            if (!dom[i + 1]) return;
            int hb = 31 - __builtin_clz(dom[i + 1]);
            dom[i] &= (hb == 31 ? ~0u : ((1u << (hb + 1)) - 1));
        }
        for (int i = 0; i < K; i++) if (!dom[i]) return;
        memset(cov, 0, 8 * w); memset(c1, 0, 8 * w); memset(c2, 0, 8 * w); memset(c3, 0, 8 * w);
        if (lookf) { for (int k = 1; k <= p + 2; k++) memset(g[k], 0, 8 * w); memset(g[0], 0xff, 8 * w); }
        if (lookg) {       /* counter starts at 2^Bv - p: overflow <=> sum >= p; no wrap since sum <= 17p */
            int off = (1 << Bv) - p;
            for (int j = 0; j < Bv; j++) for (int x = 0; x < w; x++) pl[j][x] = ((off >> j) & 1) ? ~0ULL : 0;
            memset(pl[Bv], 0, 8 * w);
        }
        for (int i = 0; i < K; i++) {
            uint64_t a[w];
            memset(U[i], 0, 8 * w); memset(a, 0xff, 8 * w);
            if (lookg) for (int j = 0; j < Bv; j++) memset(cpo[i][j], 0, 8 * w);
            if (lookf) { memset(o1[i], 0, 8 * w); memset(of[i], 0, 8 * w); }
            for (uint32_t m = dom[i]; m; m &= m - 1) {
                int d = __builtin_ctz(m);
                const uint64_t *k = L->Kl[i][d];
                for (int x = 0; x < w; x++) { U[i][x] |= k[x]; a[x] &= k[x]; }
                if (lookg) for (int j = 0; j < Bv; j++) { const uint64_t *c = L->Cp[i][d][j]; for (int x = 0; x < w; x++) cpo[i][j][x] |= c[x]; }
                if (lookf) { const uint64_t *c = L->C1[i][d], *f = L->CF[i][d]; for (int x = 0; x < w; x++) { o1[i][x] |= c[x]; of[i][x] |= f[x]; } }
            }
            for (int x = 0; x < w; x++) {
                cov[x] |= a[x];
                uint64_t u = U[i][x];
                c3[x] |= c2[x] & u; c2[x] |= c1[x] & u; c1[x] |= u;
            }
            if (lookf) for (int x = 0; x < w; x++) {     /* g[k]: sum >= k, saturating at p + 2 */
                uint64_t o = o1[i][x], f = of[i][x];
                for (int k = p + 2; k >= 1; k--) g[k][x] |= (o & g[k - 1][x]) | (f & (k <= p ? ~0ULL : g[k - p][x]));
            }
            if (lookg) for (int x = 0; x < w; x++) {
                uint64_t carry = 0;
                for (int j = 0; j < Bv; j++) {
                    uint64_t s = pl[j][x] ^ cpo[i][j][x] ^ carry;
                    carry = (pl[j][x] & cpo[i][j][x]) | (carry & (pl[j][x] ^ cpo[i][j][x]));
                    pl[j][x] = s;
                }
                pl[Bv][x] |= carry;
            }
        }
        int two = -1, any = -1, anyf = 0, anyt = 0;
        uint64_t F[w], T[w];
        for (int x = 0; x < w; x++) {
            uint64_t unc = L->all[x] & ~cov[x];
            if (unc & ~c1[x]) return;
            F[x] = unc & ~c2[x]; anyf |= (F[x] != 0);
            T[x] = 0;
            if (lookg) {
                if (L->all[x] & ~pl[Bv][x]) return;
                if (tightprop) { uint64_t z = 0; for (int j = 0; j < Bv; j++) z |= pl[j][x]; T[x] = L->all[x] & ~z; anyt |= (T[x] != 0); }
            }
            if (lookf) {
                if (L->all[x] & ~g[p][x]) return;
                if (tightprop) { T[x] = L->all[x] & ~g[p + 1][x]; anyt |= (T[x] != 0); }
            }
            if (two < 0 && (unc & ~c3[x])) two = x * 64 + __builtin_ctzll(unc & ~c3[x]);
            if (any < 0 && unc) any = x * 64 + __builtin_ctzll(unc);
        }
        /* propagation: a time with one option forces it; a time whose capacity
           bound is exactly p forces every coordinate to a digit of maximal capacity */
        int changed = 0;
        if (anyf || anyt) for (int i = 0; i < K; i++) {
            if (!(dom[i] & (dom[i] - 1))) continue;
            for (uint32_t m = dom[i]; m; m &= m - 1) {
                int d = __builtin_ctz(m); uint64_t bad = 0;
                if (anyf) { const uint64_t *k = L->Kl[i][d]; for (int x = 0; x < w; x++) bad |= F[x] & U[i][x] & ~k[x]; }
                if (anyt && !bad && lookg) for (int j = 0; j < Bv; j++) { const uint64_t *c = L->Cp[i][d][j]; for (int x = 0; x < w; x++) bad |= T[x] & (cpo[i][j][x] ^ c[x]); }
                if (anyt && !bad && lookf) { const uint64_t *c = L->C1[i][d], *f = L->CF[i][d];
                    for (int x = 0; x < w; x++) bad |= T[x] & ((of[i][x] ^ f[x]) | (~of[i][x] & (o1[i][x] ^ c[x]))); }
                if (bad) { dom[i] &= ~(1u << d); changed = 1; }
            }
            if (!dom[i]) return;
        }
        if (changed) continue;
        if (any < 0) {
            int i;
            for (i = 0; i < K; i++) if (dom[i] & (dom[i] - 1)) break;
            if (i == K) { emit(L, dom); return; }
            for (uint32_t m = dom[i]; m; m &= m - 1) {
                uint32_t d2[K]; memcpy(d2, dom, sizeof d2); d2[i] = m & -m;
                cspsolve(L, d2);
            }
            return;
        }
        /* branching on a capacity constraint with slack 1 (sum = p + 1) */
        if (L->lookcsp && tightprop && capbranch && (two < 0 || capbranch == 2)) {
            int tc = -1;
            for (int x = 0; x < w && tc < 0; x++) {
                uint64_t z;
                if (lookf) z = L->all[x] & g[p + 1][x] & ~g[p + 2][x];
                else { z = L->all[x] & pl[0][x]; for (int j = 1; j < Bv; j++) z &= ~pl[j][x]; }
                while (z && tc < 0) {
                    int t = x * 64 + __builtin_ctzll(z); z &= z - 1;
                    for (int i = 0; i < K && tc < 0; i++) {
                        if (!(dom[i] & (dom[i] - 1))) continue;
                        uint32_t mx = 0;
                        for (uint32_t m = dom[i]; m; m &= m - 1) { int d = __builtin_ctz(m), eq = 1;
                            if (lookf) { if ((((of[i][x] ^ L->CF[i][d][x]) | (~of[i][x] & (o1[i][x] ^ L->C1[i][d][x]))) >> (t & 63)) & 1) eq = 0; }
                            else for (int j = 0; j < Bv; j++) if (((L->Cp[i][d][j][x] ^ cpo[i][j][x]) >> (t & 63)) & 1) eq = 0;
                            if (eq) mx |= 1u << d; }
                        if (mx != dom[i]) {
                            uint32_t d2[K]; memcpy(d2, dom, sizeof d2); d2[i] = dom[i] & ~mx;
                            cspsolve(L, d2);
                            dom[i] = mx; tc = t;
                        }
                    }
                }
            }
            if (tc >= 0) continue;
        }
        int t = two >= 0 ? two : any;
        for (int i = 0; i < K; i++) {
            if (!((U[i][t >> 6] >> (t & 63)) & 1)) continue;
            uint32_t km = 0;
            for (uint32_t m = dom[i]; m; m &= m - 1) { int d = __builtin_ctz(m); if ((L->Kl[i][d][t >> 6] >> (t & 63)) & 1) km |= 1u << d; }
            uint32_t d2[K]; memcpy(d2, dom, sizeof d2); d2[i] = km;
            cspsolve(L, d2);
            dom[i] &= ~km;
            if (!dom[i]) return;
        }
        return;
    }
}

/* y: values mod p^a (fixed first, free sorted) */
static void lift(int a, const long long *y, const int *isfix) {
    int b = a + 1;
    lev_t *L = lev[b];
    L->b = b; L->nT = ntl[b]; L->w = (L->nT + 63) / 64; L->look = (b < A) || LOOK; L->lookcsp = L->look && b != nolook;
    memcpy(L->y, y, sizeof L->y);
    const int w = L->w;
    long long P = pw[b], P1 = pw[b + 1];
    int mr = p / NTH + 1;
    for (int i = 0; i < K; i++) {
        L->grp[i] = (i < nfix) ? i : ((i > nfix && y[i] == y[i - 1]) ? L->grp[i - 1] : i);
        for (int d = 0; d < p; d++) {
            memset(L->Kl[i][d], 0, 8 * w);
            if (L->look && fastcap) { memset(L->C1[i][d], 0, 8 * w); memset(L->CF[i][d], 0, 8 * w); }
            if (L->look && !fastcap) for (int j = 0; j < Bv; j++) memset(L->Cp[i][d][j], 0, 8 * w);
        }
        for (int t = 0; t < L->nT; t++) {
            long long s = tl[b][t];
            long long r0 = (y[i] * s) % P, q = (pw[a] * s) % P;
            for (int d = 0; d < p; d++) {
                long long r = r0 + d * q; r %= P; if (2 * r > P) r -= P;
                long long ar = r < 0 ? -r : r;
                if (NTH * ar < P) L->Kl[i][d][t >> 6] |= 1ULL << (t & 63);
                if (!L->look) continue;
                int c = 0;
                if (i < nfix && b < A) {     /* exact: lifts s + P m of s killed by the fixed value */
                    if ((int)((fixv[i] / pw[a]) % p) != d) continue;
                    long long f = fixv[i] % P1;
                    for (int m = 0; m < p; m++) { long long z = (f * ((s + P * m) % P1)) % P1; if (2 * z > P1) z = P1 - z; if (NTH * z < P1) c++; }
                } else {
                    for (int m = -mr; m <= mr; m++) { long long z = r + P * m; if (z < 0) z = -z; if (NTH * z < P1) c++; }
                    if ((y[i] + pw[a] * d) % p == 0) c = c ? p : 0;
                    if (c > p) c = p;
                }
                if (fastcap) {
                    if (c != 0 && c != 1 && c != p) { fprintf(stderr, "digits: capacity %d outside {0,1,p}\n", c); exit(4); }
                    if (c == 1) L->C1[i][d][t >> 6] |= 1ULL << (t & 63);
                    if (c == p) L->CF[i][d][t >> 6] |= 1ULL << (t & 63);
                } else
                for (int j = 0; j < Bv; j++) if ((c >> j) & 1) L->Cp[i][d][j][t >> 6] |= 1ULL << (t & 63);
            }
        }
    }
    memset(L->all, 0, sizeof L->all);
    for (int t = 0; t < L->nT; t++) L->all[t >> 6] |= 1ULL << (t & 63);
    /* free coordinates that are 0 mod p^a: z0 of them stay 0 */
    int z1 = nfix, z2 = nfix; while (z2 < K && y[z2] == 0) z2++;
    int base = 0; uint32_t dom0[K];
    for (int i = 0; i < K; i++) {
        if (i < nfix) { int d = (int)((fixv[i] / pw[a]) % p); dom0[i] = 1u << d; int v = vp(fixv[i] % P, b); base += v < E ? v : E; }
        else if (i >= z2) {
            dom0[i] = (1u << p) - 1;
            if (p == 2 && y[i] == pw[a - 1]) dom0[i] = 1u;   /* sign for p = 2: the digit after the first 1 is 0 */
            int v = vp(y[i], a); base += v < E ? v : E;
        }
    }
    /* residual symmetry: if u = 1 + p^a k fixes every fixed coordinate mod p^A,
       then v -> u v preserves S(p^A), the fixed coordinates and all digits
       below position a, and adds k (y mod p) to digit a of every unit
       coordinate.  So digit a of one coordinate of the first group of free
       unit coordinates may be taken to be 0; in sorted order it is the first. */
    if (canon && b <= canon) {      /* units u = 1 mod 3, mod p^b, fixing the multiset y mod p^a */
        L->nstab = 0;
        for (long long u = 1; u < P; u += 3) {
            long long img[K]; int n = 0, same = 1;
            for (int i = nfix; i < K; i++) img[n++] = (y[i] * u) % pw[a];
            for (int i = 1; i < n; i++) { long long v = img[i]; int j = i; while (j > 0 && img[j - 1] > v) { img[j] = img[j - 1]; j--; } img[j] = v; }
            for (int i = 0; i < n; i++) if (img[i] != y[nfix + i]) same = 0;
            if (same && u != 1) L->stabu[L->nstab++] = (int)u;
        }
    }
    if (stab && !LOOK && a >= (p == 2 ? 2 : 1) && (!canon || a >= canon)) {
        int ok = 1;
        for (int i = 0; i < nfix; i++) if ((fixv[i] % pw[A - a < 0 ? 0 : (A - a)]) != 0) ok = 0;
        /* DIG_STABFROM=a0: the caller asserts that every unit u = 1 mod p^a0 maps
           S(p^A) with the fixed coordinates to itself (e.g. p = 3, A = 6, fixed
           81: whether 81 w kills a time of denominator <= 729 does not depend on
           the unit w, so the fixed coordinate stands for all 81 w). */
        if (stabfrom > 0 && a >= stabfrom) ok = 1;
        if (canon) ok = 1;
        if (ok) for (int i = z2; i < K; i++) if (y[i] % p) { dom0[i] = 1u; break; }
    }
    for (int z0 = 0; z0 <= z2 - z1; z0++) {
        if (unitsonly && (z0 > 0 || (a > 0 && z2 > z1))) continue;
        int val = base + z0 * (b < E ? b : E) + (z2 - z1 - z0) * (a < E ? a : E);
        if (val >= E) continue;
        uint32_t dom[K]; memcpy(dom, dom0, sizeof dom);
        for (int i = z1; i < z2; i++) dom[i] = (i - z1 < z0) ? 1u : (((1u << ((p - 1) / 2 + 1)) - 1) & ~1u);
        if (p == 2) for (int i = z1; i < z2; i++) if (i - z1 >= z0) dom[i] = 2u;
        cspsolve(L, dom);
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: digits p E A [fixed values mod p^A ...]\n"); return 1; }
    p = atoi(argv[1]); E = atoi(argv[2]); A = atoi(argv[3]);
    if (p >= MAXP || A > MAXA || 0) { fprintf(stderr, "bad parameters\n"); return 1; }
    for (Bv = 1; (1 << Bv) <= 18 * p; Bv++) ;
    pw[0] = 1; for (int i = 1; i <= A + 1; i++) pw[i] = pw[i - 1] * p;
    for (int i = 4; i < argc; i++) { fixv[nfix] = atoll(argv[i]) % pw[A]; if (fixv[nfix] < 0) fixv[nfix] += pw[A]; nfix++; }
    fastcap = (p <= 7); if (getenv("DIG_FASTCAP")) fastcap = atoi(getenv("DIG_FASTCAP")) && p <= 7;
    tightprop = (p <= 7);
    if (getenv("DIG_TIGHT")) tightprop = atoi(getenv("DIG_TIGHT")) && p <= 7;
    if (getenv("DIG_CAPBRANCH")) capbranch = atoi(getenv("DIG_CAPBRANCH"));
    if (getenv("DIG_LOOK")) LOOK = atoi(getenv("DIG_LOOK"));
    if (getenv("DIG_NOLOOKLEVEL")) nolook = atoi(getenv("DIG_NOLOOKLEVEL"));
    if (getenv("DIG_MINVAL")) { minval = atoi(getenv("DIG_MINVAL")); minvallev = atoi(getenv("DIG_MINVALLEVEL")); }
    if (getenv("DIG_PRINTSPLIT")) printsplit = atoi(getenv("DIG_PRINTSPLIT"));
    if (getenv("DIG_STOPFIRST")) stopfirst = atoi(getenv("DIG_STOPFIRST"));
    if (getenv("DIG_STABFROM")) stabfrom = atoi(getenv("DIG_STABFROM"));
    if (getenv("DIG_CANON")) canon = atoi(getenv("DIG_CANON"));
    if (getenv("DIG_UNITSONLY")) unitsonly = atoi(getenv("DIG_UNITSONLY"));
    if (canon && (p != 3 || !unitsonly || canon > 5)) { fprintf(stderr, "DIG_CANON needs p = 3, DIG_UNITSONLY=1, level <= 5\n"); return 1; }
    if (getenv("DIG_STAB")) stab = atoi(getenv("DIG_STAB"));
    if (getenv("DIG_MAXLEVEL")) maxlevel = atoi(getenv("DIG_MAXLEVEL"));
    if (getenv("DIG_PRINT")) nprint = atoi(getenv("DIG_PRINT"));
    if (getenv("DIG_MAXCSP")) maxcsp = atoll(getenv("DIG_MAXCSP"));
    if (getenv("DIG_SPLIT")) splitb = atoi(getenv("DIG_SPLIT"));
    if (getenv("DIG_PART")) part = atoi(getenv("DIG_PART"));
    if (getenv("DIG_NPARTS")) nparts = atoi(getenv("DIG_NPARTS"));
    if (getenv("DIG_DONE")) {
        doneset = calloc(donecap, 1);
        FILE *f = fopen(getenv("DIG_DONE"), "r");
        if (f) { char ln[1024]; while (fgets(ln, sizeof ln, f)) { long long id; if (strchr(ln, '\n') && sscanf(ln, "%lld", &id) == 1 && id >= 0 && id < donecap) doneset[id] = 1; } fclose(f); }
        donef = fopen(getenv("DIG_DONE"), "a");
    }
    for (int b = 1; b <= A; b++) {
        long long n = pw[b - 1] * (p - 1) / 2; if (p == 2) n = b == 1 ? 1 : pw[b - 2];
        if (n > 64 * W) { fprintf(stderr, "too many times at level %d\n", b); return 1; }
        tl[b] = malloc(sizeof(int) * (n + 1)); ntl[b] = 0;
        for (long long s = 1; 2 * s <= pw[b]; s++) if (s % p) tl[b][ntl[b]++] = (int)s;
        lev[b] = malloc(sizeof(lev_t));
        if (!lev[b]) { fprintf(stderr, "out of memory\n"); return 1; }
    }
    long long y[K]; int isfix[K];
    for (int i = 0; i < K; i++) { y[i] = 0; isfix[i] = i < nfix; }
    lift(0, y, isfix);
    printf("digits p=%d E=%d A=%d look=%d fixed=%d split=%d part=%d/%d:", p, E, A, LOOK, nfix, splitb, part, nparts);
    for (int b = 1; b <= A; b++) printf(" L%d=%lld", b, cnt[b]);
    if (nolook > 0) printf(" cover-only L%d=%lld", nolook, cntc[nolook]);
    printf(" csp=%lld\n", cspn);
    return 0;
}
