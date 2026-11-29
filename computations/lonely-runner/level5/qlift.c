/* qlift.c -- does a level-one base have a retained (extended-improper) lift to
 * a PRIME level q?  (notes/lonely-runner/level5.md, section 2.)
 *
 * By Lemma M of enumfree17.md a residue vector e in Z_q^k is retained iff
 *   (i)  every grid time (a, s), s != 0, is blocked by some coordinate i:
 *        || a b_i / p + s e_i / q || < 1/(k+1), and
 *   (ii) e is not settled.  For a prime q, with F = {i : e_i != 0} and
 *        c = ceil(2q/(k+1)): the gcd clause settles e iff |F| <= 1, and
 *        Lemma S (only d = q) settles e iff |F| >= 2 and |F| c < q.
 *        So e is unsettled iff |F| >= max(2, ceil(q/c)) =: FMIN.
 *
 * The search is a covering DFS: pick an unblocked element (one that a single
 * unassigned coordinate can still block, if there is one; otherwise one with
 * the fewest options: coordinate i not yet assigned, residue r still allowed,
 * (i, r) blocks the element), branch on its options in order, forbidding the
 * earlier ones in later branches.  The choice of element affects only speed.  A solution follows its own first option at every
 * node, so the search is exact.  At a leaf every element is blocked; the
 * unassigned coordinates are free, and (ii) asks for at least FMIN nonzero
 * residues among assigned + (unassigned with a nonzero residue still allowed).
 *
 * Usage: qlift k p q [all] < bases
 *   default: one line per base: "0" or "1 e_1 ... e_k" (a retained lift; the
 *            residues follow the SORTED base), then "# nodes N".
 *   all:     before that line, every leaf: "L i:r ..." (assigned residues) or
 *            "i:mD" (unassigned, D = bitmask of the residues still allowed).
 * Compile-time controls for the tests:
 *   -DNOSIDE   skip (ii)           -DNOFORBID  do not forbid earlier options
 *   -DDROPLAST never branch on the residue q-1
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define MAXK 24
#define MAXQ 16
#define MAXEL 8192
#define MAXW (MAXEL / 64)
static int k, p, h, q, nel, nW, FMIN, allmode;
static int elA[MAXEL], elS[MAXEL];
static int base[MAXK], e[MAXK];
static unsigned dom[MAXK];
static uint64_t M[MAXK][MAXQ][MAXW], FULL[MAXW];
static uint16_t blk[MAXK][MAXEL];          /* residues r such that (i, r) blocks el */
static long nodes;
static int found, witness[MAXK];

static int leaf_ok(void) {
#ifdef NOSIDE
    return 1;
#else
    int nz = 0;
    for (int i = 0; i < k; i++) {
        if (e[i] > 0) nz++;
        else if (e[i] < 0 && (dom[i] & ~1u)) nz++;
    }
    return nz >= FMIN;
#endif
}

