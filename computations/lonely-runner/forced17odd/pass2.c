/* pass2.c -- full second pass for S(729), p = 3 (E = 3 and E = 4), written
 * from the definitions and sharing no code with digits.c: no look-ahead
 * (Lemma C), no residual-symmetry rule (Lemma R), no digit CSP.
 * See notes/lonely-runner/forced-divisor17-odd.md, section 4.
 *
 * A vector of S(729) is, up to signs, order and one unit factor, of one of
 * three shapes (Lemma N and condition (V)):
 *   case A:  (9, 16 units)                       [3^3, and 3^4 with valuation sum 2]
 *   case B:  (9, 3z, 15 units), z a unit         [3^4, valuation sum 3]
 *   case C:  (27w, 16 units), w a unit           [3^4, no coordinate of valuation 2]
 * In cases A, B the unit factor is spent on the 9.  In case C it is spent
 * differently from digits.c: w is left free, and the 16 units mod 81 are
 * required to be the lexicographically least member of their orbit under all
 * 27 units of (Z/81)/+-1 (valid: scaling v by u scales the units and w, and
 * every w is still tried).
 *
 * Stage 1: all multisets of the unit coordinates mod 27 (and z mod 9) whose
 *   times of denominator 27 are all killed.  Each is a "subtree".
 * Stage 2: all lifts mod 81 (and z mod 27) whose times of denominator 81 are
 *   all killed: the cover-only nodes of level 81.  Plain recursion; pruning
 *   only by "an unkilled time that no later coordinate can kill".
 * Stage 3: for each, an exact search: is there a lift of every coordinate to
 *   a residue mod 729 (9 lifts each; w: 9 classes) such that every time of
 *   denominator 243 and 729 is killed?  Search: take an unkilled time with
 *   the fewest coordinates able to kill it; "coordinate i_1 kills it", or
 *   "i_1 does not and i_2 does", ...  A coordinate kills a time for sure when
 *   all its remaining lifts do.  Every positive answer is re-checked by brute
 *   force over all T mod 729 before it is reported.
 *
 * Test options: PASS2_NOSEARCH=1 (stages 1, 2 only), PASS2_PRINT=1 (print
 * every searched node as "NODE feasible: residues"), PASS2_ONLY243=1 (stage 3
 * asks for the times of denominator 243 only: a positive control, compared
 * in the tests with csp.c of forced17/).
 *
 * Usage: pass2 A|B|C part nparts donefile
 * Subtree i is processed iff i % nparts == part and it is not in donefile;
 * each finished subtree appends "i level81-nodes kept feasible search-nodes"
 * (kept = after the orbit rule of case C; equal to level81-nodes in A, B).
 * Case C appends a sixth column: the sum of the orbit sizes of the kept nodes.
 * Summed over all subtrees it must equal the number of level-81 nodes, since
 * the orbits partition them (an orbit may cross subtrees).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define NT 324                 /* 81 times of denominator 243, 243 of denominator 729 */
#define TW 6
typedef struct { uint64_t w[TW]; } tset;

static int kills(int y, int s, int D) { int r = (int)(((long long)y * s) % D); if (r < 0) r += D; if (2 * r > D) r = D - r; return 18 * r < D; }

static int tden[NT], tnum[NT];
static tset KT[729];           /* per residue mod 729: the times it kills */
static uint32_t K81[81];       /* per residue mod 81: mask of killed times s/81 (27 of them) */
static int t81[27];
static uint16_t K27[27];       /* per residue mod 27: mask of killed times s/27 (9 of them) */
static int t27[9];

static char mode;
static int nu;                 /* number of unit coordinates */
static long long searchnodes;

