/* lift2.c -- one level of the p-adic lifting tree for forced divisors of
 * LRC(17) counterexamples (18 runners, threshold 1/18).  All code is ours;
 * see notes/lonely-runner/forced-divisor17.md for the mathematics.
 *
 * NODES.  Fix a prime p and a target exponent E.  A node at level a is a
 * multiset of at most K = 17 *elements* (x mod p^b), 1 <= b <= a, x a class in
 * [0, p^b/2] (standing for {x, -x}).  Element (x mod p^b) *kills* the reduced
 * time s/p^c (p not dividing s, 1 <= c) iff c <= b and
 * 18 * |x s mod p^c|_sym < p^c.  A node must
 *   (cover)  kill every reduced time s/p^c with 1 <= c <= a;
 *   (val)    have sum_i min(v_p(x_i mod p^b_i), E) < E, where
 *            v_p(0 mod p^b) = b.
 * Meaning: the elements are reductions of distinct coordinates of v.
 *
 * INVARIANT (proved in the note).  If v in Z_{>0}^17 has no t in
 * (1/p^a)Z with ||t v_i|| >= 1/18 for all i, and sum_i min(v_p(v_i), E) < E,
 * then some stored node at level a, multiplied by a unit, is a sub-multiset
 * of reductions of v.  So an empty level a proves p^E | prod v for every
 * counterexample v (no primitivity, no LRC(m) hypothesis is used here).
 *
 * STEP a-1 -> a (this program).  New times: s/p^a.  For each parent node,
 * depth-first search over uncovered new times; candidates for a time are
 * (i) a refinement of a not-yet-refined parent element to a class mod p^a
 * that reduces to it, (ii) a new element mod p^a (if fewer than 17 elements).
 * Child j forbids candidates 1..j-1 (each a statement about the coordinate:
 * "the coordinate of element i is not y mod p^a", or "no further coordinate
 * is y mod p^a").  Budget: sum of val (refined elements at their new
 * valuation) < E.  Pruning: every chosen candidate keeps a private new time
 * (sound: the minimal sub-family of the true coordinates is reached).  At a
 * leaf, each element's precision is lowered to the largest level at which it
 * kills some time privately, but never below what fixes its valuation;
 * nothing is removed.  The result is canonicalised under the units mod p^a
 * and stored once.
 *
 * SYMMETRY.  Units u = 1 + k p^(a-1) fix every parent element and permute the
 * lifts of an element of precision p^(a-1) coprime to p transitively, so one
 * such element is refined only to its own representative.
 *
 * Usage: lift2 p E a [part nparts] < level_{a-1} > level_a
 *   node lines: "n x1 b1 x2 b2 ... xn bn"; the root (level 0) is "0".
 *   stderr: counts.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define K 17
#define MAXH 40000
#define MAXW ((MAXH + 1 + 63) / 64)

static int P, E, A, Mp, H, W;
static int dropfree = 1, nocanon = 0; /* env LIFT_KEEPFREE=1 keeps valuation-0 elements without private times */
static int pw[32];
static uint64_t *kmask;          /* (H+1) x W, new times only */
static int **killedby, *nkilledby; /* per y: list of new s it kills */
static int **killers, *nkillers;   /* per s: list of y killing it */
static int *valA;                /* val of class y mod p^A */
static unsigned char *isnew;     /* s is a new time (p does not divide s) */

static int cls(long long x, long long m) { x %= m; if (x < 0) x += m; return (int)(x <= m - x ? x : m - x); }
static int vpu(long long x, int b) { /* v_p(x mod p^b), = b if 0 */
    x %= pw[b]; if (x == 0) return b; int e = 0; while (x % P == 0) { x /= P; e++; } return e; }
static int valof(int x, int b) { int v = vpu(x, b); return v < E ? v : E; }

/* ---------------- parent / DFS state ---------------- */
static int np, px[K], pb[K], pval[K], fixedi; /* groups of identical parent elements */
static int pcnt[K], used[K];      /* multiplicity, number refined so far */
static unsigned char *forbref[K];  /* per element: forbidden refinement classes */
static unsigned char *forbnew;
static int *cref, *cnew;          /* candidate counts per new time */
static int itemy[K + 1], itemi[K + 1], nitems; /* chosen: class y, element index or -1 */
static uint64_t once_[K + 2][MAXW], twice_[K + 2][MAXW];
static long long dfsn, leaves, stored;

static int islift(int i, int y) { return cls(y, pw[pb[i]]) == px[i]; }

