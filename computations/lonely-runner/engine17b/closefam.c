/* closefam.c -- exact level-2 and level-3 closure of whole families of
 * level-one bases, without materialising the bases that close at level 2.
 *
 * Replaces, in the gate pipeline,
 *     expand | xcascq k p 2 | (level 3 of) xcascq k p 3,3,2,2
 * by one program.  Statements and proofs: notes/lonely-runner/engine17b.md,
 * sections 3 and 4.  The cascade definitions are those of gate251/xcascq.c
 * (header) and midprimes17.md section 2; xcascq.c is not changed and is still
 * run on every base that this program does not close.
 *
 * Input (stdin): one cover per line (c <= k distinct folded classes).
 * The bases of a cover C are all k-multisets containing C: C plus a multiset
 * of r = k - c "extras" from 1..h, h = (p-1)/2 (as gate251/expand.c).
 *
 * For L in {2, 3} a lift of the base b to level L is w_i = (b_i mod p, e_i mod L).
 * Lemma A (note): the lift is retained at level L (not discarded by a witness
 * on the grid (1/(Lp))Z, the gcd clause or Lemma S) iff
 *   (1) every t in Z_p (L = 3) resp. every t in 0..h (L = 2) is "hit": some i
 *       has t in S_L[b_i][e_i], where for t != 0
 *         S_L[x][e] = { t : (k+1)|r| < L p and r = e (mod L) },  r = the signed
 *                     residue of t x mod p in (-p/2, p/2),
 *       and t = 0 lies in S_L[x][0] only;  and
 *   (2) at least NEMIN(L) of the e_i are non-zero, NEMIN(L) = the least n >= 2
 *       with n * ceil(2L/(k+1)) >= L   (2 for L = 2, 3 for L = 3 when k = 17).
 * (For L = 2 the times t and -t give the same condition, so t runs over 0..h.)
 * So "b closes at level L from level one" is the unsatisfiability of a small
 * constraint problem with k variables e_i in Z_L, solved here exactly by a
 * backtracking search with unit propagation (solve()).
 *
 * Per cover:
 *   - the set O2 of extras multisets whose base is open at level 2 is computed
 *     without enumerating the others (famrec(), note section 4);
 *   - each base of O2 is tested at level 3 (from level one, as the first step
 *     of the chain 3,3,2,2), and if open there, at level 9 (second step);
 *   - bases still open are printed to stdout (for xcascq k p 3,3,2,2).
 *
 * Usage: closefam k p < covers > bases_still_open
 * Env:   CF_SAMPLE=path CF_EVERY=n (default 100): the bases number n, 2n, ...
 *          in the order of expand.c (covers in input order, extras in
 *          lexicographic order) are written to path as "V b_1 .. b_k" with
 *          V = 2 or 3 (closing level) or 0 (open after level 3), for the
 *          independent re-check with cascade_verify.c.
 *        CF_DUMP2=path: every base open at level 2 is written to path as
 *          "V b_1 .. b_k", V = 3 or 0 (for tests against xcascq k p 2).
 *        CF_EXPLICIT=1: enumerate every base and test it on its own (slow;
 *          for tests of the family search).  By default this is done for the
 *          covers with three or more free slots only; CF_EXPLICIT=2 uses the
 *          family search for every cover (for tests).
 *        CF_L9=0: no level-9 step.  By default (and only if k + 1 >= 18) a base
 *          open after level 3 is also tested at level 9 along the chain 3,3
 *          (note section 2.4); "closed9" counts the bases closing there, and
 *          CF_LOG9=path lists them.  Then V = 9 is a possible verdict, and the
 *          bases printed to stdout are those open after level 9.
 *          CF_CUBECAP=n (default 200000): give up level 9 for a base with more
 *          level-3 leaves (the base is then passed on as open; counted "gaveup").
 *        CF_TEST_NOCOVERCHECK=1 (tests only): accept input sets that are not
 *          level-one covers.  The output is then about the constraint problems
 *          of Lemma A alone, not about the cascade (used to compare the family
 *          search with the explicit enumeration on partly open families).
 *        CF_BASES=1: every input line is one base (k classes, repeats allowed)
 *          instead of a cover; prints "V b_1 .. b_k" for each (V = 2, 3, 9, 0).
 * stderr: "CLOSEFAM covers N bases M closed2 A closed3 B open C sampled S
 *          bad 0 notcover 0 solves n2 n3 level9 f closed9 D solves9 n cubes n
 *          gaveup n", then "COVERSIZES c:n ...".
 * Exit status 1 if any input line is malformed or is not a level-one cover.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#ifndef CF_BREAK
#define CF_BREAK 0
#endif
#define MAXK 24
#define MAXP 1280
#define MAXW (MAXP / 64)
typedef unsigned long long ull;

static int k, p, h;
static int WL[4];                      /* words of the universe at level L */
static uint64_t *S[4];                 /* S[L][(x*L + e)*MAXW ..] */
static uint64_t *A[4];                 /* A[L][x*MAXW ..] = union over e of S[L][x][e] */
static uint64_t UNIV[4][MAXW];
static uint64_t A1[MAXP / 2 + 2][MAXW];/* level one: times 1..h covered by class x */
static int nemin[4], maxhalf2;
static ull nsolve[4];

