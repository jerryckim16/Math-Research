/* engine17b.c -- engine17.c with a different CHOICE of the weights of the weighted
 * gain bound (sibling start, larger first step).  New file; engine17/engine17.c is
 * not changed.  Statements and proofs: notes/lonely-runner/engine17b.md, section 4
 * (and engine17.md for everything inherited).
 *
 * This file is a copy of engine17/engine17.c (see its header for the search, the
 * rules and the environment E17_*) with the changes below.  All of them act only at
 * nodes with at least E17B_HDEPTH selected classes (default 6) and only on the
 * choice of weights, of the step of a weight round, or of the branching time.  By
 * engine17.md, Lemma 2, the cuts and deletions are valid for ANY non-negative
 * integer weights, and by Lemma 1 any deterministic choice of the branching time
 * is valid; the orbit rules (levels 0 and 1) use the candidate lists of the nodes
 * with one and two selected classes only, which are untouched because
 * E17B_HDEPTH >= 3 is enforced.  So below every node with fewer than E17B_HDEPTH
 * selected classes this program prints the same SET of covers as engine17.c.  With
 * E17_SHARD_DEPTH < E17B_HDEPTH every shard prints the same set of covers as the
 * same shard of engine17.c, in a different order (tested).
 *
 *   E17B_SIB=2 (default)  sibling start.  At a node, the first ordinary child
 *                   starts from the parent's weights (as in engine17.c).  Every
 *                   later child starts from the FINAL weights of the previous
 *                   child: the times covered by the new class get weight 0, and
 *                   the times the previous child's class covered and the new one
 *                   does not get the last weight they had under an earlier child
 *                   of the same node (the parent's weight if none).
 *   E17B_SIB=0      off: the weights of engine17.c (with E17B_ANNEAL=0 the output
 *                   is byte-identical to engine17.c; tested).
 *   E17B_ANNEAL=n (default 3)  step of the weight round number it = 0, 1, ...:
 *                   shifts E17_UPSH + q and E17_DNSH + q with q = min(it, n) - 1,
 *                   i.e. a larger first step and smaller later ones; 0 = off.
 *   E17B_HDEPTH=q   see above (>= 3).
 * Switches kept only so that the failed experiments of the note can be re-run:
 *   E17B_SIB=1      as 2, but the re-opened times get the parent's weight.
 *   E17B_SIB=3      as 2, plus a "cousin start" of the first child.
 *   E17B_BRULE=1    branching time by score = #coverers + E17B_BBETA * #coverers
 *                   with gain >= del + (thr - del) * E17B_BALPHA / 4.
 * The summary line on stderr starts with "E17B" and ends with the switch values.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#ifdef __AVX512BW__
#include <immintrin.h>
#endif

#ifdef WFIX
#define MAXW WFIX
#define W WFIX
#else
#define MAXW 17            /* h <= 1087 */
static int W;
#endif
#define MAXH (64 * MAXW)   /* a multiple of 64: the vector loops read whole 64-class blocks */
#define MAXK 24
#define MAXD 12
typedef struct { uint64_t w[MAXW]; } bs;

