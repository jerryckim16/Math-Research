/* windowc.c: near-Hadamard window enumeration of greedy relation bases (exact).
 *
 * Statement (notes/lonely-runner/bound-rank5-deep.md, section 2).  Let O be
 * the odd relation space of a counterexample, of rank r and support a, and
 * h_1..h_r a greedy basis (odd ternary lines chosen by increasing support,
 * each independent of the previous ones) with supports s_1 <= .. <= s_r.
 * On the a support columns let H be the r x a matrix of the h_i.  Then
 *   (i)   every column of H is nonzero;
 *   (ii)  g = det(H H^T) / iota^2 <= det(H H^T)            (saturation);
 *   (iii) for every k, every ternary vector of V_k = span(h_1..h_k) is a
 *         line of the final section with the same support, so
 *           - no ternary vector of V_k has support <= 2 (distinct speeds),
 *           - an odd ternary vector of V_k whose top coefficient (largest i
 *             with mu_i != 0 in x = sum mu_i h_i) is j has support >= s_j
 *             (greedy minimality at step j);
 *   (iv)  at k = r, signed Riesz is not excluded (S_O(delta) >= delta at an
 *         endpoint of the delta enclosure).
 * This program lists every H with row supports s, det(H H^T) > GSTAR and
 * (i), (iii), (iv), up to column permutations and column signs.  So
 * "no output with det > GSTAR whose section passes the full tests of
 * window.leaf_test" proves g <= GSTAR for this profile and support.
 *
 * Generation: column-class refinement row by row (classes = columns with
 * equal prefix; a class whose prefix is zero has a free column sign, so its
 * nonzero entries are +1).  Optional row-sign quotient (ROWSIGN=1 default):
 * negating row k and re-signing the columns of zero prefix maps the subtree
 * bijectively onto the one with (minus, plus) swapped in every class of
 * nonzero prefix; we keep split sequences with plus > minus at the first
 * such class where they differ.  All tests are invariant under these maps.
 *
 * Pruning: Fischer det(M) <= det(M_k) prod_{i>k} s_i (cut if <= GSTAR) and
 * the section tests (iii) after every row.
 *
 * Usage: windowc n PLO PHI QD a GSTAR s_1 .. s_r   (env SHARD=i/m, SHARD_DEPTH=d)
 * Output: "L det c1:k1 c2:k2 ..." per surviving leaf (ci = column over
 * {-,0,+}), then SUMMARY with counters.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef __int128 i128;
typedef long long ll;
#define MAXR 7
#define MAXC 40

static int R, A, NN, S[MAXR], ROWSIGN = 1, NOSECT = 0, CHECKDET = 0;
static ll GSTAR, PLO, PHI, QD;
static ll tailp[MAXR + 1];
static ll SH = 0, NSH = 1, SHD = 2, shard_ctr = 0;
static ll nodes, cut_det, cut_short, cut_greedy, cut_riesz, leaves;

typedef struct { signed char pre[MAXR]; int cnt; } Cls;
static int LAST_ODD = 0;        /* odd lines found by the last section_test */

static i128 det_n(i128 a[MAXR][MAXR], int n) {
    i128 prev = 1; int sign = 1;
    for (int k = 0; k < n - 1; k++) {
        if (a[k][k] == 0) {
            int p = -1;
            for (int i = k + 1; i < n; i++) if (a[i][k] != 0) { p = i; break; }
            if (p < 0) return 0;
            for (int j = 0; j < n; j++) { i128 t = a[k][j]; a[k][j] = a[p][j]; a[p][j] = t; }
            sign = -sign;
        }
        for (int i = k + 1; i < n; i++)
            for (int j = k + 1; j < n; j++)
                a[i][j] = (a[i][j] * a[k][k] - a[i][k] * a[k][j]) / prev;
        prev = a[k][k];
    }
    return n ? sign * a[n - 1][n - 1] : 1;
}

static i128 gram_det(Cls *c, int nc, int k) {
    i128 M[MAXR][MAXR];
    for (int i = 0; i < k; i++)
        for (int j = 0; j < k; j++) {
            ll s = 0;
            for (int t = 0; t < nc; t++) s += (ll)c[t].cnt * c[t].pre[i] * c[t].pre[j];
            M[i][j] = s;
        }
    return det_n(M, k);
}