static inline const uint64_t *Sx(int L, int x, int e) { return S[L] + ((size_t)x * L + e) * MAXW; }
static inline const uint64_t *Ax(int L, int x) { return A[L] + (size_t)x * MAXW; }

static void build(void) {
    for (int L = 2; L <= 3; L++) {
        int nb = (L == 2) ? h + 1 : p;
        WL[L] = (nb + 63) / 64;
        S[L] = calloc((size_t)(h + 1) * L * MAXW, 8); A[L] = calloc((size_t)(h + 1) * MAXW, 8);
        for (int t = 0; t < nb; t++) UNIV[L][t >> 6] |= 1ULL << (t & 63);
        for (int x = 1; x <= h; x++) {
            uint64_t *s0 = S[L] + ((size_t)x * L) * MAXW;
            s0[0] |= 1ULL;                                   /* t = 0: hit by e = 0 only */
            for (int t = 1; t < nb; t++) {
                long r = ((long)t * x) % p; if (2 * r > p) r -= p;      /* signed residue */
                long a = r < 0 ? -r : r;
                if ((long)(k + 1) * a >= (long)L * p) continue;
                int e = (int)(((r % L) + L) % L);
                s0[(size_t)e * MAXW + (t >> 6)] |= 1ULL << (t & 63);
            }
            uint64_t *a = A[L] + (size_t)x * MAXW;
            for (int e = 0; e < L; e++) for (int w = 0; w < WL[L]; w++) a[w] |= s0[(size_t)e * MAXW + w];
        }
        int c0 = (2 * L + k) / (k + 1), n = 2;               /* ceil(2L/(k+1)) */
        while (n * c0 < L) n++;
        nemin[L] = n;
    }
    maxhalf2 = 0;
    for (int x = 1; x <= h; x++) for (int e = 0; e < 2; e++) {
        int c = 0; const uint64_t *s = Sx(2, x, e);
        for (int w = 0; w < WL[2]; w++) c += __builtin_popcountll(s[w]);
        if (c > maxhalf2) maxhalf2 = c;
    }
    for (int x = 1; x <= h; x++) for (int t = 1; t <= h; t++) {
        long r = ((long)t * x) % p, d = r < p - r ? r : p - r;
        if ((long)(k + 1) * d < p) A1[x][t >> 6] |= 1ULL << (t & 63);
    }
}

/* ---- the constraint solver ------------------------------------------------
 * n coordinates with classes cls[i] and value sets mask[i] (bit v: e_i = v is
 * allowed; one bit = assigned).  cov = times already hit by the assigned
 * coordinates.  Returns 1 iff some choice of values within the masks hits the
 * whole universe and has at least nemin[L] - bonus non-zero values.
 * Search: (a) a time no free coordinate can hit: fail; (b) a time that exactly
 * one free coordinate can hit forces its value; (c) otherwise branch on a time
 * t: way j assigns the j-th free coordinate that can hit t its hitting value,
 * and removes that value from the coordinates of the earlier ways. */