static int k, p, h, kmax, mcov;
static bs cov[MAXH];
static uint16_t *adj;            /* adj[x*mcov + j], j < mcov: the times covered by x */
static uint16_t *quot;           /* quot[a*(h+1)+b] = fold(a b^-1) */
static unsigned long long nodes, leaves, printed, wprune, bysize[MAXK + 2];
static int L[MAXK + 2], nL;
static int D = 2, wit = 4, wmins = 3, wtop = 30, dtop = 4, quiet = 0, upsh = 3, dnsh = 4;
static int pathsel[MAXK + 2], npathsel = 0;      /* E17_PATH=i,j,..: explore only child i of the root, child j of that node, ... */
static long nshards = 1, shard = 0; static int sharddepth = 6;
static unsigned long long dealcount = 0; static int shard_passed = 0;
/* probe mode */
static int probing = 0; static double p_est, p_mult;
static unsigned long long rng = 88172645463325252ULL;
static inline unsigned long long xs(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

static inline int popc(const bs *a) { int s = 0; for (int i = 0; i < W; i++) s += __builtin_popcountll(a->w[i]); return s; }
static inline int popand(const bs *a, const bs *b) { int s = 0; for (int i = 0; i < W; i++) s += __builtin_popcountll(a->w[i] & b->w[i]); return s; }
static inline int isempty(const bs *a) { for (int i = 0; i < W; i++) if (a->w[i]) return 0; return 1; }
static inline int has(const bs *a, int x) { return (a->w[x >> 6] >> (x & 63)) & 1; }
static inline void clr(bs *a, int x) { a->w[x >> 6] &= ~(1ULL << (x & 63)); }
static inline void setb(bs *a, int x) { a->w[x >> 6] |= 1ULL << (x & 63); }
static inline int fold(long x) { x %= p; if (x < 0) x += p; return x < p - x ? (int)x : (int)(p - x); }

/* ---- orderly rule, depth D (note §4) -------------------------------------
 * idx[j][c] = position of class c in the candidate list of the depth-j node of
 * the current path (NOIDX if absent), j < D; pidx[j] = idx[j][L[j+1]].
 * ml[d][i] = match level of s = L[i] in the selection L[0..d]: the largest
 * j <= min(D-1, d) with s*L[0..j] all in the selection. */
#define NOIDX 0xFFFF
static uint16_t idx[MAXD][MAXH]; static int pidx[MAXD];
static signed char ml[MAXK + 2][MAXK + 2];
static bs Tb;                     /* the selection as a bitset */
static bs forb[MAXH];             /* level-0 forward deletion: forb[s] = { x : x/s or s/x is an earlier root candidate } */
static int fwd = 1;
static int invc[MAXH];            /* invc[b] = fold(b^-1) */
static int blist[MAXD][MAXH], nbl[MAXD];   /* B_j: the candidates before L[j+1] in the level-j list */
static uint32_t pm[MAXH];         /* pm[g] bit i (i < D): g*L[i] is selected */
#define MUL(g, b) quot[(g) * (h + 1) + invc[b]]
static void build_forb(const int *ch, int ci) {
    static uint8_t isB[MAXH];
    memset(isB, 0, h + 1);
    for (int i = 0; i < ci; i++) isB[ch[i]] = 1;
    for (int s = 1; s <= h; s++) {
        memset(&forb[s], 0, sizeof(bs));
        for (int x = 1; x <= h; x++) if (isB[quot[x * (h + 1) + s]] || isB[quot[s * (h + 1) + x]]) setb(&forb[s], x);
    }
}
/* Unit propagation of the level-j nogoods g*(P_j + b), b in B_j, P_j = L[0..j], for one unit g:
 * all of g*P_j selected -> delete g*B_j from R; all but one element of g*P_j selected and some
 * g*b selected -> delete the missing element.  Returns 0 if a nogood is already contained in
 * the selection. */
static inline int nogood_eval(int g, int j, bs *R) {
    uint32_t miss = ((2u << j) - 1) & ~pm[g];
    const int *B = blist[j]; int nb = nbl[j];
    if (!miss) {
        for (int i = 0; i < nb; i++) { int x = MUL(g, B[i]); if (has(&Tb, x)) return 0; clr(R, x); }
    } else if (!(miss & (miss - 1))) {
        for (int i = 0; i < nb; i++) if (has(&Tb, MUL(g, B[i]))) { clr(R, MUL(g, L[__builtin_ctz(miss)])); break; }
    }
    return 1;
}
static inline void pm_update(int d, int set) {
    int c = L[d], n = d < D ? d : D;
    for (int i = 0; i < n; i++) { uint32_t *q = &pm[quot[c * (h + 1) + L[i]]]; if (set) *q |= 1u << i; else *q &= ~(1u << i); }
    if (d < D) for (int i = 0; i <= d; i++) { uint32_t *q = &pm[quot[L[i] * (h + 1) + c]]; if (set) *q |= 1u << d; else *q &= ~(1u << d); }
}
/* forward deletion after L[d] = c was appended (pm updated, blist[d-1] set if d-1 < D); R = allowed set of the child */
static int forward(int d, bs *R) {
    int c = L[d], jtop = D - 1 < d - 1 ? D - 1 : d - 1;
    for (int w = 0; w < W; w++) R->w[w] &= ~forb[c].w[w];
    if (d == 1) for (int w = 0; w < W; w++) R->w[w] &= ~forb[1].w[w];
    for (int j = 1; j <= jtop; j++) {
        if (j == d - 1) {                 /* level newly active: every unit that is a ratio of selected classes */
            for (int a = 0; a <= d; a++) for (int i = 0; i <= d; i++) if (!nogood_eval(quot[L[a] * (h + 1) + L[i]], j, R)) return 0;
            for (int a = 0; a <= d; a++) for (int i = 0; i < nbl[j]; i++) if (!nogood_eval(quot[L[a] * (h + 1) + blist[j][i]], j, R)) return 0;
        } else {
            for (int i = 0; i <= j; i++) if (!nogood_eval(quot[c * (h + 1) + L[i]], j, R)) return 0;
            for (int i = 0; i < nbl[j]; i++) if (!nogood_eval(quot[c * (h + 1) + blist[j][i]], j, R)) return 0;
        }
    }
    return 1;
}
static inline int badpair(int s, int t, int jhi) {     /* some level j <= jhi with idx[j][t/s] < pidx[j] */
    int q = quot[t * (h + 1) + s];
    for (int j = 0; j <= jhi; j++) if (idx[j][q] < pidx[j]) return 1;
    return 0;
}
/* The selection is L[0..d-1] (all pairs already checked); class c = L[d] has
 * just been appended (L[d] = c, Tb has c, pidx[d-1] set if d-1 < D).  Returns 0
 * if the new selection contains a bad translate; fills ml[d]. */
static int orderly_add(int d) {
    int c = L[d], cap = D - 1 < d - 1 ? D - 1 : d - 1;        /* usable levels: j <= cap */
    int jmax = D - 1 < d ? D - 1 : d;
    for (int i = 0; i <= d; i++) {
        int s = L[i], m0 = i < d ? ml[d - 1][i] : 0, m = m0;
        while (m < jmax && has(&Tb, fold((long)s * L[m + 1]))) m++;
        ml[d][i] = (signed char)m;
        int hi = m < cap ? m : cap;
        if (i < d && m == m0 && !(d - 1 < D && d - 1 <= m)) {   /* only the new element t = c is new for s */
            if (badpair(s, c, hi)) return 0;
        } else {
            for (int t = 0; t <= d; t++) if (badpair(s, L[t], hi)) return 0;
        }
    }
    return 1;
}
/* exact canonical test at a leaf L[0..n-1] (note §4.2) */
static int canonical(void) {
    int n = nL, S[MAXK + 2], T[MAXK + 2], sorted = 0;
    int nlev = D < n - 1 ? D : n - 1;
    for (int a = 1; a < n; a++) {
        int s0 = L[a], j, less = 0, greater = 0;
        for (int i = 0; i < n; i++) T[i] = quot[L[i] * (h + 1) + s0];
        for (j = 0; j < nlev; j++) {
            int r = NOIDX;
            for (int i = 0; i < n; i++) if (idx[j][T[i]] < r) r = idx[j][T[i]];
            if (r < pidx[j]) { less = 1; break; }
            if (r > pidx[j]) { greater = 1; break; }
        }
        if (less) return 0;
        if (greater) continue;
        if (!sorted) {
            for (int i = 0; i < n; i++) S[i] = L[i];
            for (int i = 1; i < n; i++) { int x = S[i], q = i - 1; while (q >= 0 && S[q] > x) { S[q + 1] = S[q]; q--; } S[q + 1] = x; }
            sorted = 1;
        }
        for (int i = 1; i < n; i++) { int x = T[i], q = i - 1; while (q >= 0 && T[q] > x) { T[q + 1] = T[q]; q--; } T[q + 1] = x; }
        for (int i = 0; i < n; i++) { if (T[i] < S[i]) return 0; if (T[i] > S[i]) break; }
    }
    return 1;
}

static int minimal(void) {
    for (int i = 0; i < nL; i++) {
        uint64_t any = 0;
        for (int w = 0; w < W; w++) {
            uint64_t x = cov[L[i]].w[w];
            for (int j = 0; j < nL; j++) if (j != i) x &= ~cov[L[j]].w[w];
            any |= x;
        }
        if (!any) return 0;
    }
    return 1;
}

static int probe_run = 0;
static void leaf(void) {
    if (probing || probe_run) return;
    if (nshards > 1 && !shard_passed && shard != 0) return;
    leaves++;
    if (D >= 0 && !canonical()) return;
    if (!minimal()) return;
    printed++; bysize[nL]++;
    if (!quiet) {
        char buf[8 * (MAXK + 2)]; int n = 0;
        for (int i = 0; i < nL; i++) n += sprintf(buf + n, i ? " %d" : "%d", L[i]);
        buf[n++] = '\n'; fwrite(buf, 1, n, stdout);
    }
}

/* last class: every class of R covering all of U */
static void finish1(const bs *U, const bs *R) {
    bs comp = *R; uint64_t any = 1;
    for (int w = 0; w < W && any; w++) {
        uint64_t x = U->w[w];
        while (x) {
            int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
            any = 0;
            for (int u = 0; u < W; u++) { comp.w[u] &= cov[t].w[u]; any |= comp.w[u]; }
            if (!any) break;
        }
    }
    if (!any) return;
    if (probing) { p_est += p_mult * popc(&comp); return; }
    for (int w = 0; w < W; w++) {
        uint64_t x = comp.w[w];
        while (x) {
            int c2 = w * 64 + __builtin_ctzll(x); x &= x - 1;
            L[nL++] = c2; nodes++; leaf(); nL--;
        }
    }
}

/* ---- weighted gain bound with inherited weights (note §3) -----------------
 * Per depth d (= number of selected classes): WT[d][t] = weight of time t (an
 * integer in 0..WCAP; 0 if t is covered), GW[d][x] = sum of WT[d] over cov(x)
 * (below 2^16: checked at start-up), WU[d] = total weight.  A child starts from
 * its parent's final weights with the newly covered times set to 0.
 *
 * With AVX-512BW the gains are updated by masked 16-bit vector adds (the classes
 * covering a time are a bit mask) and scanned by masked compares; without it the
 * same integer operations are done one class at a time.  Both builds compute the
 * same weights, gains and class lists, hence the same tree (tested). */
static uint8_t (*WT)[MAXH]; static uint16_t (*GW)[MAXH]; static long WU[MAXK + 2];
#define W0 32
#define WCAP 254
static unsigned long long nd[MAXK + 3], wp[MAXK + 3], rounds_done;
static int gbits = 16;              /* gains < 2^gbits (set at start-up from m * WCAP) */

/* g[x] += delta (mod 2^16) for every class x of the mask */
static inline void gain_add(uint16_t *g, const bs *mask, int delta) {
#ifdef __AVX512BW__
    const __m512i dv = _mm512_set1_epi16((short)delta);
    for (int w = 0; w < W; w++) {
        uint64_t m = mask->w[w];
        if (!m) continue;
        __m512i a = _mm512_loadu_si512((const void *)(g + 64 * w)), b = _mm512_loadu_si512((const void *)(g + 64 * w + 32));
        _mm512_storeu_si512((void *)(g + 64 * w), _mm512_mask_add_epi16(a, (__mmask32)m, a, dv));
        _mm512_storeu_si512((void *)(g + 64 * w + 32), _mm512_mask_add_epi16(b, (__mmask32)(m >> 32), b, dv));
    }
#else
    for (int w = 0; w < W; w++) {
        uint64_t m = mask->w[w];
        while (m) { int x = w * 64 + __builtin_ctzll(m); m &= m - 1; g[x] = (uint16_t)(g[x] + delta); }
    }
#endif
}

/* The s classes of R with the largest gains, ordered by (gain descending, class
 * ascending); if |R| < s, all of R.  Returns the sum of their gains; *ntp = how many,
 * topx[] = the classes (in no particular order), *thr = the smallest gain among them
 * (used only when *ntp = s).
 * AVX-512BW version: the s-th largest gain is found by a bitwise binary search on the
 * value (counting the classes of R with gain >= candidate), then the classes above it
 * and the first classes equal to it are collected.  The scalar version keeps a sorted
 * list.  Both return the same set, sum and threshold. */
static inline long topscan(const bs *R, const uint16_t *g, int s, int *topx, int *ntp, int *thr) {
#ifdef __AVX512BW__
    __m512i v[2 * MAXW]; __mmask32 km[2 * MAXW]; int nR = 0;
    for (int w = 0; w < W; w++) {
        uint64_t x = R->w[w];
        v[2 * w] = _mm512_loadu_si512((const void *)(g + 64 * w)); v[2 * w + 1] = _mm512_loadu_si512((const void *)(g + 64 * w + 32));
        km[2 * w] = (__mmask32)x; km[2 * w + 1] = (__mmask32)(x >> 32);
        nR += __builtin_popcountll(x);
    }
    const __m512i lowb = _mm512_set1_epi16(0x00FF), zero = _mm512_setzero_si512();
    if (nR < s) {                                /* all of R */
        __m512i acc = zero; int nt = 0;
        for (int i = 0; i < 2 * W; i++) {
            __m512i a = _mm512_maskz_mov_epi16(km[i], v[i]);
            acc = _mm512_add_epi64(acc, _mm512_add_epi64(_mm512_sad_epu8(_mm512_and_si512(a, lowb), zero), _mm512_slli_epi64(_mm512_sad_epu8(_mm512_srli_epi16(a, 8), zero), 8)));
            uint32_t m = km[i]; while (m) { topx[nt++] = 32 * i + __builtin_ctz(m); m &= m - 1; }
        }
        *ntp = nt; *thr = 0;
        return (long)_mm512_reduce_add_epi64(acc);
    }
    unsigned th = 0;
    for (int bit = gbits - 1; bit >= 0; bit--) {      /* gains are below 2^gbits */
        const __m512i cv = _mm512_set1_epi16((short)(th | 1u << bit));
        int cnt = 0;
        for (int i = 0; i < 2 * W; i++) cnt += __builtin_popcount(_mm512_mask_cmpge_epu16_mask(km[i], v[i], cv));
        if (cnt >= s) th |= 1u << bit;
    }
    const __m512i tv = _mm512_set1_epi16((short)th);
    __m512i acc = zero; int nt = 0; __mmask32 eq[2 * MAXW];
    for (int i = 0; i < 2 * W; i++) {
        __mmask32 gt = _mm512_mask_cmpgt_epu16_mask(km[i], v[i], tv);
        eq[i] = _mm512_mask_cmpeq_epu16_mask(km[i], v[i], tv);
        __m512i a = _mm512_maskz_mov_epi16(gt, v[i]);
        acc = _mm512_add_epi64(acc, _mm512_add_epi64(_mm512_sad_epu8(_mm512_and_si512(a, lowb), zero), _mm512_slli_epi64(_mm512_sad_epu8(_mm512_srli_epi16(a, 8), zero), 8)));
        uint32_t m = gt; while (m) { topx[nt++] = 32 * i + __builtin_ctz(m); m &= m - 1; }
    }
    long ts = (long)_mm512_reduce_add_epi64(acc) + (long)(s - nt) * th;
    for (int i = 0; i < 2 * W && nt < s; i++) { uint32_t m = eq[i]; while (m && nt < s) { topx[nt++] = 32 * i + __builtin_ctz(m); m &= m - 1; } }
    *ntp = nt; *thr = (int)th;
    return ts;
#else
    int32_t top[MAXK + 2]; int nt = 0;
    for (int w = 0; w < W; w++) {
        uint64_t x = R->w[w];
        while (x) {
            int c = w * 64 + __builtin_ctzll(x); x &= x - 1;
            int32_t val = g[c];
            if (nt == s && val <= top[nt - 1]) continue;
            int j = nt < s ? nt++ : s - 1;
            while (j > 0 && top[j - 1] < val) { top[j] = top[j - 1]; topx[j] = topx[j - 1]; j--; }
            top[j] = val; topx[j] = c;
        }
    }
    long ts = 0; for (int i = 0; i < nt; i++) ts += top[i];
    *ntp = nt; *thr = nt == s ? top[s - 1] : 0;
    return ts;
#endif
}
/* rule (E): delete from R every class with g < del (0 < del < 2^16) */
static inline void edelete(bs *R, const uint16_t *g, long del) {
#ifdef __AVX512BW__
    const __m512i dv = _mm512_set1_epi16((short)del);
    for (int w = 0; w < W; w++) {
        uint64_t x = R->w[w];
        if (!x) continue;
        uint64_t lo = _mm512_mask_cmplt_epu16_mask((__mmask32)x, _mm512_loadu_si512((const void *)(g + 64 * w)), dv);
        uint64_t hi = _mm512_mask_cmplt_epu16_mask((__mmask32)(x >> 32), _mm512_loadu_si512((const void *)(g + 64 * w + 32)), dv);
        R->w[w] = x & ~(lo | hi << 32);
    }
#else
    for (int w = 0; w < W; w++) {
        uint64_t x = R->w[w];
        while (x) { int c = w * 64 + __builtin_ctzll(x); x &= x - 1; if (g[c] < del) R->w[w] &= ~(1ULL << (c & 63)); }
    }
#endif
}

static int selfcheck = 0;
/* sibling warm start (note, section 4): per depth, the class of the previous ordinary child created
 * from the current parent visit (0 = none) and the number of halvings its weights went through */
static int anneal = 3;
static int sib = 2, hdepth = 6, brule = 0, balpha = 4, bbeta = 7;
static int SIBC[MAXK + 4], HALV[MAXK + 4], SWV[MAXK + 4], PREVC[MAXK + 4];
static unsigned long long ncous;
static uint8_t SW[MAXK + 4][MAXH];   /* E17B_SIB=2: per depth, the last non-zero weight of each time among the children of the current parent */
static unsigned long long nsib;
static int pdepth = 0; static double p_time;      /* E17_PROBE_DEPTH: probes end in an exact, timed DFS */
static void dfs(const bs *U, const bs *Rin) {
    if (probing && pdepth > 0 && nL >= pdepth) {
        /* stratified probe: enumerate the whole subtree of this node (already counted once by the parent) */
        unsigned long long n0 = nodes; clock_t t0 = clock();
        probing = 0; dfs(U, Rin); probing = 1;
        p_est += p_mult * (double)(nodes - n0 - 1);
        p_time += p_mult * (double)(clock() - t0) / CLOCKS_PER_SEC;
        return;
    }
    nodes++; nd[nL]++;
    if (isempty(U)) { leaf(); return; }
    int d = nL, s = kmax - nL;
    if (s == 0) return;
    if (s == 1) { finish1(U, Rin); return; }
    bs R = *Rin;
    uint8_t *wt = WT[d]; uint16_t *g = GW[d]; long wU = WU[d];
    int topx[MAXK + 2], nt, thr; long WSUM = 0;
    int nr = (s >= wmins) ? wit : 0;
    if (d <= dtop && wtop > nr) nr = wtop;
    for (int it = 0; ; it++) {
        if (selfcheck) {                        /* E17_CHECK=1: the invariants of the weight state, from scratch */
            long su = 0;
            for (int t = 1; t <= h; t++) { if (!has(U, t) && wt[t]) { fprintf(stderr, "E17 selfcheck: weight on a covered time\n"); exit(3); } su += wt[t]; }
            if (su != wU) { fprintf(stderr, "E17 selfcheck: total weight\n"); exit(3); }
            for (int x = 1; x <= h; x++) { long v = 0; for (int j = 0; j < mcov; j++) v += wt[adj[(size_t)x * mcov + j]]; if (v != g[x]) { fprintf(stderr, "E17 selfcheck: gain of class %d\n", x); exit(3); } }
            for (int i = 0; i < nL; i++) if (has(&R, L[i])) { fprintf(stderr, "E17 selfcheck: selected class allowed\n"); exit(3); }
        }
        long ts = topscan(&R, g, s, topx, &nt, &thr);
        WSUM = ts;
        if (ts < wU) { wprune++; wp[d]++; return; }                           /* (B) */
        long del = wU - (ts - (nt == s ? thr : 0));                            /* (E): delete x with g(x) < wU - Top_{s-1} */
        if (del > 0) edelete(&R, g, del < 65535 ? del : 65535);
        if (it >= nr) break;
        /* round: times missed by the top-s classes gain weight, times hit at least twice lose */
        rounds_done++;
        int ush = upsh, dsh = dnsh;
        if (anneal && d >= hdepth) { int q = it < anneal ? it - 1 : anneal - 1; ush += q; if (dsh) dsh += q; if (ush < 1) ush = 1; if (dsh < 0) dsh = 1; }
        bs ones, twos; memset(&ones, 0, sizeof ones); memset(&twos, 0, sizeof twos);
        for (int i = 0; i < nt; i++) { const bs *a = &cov[topx[i]]; for (int w = 0; w < W; w++) { twos.w[w] |= ones.w[w] & a->w[w]; ones.w[w] |= a->w[w]; } }
        int big = 0;
        for (int w = 0; w < W; w++) {
            uint64_t x = U->w[w] & ~ones.w[w];                                  /* missed */
            while (x) {
                int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
                int v = wt[t], nv = v + (v >> ush) + 1;
                if (nv >= WCAP) { nv = WCAP; big = 1; }
                if (nv == v) continue;
                wt[t] = (uint8_t)nv; wU += nv - v; gain_add(g, &cov[t], nv - v);
            }
            x = dnsh ? U->w[w] & twos.w[w] : 0;                                 /* hit at least twice */
            while (x) {
                int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
                int v = wt[t], dl = v >> dsh;
                if (!dl) continue;
                wt[t] = (uint8_t)(v - dl); wU -= dl; gain_add(g, &cov[t], -dl);
            }
        }
        if (big) {                                    /* rescale: halve every weight (rounding up), recompute the gains */
            HALV[d]++;
            if (sib >= 2) for (int t = 1; t <= h; t++) SW[d][t] = (uint8_t)((SW[d][t] + 1) >> 1);
            wU = 0; memset(g, 0, sizeof(uint16_t) * MAXH);
            for (int t = 1; t <= h; t++) if (wt[t]) { wt[t] = (uint8_t)((wt[t] + 1) >> 1); wU += wt[t]; gain_add(g, &cov[t], wt[t]); }
        }
        WU[d] = wU;                                   /* kept current: a later sibling may start from this state */
    }
    /* branching time: fewest coverers in R (ties: least time) */
    int besta = -1, bestm = 1 << 30;
    if (brule && d >= hdepth && nt == s) {
        /* branching rule B (note, section 8): score(t) = #coverers + bbeta * #strong coverers, where a
         * class is strong if its gain is at least del + (thr - del) * balpha / 4 (del = the (E)
         * threshold, thr = the s-th largest gain).  Any deterministic choice of the time is valid. */
        long del = wU - (WSUM - thr); if (del < 0) del = 0;
        long cut = del + ((long)(thr - del) * balpha) / 4;
        bs strong; memset(&strong, 0, sizeof strong);
        for (int w = 0; w < W; w++) { uint64_t x = R.w[w]; while (x) { int c = w * 64 + __builtin_ctzll(x); x &= x - 1; if (g[c] >= cut) strong.w[w] |= 1ULL << (c & 63); } }
        for (int w = 0; w < W; w++) {
            uint64_t x = U->w[w];
            while (x) { int t = w * 64 + __builtin_ctzll(x); x &= x - 1; int m = popand(&cov[t], &R); if (m == 0) return;
                int sc = m + bbeta * popand(&cov[t], &strong);
                if (sc < bestm) { bestm = sc; besta = t; } }
        }
    } else
    for (int w = 0; w < W; w++) {
        uint64_t x = U->w[w];
        while (x) { int t = w * 64 + __builtin_ctzll(x); x &= x - 1; int m = popand(&cov[t], &R); if (m < bestm) { if (m == 0) return; bestm = m; besta = t; } }
    }
    /* candidates, ordered by (unit gain desc, class asc) */
    int ch[MAXH], chg[MAXH], nch = 0;
    for (int w = 0; w < W; w++) {
        uint64_t x = cov[besta].w[w] & R.w[w];
        while (x) { ch[nch++] = w * 64 + __builtin_ctzll(x); x &= x - 1; }
    }
    for (int i = 0; i < nch; i++) chg[i] = popand(&cov[ch[i]], U);
    for (int i = 1; i < nch; i++) {
        int c = ch[i], gg = chg[i], j = i - 1;
        while (j >= 0 && (chg[j] < gg || (chg[j] == gg && ch[j] > c))) { ch[j + 1] = ch[j]; chg[j + 1] = chg[j]; j--; }
        ch[j + 1] = c; chg[j + 1] = gg;
    }
    int lev = d - 1;                                  /* this node is the depth-(d-1) node of the path */
    if (lev < D) { memset(idx[lev], 0xFF, sizeof(uint16_t) * (h + 1)); for (int i = 0; i < nch; i++) idx[lev][ch[i]] = (uint16_t)i; }
    int pick = -1;
    if (probing) {
        /* count the children that would be entered, pick one uniformly */
        int ok[MAXH], nok = 0; bs R2 = R;
        for (int ci = 0; ci < nch; ci++) {
            int c = ch[ci];
            clr(&R2, c);
            if (lev < npathsel && ci != pathsel[lev]) continue;
            if (D >= 1) {
                L[nL] = c; setb(&Tb, c);
                if (lev < D) { pidx[lev] = ci; nbl[lev] = ci; for (int i = 0; i < ci; i++) blist[lev][i] = ch[i]; }
                int o = orderly_add(d);
                if (o && fwd) { bs Rt = R2; if (lev == 0) build_forb(ch, ci); pm_update(d, 1); o = forward(d, &Rt); pm_update(d, 0); }
                clr(&Tb, c); if (!o) continue;
            }
            ok[nok++] = ci;
        }
        if (nok == 0) return;
        pick = ok[(int)(xs() % (unsigned long long)nok)];
        p_mult *= nok; p_est += p_mult;
    }
    bs R2 = R;
    SIBC[d + 1] = 0; SWV[d + 2] = 0;
    for (int ci = 0; ci < nch; ci++) {
        int c = ch[ci];
        clr(&R2, c);
        if (probing && ci != pick) continue;
        if (lev < npathsel && ci != pathsel[lev]) continue;
        if (!probing && nshards > 1 && d == sharddepth && (long)(dealcount++ % (unsigned long long)nshards) != shard) continue;
        L[nL] = c; setb(&Tb, c);
        if (lev < D) { pidx[lev] = ci; nbl[lev] = ci; for (int i = 0; i < ci; i++) blist[lev][i] = ch[i]; }
        if (D >= 1 && !orderly_add(d)) { clr(&Tb, c); continue; }
        bs U2, R3 = R2; uint64_t anyu = 0;
        for (int w = 0; w < W; w++) { U2.w[w] = U->w[w] & ~cov[c].w[w]; anyu |= U2.w[w]; }
        if (D >= 1 && fwd) {
            if (lev == 0) build_forb(ch, ci);
            pm_update(d, 1);
            if (!forward(d, &R3)) { pm_update(d, 0); clr(&Tb, c); continue; }
        }
        nL++;
        int sp = shard_passed;
        if (nshards > 1 && d == sharddepth) shard_passed = 1;
        if (!anyu) { if (!probing) { nodes++; nd[nL]++; leaf(); } }
        else if (s == 2) { nodes++; finish1(&U2, &R3); }
        else {
            uint8_t *wt2 = WT[d + 1]; uint16_t *g2 = GW[d + 1]; long wU2;
            int a = SIBC[d + 1];
            if (sib && d >= hdepth && a && !probing) {
                /* sibling warm start: WT[d+1], GW[d+1], WU[d+1] still hold the final weights of the
                 * previous child (class a) of this node.  Turn them into weights for this child: the
                 * times covered by a but not by c get the parent's weight (halved as often as the
                 * sibling's weights were), the times covered by c get 0.  Any weights are valid. */
                wU2 = WU[d + 1]; nsib++;
                int hv = HALV[d + 1];
                for (int w = 0; w < W; w++) {
                    uint64_t x = U->w[w] & cov[a].w[w] & ~cov[c].w[w];
                    while (x) {
                        int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
                        int v;
                        if (sib >= 2) v = SW[d + 1][t];                 /* the last weight this time had under an earlier sibling */
                        else { v = wt[t]; for (int q = 0; q < hv; q++) v = (v + 1) >> 1; }
                        wt2[t] = (uint8_t)v; wU2 += v; gain_add(g2, &cov[t], v);
                    }
                    x = U->w[w] & cov[c].w[w] & ~cov[a].w[w];
                    while (x) {
                        int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
                        int v = wt2[t]; if (!v) continue;
                        SW[d + 1][t] = (uint8_t)v;
                        wt2[t] = 0; wU2 -= v; gain_add(g2, &cov[t], -v);
                    }
                }
            } else if (sib == 3 && d >= hdepth + 1 && SWV[d + 1] && PREVC[d] && !probing) {
                /* cousin start (E17B_SIB=3): this node was made from its previous sibling (class pa), and
                 * SW[d+1] holds the weights tuned under that sibling's children.  First child of this node:
                 * a time that was uncovered under the previous sibling gets its SW value, rescaled to this
                 * node's weights (ratio of the two totals over those times); the others get this node's weight. */
                int pa = PREVC[d]; long sumS = 0, sumP = 0; ncous++;
                for (int w = 0; w < W; w++) { uint64_t x = U->w[w] & ~cov[pa].w[w]; while (x) { int t = w * 64 + __builtin_ctzll(x); x &= x - 1; sumS += SW[d + 1][t]; sumP += wt[t]; } }
                memset(wt2, 0, MAXH); memset(g2, 0, sizeof(uint16_t) * MAXH); wU2 = 0; HALV[d + 1] = 0;
                for (int w = 0; w < W; w++) {
                    uint64_t x = U->w[w];
                    while (x) {
                        int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
                        long v = wt[t];
                        if (!has(&cov[pa], t) && sumS > 0) { v = ((long)SW[d + 1][t] * sumP + sumS / 2) / sumS; if (v < 1) v = 1; if (v > WCAP) v = WCAP; }
                        SW[d + 1][t] = (uint8_t)v;
                        if (has(&cov[c], t)) continue;
                        wt2[t] = (uint8_t)v; wU2 += v; gain_add(g2, &cov[t], (int)v);
                    }
                }
            } else {
                /* child weights: the parent's, with the newly covered times set to 0 */
                wU2 = wU; HALV[d + 1] = 0;
                memcpy(wt2, wt, MAXH); memcpy(g2, g, sizeof(uint16_t) * MAXH);
                if (sib >= 2) memcpy(SW[d + 1], wt, MAXH);
                for (int w = 0; w < W; w++) {
                    uint64_t x = U->w[w] & cov[c].w[w];
                    while (x) {
                        int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
                        int v = wt2[t]; if (!v) continue;
                        wt2[t] = 0; wU2 -= v; gain_add(g2, &cov[t], -v);
                    }
                }
            }
            PREVC[d + 1] = (sib && d >= hdepth && a && !probing) ? a : 0;
            SIBC[d + 1] = c; SWV[d + 1] = 1;
            WU[d + 1] = wU2;
            dfs(&U2, &R3);
        }
        shard_passed = sp;
        nL--; clr(&Tb, c);
        if (D >= 1 && fwd) pm_update(d, 0);
        if (probing) return;
    }
}

/* state of the root node (selection {1}); called before every descent from the root */
static void root_init(void) {
    L[0] = 1; nL = 1; memset(&Tb, 0, sizeof Tb); setb(&Tb, 1); ml[0][0] = 0;
    memset(pm, 0, sizeof pm); if (D >= 1) pm[1] = 1;
    memset(WT[1], 0, sizeof(*WT)); memset(GW[1], 0, sizeof(*GW)); WU[1] = 0;
    for (int t = 1; t <= h; t++) if (!has(&cov[1], t)) { WT[1][t] = W0; WU[1] += W0; gain_add(GW[1], &cov[t], W0); }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: engine17b k p [PROBES SEED]\n"); return 2; }
    k = atoi(argv[1]); p = atoi(argv[2]);
    long probes = argc > 4 ? atol(argv[3]) : 0;
    if (argc > 4) rng ^= (unsigned long long)atol(argv[4]) * 2654435761ULL;
    h = (p - 1) / 2; kmax = k;
    if (getenv("E17_KMAX")) kmax = atoi(getenv("E17_KMAX"));
    if (getenv("E17_D")) D = atoi(getenv("E17_D"));
    if (getenv("E17_WIT")) wit = atoi(getenv("E17_WIT"));
    if (getenv("E17_WMINS")) wmins = atoi(getenv("E17_WMINS"));
    if (getenv("E17_UPSH")) upsh = atoi(getenv("E17_UPSH"));
    if (getenv("E17_DNSH")) dnsh = atoi(getenv("E17_DNSH"));
    if (getenv("E17_WTOP")) wtop = atoi(getenv("E17_WTOP"));
    if (getenv("E17_DTOP")) dtop = atoi(getenv("E17_DTOP"));
    if (getenv("E17_FWD")) fwd = atoi(getenv("E17_FWD"));
    if (getenv("E17_PROBE_DEPTH")) pdepth = atoi(getenv("E17_PROBE_DEPTH"));
    if (getenv("E17_CHECK")) selfcheck = atoi(getenv("E17_CHECK"));
    if (getenv("E17_QUIET")) quiet = atoi(getenv("E17_QUIET"));
    if (getenv("E17B_SIB")) sib = atoi(getenv("E17B_SIB"));
    if (getenv("E17B_ANNEAL")) anneal = atoi(getenv("E17B_ANNEAL"));
    if (getenv("E17B_BRULE")) brule = atoi(getenv("E17B_BRULE"));
    if (getenv("E17B_BALPHA")) balpha = atoi(getenv("E17B_BALPHA"));
    if (getenv("E17B_BBETA")) bbeta = atoi(getenv("E17B_BBETA"));
    if (getenv("E17B_HDEPTH")) hdepth = atoi(getenv("E17B_HDEPTH"));
    if (getenv("E17_PATH")) { const char *q = getenv("E17_PATH"); while (*q && npathsel < MAXK) { pathsel[npathsel++] = (int)strtol(q, (char **)&q, 10); if (*q == ',') q++; } }
    if (getenv("E17_SHARD_DEPTH")) sharddepth = atoi(getenv("E17_SHARD_DEPTH"));
    if (getenv("E17_NSHARDS")) { nshards = atol(getenv("E17_NSHARDS")); shard = getenv("E17_SHARD") ? atol(getenv("E17_SHARD")) : 0; }
#ifdef WFIX
    if ((h + 1 + 63) / 64 != WFIX) { fprintf(stderr, "this build needs (p-1)/2+1 in (%d,%d] (WFIX=%d)\n", 64 * (WFIX - 1), 64 * WFIX, WFIX); return 2; }
#else
    W = (h + 1 + 63) / 64;
#endif
    if (upsh < 0 || upsh > 30 || dnsh < 0 || dnsh > 30) { fprintf(stderr, "E17_UPSH and E17_DNSH must be in [0, 30]\n"); return 2; }
    if (hdepth < 3 || anneal < 0 || anneal > 8 || sib < 0 || sib > 3) { fprintf(stderr, "E17B_HDEPTH must be >= 3 (the orbit rules use the candidate lists of the first two levels), E17B_ANNEAL in [0, 8]\n"); return 2; }
    if (wit < 0 || wtop < 0 || fwd < 0) { fprintf(stderr, "E17_WIT, E17_WTOP, E17_FWD must be >= 0\n"); return 2; }
    if (k < 2 || k > MAXK || kmax < 2 || kmax > k || p < 5 || h + 1 > MAXH || p <= k + 1) { fprintf(stderr, "bad args\n"); return 2; }
    for (int q = 2; q * q <= p; q++) if (p % q == 0) { fprintf(stderr, "p must be prime\n"); return 2; }
    if (D > MAXD) D = MAXD;
    if (D > kmax - 2) D = kmax - 2 > 0 ? kmax - 2 : 0;     /* the last two selections have no candidate list (finish) */
    if (nshards > 1 && (sharddepth < 1 || sharddepth > kmax - 3)) { fprintf(stderr, "E17_SHARD_DEPTH must be in [1, KMAX-3]\n"); return 2; }
    if (nshards < 1 || shard < 0 || shard >= nshards) { fprintf(stderr, "bad shard\n"); return 2; }
    mcov = 0;
    for (int v = 1; v <= h; v++) {
        int c = 0;
        for (int a = 1; a <= h; a++) {
            long r = ((long)a * v) % p, dd = r < p - r ? r : p - r;
            if ((long)(k + 1) * dd < p) { setb(&cov[v], a); c++; }
        }
        if (v == 1) mcov = c; else if (c != mcov) { fprintf(stderr, "internal: unequal cover sizes\n"); return 3; }
    }
    adj = malloc(sizeof(uint16_t) * (size_t)(h + 1) * (mcov ? mcov : 1));
    for (int v = 1; v <= h; v++) { int n = 0; for (int a = 1; a <= h; a++) if (has(&cov[v], a)) adj[(size_t)v * mcov + n++] = (uint16_t)a; }
    quot = malloc(sizeof(uint16_t) * (size_t)(h + 1) * (h + 1));
    for (int b = 1; b <= h; b++) {
        long r = 1, bb = b, e = p - 2; while (e) { if (e & 1) r = r * bb % p; bb = bb * bb % p; e >>= 1; }
        invc[b] = fold(r);
        for (int a = 1; a <= h; a++) quot[a * (h + 1) + b] = (uint16_t)fold((long)a * r);
    }
    WT = calloc(MAXK + 2, sizeof(*WT)); GW = calloc(MAXK + 2, sizeof(*GW));
    if ((long)mcov * WCAP >= 65536) { fprintf(stderr, "gains would not fit 16 bits (m = %d)\n", mcov); return 2; }
    gbits = 1; while ((1L << gbits) <= (long)mcov * WCAP) gbits++;
    bs U, R; memset(&U, 0, sizeof U); memset(&R, 0, sizeof R);
    for (int a = 1; a <= h; a++) { setb(&U, a); setb(&R, a); }
    for (int w = 0; w < W; w++) U.w[w] &= ~cov[1].w[w];
    clr(&R, 1);
    memset(idx, 0xFF, sizeof idx);
    if (probes > 0) {
        probing = 1; probe_run = 1; double sum = 0, sum2 = 0, tsum = 0, tsum2 = 0;
        for (long r = 0; r < probes; r++) {
            root_init();
            p_est = 1.0; p_mult = 1.0; p_time = 0.0;
            dfs(&U, &R);
            sum += p_est; sum2 += p_est * p_est; tsum += p_time; tsum2 += p_time * p_time;
        }
        double mean = sum / probes, var = sum2 / probes - mean * mean;
        fprintf(stderr, "E17 knuth_estimate_nodes %.6e stderr %.3e probes %ld k %d p %d kmax %d D %d wit %d wmins %d", mean, var > 0 ? sqrt(var / probes) : 0.0, probes, k, p, kmax, D, wit, wmins);
        if (pdepth > 0) { double tm = tsum / probes, tv = tsum2 / probes - tm * tm; fprintf(stderr, " probe_depth %d est_cpu_seconds %.4e stderr %.3e", pdepth, tm, tv > 0 ? sqrt(tv / probes) : 0.0); }
        fprintf(stderr, "\n");
        return 0;
    }
    root_init();
    dfs(&U, &R);
    if (fflush(stdout) != 0 || ferror(stdout)) { fprintf(stderr, "E17 write error\n"); return 1; }
    fprintf(stderr, "E17B k %d p %d kmax %d D %d wit %d wmins %d wtop %d dtop %d upsh %d dnsh %d fwd %d quiet %d path %s shard %ld/%ld depth %d nodes %llu leaves %llu wprune %llu rounds %llu minimal_covers %llu sizes", k, p, kmax, D, wit, wmins, wtop, dtop, upsh, dnsh, fwd, quiet, npathsel ? getenv("E17_PATH") : "-", shard, nshards, sharddepth, nodes, leaves, wprune, rounds_done, printed);
    for (int i = 1; i <= kmax; i++) if (bysize[i]) fprintf(stderr, " %d:%llu", i, bysize[i]);
    if (getenv("E17_PROFILE")) { fprintf(stderr, " profile"); for (int i = 1; i <= kmax; i++) fprintf(stderr, " d%d:%llu/%llu", i, nd[i], wp[i]); }
    fprintf(stderr, " sib %d hdepth %d anneal %d brule %d sibstarts %llu cousinstarts %llu", sib, hdepth, anneal, brule, nsib, ncous);
    fprintf(stderr, " done\n");
    return 0;
}
