/* engine17.c -- level-one minimal-cover generator with a weighted gain bound
 * and a depth-D orderly rule.  New program; covergen.c is not changed.
 *
 * Statements and proofs of every rule: notes/lonely-runner/engine17.md.
 * Sources of the ideas (their code was NOT run and NOT copied; this file is
 * written from the mathematical statements):
 *   - weighted gain bounds (B) and (E): D. H. Silver, Zenodo
 *     10.5281/zenodo.24641893 (v1.0.1), Appendix "Search-engine soundness and
 *     gain pruning (T3)", Proposition (a);
 *   - orbit pruning by translates of closed selections: the same appendix and
 *     his lean/LRC16/TranslateNogood.lean (statement only); the depth-1 case
 *     is Toner's Lemma B.1 (Zenodo 10.5281/zenodo.23552885), as in covergen.c
 *     (LRC_ORDERLY).  The depth-D canonical form used here is ours (note §4);
 *   - child order by gain, child cutoff, exact two-slot finish: Allikvere's
 *     generator change log, as in covergen.c.
 *
 * Setting.  k, prime p, h = (p-1)/2.  Folded classes and folded times are
 * 1..h; class v covers time a iff (k+1) d_p(a v) < p.  The relation is
 * symmetric, so cov[a] is also the set of classes covering time a.
 * Output: one minimal cover with at most KMAX (default k) classes per unit
 * orbit, each containing class 1, one per line (classes in selection order).
 *
 * Node (S, R, U): S selected (S[0] = 1), R allowed, U uncovered, s = KMAX-|S|
 * (note section 2).
 *   1. U empty: leaf.  s = 0: stop.  s = 1: list the classes of R covering U.
 *   2. weighted bound (note section 3).  Every node carries integer weights
 *      w(t) >= 0 on U (0 on covered times) and the gains g(x) = sum of w over
 *      cov(x).  (B): Top_s(g over R) >= w(U), else stop.  (E): delete from R
 *      every x with g(x) < w(U) - Top_{s-1}(g).  Then up to E17_WIT rounds:
 *      times missed by the s classes of largest gain gain weight, times hit by
 *      at least two of them lose weight; (B) and (E) again.  A child inherits
 *      the final weights of its parent.  Any weights are valid: the choice
 *      only affects speed.
 *   3. branching time u = the uncovered time with fewest coverers in R (ties:
 *      least); its coverers in R, ordered by (|cov(x) & U| desc, class asc),
 *      are the candidates x_1..x_n; child j = (S + x_j, R - {x_1..x_j}).
 *   4. orbit rules (note section 4), levels 0..D-1: a child is skipped if its
 *      selection contains a nogood g*(P_j + b) (orderly_add, forward), and
 *      classes that would complete a nogood are deleted from the child's R
 *      (forb[] for level 0, nogood_eval for levels >= 1).
 *   5. s = 2: exact finish (the last class must cover all of U - cov(x_j)).
 * A leaf is printed iff it is canonical (canonical(), exact) and minimal.
 *
 * Usage: engine17 k p            full run (or one shard)
 *        engine17 k p PROBES SEED    Knuth estimate of the tree size
 * Environment:
 *   E17_KMAX=n      only covers with <= n classes (default k)
 *   E17_D=d         orbit-rule depth D (default 2; 1 = Toner's orderly-root rule
 *                   with forward deletion; 0 = leaf filter only; -1 = no orbit
 *                   reduction: every minimal cover containing the class 1)
 *   E17_FWD=0       no forward deletion (conflict test and leaf filter only)
 *   E17_WIT=n       weight rounds per node with s >= E17_WMINS (default 4, 3)
 *   E17_WTOP=n E17_DTOP=d   n rounds at nodes with at most d selected classes
 *                   (default 30, 4)
 *   E17_UPSH=a E17_DNSH=b   round step: missed times w += (w >> a) + 1, times
 *                   hit twice w -= w >> b (default 3, 4; E17_DNSH=0: no decrease)
 *   E17_NSHARDS=m E17_SHARD=r E17_SHARD_DEPTH=q (default q = 6): the children
 *                   of the nodes with q selected classes are dealt out by a
 *                   global counter in DFS order; all shards walk the nodes
 *                   above identically; leaves above the cut are printed by
 *                   shard 0 only.  The union over r is the unsharded output.
 *   E17_PATH=i,j,.. explore only child i of the root, child j of that node, ...
 *                   (for comparisons and timing slices)
 *   E17_QUIET=1     print nothing to stdout (counts only)
 *   E17_PROFILE=1   also print nodes / weighted cuts per depth
 * stderr: "E17 k K p P ... nodes N leaves L ... minimal_covers C sizes s:n ... done"
 * The output set does not depend on the weight parameters or on the sharding
 * (tested); it depends on D only through the choice of orbit representative.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

#ifdef WFIX
#define MAXW WFIX
#define W WFIX
#else
#define MAXW 17            /* h <= 1087 */
static int W;
#endif
#define MAXH (64 * MAXW)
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