static int L_, n_, W_, bonus_;
static const int *cls_;
static int cube_mode; static int cube_leaf(const uint8_t *mask3);
static int rec(uint8_t *mask, uint64_t *cov) {
    const int L = L_, W = W_, n = n_;
    for (;;) {
        uint64_t unc[MAXW], ones[MAXW], twos[MAXW], thr[MAXW], av[MAXK][MAXW], any = 0;
        for (int w = 0; w < W; w++) { unc[w] = UNIV[L][w] & ~cov[w]; any |= unc[w]; ones[w] = twos[w] = thr[w] = 0; }
        if (!any) {
            int nz = bonus_;
            for (int i = 0; i < n; i++) if (mask[i] != 1) nz++;      /* assigned non-zero, or free (a free mask holds a non-zero value) */
#if CF_BREAK == 1          /* negative control for the tests: condition (2) dropped (unsound for the counts, keeps too many) */
            return 1;
#endif
            if (cube_mode) return nz >= nemin[L] ? cube_leaf(mask) : 0;     /* level 9: go on to the next level-3 leaf unless this one has a level-9 solution */
            return nz >= nemin[L];
        }
        for (int i = 0; i < n; i++) {
            if (!(mask[i] & (mask[i] - 1))) continue;
            for (int w = 0; w < W; w++) {
                uint64_t a = 0;
                for (int v = 0; v < L; v++) if (mask[i] >> v & 1) a |= Sx(L, cls_[i], v)[w];
                a &= unc[w]; av[i][w] = a;
                thr[w] |= twos[w] & a; twos[w] |= ones[w] & a; ones[w] |= a;
            }
        }
        uint64_t miss = 0, sg = 0;
        for (int w = 0; w < W; w++) { miss |= unc[w] & ~ones[w]; sg |= ones[w] & ~twos[w]; }
        if (miss) return 0;
        if (sg) {                                            /* forced values */
            for (int i = 0; i < n; i++) {
                if (!(mask[i] & (mask[i] - 1))) continue;
                int fv = -1;
                for (int v = 0; v < L; v++) {
                    if (!(mask[i] >> v & 1)) continue;
                    const uint64_t *s = Sx(L, cls_[i], v); uint64_t hit = 0;
                    for (int w = 0; w < W; w++) hit |= s[w] & av[i][w] & ones[w] & ~twos[w];
                    if (hit) { if (fv >= 0) return 0; fv = v; }
                }
                if (fv >= 0) { mask[i] = (uint8_t)(1 << fv); const uint64_t *s = Sx(L, cls_[i], fv); for (int w = 0; w < W; w++) cov[w] |= s[w]; }
            }
            continue;
        }
        /* branch: a time hit by exactly two free coordinates if there is one, else the least open time */
        int t = -1;
        for (int w = 0; w < W && t < 0; w++) { uint64_t x = twos[w] & ~thr[w]; if (x) t = w * 64 + __builtin_ctzll(x); }
        for (int w = 0; w < W && t < 0; w++) if (unc[w]) t = w * 64 + __builtin_ctzll(unc[w]);
        int wi[MAXK], wv[MAXK], nw = 0;
        for (int i = 0; i < n; i++) {
            if (!(mask[i] & (mask[i] - 1))) continue;
            if (!(av[i][t >> 6] >> (t & 63) & 1)) continue;
            for (int v = 0; v < L; v++) if ((mask[i] >> v & 1) && (Sx(L, cls_[i], v)[t >> 6] >> (t & 63) & 1)) { wi[nw] = i; wv[nw++] = v; }
        }
        for (int j = 0; j < nw; j++) {
            uint8_t m2[MAXK]; uint64_t c2[MAXW];
            memcpy(m2, mask, n); memcpy(c2, cov, 8 * W);
            for (int l = 0; l <= j; l++) {
                int i = wi[l];
                m2[i] = (uint8_t)(l == j ? 1 << wv[l] : m2[i] & ~(1 << wv[l]));
                if (!(m2[i] & (m2[i] - 1))) { const uint64_t *s = Sx(L, cls_[i], __builtin_ctz(m2[i])); for (int w = 0; w < W; w++) c2[w] |= s[w]; }
            }
            if (rec(m2, c2)) return 1;
        }
        return 0;
    }
}
/* cls[0..n-1] free, then extras (xcls[j], xval[j]) assigned; bonus = number of further coordinates with free class and value */
static int solve(int L, int n, const int *cls, int nx, const int *xcls, const int *xval, int bonus) {
    int c[MAXK]; uint8_t mask[MAXK]; uint64_t cov[MAXW];
    nsolve[L]++;
    memset(cov, 0, sizeof cov);
    uint64_t poss[MAXW]; memset(poss, 0, sizeof poss);
    for (int i = 0; i < n; i++) { c[i] = cls[i]; mask[i] = (uint8_t)((1 << L) - 1); const uint64_t *a = Ax(L, cls[i]); for (int w = 0; w < WL[L]; w++) poss[w] |= a[w]; }
    for (int j = 0; j < nx; j++) { c[n + j] = xcls[j]; mask[n + j] = (uint8_t)(1 << xval[j]); const uint64_t *s = Sx(L, xcls[j], xval[j]); for (int w = 0; w < WL[L]; w++) { cov[w] |= s[w]; poss[w] |= s[w]; } }
    for (int w = 0; w < WL[L]; w++) if (UNIV[L][w] & ~poss[w]) return 0;        /* quick exit: a time nobody can hit */
    L_ = L; n_ = n + nx; W_ = WL[L]; cls_ = c; bonus_ = bonus;
    return rec(mask, cov);
}