/* Section tests on V_k (k rows).  Returns 0 ok, 1 short, 2 greedy; at k == R
 * also fills the Riesz numerators. */
static int section_test(Cls *c, int nc, int k, i128 *RA, i128 *RB) {
    /* choose k classes with independent prefixes (greedy row reduction) */
    int bas[MAXR], nb = 0;
    i128 red[MAXR][MAXR];        /* echelon rows for independence test */
    int piv[MAXR];
    for (int t = 0; t < nc && nb < k; t++) {
        i128 v[MAXR];
        for (int i = 0; i < k; i++) v[i] = c[t].pre[i];
        for (int b = 0; b < nb; b++) {
            int p = piv[b];
            if (v[p] != 0) {
                i128 f = v[p], g = red[b][p];
                for (int i = 0; i < k; i++) v[i] = v[i] * g - red[b][i] * f;
                i128 gg = 0;
                for (int i = 0; i < k; i++) { i128 y = v[i] < 0 ? -v[i] : v[i], z = gg; while (y) { i128 t = z % y; z = y; y = t; } gg = z; }
                if (gg > 1) for (int i = 0; i < k; i++) v[i] /= gg;
            }
        }
        int p = -1;
        for (int i = 0; i < k; i++) if (v[i] != 0) { p = i; break; }
        if (p < 0) continue;
        for (int i = 0; i < k; i++) red[nb][i] = v[i];
        piv[nb] = p; bas[nb++] = t;
    }
    if (nb < k) return 3;        /* rank deficient (cannot happen when det > 0) */
    /* P: rows = prefixes of the basis classes; mu = adj(P) x / det(P) */
    i128 P[MAXR][MAXR], adj[MAXR][MAXR], tmp[MAXR][MAXR];
    for (int i = 0; i < k; i++) for (int j = 0; j < k; j++) P[i][j] = c[bas[i]].pre[j];
    for (int i = 0; i < k; i++) for (int j = 0; j < k; j++) tmp[i][j] = P[i][j];
    i128 D = det_n(tmp, k);
    for (int i = 0; i < k; i++)
        for (int j = 0; j < k; j++) {
            /* adj[j][i] = (-1)^(i+j) minor(i,j) */
            i128 m[MAXR][MAXR]; int ri = 0;
            for (int a = 0; a < k; a++) {
                if (a == i) continue;
                int cj = 0;
                for (int b = 0; b < k; b++) { if (b == j) continue; m[ri][cj++] = P[a][b]; }
                ri++;
            }
            i128 mm = det_n(m, k - 1);
            adj[j][i] = ((i + j) & 1) ? -mm : mm;
        }
    /* loop over x in {-1,0,1}^k, first nonzero coordinate +1 (projective) */
    int x[MAXR];
    int total = 1;
    for (int i = 0; i < k; i++) total *= 3;
    i128 ra = 0, rb = 0;
    int nodd = 0;
    for (int code = 0; code < total; code++) {
        int cc = code, nz = -1;
        for (int i = 0; i < k; i++) { x[i] = cc % 3 - 1; cc /= 3; }
        for (int i = 0; i < k; i++) if (x[i]) { nz = i; break; }
        if (nz < 0 || x[nz] < 0) continue;
        i128 mu[MAXR];
        for (int i = 0; i < k; i++) { mu[i] = 0; for (int j = 0; j < k; j++) mu[i] += adj[i][j] * x[j]; }
        int sup = 0, ok = 1;
        for (int t = 0; t < nc; t++) {
            i128 v = 0;
            for (int i = 0; i < k; i++) v += mu[i] * c[t].pre[i];
            if (v == 0) continue;
            if (v != D && v != -D) { ok = 0; break; }
            sup += c[t].cnt;
        }
        if (!ok) continue;
        if (sup <= 2) return 1;
        if (sup & 1) {
            int top = -1;
            for (int i = k - 1; i >= 0; i--) if (mu[i] != 0) { top = i; break; }
            if (sup < S[top]) return 2;
        }
        {
            i128 w = (i128)1 << (NN - sup);
            if (sup & 1) { ra += w; rb += w * sup; nodd++; } else { ra -= w; rb -= w * sup; }
        }
    }
    if (RA) { *RA = ra; *RB = rb; }
    LAST_ODD = nodd;
    return 0;
}

