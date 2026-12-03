/* hardpart.c -- which level-one bases have retained lifts at several prime levels?
 * (notes/lonely-runner/asymptotic17.md, section 2.)
 *
 * For a base b of I(k,p,1) and a prime q != p, "b in F_q" means: b has a retained
 * (extended-improper) lift to level q.  A base outside F_q closes at level q
 * (Lemma J of enumfree17.md).  This filter reads bases and tests the primes
 * of QLIST in order with the exact covering search of level5/qlift.c (the
 * file is included, its main() renamed; nothing in it is changed).
 *
 * Usage: hardpart k p QLIST [NALL] < bases > hard_bases
 *   QLIST  comma-separated primes, e.g. 2,3,5
 *   NALL   the first NALL primes are tested on EVERY base (default 2), so the
 *          sizes of the single F_q are known; the later ones only on the
 *          bases that passed all earlier ones.
 * stdout: the bases that are in F_q for every q of QLIST (sorted, folded).
 * stderr: one line  HARDPART k K p P bases N mask0:n0 mask1:n1 ... hard H
 *         where mask bit j says "in F_{q_j}" for j < NALL.
 * Env HP_DUMP=path: also write the first 300 bases read (all of level one when
 *         it is small) to path.
 * -DHP_NEG1: (negative control) report every base as lying in F_q.
 */
#define main qlift_main_unused
#include "../level5/qlift.c"
#undef main

static void setup(int qq) {
    q = qq;
    int c = (2 * q + k) / (k + 1);
    FMIN = (q + c - 1) / c; if (FMIN < 2) FMIN = 2;
    nel = 0;
    for (int s = 1; s < q; s++) for (int a = 0; a < p; a++) {
        int a2 = (p - a) % p, s2 = (q - s) % q;
        if (s2 < s || (s2 == s && a2 < a)) continue;
        if (nel >= MAXEL) { fprintf(stderr, "too large\n"); exit(2); }
        elA[nel] = a; elS[nel] = s; nel++;
    }
    nW = (nel + 63) / 64;
    memset(FULL, 0, sizeof FULL);
    for (int x = 0; x < nel; x++) FULL[x / 64] |= 1ULL << (x % 64);
}

/* 1 iff the current base[] has a retained q-lift */
static int inF(int qq) {
#ifdef HP_NEG1
    (void)qq; return 1;
#else
    setup(qq);
    long qp = (long)q * p;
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
    return found;
#endif
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: hardpart k p QLIST [NALL] < bases\n"); return 2; }
    k = atoi(argv[1]); p = atoi(argv[2]); h = (p - 1) / 2;
    int qs[8], nq = 0;
    for (char *s = argv[3]; *s && nq < 8;) { qs[nq++] = (int)strtol(s, &s, 10); if (*s == ',') s++; }
    int nall = argc > 4 ? atoi(argv[4]) : 2;
    if (nall > nq) nall = nq;
    if (k > MAXK) { fprintf(stderr, "bad parameters\n"); return 2; }
    for (int j = 0; j < nq; j++) {
        if (qs[j] < 2 || qs[j] > MAXQ || qs[j] == p) { fprintf(stderr, "bad q\n"); return 2; }
        for (int d = 2; d < qs[j]; d++) if (qs[j] % d == 0) { fprintf(stderr, "q must be prime\n"); return 2; }
    }
    allmode = 0;
    unsigned long long nb = 0, hard = 0, cnt[256];
    memset(cnt, 0, sizeof cnt);
    char line[4096];
    FILE *dump = getenv("HP_DUMP") ? fopen(getenv("HP_DUMP"), "w") : NULL;
    while (fgets(line, sizeof line, stdin)) {
        int n = 0; char *s = line, *t;
        for (;;) { long x = strtol(s, &t, 10); if (t == s) break; if (n < MAXK) { long r = ((x % p) + p) % p; base[n++] = (int)(r <= h ? r : p - r); } s = t; }
        if (n == 0) continue;
        if (n != k) { fprintf(stderr, "bad line\n"); return 2; }
        qsort(base, k, sizeof(int), cmpi);
        for (int a = 1; a <= h; a++) {
            int ok = 0;
            for (int i = 0; i < k && !ok; i++) { long y = (long)a * base[i] % p; long d = y < p - y ? y : p - y; if ((long)(k + 1) * d < p) ok = 1; }
            if (!ok) { fprintf(stderr, "base does not cover\n"); return 3; }
        }
        nb++;
        if (dump && nb <= 300) { for (int i = 0; i < k; i++) fprintf(dump, i ? " %d" : "%d", base[i]); fputc('\n', dump); }
        unsigned mask = 0; int all = 1;
        for (int j = 0; j < nall; j++) { if (inF(qs[j])) mask |= 1u << j; else all = 0; }
        cnt[mask]++;
        for (int j = nall; j < nq && all; j++) if (!inF(qs[j])) all = 0;
        if (all) {
            hard++;
            for (int i = 0; i < k; i++) printf(i ? " %d" : "%d", base[i]);
            putchar('\n');
        }
    }
    if (dump) fclose(dump);
    fprintf(stderr, "HARDPART k %d p %d bases %llu", k, p, nb);
    for (unsigned m = 0; m < (1u << nall); m++) fprintf(stderr, " mask%u:%llu", m, cnt[m]);
    fprintf(stderr, " hard %llu\n", hard);
    return 0;
}