/* ---- level 9 (note section 2.4; only for k + 1 >= 18) ------------------------
 * A lift to level 9 is e in Z_9^k.  It is retained along the chain 1 -> 3 -> 9 iff
 * e mod 3 is retained at level 3, every pair (t, mu), t in Z_p, mu in {1, 2, 4}, is
 * hit by some i ((k+1)|rho_{b_i}(t)| < 9p and rho_{b_i}(t) = mu e_i mod 9), and the sum of c(e_i) over e_i != 0 is
 * at least 9, where c(e) = g ceil(18 / ((k+1) g)), g = gcd(e, 9)   (Lemma A9).
 * The universe has 3p elements, index s*p + t for mu = 1, 2, 4 (s = 0, 1, 2).
 * level9() lists the level-3 solutions as disjoint "cubes" (the leaves of rec() with
 * every free coordinate left free) and searches each cube for a level-9 solution with
 * rec9(), the procedure of rec() with value sets in Z_9. */
#define MAXW9 (3 * MAXP / 64 + 1)
static int l9on = 0, W9, cost9[9];
static uint64_t *S9, UNIV9[MAXW9];
static ull ncubes, ncubes_tot, noverflow, nsolve9;
static long cubecap = 200000;
static inline const uint64_t *S9x(int x, int e) { return S9 + ((size_t)x * 9 + e) * W9; }
static void build9(void) {
    static const int muinv[3] = {1, 5, 7};      /* inverses of 1, 2, 4 modulo 9 */
    W9 = (3 * p + 63) / 64;
    S9 = calloc((size_t)(h + 1) * 9 * W9, 8);
    for (int i = 0; i < 3 * p; i++) UNIV9[i >> 6] |= 1ULL << (i & 63);
    for (int x = 1; x <= h; x++) for (int sidx = 0; sidx < 3; sidx++) for (int t = 0; t < p; t++) {
        long r = ((long)t * x) % p; if (2 * r > p) r -= p;
        if ((long)(k + 1) * (r < 0 ? -r : r) >= 9L * p) continue;       /* never for k = 17 */
        int e = (int)((((r * muinv[sidx]) % 9) + 9) % 9);
        int idx = sidx * p + t;
        S9[((size_t)x * 9 + e) * W9 + (idx >> 6)] |= 1ULL << (idx & 63);
    }
    for (int e = 0; e < 9; e++) {
        int g = e % 3 ? 1 : 3;
        cost9[e] = e ? g * ((18 + (k + 1) * g - 1) / ((k + 1) * g)) : 0;
    }
}
static int rec9(uint16_t *mask, uint64_t *cov) {
    const int W = W9, n = n_;
    for (;;) {
        uint64_t unc[MAXW9], ones[MAXW9], twos[MAXW9], thr[MAXW9], any = 0;
        static uint64_t avs[32][MAXK][MAXW9]; static int depth9 = 0;
        uint64_t (*av)[MAXW9] = avs[depth9];
        for (int w = 0; w < W; w++) { unc[w] = UNIV9[w] & ~cov[w]; any |= unc[w]; ones[w] = twos[w] = thr[w] = 0; }
        if (!any) {
            /* every pair is hit by the assigned coordinates.  Free coordinates may take any value of
             * their set: maximise the cost subject to at least nemin[3] values not divisible by 3. */
            int n3 = 0, cost = 0, flex = 0;
            for (int i = 0; i < n; i++) {
                int hasu = (mask[i] & 0x1B6) != 0, has3 = (mask[i] & 0x48) != 0;     /* units: 1,2,4,5,7,8; threes: 3,6 */
                if (hasu && has3) { flex++; cost += cost9[3]; }
                else if (hasu) { n3++; cost += cost9[1]; }
                else if (has3) cost += cost9[3];
            }
            while (n3 < nemin[3] && flex > 0) { n3++; flex--; cost += cost9[1] - cost9[3]; }
            return n3 >= nemin[3] && cost >= 9;
        }
        for (int i = 0; i < n; i++) {
            if (!(mask[i] & (mask[i] - 1))) continue;
            for (int w = 0; w < W; w++) av[i][w] = 0;
            for (int v = 0; v < 9; v++) if (mask[i] >> v & 1) { const uint64_t *q = S9x(cls_[i], v); for (int w = 0; w < W; w++) av[i][w] |= q[w]; }
            for (int w = 0; w < W; w++) { uint64_t a = av[i][w] & unc[w]; av[i][w] = a; thr[w] |= twos[w] & a; twos[w] |= ones[w] & a; ones[w] |= a; }
        }
        uint64_t miss = 0, sg = 0;
        for (int w = 0; w < W; w++) { miss |= unc[w] & ~ones[w]; sg |= ones[w] & ~twos[w]; }
        if (miss) return 0;
        if (sg) {
            for (int i = 0; i < n; i++) {
                if (!(mask[i] & (mask[i] - 1))) continue;
                int fv = -1;
                for (int v = 0; v < 9; v++) {
                    if (!(mask[i] >> v & 1)) continue;
                    const uint64_t *q = S9x(cls_[i], v); uint64_t hit = 0;
                    for (int w = 0; w < W; w++) hit |= q[w] & av[i][w] & ones[w] & ~twos[w];
                    if (hit) { if (fv >= 0) return 0; fv = v; }
                }
                if (fv >= 0) { mask[i] = (uint16_t)(1 << fv); const uint64_t *q = S9x(cls_[i], fv); for (int w = 0; w < W; w++) cov[w] |= q[w]; }
            }
            continue;
        }
        int t = -1;
        for (int w = 0; w < W && t < 0; w++) { uint64_t x = twos[w] & ~thr[w]; if (x) t = w * 64 + __builtin_ctzll(x); }
        for (int w = 0; w < W && t < 0; w++) if (unc[w]) t = w * 64 + __builtin_ctzll(unc[w]);
        int wi[MAXK], wv[MAXK], nw = 0;
        for (int i = 0; i < n; i++) {
            if (!(mask[i] & (mask[i] - 1))) continue;
            if (!(av[i][t >> 6] >> (t & 63) & 1)) continue;
            for (int v = 0; v < 9; v++) if ((mask[i] >> v & 1) && (S9x(cls_[i], v)[t >> 6] >> (t & 63) & 1)) { wi[nw] = i; wv[nw++] = v; }
        }
        if (depth9 >= 31) { noverflow++; return 1; }          /* never seen; "open" is the safe answer */
        for (int j = 0; j < nw; j++) {
            uint16_t m2[MAXK]; uint64_t c2[MAXW9];
            memcpy(m2, mask, n * sizeof(uint16_t)); memcpy(c2, cov, 8 * W);
            for (int l = 0; l <= j; l++) {
                int i = wi[l];
                m2[i] = (uint16_t)(l == j ? 1 << wv[l] : m2[i] & ~(1 << wv[l]));
                if (!(m2[i] & (m2[i] - 1))) { const uint64_t *q = S9x(cls_[i], __builtin_ctz(m2[i])); for (int w = 0; w < W; w++) c2[w] |= q[w]; }
            }
            depth9++; int r = rec9(m2, c2); depth9--;
            if (r) return 1;
        }
        return 0;
    }
}
/* called by rec() at a leaf of the level-3 search (cube_mode): 1 = a level-9 solution in this cube (or give up) */
static int cube_leaf(const uint8_t *mask3) {
    if ((long)++ncubes > cubecap) { noverflow++; return 1; }
    uint16_t m9[MAXK]; uint64_t cov9[MAXW9];
    memset(cov9, 0, sizeof cov9);
    for (int i = 0; i < n_; i++) { m9[i] = 0; for (int e = 0; e < 9; e++) if (mask3[i] >> (e % 3) & 1) m9[i] |= (uint16_t)(1 << e); }
    return rec9(m9, cov9);
}