static void emit(Cls *c, int nc, i128 d) {
    printf("L %lld", (ll)d);
    for (int t = 0; t < nc; t++) {
        putchar(' ');
        for (int i = 0; i < R; i++) putchar(c[t].pre[i] < 0 ? '-' : c[t].pre[i] > 0 ? '+' : '0');
        printf(":%d", c[t].cnt);
    }
    putchar('\n');
}

static void row_dfs(int k, Cls *c, int nc);
static int sm[MAXR][MAXC], sp[MAXR][MAXC];
static Cls buf[MAXR + 1][MAXC];
/* incremental determinant: det [[M_k, b], [b^T, s_k]] = s_k det M_k - b^T adj(M_k) b */
static i128 ADJ[MAXR + 1][MAXR][MAXR], DK[MAXR + 1], DNEXT[MAXR + 1];
static ll BACC[MAXR + 1][MAXC + 1][MAXR];
/* Schur-coordinate prune: with D = det(M_k) tail_{k+1} > 0, the Fischer cut needs
 * q = b^T M_k^{-1} b < s_k - GSTAR / D, and q >= b_j^2 / s_j (Cauchy-Schwarz), so
 * b_j^2 D < s_j (s_k D - GSTAR) for every j.  AVAIL[k][i][j]: number of columns in
 * classes i.. with nonzero prefix entry j (bounds what is left to add to b_j). */
static int AVAIL[MAXR + 1][MAXC + 1][MAXR];
static int NOSCHUR = 0, NOTAIL = 0, BREAK_TAIL = 0;   /* BREAK_TAIL=1: tail dropped (invalid; negative control) */
static ll cut_tail = 0;
/* Tail Riesz bound (condition 6 of Lemma W): with o_k odd lines in V_k and at most
 * 3^(j-1) odd lines in any j-dimensional space (Allikvere, greedy support lemma),
 *   S_O <= S(V_k) + (3^k - o_k) w(s_{k+1}) + sum_{j=k+2}^{r} 2 3^(j-2) w(s_j),
 * since odd lines outside V_{j-1} have support >= s_j and even lines outside V_k
 * only lower S_O.  In units of 2^(n-1): w(s) = (delta + s) 2^(n-s). */
static int tail_ok(int k, i128 ra, i128 rb) {
    i128 ta = 0, tb = 0, p3 = 1;
    for (int i = 0; i < k; i++) p3 *= 3;                 /* 3^k */
    for (int j = k + 1; j <= R; j++) {                   /* level j (1-based), support S[j-1] */
        i128 cnt;
        if (j == k + 1) cnt = p3 - LAST_ODD;
        else { i128 a = 1; for (int i = 0; i < j - 2; i++) a *= 3; cnt = 2 * a; }
        if (BREAK_TAIL) cnt = 0;
        if (cnt < 0) cnt = 0;
        i128 w = (i128)1 << (NN - S[j - 1]);
        ta += cnt * w; tb += cnt * w * S[j - 1];
    }
    i128 A = ra + ta, Bq = rb + tb, half = (i128)1 << (NN - 1);
    return (A * PLO + Bq * QD >= half * PLO) || (A * PHI + Bq * QD >= half * PHI);
}
static ll cut_schur = 0;

static void prepare_node(int k, Cls *c, int nc) {
    i128 M[MAXR][MAXR];
    for (int i = 0; i < k; i++)
        for (int j = 0; j < k; j++) {
            ll s = 0;
            for (int t = 0; t < nc; t++) s += (ll)c[t].cnt * c[t].pre[i] * c[t].pre[j];
            M[i][j] = s;
        }
    i128 tmp[MAXR][MAXR];
    for (int i = 0; i < k; i++) for (int j = 0; j < k; j++) tmp[i][j] = M[i][j];
    DK[k] = det_n(tmp, k);
    for (int i = 0; i < k; i++)
        for (int j = 0; j < k; j++) {
            i128 m[MAXR][MAXR]; int ri = 0;
            for (int a = 0; a < k; a++) {
                if (a == i) continue;
                int cj = 0;
                for (int b = 0; b < k; b++) { if (b == j) continue; m[ri][cj++] = M[a][b]; }
                ri++;
            }
            i128 mm = det_n(m, k - 1);
            ADJ[k][j][i] = ((i + j) & 1) ? -mm : mm;
        }
}

