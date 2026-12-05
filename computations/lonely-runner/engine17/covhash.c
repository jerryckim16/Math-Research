/* covhash.c -- order-independent fingerprint of a list of covers, by unit orbit.
 *
 * Reads covers (one per line, distinct folded classes mod p).  For each line it
 * computes the canonical form of gate251/cover_canon.c: the lexicographically
 * least sorted tuple (fold(u s))_{s in S} over units u.  Only the |S| units
 * u = s^-1 (s in S) are tried: a least tuple starts with the class 1 (the
 * image under u = s^-1 does), and an image contains 1 only if u = s^-1 for
 * some s in S.  (Checked against cover_canon.c, which tries every unit, in
 * test_engine17.py.)
 *
 * stderr: "COVHASH p P lines N sizes s:n ... sum HHHH...(32 hex) xor HHHH(16 hex)"
 *   sum = sum mod 2^128 over the lines of a 128-bit mix of the canonical
 *   tuple, xor = xor of a third 64-bit mix.  Both are independent of the order
 *   of the lines, so two generators that print one cover per orbit in
 *   different orders (or different orbit representatives) give equal
 *   fingerprints iff, up to hash collisions, their orbit multisets are equal.
 *   This is a fingerprint (a non-cryptographic mix), not a proof of equality;
 *   use mode "canon" with sort | sha256sum for an exact comparison.
 * Usage: covhash p [canon [MAXSIZE]] < covers
 *   canon: also print the canonical form of every line with at most MAXSIZE
 *   classes (default: all) to stdout.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static inline uint64_t mix(uint64_t x) { x ^= x >> 30; x *= 0xbf58476d1ce4e5b9ULL; x ^= x >> 27; x *= 0x94d049bb133111ebULL; x ^= x >> 31; return x; }

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: covhash p [canon [MAXSIZE]] < covers\n"); return 2; }
    int p = atoi(argv[1]), h = (p - 1) / 2, canon = argc > 2 && !strcmp(argv[2], "canon"), maxsize = argc > 3 ? atoi(argv[3]) : 1 << 30;
    static int inv[1 << 16];
    if (p < 3 || p >= (1 << 16)) return 2;
    for (int b = 1; b < p; b++) { long r = 1, bb = b, e = p - 2; while (e) { if (e & 1) r = r * bb % p; bb = bb * bb % p; e >>= 1; } inv[b] = (int)r; }
    char line[8192]; int S[64], T[64], best[64];
    unsigned long long n = 0, bysize[65]; memset(bysize, 0, sizeof bysize);
    uint64_t s0 = 0, s1 = 0, x2 = 0;
    while (fgets(line, sizeof line, stdin)) {
        size_t len = strlen(line);
        if (!len || line[len - 1] != '\n') { fprintf(stderr, "COVHASH truncated line\n"); return 1; }
        int m = 0; char *s = line, *e;
        for (;;) { long x = strtol(s, &e, 10); if (e == s) break; if (m >= 64 || x < 1 || x > h) { fprintf(stderr, "COVHASH bad line\n"); return 1; } S[m++] = (int)x; s = e; }
        while (*s == ' ' || *s == '\n' || *s == '\r') s++;
        if (*s) { fprintf(stderr, "COVHASH bad line\n"); return 1; }
        if (!m) continue;
        for (int a = 0; a < m; a++) {
            long u = inv[S[a]];
            for (int i = 0; i < m; i++) { long r = u * S[i] % p; T[i] = (int)(r < p - r ? r : p - r); }
            for (int i = 1; i < m; i++) { int x = T[i], j = i - 1; while (j >= 0 && T[j] > x) { T[j + 1] = T[j]; j--; } T[j + 1] = x; }
            int lt = a == 0;
            if (!lt) for (int i = 0; i < m; i++) { if (T[i] != best[i]) { lt = T[i] < best[i]; break; } }
            if (lt) memcpy(best, T, m * sizeof(int));
        }
        for (int i = 1; i < m; i++) if (best[i] == best[i - 1]) { fprintf(stderr, "COVHASH repeated class\n"); return 1; }
        uint64_t a = 0x9e3779b97f4a7c15ULL ^ (uint64_t)m, b = 0xc2b2ae3d27d4eb4fULL + (uint64_t)m, c = 0x165667b19e3779f9ULL * (uint64_t)(m + 1);
        for (int i = 0; i < m; i++) { a = mix(a ^ (uint64_t)best[i]); b = mix(b + 0x9e3779b97f4a7c15ULL * (uint64_t)(best[i] + 1)); c = mix((c << 7 | c >> 57) ^ (uint64_t)(best[i] * 2654435761U)); }
        uint64_t o = s0; s0 += a; s1 += b + (s0 < o); x2 ^= c;
        n++; bysize[m]++;
        if (canon && m <= maxsize) { char buf[512]; int q = 0; for (int i = 0; i < m; i++) q += sprintf(buf + q, i ? " %d" : "%d", best[i]); buf[q++] = '\n'; fwrite(buf, 1, q, stdout); }
    }
    if (ferror(stdin)) { fprintf(stderr, "COVHASH read error\n"); return 1; }
    if (fflush(stdout) != 0) return 1;
    fprintf(stderr, "COVHASH p %d lines %llu sizes", p, n);
    for (int i = 1; i <= 64; i++) if (bysize[i]) fprintf(stderr, " %d:%llu", i, bysize[i]);
    fprintf(stderr, " sum %016llx%016llx xor %016llx\n", (unsigned long long)s1, (unsigned long long)s0, (unsigned long long)x2);
    return 0;
}