/* ---- per-cover hash set of sorted extras tuples --------------------------- */
static int C[MAXK], nC, r_;
static uint16_t *hkeys; static uint8_t *hused; static size_t hcap = 0, hcnt = 0;
static int allopen;
static void hs_clear(void) { if (hcnt) memset(hused, 0, hcap); hcnt = 0; }
static int hs_add(const uint16_t *t);
static void hs_grow(void) {
    size_t oc = hcap; uint16_t *ok = hkeys; uint8_t *ou = hused;
    hcap = oc ? oc * 2 : 1024; hkeys = malloc(hcap * MAXK * sizeof(uint16_t)); hused = calloc(hcap, 1); hcnt = 0;
    if (!hkeys || !hused) { fprintf(stderr, "closefam: out of memory\n"); exit(3); }
    for (size_t i = 0; i < oc; i++) if (ou[i]) hs_add(ok + i * MAXK);
    free(ok); free(ou);
}
static int hs_find(const uint16_t *t, int add) {
    if (!hcap) { if (!add) return 0; hs_grow(); }
    uint64_t x = 1469598103934665603ULL;
    for (int i = 0; i < r_; i++) { x ^= t[i]; x *= 1099511628211ULL; }
    size_t i = (x ^ (x >> 29)) & (hcap - 1);
    while (hused[i]) { if (!memcmp(hkeys + i * MAXK, t, r_ * sizeof(uint16_t))) return 1; i = (i + 1) & (hcap - 1); }
    if (!add) return 0;
    hused[i] = 1; memcpy(hkeys + i * MAXK, t, r_ * sizeof(uint16_t)); hcnt++;
    return 0;
}
static int hs_add(const uint16_t *t) {
    if (2 * (hcnt + 1) > hcap) hs_grow();
    return hs_find(t, 1);
}
/* insert every r-multiset containing the multiset y[0..ny-1] */
static void fam_insert_rec(uint16_t *t, int n, int start) {
    if (n == r_) {
        uint16_t s[MAXK]; memcpy(s, t, r_ * sizeof(uint16_t));
        for (int i = 1; i < r_; i++) { uint16_t x = s[i]; int q = i - 1; while (q >= 0 && s[q] > x) { s[q + 1] = s[q]; q--; } s[q + 1] = x; }
        hs_add(s); return;
    }
    for (int a = start; a <= h; a++) { t[n] = (uint16_t)a; fam_insert_rec(t, n + 1, a); }
}

