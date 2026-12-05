"""Brute-force check of survivor vectors, independent of the search code.

survivor(X, p, E, M): X (17 integers) has no lonely time on (1/M)Z, i.e. for
every T = 1..M-1 some x has 18 * |T x mod M|_sym < M  (condition (W)), and
sum_x min(v_p(x mod M), v_p(M), E) < E  (condition (V) for the residues).

Command line: python3 check_witness.py p E M < lines
Each line holding at least 17 integers (text before a colon is ignored) is
checked; exit status 1 if any line fails.
"""
import sys

K = 17


def witness_free(X, M):
    for T in range(1, M):
        if all(18 * min((T * x) % M, M - (T * x) % M) >= M for x in X):
            return False
    return True


def lonely_times(X, M):
    return [T for T in range(1, M)
            if all(18 * min((T * x) % M, M - (T * x) % M) >= M for x in X)]


def val(x, p, E, M):
    x %= M
    if x == 0:
        x = M
    e = 0
    while x % p == 0:
        x //= p
        e += 1
    return min(e, E)


def valsum(X, p, E, M):
    return sum(val(x, p, E, M) for x in X)


def survivor(X, p, E, M):
    return len(X) == K and valsum(X, p, E, M) < E and witness_free(X, M)


if __name__ == "__main__":
    p, E, M = (int(a) for a in sys.argv[1:4])
    n = bad = 0
    for line in sys.stdin:
        body = line.split(":")[-1].split()
        try:
            X = [int(t) for t in body]
        except ValueError:
            continue
        if len(X) < K:
            continue
        n += 1
        if not survivor(X[:K], p, E, M):
            bad += 1
            print("FAIL", line.strip())
    print(f"checked {n} vectors mod {M} for p={p} E={E}: {n - bad} survivors, {bad} failures")
    sys.exit(1 if bad else 0)