/* ---------- stage 3 ---------- */
static tset skipT;             /* PASS2_ONLY243=1 (tests): the times of denominator 729 are ignored */
static int only243, printnodes;
static int nv, base[17];       /* variable i has the lifts base[i] + 81 c, c = 0..8 */
static int solve(const uint16_t *dom0, int *wit) {
    uint16_t dom[17];
    memcpy(dom, dom0, sizeof dom);
    for (;;) {
        searchnodes++;
        tset any[17], sure, one, two, three;
        memset(&sure, 0, sizeof sure); memset(&one, 0, sizeof one); memset(&two, 0, sizeof two); memset(&three, 0, sizeof three);
        for (int i = 0; i < nv; i++) {
            tset a, o; memset(&a, 0xff, sizeof a); memset(&o, 0, sizeof o);
            for (int c = 0; c < 9; c++) if ((dom[i] >> c) & 1) {
                const tset *k = &KT[base[i] + 81 * c];
                for (int x = 0; x < TW; x++) { a.w[x] &= k->w[x]; o.w[x] |= k->w[x]; }
            }
            any[i] = o;
            for (int x = 0; x < TW; x++) {
                sure.w[x] |= a.w[x] | skipT.w[x];
                three.w[x] |= two.w[x] & o.w[x]; two.w[x] |= one.w[x] & o.w[x]; one.w[x] |= o.w[x];
            }
        }
        int t1 = -1, t2 = -1, t3 = -1;
        for (int x = 0; x < TW; x++) {
            uint64_t all = x < TW - 1 ? ~0ULL : ((1ULL << (NT - 64 * (TW - 1))) - 1);
            uint64_t open = all & ~sure.w[x];
            if (open & ~one.w[x]) return 0;                    /* a time nobody can kill */
            if (t1 < 0 && (open & ~two.w[x])) t1 = 64 * x + __builtin_ctzll(open & ~two.w[x]);
            if (t2 < 0 && (open & ~three.w[x])) t2 = 64 * x + __builtin_ctzll(open & ~three.w[x]);
            if (t3 < 0 && open) t3 = 64 * x + __builtin_ctzll(open);
        }
        if (t3 < 0) { for (int i = 0; i < nv; i++) wit[i] = base[i] + 81 * __builtin_ctz(dom[i]); return 1; }
        int t = t1 >= 0 ? t1 : (t2 >= 0 ? t2 : t3);
        int branched = 0;
        for (int i = 0; i < nv; i++) {
            if (!((any[i].w[t >> 6] >> (t & 63)) & 1)) continue;
            uint16_t km = 0;
            for (int c = 0; c < 9; c++) if (((dom[i] >> c) & 1) && ((KT[base[i] + 81 * c].w[t >> 6] >> (t & 63)) & 1)) km |= 1 << c;
            if (t1 >= 0) { dom[i] = km; branched = 1; break; }  /* the only coordinate that can */
            uint16_t d2[17]; memcpy(d2, dom, sizeof d2); d2[i] = km;
            if (solve(d2, wit)) return 1;
            dom[i] &= ~km;
            if (!dom[i]) return 0;
        }
        if (!branched) return 0;
    }
}
static int bruteforce(const int *v, int n) {     /* no lonely time on (1/729)Z ? */
    for (int T = only243 ? 3 : 1; T < 729; T += only243 ? 3 : 1) { int k = 0; for (int i = 0; i < n && !k; i++) k = kills(v[i], T, 729); if (!k) return 0; }
    return 1;
}

/* ---------- stages 1, 2 ---------- */
static int u27[16], z9, u81[16], z27;
static long long n81, nkept, nfeas;
static int nosearch;           /* PASS2_NOSEARCH=1: stages 1 and 2 only (counts) */