/* ---- level 2 for a whole family (note section 4) --------------------------
 * Y = (yc[j], yv[j]), j < ny: extras already chosen, with their parities;
 * slots = r - ny extras still free.  Records every extras multiset containing
 * Y for which the base is open at level 2.
 *  (F1) slots = 0: one call of solve().
 *  (F2) some time can be hit neither by a class of C (either parity) nor by Y:
 *       it must be hit by a further extra; branch over the half-classes hitting
 *       one such time (the one with fewest).  More such times than slots *
 *       maxhalf2: nothing to record.
 *  (F3) otherwise: if C + Y is satisfiable with `slots` free coordinates, every
 *       multiset containing Y is recorded; if not, branch over all half-classes
 *       (y, e) with 2y + e >= minq, the last half-class chosen by an (F3) step. */
static void famrec(int ny, int *yc, int *yv, int minq) {
    if (allopen) return;
    int slots = r_ - ny;
    if (slots == 0) {
        if (solve(2, nC, C, ny, yc, yv, 0)) { uint16_t t[MAXK]; for (int j = 0; j < ny; j++) t[j] = (uint16_t)yc[j]; fam_insert_rec(t, ny, 1); }
        return;
    }
    const int W = WL[2];
    uint64_t need[MAXW]; int nneed = 0;
    for (int w = 0; w < W; w++) {
        uint64_t x = 0;
        for (int i = 0; i < nC; i++) x |= Ax(2, C[i])[w];
        for (int j = 0; j < ny; j++) x |= Sx(2, yc[j], yv[j])[w];
        need[w] = UNIV[2][w] & ~x; nneed += __builtin_popcountll(need[w]);
    }
    if (nneed > slots * maxhalf2) return;
    if (nneed == 0) {
        if (solve(2, nC, C, ny, yc, yv, slots)) {
            if (ny == 0) { allopen = 1; return; }
            uint16_t t[MAXK]; for (int j = 0; j < ny; j++) t[j] = (uint16_t)yc[j];
            fam_insert_rec(t, ny, 1);
            return;
        }
        for (int q = minq; q < 2 * h + 2; q++) { yc[ny] = q >> 1; yv[ny] = q & 1; famrec(ny + 1, yc, yv, q); if (allopen) return; }   /* in non-decreasing order of 2y+e: see the note */
        return;
    }
    /* the needed time with the fewest hitting half-classes; t = 0 is hit by (y, 0) for every y */
    int bt = -1, bn = 1 << 30;
    for (int w = 0; w < W; w++) { uint64_t x = need[w]; while (x) { int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
        int c = 0; if (t == 0) c = h; else for (int y = 1; y <= h; y++) c += (int)(Ax(2, y)[t >> 6] >> (t & 63) & 1);
        if (c < bn) { bn = c; bt = t; } } }
    for (int y = 1; y <= h; y++) for (int e = 0; e < 2; e++) {
#if CF_BREAK == 2          /* negative control for the tests: the odd half-classes are forgotten here; loses open bases */
        if (e) continue;
#endif
        if (!(Sx(2, y, e)[bt >> 6] >> (bt & 63) & 1)) continue;
        yc[ny] = y; yv[ny] = e; famrec(ny + 1, yc, yv, minq); if (allopen) return;
    }
}

/* ---- output --------------------------------------------------------------- */
static ull ncov = 0, nbase = 0, nclosed2 = 0, nclosed3 = 0, nopen = 0, nsamp = 0, bad = 0, notcover = 0, bysize[MAXK + 1], every = 100;
static FILE *samp = NULL, *dump2 = NULL;
static int explicit_ = 0;