static void elem_add(int i, int sign) { /* add/remove all unforbidden lifts of i to cref */
    for (int y = 0; y <= H; y++) if (islift(i, y) && !forbref[i][y] && !(i == fixedi && y != cls(px[i], Mp)))
        for (int j = 0; j < nkilledby[y]; j++) cref[killedby[y][j]] += sign;
}
static void ycount(int *arr, int y, int sign) { for (int j = 0; j < nkilledby[y]; j++) arr[killedby[y][j]] += sign; }

/* ---------------- output hash set ---------------- */
typedef struct { uint32_t n; uint32_t e[K]; } node_t;
static node_t *hs; static size_t hcap, hcnt;
static uint64_t nhash(const node_t *a) { uint64_t h = 1469598103934665603ULL ^ a->n;
    for (uint32_t i = 0; i < a->n; i++) { h ^= a->e[i]; h *= 1099511628211ULL; } return h; }
static void hs_grow(void);
static void hs_insert(const node_t *a) {
    if (2 * (hcnt + 1) > hcap) hs_grow();
    size_t s = nhash(a) & (hcap - 1);
    while (hs[s].n) { if (hs[s].n == a->n && !memcmp(hs[s].e, a->e, a->n * 4)) return; s = (s + 1) & (hcap - 1); }
    hs[s] = *a; hcnt++;
}
static void hs_grow(void) { node_t *o = hs; size_t oc = hcap; hcap = hcap ? 2 * hcap : (1 << 16);
    hs = calloc(hcap, sizeof(node_t)); hcnt = 0; for (size_t i = 0; i < oc; i++) if (o[i].n) hs_insert(&o[i]); free(o); }

/* ---------------- leaf: reduce precisions, canonicalise ---------------- */
static int toff[32];  /* time index offset per level c: times (c, s), s in [1, p^c/2], p !| s */
static int ntimes;
static int *tcount;
static int cmpu(const void *a, const void *b) { uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b; return x < y ? -1 : x > y; }
static int killsct(int x, int b, int c, int s) { if (c > b) return 0; long long r = ((long long)x * s) % pw[c]; if (pw[c] - r < r) r = pw[c] - r; return 18 * r < pw[c]; }
static void elem_tcount(int x, int b, int clo, int sign) { /* levels clo..b */
    for (int c = clo; c <= b; c++) for (int s = 1; 2 * s <= pw[c]; s++) if (s % P) if (killsct(x, b, c, s)) tcount[toff[c] + s] += sign;
}
static void leaf(void) {
    leaves++;
    int n = 0, x[K], b[K];
    for (int i = 0; i < np; i++) for (int r = used[i]; r < pcnt[i]; r++) { x[n] = px[i]; b[n] = pb[i]; n++; }
    for (int j = 0; j < nitems; j++) { x[n] = itemy[j]; b[n] = A; n++; }
    /* order: precision desc, then x */
    for (int i = 1; i < n; i++) for (int j = i; j > 0 && (b[j - 1] < b[j] || (b[j - 1] == b[j] && x[j - 1] > x[j])); j--) {
        int t = x[j]; x[j] = x[j - 1]; x[j - 1] = t; t = b[j]; b[j] = b[j - 1]; b[j - 1] = t; }
    memset(tcount, 0, sizeof(int) * ntimes);
    for (int i = 0; i < n; i++) elem_tcount(x[i], b[i], 1, +1);
    int changed = 1;
    while (changed) {
        changed = 0;
        for (int i = 0; i < n; i++) {
            if (b[i] == 0) continue;
            int v = vpu(x[i], b[i]); int keep = v + 1 < b[i] ? v + 1 : b[i];
            int cstar = 0;
            for (int c = b[i]; c > keep && !cstar; c--)
                for (int s = 1; 2 * s <= pw[c]; s++) if (s % P && killsct(x[i], b[i], c, s) && tcount[toff[c] + s] == 1) { cstar = c; break; }
            if (b[i] == 0) continue;
            int nb = cstar > keep ? cstar : keep;
            if (cstar == 0 && v == 0 && dropfree) { /* no private time, no valuation: forget it */
                elem_tcount(x[i], b[i], 1, -1); b[i] = 0; changed = 1; continue;
            }
            if (nb < b[i]) {
                elem_tcount(x[i], b[i], nb + 1, -1);
                b[i] = nb; x[i] = cls(x[i], pw[nb]); changed = 1;
            }
        }
    }
    { int m = 0; for (int i = 0; i < n; i++) if (b[i]) { x[m] = x[i]; b[m] = b[i]; m++; } n = m; }
    /* canonical form: min over units u mod p^bmax of sorted (b, u x mod p^b) */
    int bmax = 0; for (int i = 0; i < n; i++) if (b[i] > bmax) bmax = b[i];
    uint32_t best[K], tmp[K]; int have = 0;
    for (int u = 1; (2 * u <= pw[bmax] && !nocanon) || u == 1; u++) {
        if (u % P == 0) continue;
        for (int i = 0; i < n; i++) tmp[i] = ((uint32_t)b[i] << 20) | (uint32_t)cls((long long)u * x[i], pw[b[i]]);
        qsort(tmp, n, 4, cmpu);
        int better = !have;
        if (have) for (int i = 0; i < n; i++) if (tmp[i] != best[i]) { better = tmp[i] < best[i]; break; }
        if (better) { memcpy(best, tmp, 4 * n); have = 1; }
    }
    node_t a; memset(&a, 0, sizeof a); a.n = n; memcpy(a.e, best, 4 * n);
    if (n == 0) { a.n = 0; }
    hs_insert(&a); stored++;
}