static int cmpint(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }
static long long norbit;                 /* case C: sum of the orbit sizes of the kept nodes */
static int orbit_least(void) {           /* case C: sorted u81 least among its 27 unit multiples (sorted) */
    int me[16], size = 1;
    memcpy(me, u81, sizeof me); qsort(me, nu, sizeof(int), cmpint);      /* u81 itself is sorted mod 27 only */
    for (int u = 4; u < 81; u += 3) {    /* u = 1 mod 3: all units up to sign */
        int img[16], c = 0;
        for (int i = 0; i < nu; i++) { int x = (me[i] * u) % 81; if (x % 3 == 2) x = 81 - x; img[i] = x; }
        qsort(img, nu, sizeof(int), cmpint);
        for (int i = 0; i < nu && !c; i++) c = img[i] - me[i];
        if (c < 0) return 0;
        if (c > 0) size++;               /* c == 0: u stabilises the multiset */
    }
    /* the orbit has 27 / |stabiliser| elements, and size - 1 units are outside the stabiliser */
    norbit += 27 / (27 - (size - 1));
    return 1;
}
static void level81_node(void) {
    n81++;
    if (mode == 'C' && !orbit_least()) return;
    nkept++;
    if (nosearch) return;
    uint16_t dom[17]; int wit[17];
    nv = 0;
    if (mode == 'C') { base[nv] = 27; dom[nv++] = 0x1ff; }          /* 27 w, w = 1 + 3c */
    else { base[nv] = 9; dom[nv++] = 1; }                            /* the coordinate 9 */
    if (mode == 'B') { base[nv] = 3 * z27; dom[nv++] = 0x1ff; }      /* 3 z, z = z27 + 27 c */
    for (int i = 0; i < nu; i++) { base[nv] = u81[i]; dom[nv++] = 0x1ff; }
    if (nv != 17) { fprintf(stderr, "internal: %d coordinates\n", nv); exit(5); }
    int feas = solve(dom, wit);
    if (printnodes) { printf("NODE %d:", feas); for (int i = 0; i < nv; i++) printf(" %d", base[i]); printf("\n"); }
    if (feas) {
        if (!bruteforce(wit, 17)) { fprintf(stderr, "internal: bad witness\n"); exit(6); }
        nfeas++;
        printf("FEASIBLE:"); for (int i = 0; i < 17; i++) printf(" %d", wit[i]); printf("\n"); fflush(stdout);
    }
}
static uint32_t later81[18];   /* times of 81 that coordinates >= i can still kill */
static void lift81(int i, uint32_t cov) {
    if (i == nu) {
        if (mode == 'B') {
            for (int d = 0; d < 3; d++) { z27 = z9 + 9 * d; if ((cov | K81[(3 * z27) % 81]) == (1u << 27) - 1) level81_node(); }
        } else if (cov == (1u << 27) - 1) level81_node();
        return;
    }
    if (~(cov | later81[i]) & ((1u << 27) - 1)) return;
    for (int d = 0; d < 3; d++) {
        int y = u27[i] + 27 * d;
        if (i > 0 && u27[i] == u27[i - 1] && y < u81[i - 1]) continue;   /* equal mod 27: lifts in order */
        u81[i] = y;
        lift81(i + 1, cov | K81[y]);
    }
}
static long long subtree; static int part, nparts; static char *done; static FILE *donef;
static void level27_node(void) {
    long long id = subtree++;
    if (id % nparts != part || (id < (1 << 22) && done[id])) return;
    long long a = n81, b = nkept, c = nfeas, s = searchnodes, o = norbit;
    later81[nu] = (mode == 'B') ? (1u << 27) - 1 : 0;      /* z is placed last and is not bounded here */
    for (int i = nu - 1; i >= 0; i--) { later81[i] = later81[i + 1]; for (int d = 0; d < 3; d++) later81[i] |= K81[u27[i] + 27 * d]; }
    lift81(0, mode == 'C' ? 0 : K81[9]);
    if (mode == 'C') fprintf(donef, "%lld %lld %lld %lld %lld %lld\n", id, n81 - a, nkept - b, nfeas - c, searchnodes - s, norbit - o);
    else fprintf(donef, "%lld %lld %lld %lld %lld\n", id, n81 - a, nkept - b, nfeas - c, searchnodes - s);
    fflush(donef);
}
static void choose27(int i, int from, uint16_t cov) {       /* units mod 27: 1, 4, .., 25, non-decreasing */
    if (i == nu) {
        if (mode == 'C') { level27_node(); return; }         /* 27 w = 0 mod 27 kills every time of 27 */
        cov |= K27[9];
        if (mode == 'B') { for (z9 = 1; z9 < 9; z9 += 3) if ((cov | K27[3 * z9]) == 0x1ff) level27_node(); }
        else if (cov == 0x1ff) level27_node();
        return;
    }
    for (int y = from; y < 27; y += 3) { u27[i] = y; choose27(i + 1, y, cov | K27[y]); }
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: pass2 A|B|C part nparts donefile\n"); return 1; }
    nosearch = getenv("PASS2_NOSEARCH") != NULL;
    only243 = getenv("PASS2_ONLY243") != NULL; printnodes = getenv("PASS2_PRINT") != NULL;
    mode = argv[1][0]; part = atoi(argv[2]); nparts = atoi(argv[3]);
    nu = mode == 'B' ? 15 : 16;
    int n = 0;
    for (int D = 243; D <= 729; D *= 3) for (int s = 1; 2 * s < D; s++) if (s % 3) { tden[n] = D; tnum[n] = s; n++; }
    if (n != NT) return 2;
    for (int y = 0; y < 729; y++) for (int t = 0; t < NT; t++) if (kills(y, tnum[t], tden[t])) KT[y].w[t >> 6] |= 1ULL << (t & 63);
    if (only243) for (int t = 0; t < NT; t++) if (tden[t] == 729) skipT.w[t >> 6] |= 1ULL << (t & 63);
    n = 0; for (int s = 1; 2 * s < 81; s++) if (s % 3) t81[n++] = s;
    for (int y = 0; y < 81; y++) for (int t = 0; t < 27; t++) if (kills(y, t81[t], 81)) K81[y] |= 1u << t;
    n = 0; for (int s = 1; 2 * s < 27; s++) if (s % 3) t27[n++] = s;
    for (int y = 0; y < 27; y++) for (int t = 0; t < 9; t++) if (kills(y, t27[t], 27)) K27[y] |= 1 << t;
    /* the times of denominator 3 and 9 are killed by the coordinate 9 or 27 w */
    if (!kills(9, 1, 3) || !kills(9, 1, 9) || !kills(27, 1, 3) || !kills(27, 1, 9) || !kills(27, 2, 9) || !kills(9, 4, 9)) return 2;
    done = calloc(1 << 22, 1);
    FILE *f = fopen(argv[4], "r");
    if (f) { char ln[256]; while (fgets(ln, sizeof ln, f)) { long long id; if (strchr(ln, '\n') && sscanf(ln, "%lld", &id) == 1 && id >= 0 && id < (1 << 22)) done[id] = 1; } fclose(f); }
    donef = fopen(argv[4], "a");
    choose27(0, 1, 0);
    printf("pass2 case %c part %d/%d: subtrees %lld, level-81 nodes %lld, kept %lld, feasible %lld, search nodes %lld, orbit sum %lld\n",
           mode, part, nparts, subtree, n81, nkept, nfeas, searchnodes, norbit);
    return 0;
}