static void merged(const uint16_t *ext, int *v) {
    int i = 0, j = 0, n = 0;
    while (i < nC || j < r_) { if (j >= r_ || (i < nC && C[i] <= ext[j])) v[n++] = C[i++]; else v[n++] = ext[j++]; }
}
static void putbase(FILE *f, int verdict, const int *v) {
    char buf[8 * MAXK + 16]; int n = 0;
    if (verdict >= 0) n += sprintf(buf + n, "%d ", verdict);
    for (int t = 0; t < k; t++) n += sprintf(buf + n, t ? " %d" : "%d", v[t]);
    buf[n++] = '\n'; fwrite(buf, 1, n, f);
}
/* closing level of a base that is open at level 2: 3, 9 (only if level 9 is on) or 0 (open) */
static ull nclosed9 = 0; static FILE *log9 = NULL;
static int classify(const int *v) {
    if (!solve(3, k, v, 0, NULL, NULL, 0)) return 3;
    if (!l9on) return 0;
    nsolve9++; ncubes = 0; cube_mode = 1;
    int o = solve(3, k, v, 0, NULL, NULL, 0);         /* 1 iff some level-3 leaf has a level-9 solution */
    cube_mode = 0; ncubes_tot += ncubes;
    return o ? 0 : 9;
}
static int level3(const uint16_t *ext) {
    int v[MAXK]; merged(ext, v);
    int c = classify(v);
    if (c == 0) { nopen++; putbase(stdout, -1, v); }
    else if (c == 3) nclosed3++;
    else { nclosed9++; if (log9) putbase(log9, -1, v); }
    if (dump2) putbase(dump2, c, v);
    return c;
}
static ull binom(int n, int q) { if (q < 0 || n < q) return 0; ull b = 1; for (int i = 1; i <= q; i++) b = b * (ull)(n - q + i) / (ull)i; return b; }
/* the extras multiset number j (0-based) in lexicographic order of non-decreasing r-tuples over 1..h */
static void unrank(ull j, uint16_t *ext) {
    int a = 1;
    for (int pos = 0; pos < r_; pos++) {
        for (;; a++) { ull c = binom(h - a + (r_ - pos - 1), r_ - pos - 1); if (j < c) break; j -= c; }   /* tuples starting with a: the rest from [a..h] */
        ext[pos] = (uint16_t)a;
    }
}
static void all_rec(uint16_t *t, int n, int start, void (*fn)(const uint16_t *)) {
    if (n == r_) { fn(t); return; }
    for (int a = start; a <= h; a++) { t[n] = (uint16_t)a; all_rec(t, n + 1, a, fn); }
}
static void l3_cb(const uint16_t *t) { level3(t); }
static void explicit_cb(const uint16_t *t) {
    int v[MAXK]; merged(t, v);
    if (solve(2, k, v, 0, NULL, NULL, 0)) hs_add(t);
}

static void do_cover(void) {
    r_ = k - nC;
    ull T = binom(h + r_ - 1, r_), g0 = nbase;
    hs_clear(); allopen = 0;
    /* families with three or more free slots are rare and are enumerated base by base: the search of
     * famrec() is exact for every r (Lemma C) but can be slower than the enumeration there */
    if (explicit_ == 1 || (r_ >= 3 && explicit_ != 2)) { uint16_t t[MAXK]; all_rec(t, 0, 1, explicit_cb); }
    else { int yc[MAXK], yv[MAXK]; famrec(0, yc, yv, 2); }
    ull n2open = allopen ? T : (ull)hcnt;
    nbase += T; nclosed2 += T - n2open;
    if (allopen) { uint16_t t[MAXK]; all_rec(t, 0, 1, l3_cb); }
    else for (size_t i = 0; i < hcap && hcnt; i++) if (hused[i]) level3(hkeys + i * MAXK);
    if (samp) {
        for (ull n = (g0 / every + 1) * every; n <= g0 + T; n += every) {       /* global base numbers g0+1 .. g0+T */
            uint16_t ext[MAXK]; int v[MAXK], verdict = 2;
            unrank(n - g0 - 1, ext); merged(ext, v);
            if (allopen || hs_find(ext, 0)) verdict = classify(v);
            putbase(samp, verdict, v); nsamp++;
        }
    }
}