static void split_rec(int k, Cls *c, int nc, int i, int sup, int rest, Cls *out, int no) {
    if (sup > S[k]) return;
    if (!NOSCHUR && k > 0 && DK[k] > 0) {
        i128 D = DK[k] * tailp[k + 1];
        i128 rhs0 = (i128)S[k] * D - GSTAR;
        if (rhs0 <= 0) { cut_schur++; return; }
        int remsup = S[k] - sup;
        for (int j = 0; j < k; j++) {
            ll r = AVAIL[k][i][j] < remsup ? AVAIL[k][i][j] : remsup;
            ll lo = BACC[k][i][j] - r, hi = BACC[k][i][j] + r;
            ll mn = (lo <= 0 && hi >= 0) ? 0 : (lo > 0 ? lo : -hi);
            if ((i128)mn * mn * D >= (i128)S[j] * rhs0) { cut_schur++; return; }
        }
    }
    if (i == nc) {
        if (sup != S[k]) return;
        if (ROWSIGN) {
            for (int t = 0; t < nc; t++) {
                int zp = 1;
                for (int q = 0; q < k; q++) if (c[t].pre[q]) { zp = 0; break; }
                if (zp) continue;
                if (sm[k][t] != sp[k][t]) { if (sm[k][t] > sp[k][t]) return; break; }
            }
        }
        ll *b = BACC[k][nc];
        i128 q = 0;
        for (int x = 0; x < k; x++) for (int y = 0; y < k; y++) q += (i128)b[x] * ADJ[k][x][y] * b[y];
        i128 d = (i128)S[k] * DK[k] - q;
        if (CHECKDET) { i128 d2 = gram_det(out, no, k + 1); if (d2 != d) { fprintf(stderr, "det mismatch\n"); exit(2); } }
        DNEXT[k + 1] = d;
        if (d * tailp[k + 1] <= GSTAR) { cut_det++; return; }
        if (!NOSECT && k + 1 < R) {
            i128 ra, rb;
            int st = section_test(out, no, k + 1, &ra, &rb);
            if (st == 1) { cut_short++; return; }
            if (st == 2) { cut_greedy++; return; }
            if (!NOTAIL && !tail_ok(k + 1, ra, rb)) { cut_tail++; return; }
        }
        row_dfs(k + 1, out, no);
        return;
    }
    int cc = c[i].cnt;
    rest -= cc;
    int zp = 1;
    for (int q = 0; q < k; q++) if (c[i].pre[q]) { zp = 0; break; }
    for (int m = 0; m <= (zp ? 0 : cc); m++)
        for (int p = 0; p + m <= cc; p++) {
            int z = cc - m - p, ns = sup + m + p;
            if (ns > S[k] || ns + rest < S[k]) continue;
            int o = no;
            if (m) { out[o] = c[i]; out[o].pre[k] = -1; out[o].cnt = m; o++; }
            if (z) { out[o] = c[i]; out[o].pre[k] = 0; out[o].cnt = z; o++; }
            if (p) { out[o] = c[i]; out[o].pre[k] = 1; out[o].cnt = p; o++; }
            sm[k][i] = m; sp[k][i] = p;
            for (int x = 0; x < k; x++) BACC[k][i + 1][x] = BACC[k][i][x] + (ll)(p - m) * c[i].pre[x];
            split_rec(k, c, nc, i + 1, ns, rest, out, o);
        }
}

