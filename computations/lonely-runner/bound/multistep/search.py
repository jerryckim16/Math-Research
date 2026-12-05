"""Greedy search for a descending chain (see multistep.verify_chain).

The search uses the rigorous step itself, so every chain it prints is already
proved; multistep.py re-verifies the chains it hard-codes.

  python3 search.py lcm relrank 580.25 580      # D, prior, values of T to try
  python3 search.py 4lcm flag 583

D is 'lcm' (lcm(2..18)) or '4lcm'; the prior is 'relrank' (651.2030) or 'flag'
(686.6029).  For each T the script prints a chain ending at T, or None if the
greedy chain stalls.  About 1 to 2 minutes per value of T.
"""
import sys
import time
from fractions import Fraction as Fr

from multistep import (N, LCM18, PRIOR_FLAG, PRIOR_RELRANK, iv, ivq, ln_hi, lt, run_step)


def closes(prior, lower, ln_NL_lo):
    bound, _ = run_step(N, prior, lower, ln_NL_lo)
    return lt(bound, ivq(lower))


def find_chain(prior, T, ln_D_hi, step=Fr(1, 4), max_len=80):
    """From the current prior go to the smallest lower value T + i*step that
    the step reaches (bisection; 'closes' is monotone in the lower value in
    practice, and nothing depends on that: only successful steps are kept)."""
    ln_NL_lo = (ivq(T) - iv.mpf(ln_D_hi)).a
    cur, chain = Fr(prior), []
    for _ in range(max_len):
        if closes(cur, T, ln_NL_lo):
            return chain + [T]
        a, b = 0, int((cur - T) / step)
        best = None
        while b - a > 1:
            mid = (a + b) // 2
            if closes(cur, T + mid * step, ln_NL_lo):
                b, best = mid, T + mid * step
            else:
                a = mid
        if best is None or best >= cur:
            return None
        chain.append(best)
        cur = best
    return None


if __name__ == "__main__":
    D = {"lcm": LCM18, "4lcm": 4 * LCM18}[sys.argv[1]]
    prior = {"relrank": PRIOR_RELRANK, "flag": PRIOR_FLAG}[sys.argv[2]]
    for T in [Fr(x) for x in sys.argv[3:]]:
        t0 = time.time()
        chain = find_chain(prior, T, ln_hi(D))
        print(sys.argv[1], sys.argv[2], float(T),
              None if chain is None else [str(x) for x in chain], f"{time.time() - t0:.0f}s", flush=True)