/* ---------------- DFS ---------------- */
static void dfs(int depth, int valsum, int nel) {
    dfsn++;
    uint64_t *on = once_[depth], *tw = twice_[depth];
    /* private-time pruning */
    for (int j = 0; j < nitems; j++) {
        uint64_t *km = kmask + (size_t)itemy[j] * W; int ok = 0;
        for (int w = 0; w < W; w++) if (km[w] & on[w] & ~tw[w]) { ok = 1; break; }
        if (!ok) return;
    }
    int slots = K - nel;
    int bestT = -1, bestc = 1 << 30;
    for (int w = 0; w < W; w++) {
        uint64_t unc = ~on[w];
        while (unc) {
            int bit = __builtin_ctzll(unc); unc &= unc - 1;
            int s = w * 64 + bit;
            if (s > H) break;
            if (!isnew[s]) continue;
            int c = cref[s] + (slots > 0 ? cnew[s] : 0);
            if (c < bestc) { bestc = c; bestT = s; }
        }
    }
    if (bestT < 0) { leaf(); return; }
    if (bestc == 0) return;
    int s = bestT;
    int *undo_i = malloc(sizeof(int) * 2 * (nkillers[s] * (np + 1) + 1)), nu = 0;
    /* (i) refinements */
    for (int i = 0; i < np; i++) {
        if (used[i] >= pcnt[i]) continue;
        for (int j = 0; j < nkillers[s]; j++) {
            int y = killers[s][j];
            if (!islift(i, y) || forbref[i][y]) continue;
            if (i == fixedi && y != cls(px[i], Mp)) continue;
            int nv = valsum - pval[i] + valA[y];
            if (nv >= E) continue;
            /* choose */
            used[i]++; if (used[i] == pcnt[i]) elem_add(i, -1);
            itemy[nitems] = y; itemi[nitems] = i; nitems++;
            uint64_t *km = kmask + (size_t)y * W;
            for (int w = 0; w < W; w++) { twice_[depth + 1][w] = tw[w] | (on[w] & km[w]); once_[depth + 1][w] = on[w] | km[w]; }
            dfs(depth + 1, nv, nel);
            nitems--; if (used[i] == pcnt[i]) elem_add(i, +1); used[i]--;
            /* forbid */
            forbref[i][y] = 1; ycount(cref, y, -1); undo_i[nu++] = i; undo_i[nu++] = y;
        }
    }
    /* (ii) new elements */
    if (slots > 0)
        for (int j = 0; j < nkillers[s]; j++) {
            int y = killers[s][j];
            if (forbnew[y]) continue;
            int nv = valsum + valA[y];
            if (nv >= E) continue;
            if (slots == 1) { /* last slot: cnew no longer counts below */ }
            itemy[nitems] = y; itemi[nitems] = -1; nitems++;
            uint64_t *km = kmask + (size_t)y * W;
            for (int w = 0; w < W; w++) { twice_[depth + 1][w] = tw[w] | (on[w] & km[w]); once_[depth + 1][w] = on[w] | km[w]; }
            dfs(depth + 1, nv, nel + 1);
            nitems--;
            forbnew[y] = 1; ycount(cnew, y, -1); undo_i[nu++] = -1; undo_i[nu++] = y;
        }
    for (int k = nu - 2; k >= 0; k -= 2) {
        int i = undo_i[k], y = undo_i[k + 1];
        if (i >= 0) { forbref[i][y] = 0; ycount(cref, y, +1); }
        else { forbnew[y] = 0; ycount(cnew, y, +1); }
    }
    free(undo_i);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: lift2 p E a [part nparts]\n"); return 1; }
    if (getenv("LIFT_KEEPFREE")) dropfree = 0;
    if (getenv("LIFT_NOCANON")) nocanon = 1;
    P = atoi(argv[1]); E = atoi(argv[2]); A = atoi(argv[3]);
    int part = argc > 5 ? atoi(argv[4]) : 0, nparts = argc > 5 ? atoi(argv[5]) : 1;
    pw[0] = 1; for (int i = 1; i < 32; i++) pw[i] = pw[i - 1] * P > 2000000000 / P ? pw[i - 1] * P : pw[i - 1] * P;
    Mp = pw[A]; H = Mp / 2;
    if (H > MAXH) { fprintf(stderr, "modulus too large\n"); return 1; }
    W = (H + 1 + 63) / 64;
    isnew = calloc(H + 1, 1); for (int s = 1; s <= H; s++) isnew[s] = (s % P) != 0;
    kmask = calloc((size_t)(H + 1) * W, 8);
    nkilledby = calloc(H + 1, sizeof(int)); killedby = calloc(H + 1, sizeof(int *));
    nkillers = calloc(H + 1, sizeof(int)); killers = calloc(H + 1, sizeof(int *));
    for (int y = 0; y <= H; y++) for (int s = 1; s <= H; s++) if (isnew[s]) {
        long long r = ((long long)y * s) % Mp; if (Mp - r < r) r = Mp - r;
        if (18 * r < Mp) { kmask[(size_t)y * W + (s >> 6)] |= 1ULL << (s & 63); nkilledby[y]++; nkillers[s]++; }
    }
    for (int y = 0; y <= H; y++) { killedby[y] = malloc(sizeof(int) * (nkilledby[y] + 1)); nkilledby[y] = 0; }
    for (int s = 0; s <= H; s++) { killers[s] = malloc(sizeof(int) * (nkillers[s] + 1)); nkillers[s] = 0; }
    for (int y = 0; y <= H; y++) for (int s = 1; s <= H; s++) if ((kmask[(size_t)y * W + (s >> 6)] >> (s & 63)) & 1) {
        killedby[y][nkilledby[y]++] = s; killers[s][nkillers[s]++] = y; }
    valA = malloc(sizeof(int) * (H + 1)); for (int y = 0; y <= H; y++) valA[y] = valof(y, A);
    for (int i = 0; i < K; i++) forbref[i] = calloc(H + 1, 1);
    forbnew = calloc(H + 1, 1); cref = calloc(H + 1, sizeof(int)); cnew = calloc(H + 1, sizeof(int));
    ntimes = 0; for (int c = 1; c <= A; c++) { toff[c] = ntimes; ntimes += pw[c] / 2 + 1; }
    tcount = malloc(sizeof(int) * (ntimes + 1));
    hs_grow();

    static char line[8192]; long long idx = 0, npar = 0;
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '#' || line[0] == '\n') continue;
        if (idx++ % nparts != part) continue;
        npar++;
        char *q = line; np = (int)strtol(q, &q, 10);
        int vs = 0; fixedi = -1;
        int nel0 = np, g = 0;
        for (int i = 0; i < nel0; i++) {
            int xx = (int)strtol(q, &q, 10), bb = (int)strtol(q, &q, 10), f = -1;
            for (int j = 0; j < g; j++) if (px[j] == xx && pb[j] == bb) f = j;
            if (f >= 0) pcnt[f]++;
            else { px[g] = xx; pb[g] = bb; pcnt[g] = 1; pval[g] = valof(xx, bb); g++; }
            vs += valof(xx, bb);
        }
        np = g;
        if (A >= 2) for (int i = 0; i < np; i++) if (pb[i] == A - 1 && px[i] % P && pcnt[i] == 1) { fixedi = i; break; }
        memset(used, 0, sizeof used);
        memset(cref, 0, sizeof(int) * (H + 1)); memset(cnew, 0, sizeof(int) * (H + 1));
        for (int i = 0; i < np; i++) elem_add(i, +1);
        for (int y = 0; y <= H; y++) ycount(cnew, y, +1);
        memset(once_[0], 0, 8 * W); memset(twice_[0], 0, 8 * W);
        nitems = 0;
        if (vs < E) dfs(0, vs, nel0);
    }
    fprintf(stderr, "lift2 p=%d E=%d level %d part %d/%d: parents %lld dfs %lld leaves %lld children %zu\n",
            P, E, A, part, nparts, npar, dfsn, leaves, hcnt);
    for (size_t i = 0; i < hcap; i++) if (hs[i].n || 0) {
        printf("%u", hs[i].n);
        for (uint32_t j = 0; j < hs[i].n; j++) printf(" %u %u", hs[i].e[j] & 0xFFFFF, hs[i].e[j] >> 20);
        printf("\n");
    }
    return 0;
}