static void row_dfs(int k, Cls *c, int nc) {
    if (k == SHD && NSH > 1) { if (shard_ctr++ % NSH != SH) return; }
    nodes++;
    if (k == R) {
        for (int t = 0; t < nc; t++) {
            int nz = 0;
            for (int i = 0; i < R; i++) if (c[t].pre[i]) { nz = 1; break; }
            if (!nz) return;
        }
        i128 d = DNEXT[R];
        if (d <= GSTAR) return;
        if (!NOSECT) {
            i128 ra, rb;
            int st = section_test(c, nc, R, &ra, &rb);
            if (st == 1) { cut_short++; return; }
            if (st == 2) { cut_greedy++; return; }
            /* not excluded iff ra*d + rb >= d * 2^(n-1) at an endpoint d = PLO/QD or PHI/QD */
            i128 half = (i128)1 << (NN - 1);
            int okr = (ra * PLO + rb * QD >= half * PLO) || (ra * PHI + rb * QD >= half * PHI);
            if (!okr) { cut_riesz++; return; }
        }
        leaves++;
        emit(c, nc, d);
        return;
    }
    int rest = 0;
    for (int t = 0; t < nc; t++) rest += c[t].cnt;
    Cls loc[MAXC];
    memcpy(loc, c, sizeof(Cls) * nc);
    prepare_node(k, loc, nc);
    for (int x = 0; x < k; x++) BACC[k][0][x] = 0;
    for (int x = 0; x < k; x++) {
        AVAIL[k][nc][x] = 0;
        for (int t = nc - 1; t >= 0; t--) AVAIL[k][t][x] = AVAIL[k][t + 1][x] + (loc[t].pre[x] ? loc[t].cnt : 0);
    }
    split_rec(k, loc, nc, 0, 0, rest, buf[k + 1], 0);
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage: windowc n PLO PHI QD a GSTAR s_1..s_r\n"); return 1; }
    NN = atoi(argv[1]); PLO = atoll(argv[2]); PHI = atoll(argv[3]); QD = atoll(argv[4]);
    A = atoi(argv[5]); GSTAR = atoll(argv[6]); R = argc - 7;
    if (R > MAXR || A >= MAXC) return 1;
    for (int i = 0; i < R; i++) S[i] = atoi(argv[7 + i]);
    if (getenv("ROWSIGN")) ROWSIGN = atoi(getenv("ROWSIGN"));
    if (getenv("NOSECT")) NOSECT = atoi(getenv("NOSECT"));
    if (getenv("NOTAIL")) NOTAIL = atoi(getenv("NOTAIL"));
    if (getenv("BREAK_TAIL")) BREAK_TAIL = atoi(getenv("BREAK_TAIL"));
    if (getenv("NOSCHUR")) NOSCHUR = atoi(getenv("NOSCHUR"));
    if (getenv("CHECKDET")) CHECKDET = atoi(getenv("CHECKDET"));   /* recompute every det by Bareiss and compare */
    /* SHARD=i/m: keep the i-th of every m nodes at row depth SHARD_DEPTH (default 2), in DFS order */
    if (getenv("SHARD")) sscanf(getenv("SHARD"), "%lld/%lld", &SH, &NSH);
    if (getenv("SHARD_DEPTH")) SHD = atoll(getenv("SHARD_DEPTH"));
    tailp[R] = 1;
    /* BREAK_FISCHER=1: deliberately invalid prune (prod (s_i - 1)), negative control only */
    int brk = getenv("BREAK_FISCHER") ? atoi(getenv("BREAK_FISCHER")) : 0;
    for (int k = R - 1; k >= 0; k--) tailp[k] = tailp[k + 1] * (S[k] - brk);
    Cls c0[1]; memset(c0, 0, sizeof c0); c0[0].cnt = A;
    row_dfs(0, c0, 1);
    printf("SUMMARY n=%d a=%d gstar=%lld shard=%lld/%lld prof=", NN, A, GSTAR, SH, NSH);
    for (int i = 0; i < R; i++) printf("%d%s", S[i], i + 1 < R ? "," : "");
    printf(" cut_tail=%lld cut_schur=%lld nodes=%lld cut_det=%lld cut_short=%lld cut_greedy=%lld cut_riesz=%lld leaves=%lld rowsign=%d nosect=%d break_fischer=%d\n",
           cut_tail, cut_schur, nodes, cut_det, cut_short, cut_greedy, cut_riesz, leaves, ROWSIGN, NOSECT, brk);
    return 0;
}