static void leaf(void) {
    if (probing) return;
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
 * Per depth d (= number of selected classes): WT[d][t] = weight of time t (0 if t
 * is covered), GW[d][x] = sum of WT[d] over cov(x), WU[d] = total weight.  A child
 * starts from its parent's final weights with the newly covered times set to 0. */
static int32_t (*WT)[MAXH], (*GW)[MAXH]; static long WU[MAXK + 2];
#define W0 256
#define WCAP (1 << 20)
static unsigned long long nd[MAXK + 3], wp[MAXK + 3], rounds_done;

/* scan R: the s largest weighted gains (values and classes; ties to the smaller class);
 * returns their sum, *ntp = how many (< s only if |R| < s). */
static inline long topscan(const bs *R, const int32_t *g, int s, int32_t *top, int *topx, int *ntp) {
    int nt = 0;
    for (int w = 0; w < W; w++) {
        uint64_t x = R->w[w];
        while (x) {
            int c = w * 64 + __builtin_ctzll(x); x &= x - 1;
            int32_t v = g[c];
            if (nt == s && v <= top[nt - 1]) continue;
            int j = nt < s ? nt++ : s - 1;
            while (j > 0 && top[j - 1] < v) { top[j] = top[j - 1]; topx[j] = topx[j - 1]; j--; }
            top[j] = v; topx[j] = c;
        }
    }
    long ts = 0; for (int i = 0; i < nt; i++) ts += top[i];
    *ntp = nt; return ts;
}
/* rule (E): delete from R every class with g < del */
static inline void edelete(bs *R, const int32_t *g, long del) {
    for (int w = 0; w < W; w++) {
        uint64_t x = R->w[w];
        while (x) { int c = w * 64 + __builtin_ctzll(x); x &= x - 1; if (g[c] < del) R->w[w] &= ~(1ULL << (c & 63)); }
    }
}

static void dfs(const bs *U, const bs *Rin) {
    nodes++; nd[nL]++;
    if (isempty(U)) { leaf(); return; }
    int d = nL, s = kmax - nL;
    if (s == 0) return;
    if (s == 1) { finish1(U, Rin); return; }
    bs R = *Rin;
    int32_t *wt = WT[d], *g = GW[d]; long wU = WU[d];
    int32_t top[MAXK + 2]; int topx[MAXK + 2], nt;
    int nr = (s >= wmins) ? wit : 0;
    if (d <= dtop && wtop > nr) nr = wtop;
    for (int it = 0; ; it++) {
        long ts = topscan(&R, g, s, top, topx, &nt);
        if (ts < wU) { wprune++; wp[d]++; return; }                           /* (B) */
        long del = wU - (ts - (nt == s ? top[s - 1] : 0));                     /* (E): delete x with g(x) < wU - Top_{s-1} */
        if (del > 0) edelete(&R, g, del);
        if (it >= nr) break;
        /* multiplicative update: times missed by the top-s classes gain weight, times hit at least twice lose */
        rounds_done++;
        static uint8_t cy[MAXH];
        memset(cy, 0, h + 1);
        for (int i = 0; i < nt; i++) { const uint16_t *a = adj + (size_t)topx[i] * mcov; for (int j = 0; j < mcov; j++) cy[a[j]]++; }
        int big = 0;
        for (int w = 0; w < W; w++) {
            uint64_t x = U->w[w];
            while (x) {
                int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
                int c = cy[t]; int32_t dl;
                if (c == 0) dl = (wt[t] >> upsh) + 1; else if (c >= 2 && dnsh) dl = -(wt[t] >> dnsh); else continue;
                if (!dl) continue;
                wt[t] += dl; wU += dl; if (wt[t] > WCAP) big = 1;
                const uint16_t *a = adj + (size_t)t * mcov;
                for (int j = 0; j < mcov; j++) g[a[j]] += dl;
            }
        }
        if (big) {                                    /* rescale: halve every weight (rounding up), recompute the gains */
            wU = 0;
            for (int t = 1; t <= h; t++) { wt[t] = (wt[t] + 1) >> 1; wU += wt[t]; }
            for (int x = 1; x <= h; x++) { const uint16_t *a = adj + (size_t)x * mcov; int32_t v = 0; for (int j = 0; j < mcov; j++) v += wt[a[j]]; g[x] = v; }
        }
    }
    /* branching time: fewest coverers in R (ties: least time) */
    int besta = -1, bestm = 1 << 30;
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
            /* child weights: the parent's, with the newly covered times set to 0 */
            int32_t *wt2 = WT[d + 1], *g2 = GW[d + 1]; long wU2 = wU;
            memcpy(wt2, wt, sizeof(int32_t) * (h + 1)); memcpy(g2, g, sizeof(int32_t) * (h + 1));
            for (int w = 0; w < W; w++) {
                uint64_t x = U->w[w] & cov[c].w[w];
                while (x) {
                    int t = w * 64 + __builtin_ctzll(x); x &= x - 1;
                    int32_t v = wt2[t]; if (!v) continue;
                    wt2[t] = 0; wU2 -= v;
                    const uint16_t *a = adj + (size_t)t * mcov;
                    for (int j = 0; j < mcov; j++) g2[a[j]] -= v;
                }
            }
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
    memset(WT[1], 0, sizeof(*WT)); WU[1] = 0;
    for (int t = 1; t <= h; t++) if (!has(&cov[1], t)) { WT[1][t] = W0; WU[1] += W0; }
    for (int x = 1; x <= h; x++) { int32_t v = 0; for (int j = 0; j < mcov; j++) v += WT[1][adj[(size_t)x * mcov + j]]; GW[1][x] = v; }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: engine17 k p [PROBES SEED]\n"); return 2; }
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
    if (getenv("E17_QUIET")) quiet = atoi(getenv("E17_QUIET"));
    if (getenv("E17_PATH")) { const char *q = getenv("E17_PATH"); while (*q && npathsel < MAXK) { pathsel[npathsel++] = (int)strtol(q, (char **)&q, 10); if (*q == ',') q++; } }
    if (getenv("E17_SHARD_DEPTH")) sharddepth = atoi(getenv("E17_SHARD_DEPTH"));
    if (getenv("E17_NSHARDS")) { nshards = atol(getenv("E17_NSHARDS")); shard = getenv("E17_SHARD") ? atol(getenv("E17_SHARD")) : 0; }
#ifdef WFIX
    if ((h + 1 + 63) / 64 != WFIX) { fprintf(stderr, "this build needs (p-1)/2+1 in (%d,%d] (WFIX=%d)\n", 64 * (WFIX - 1), 64 * WFIX, WFIX); return 2; }
#else
    W = (h + 1 + 63) / 64;
#endif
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
    WT = malloc(sizeof(*WT) * (MAXK + 2)); GW = malloc(sizeof(*GW) * (MAXK + 2));
    bs U, R; memset(&U, 0, sizeof U); memset(&R, 0, sizeof R);
    for (int a = 1; a <= h; a++) { setb(&U, a); setb(&R, a); }
    for (int w = 0; w < W; w++) U.w[w] &= ~cov[1].w[w];
    clr(&R, 1);
    memset(idx, 0xFF, sizeof idx);
    if (probes > 0) {
        probing = 1; double sum = 0, sum2 = 0;
        for (long r = 0; r < probes; r++) {
            root_init();
            p_est = 1.0; p_mult = 1.0;
            dfs(&U, &R);
            sum += p_est; sum2 += p_est * p_est;
        }
        double mean = sum / probes, var = sum2 / probes - mean * mean;
        fprintf(stderr, "E17 knuth_estimate_nodes %.6e stderr %.3e probes %ld k %d p %d kmax %d D %d wit %d wmins %d\n", mean, var > 0 ? sqrt(var / probes) : 0.0, probes, k, p, kmax, D, wit, wmins);
        return 0;
    }
    root_init();
    dfs(&U, &R);
    if (fflush(stdout) != 0 || ferror(stdout)) { fprintf(stderr, "E17 write error\n"); return 1; }
    fprintf(stderr, "E17 k %d p %d kmax %d D %d wit %d wmins %d shard %ld/%ld depth %d nodes %llu leaves %llu wprune %llu rounds %llu minimal_covers %llu sizes", k, p, kmax, D, wit, wmins, shard, nshards, sharddepth, nodes, leaves, wprune, rounds_done, printed);
    for (int i = 1; i <= kmax; i++) if (bysize[i]) fprintf(stderr, " %d:%llu", i, bysize[i]);
    if (getenv("E17_PROFILE")) { fprintf(stderr, " profile"); for (int i = 1; i <= kmax; i++) fprintf(stderr, " d%d:%llu/%llu", i, nd[i], wp[i]); }
    fprintf(stderr, " done\n");
    return 0;
}
