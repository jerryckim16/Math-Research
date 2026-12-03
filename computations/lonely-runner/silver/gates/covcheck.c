/* covcheck.c -- our own check that every input row is a minimal cover (K = k, prime p).
 *
 * Definitions as covergen.c: h = (p-1)/2; folded class v covers folded time a (1 <= a <= h)
 * iff (k+1) * d_p(a v) < p.  A row (distinct classes in 1..h) is a COVER if its classes cover
 * every time, MINIMAL if no class can be dropped (each class covers a time no other class does).
 *
 * Usage: covcheck k p < rows
 * stdout: "COVCHECK k=.. p=.. rows N ok N bad_range B not_cover C not_minimal M dup_class D sizes s:n ..."
 * Exit 0 iff every row is a minimal cover with distinct in-range classes.
 * Written for the audit of Silver's clean-prime lists (notes/lonely-runner/silver-audit-gates.md);
 * shares no code with his mincheck.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define MW 8                       /* h + 1 <= 512 */
typedef struct { uint64_t w[MW]; } bs;

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: covcheck k p < rows\n"); return 2; }
    int k = atoi(argv[1]), p = atoi(argv[2]), h = (p - 1) / 2;
    if (h + 1 > 64 * MW) { fprintf(stderr, "p too large\n"); return 2; }
    static bs cov[600];
    bs full; memset(&full, 0, sizeof full);
    for (int a = 1; a <= h; a++) full.w[a >> 6] |= 1ULL << (a & 63);
    for (int v = 1; v <= h; v++) {
        memset(&cov[v], 0, sizeof(bs));
        for (int a = 1; a <= h; a++) {
            long r = (long)a * v % p; long d = r < p - r ? r : p - r;
            if ((long)(k + 1) * d < p) cov[v].w[a >> 6] |= 1ULL << (a & 63);
        }
    }
    char line[1 << 14];
    unsigned long long rows = 0, ok = 0, badr = 0, notc = 0, notm = 0, dup = 0, sizes[64] = {0};
    int S[64];
    while (fgets(line, sizeof line, stdin)) {
        int m = 0; char *s = line, *e; int bad = 0;
        for (;;) { long x = strtol(s, &e, 10); if (e == s) break; if (m < 64) S[m++] = (int)x; else bad = 1; s = e; }
        if (!m) continue;
        rows++;
        for (int i = 0; i < m; i++) if (S[i] < 1 || S[i] > h) bad = 1;
        if (bad) { badr++; continue; }
        int d = 0;
        for (int i = 0; i < m; i++) for (int j = i + 1; j < m; j++) if (S[i] == S[j]) d = 1;
        if (d) { dup++; continue; }
        bs u; memset(&u, 0, sizeof u);
        for (int i = 0; i < m; i++) for (int w = 0; w < MW; w++) u.w[w] |= cov[S[i]].w[w];
        if (memcmp(&u, &full, sizeof u)) { notc++; continue; }
        int minimal = 1;
        for (int i = 0; i < m && minimal; i++) {
            bs o; memset(&o, 0, sizeof o);
            for (int j = 0; j < m; j++) if (j != i) for (int w = 0; w < MW; w++) o.w[w] |= cov[S[j]].w[w];
            if (!memcmp(&o, &full, sizeof o)) minimal = 0;
        }
        if (!minimal) { notm++; continue; }
        ok++; sizes[m]++;
    }
    printf("COVCHECK k=%d p=%d rows %llu ok %llu bad_range %llu not_cover %llu not_minimal %llu dup_class %llu sizes", k, p, rows, ok, badr, notc, notm, dup);
    for (int s = 1; s < 64; s++) if (sizes[s]) printf(" %d:%llu", s, sizes[s]);
    printf("\n");
    return (ok == rows && rows > 0) ? 0 : 1;
}
