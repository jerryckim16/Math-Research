"""Print the scenario table of the note (largest proved radius by level j and
largest class size k1), and which scheme gives it."""
from fractions import Fraction as Fr

from multistep import N, R_A, covered, ok_A, ok_N, ok_P


def sup_radius(n, j, k1, den=10 ** 4):
    lo, hi = 0, den // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if covered(n, j, k1, Fr(mid, den)) else (lo, mid)
    R = Fr(lo, den)
    tag = "N" if ok_N(n, j, k1, R) and not ok_A(n, j, R) else "P" if ok_P(n, j, k1, R) and not ok_A(n, j, R) else "A"
    return R, tag


if __name__ == "__main__":
    n = N
    print("| $j$ | (A) | " + " | ".join(f"$k_1={k}$" for k in range(1, n)) + " |")
    print("| --- | --- | " + " | ".join("---" for _ in range(1, n)) + " |")
    for j in range(1, n - 1):
        cells = []
        for k1 in range(1, n):
            if k1 > n - j:
                cells.append("")
            else:
                R, tag = sup_radius(n, j, k1)
                cells.append(f"{float(R):.4f}{'' if tag == 'A' else ' ' + tag}")
        print(f"| {j} | {float(R_A(n, j)):.4f} | " + " | ".join(cells) + " |")