static int cmpi(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }
int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: closefam k p < covers\n"); return 2; }
    k = atoi(argv[1]); p = atoi(argv[2]); h = (p - 1) / 2;
    if (k < 5 || k > MAXK || p < 7 || p >= MAXP || p <= k + 1) { fprintf(stderr, "closefam: need 5 <= k <= %d, k + 1 < p < %d\n", MAXK, MAXP); return 2; }
    for (int q = 2; q * q <= p; q++) if (p % q == 0) { fprintf(stderr, "p must be prime\n"); return 2; }
    if (getenv("CF_EVERY")) every = strtoull(getenv("CF_EVERY"), 0, 10);
    if (every < 1) { fprintf(stderr, "CF_EVERY must be >= 1\n"); return 2; }
    if (getenv("CF_SAMPLE")) { samp = fopen(getenv("CF_SAMPLE"), "w"); if (!samp) { fprintf(stderr, "cannot open CF_SAMPLE\n"); return 2; } }
    if (getenv("CF_DUMP2")) { dump2 = fopen(getenv("CF_DUMP2"), "w"); if (!dump2) { fprintf(stderr, "cannot open CF_DUMP2\n"); return 2; } }
    if (getenv("CF_EXPLICIT")) explicit_ = atoi(getenv("CF_EXPLICIT"));
    l9on = k + 1 >= 18;
    if (getenv("CF_L9")) l9on = l9on && atoi(getenv("CF_L9"));
    if (getenv("CF_CUBECAP")) cubecap = atol(getenv("CF_CUBECAP"));
    if (getenv("CF_LOG9")) { log9 = fopen(getenv("CF_LOG9"), "w"); if (!log9) { fprintf(stderr, "cannot open CF_LOG9\n"); return 2; } }
    int basemode = getenv("CF_BASES") ? atoi(getenv("CF_BASES")) : 0;
    int nocheck = getenv("CF_TEST_NOCOVERCHECK") != NULL;       /* test hook, see the header */
    build();
    if (l9on) build9();
    char line[8192];
    while (fgets(line, sizeof line, stdin)) {
        size_t n = strlen(line);
        if (n == 0 || line[n - 1] != '\n') { bad++; continue; }
        nC = 0; char *s = line, *e; int tmp[MAXK + 1], cnt = 0;
        for (;;) { long x = strtol(s, &e, 10); if (e == s) break; if (cnt <= MAXK) tmp[cnt < MAXK ? cnt : MAXK] = (int)x; cnt++; s = e; }
        while (*s == ' ' || *s == '\t' || *s == '\r') s++;
        if (*s != '\n') { bad++; continue; }
        if (cnt == 0) continue;
        if (cnt > k) { bad++; continue; }
        int ok = 1;
        for (int i = 0; i < cnt; i++) if (tmp[i] < 1 || tmp[i] > h) ok = 0;
        qsort(tmp, cnt, sizeof(int), cmpi);
        if (basemode) {                                  /* CF_BASES=1: the line is one base (k classes, repeats allowed) */
            uint64_t ms = 0;
            if (cnt != k || !ok) { bad++; continue; }
            for (int w = 0; w <= h / 64; w++) { uint64_t x = 0; for (int i = 0; i < k; i++) x |= A1[tmp[i]][w]; ms |= UNIV[2][w] & ~x & ~(w == 0 ? 1ULL : 0ULL); }
            if (ms) { notcover++; continue; }
            nbase++;
            int c = solve(2, k, tmp, 0, NULL, NULL, 0) ? classify(tmp) : 2;
            if (c == 2) nclosed2++; else if (c == 3) nclosed3++; else if (c == 9) nclosed9++; else nopen++;
            putbase(stdout, c, tmp);
            continue;
        }
        for (int i = 1; i < cnt; i++) if (tmp[i] == tmp[i - 1]) ok = 0;
        if (!ok) { bad++; continue; }
        nC = cnt; memcpy(C, tmp, sizeof(int) * cnt);
        uint64_t miss = 0;
        for (int w = 0; w <= h / 64; w++) { uint64_t x = 0; for (int i = 0; i < nC; i++) x |= A1[C[i]][w]; miss |= UNIV[2][w] & ~x & ~(w == 0 ? 1ULL : 0ULL); }
        if (miss && !nocheck) { notcover++; continue; }
        ncov++; bysize[nC]++;
        do_cover();
    }
    if (fflush(stdout) != 0 || ferror(stdout)) { fprintf(stderr, "closefam: write error\n"); return 1; }
    if (samp && fclose(samp) != 0) { fprintf(stderr, "closefam: write error (sample)\n"); return 1; }
    if (dump2 && fclose(dump2) != 0) { fprintf(stderr, "closefam: write error (dump)\n"); return 1; }
    if (log9 && fclose(log9) != 0) { fprintf(stderr, "closefam: write error (log9)\n"); return 1; }
    fprintf(stderr, "CLOSEFAM covers %llu bases %llu closed2 %llu closed3 %llu open %llu sampled %llu bad %llu notcover %llu solves %llu %llu level9 %d closed9 %llu solves9 %llu cubes %llu gaveup %llu\n",
            ncov, nbase, nclosed2, nclosed3, nopen, nsamp, bad, notcover, nsolve[2], nsolve[3], l9on, nclosed9, nsolve9, ncubes_tot, noverflow);
    fprintf(stderr, "COVERSIZES");
    for (int c = 1; c <= k; c++) if (bysize[c]) fprintf(stderr, " %d:%llu", c, bysize[c]);
    fprintf(stderr, "\n");
    return (bad || notcover) ? 1 : 0;
}