/* returns 1 to stop (found, not all-mode) */
static int rec(const uint64_t *cur) {
    nodes++;
    int best = -1, bestc = 1 << 30;
    /* bit-sliced option counts: z = elements with no option, o = with exactly one */
    {
        uint64_t one[MAXW], two[MAXW];
        for (int w = 0; w < nW; w++) one[w] = two[w] = 0;
        for (int i = 0; i < k; i++) if (e[i] < 0) {
            unsigned d = dom[i];
            for (int w = 0; w < nW; w++) {
                uint64_t o = 0;
                for (unsigned dd = d; dd; dd &= dd - 1) o |= M[i][__builtin_ctz(dd)][w];
                two[w] |= one[w] & o; one[w] |= o;
            }
        }
        int forced = -1, any = 0;
        for (int w = 0; w < nW; w++) {
            uint64_t u = FULL[w] & ~cur[w];
            if (u & ~one[w]) return 0;                       /* an unblocked element with no option */
            if (u) any = 1;
            if (forced < 0 && (u & ~two[w])) forced = w * 64 + __builtin_ctzll(u & ~two[w]);
        }
        if (forced >= 0) { best = forced; bestc = 1; }
        else if (any) {
            /* every unblocked element is covered by at least two coordinates' options: full count */
            for (int w = 0; w < nW; w++) {
                uint64_t u = FULL[w] & ~cur[w];
                while (u) {
                    int x = w * 64 + __builtin_ctzll(u); u &= u - 1;
                    int c = 0;
                    for (int i = 0; i < k; i++) if (e[i] < 0) c += __builtin_popcount(blk[i][x] & dom[i]);
                    if (c < bestc) { bestc = c; best = x; }
                }
            }
        }
    }
    if (best < 0) {
        if (!leaf_ok()) return 0;
        if (!found) {
            found = 1;
            /* unassigned coordinates take a nonzero allowed residue if any (this maximises |F|) */
            for (int i = 0; i < k; i++) {
                if (e[i] >= 0) witness[i] = e[i];
                else { unsigned d = dom[i] & ~1u; witness[i] = d ? __builtin_ctz(d) : 0; }
            }
        }
        if (allmode) {
            printf("L");
            for (int i = 0; i < k; i++) { if (e[i] >= 0) printf(" %d:%d", i, e[i]); else printf(" %d:m%u", i, dom[i]); }
            printf("\n");
            return 0;
        }
        return 1;
    }
    unsigned saved[MAXK];
    memcpy(saved, dom, sizeof(unsigned) * k);
    uint64_t nx[MAXW];
    int stop = 0;
    for (int i = 0; i < k && !stop; i++) if (e[i] < 0) {
        unsigned opts = blk[i][best] & dom[i];
        while (opts && !stop) {
            int r = __builtin_ctz(opts); opts &= opts - 1;
#ifdef DROPLAST
            if (r == q - 1) continue;
#endif
            e[i] = r;
            for (int w = 0; w < nW; w++) nx[w] = cur[w] | M[i][r][w];
            stop = rec(nx);
            e[i] = -1;
#ifndef NOFORBID
            dom[i] &= ~(1u << r);
#endif
        }
    }
    memcpy(dom, saved, sizeof(unsigned) * k);
    return stop;
}
static int cmpi(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: qlift k p q [all] < bases\n"); return 2; }
    k = atoi(argv[1]); p = atoi(argv[2]); q = atoi(argv[3]); h = (p - 1) / 2;
    allmode = argc > 4 && !strcmp(argv[4], "all");
    for (int d = 2; d < q; d++) if (q % d == 0) { fprintf(stderr, "q must be prime\n"); return 2; }
    if (q > MAXQ || k > MAXK || q == p || q < 2) { fprintf(stderr, "bad parameters\n"); return 2; }
    int c = (2 * q + k) / (k + 1);
    FMIN = (q + c - 1) / c; if (FMIN < 2) FMIN = 2;
    nel = 0;
    for (int s = 1; s < q; s++) for (int a = 0; a < p; a++) {
        int a2 = (p - a) % p, s2 = (q - s) % q;
        if (s2 < s || (s2 == s && a2 < a)) continue;
        if (nel >= MAXEL) { fprintf(stderr, "too large\n"); return 2; }
        elA[nel] = a; elS[nel] = s; nel++;
    }
    nW = (nel + 63) / 64;
    memset(FULL, 0, sizeof FULL);
    for (int x = 0; x < nel; x++) FULL[x / 64] |= 1ULL << (x % 64);
    long qp = (long)q * p;
    char line[4096];
    long total = 0;
    while (fgets(line, sizeof line, stdin)) {
        int n = 0; char *s = line, *t;
        for (;;) { long x = strtol(s, &t, 10); if (t == s) break; if (n < MAXK) { long r = ((x % p) + p) % p; base[n++] = (int)(r <= h ? r : p - r); } s = t; }
        if (n == 0) continue;
        if (n != k) { fprintf(stderr, "bad line\n"); return 2; }
        qsort(base, k, sizeof(int), cmpi);
        /* the base must cover level one */
        for (int a = 1; a <= h; a++) {
            int ok = 0;
            for (int i = 0; i < k && !ok; i++) { long y = (long)a * base[i] % p; long d = y < p - y ? y : p - y; if ((long)(k + 1) * d < p) ok = 1; }
            if (!ok) { fprintf(stderr, "base does not cover\n"); return 3; }
        }
        for (int i = 0; i < k; i++) {
            for (int x = 0; x < nel; x++) blk[i][x] = 0;
            for (int r = 0; r < q; r++) {
                memset(M[i][r], 0, sizeof(uint64_t) * nW);
                for (int x = 0; x < nel; x++) {
                    long y = ((long)q * elA[x] % qp * base[i] + (long)p * elS[x] * r) % qp;
                    long d = y < qp - y ? y : qp - y;
                    if ((long)(k + 1) * d < qp) { M[i][r][x / 64] |= 1ULL << (x % 64); blk[i][x] |= (uint16_t)(1u << r); }
                }
            }
            e[i] = -1; dom[i] = (1u << q) - 1;
        }
        found = 0; nodes = 0;
        uint64_t z[MAXW]; memset(z, 0, sizeof z);
        rec(z);
        total += nodes;
        if (found) { printf("1"); for (int i = 0; i < k; i++) printf(" %d", witness[i]); printf("\n"); }
        else printf("0\n");
    }
    printf("# nodes %ld\n", total);
    return 0;
}
