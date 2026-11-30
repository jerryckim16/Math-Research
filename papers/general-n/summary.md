# Lonely runners with bounded speeds: a one-page summary

**The question.** Runners start together on a circular track of length 1, each with a different constant speed. The *lonely runner conjecture* says that each runner is, at some moment, at distance at least $1/(\text{number of runners})$ from all the others. In number terms: for any $n$ distinct positive whole numbers $v_1 < \dots < v_n$ (the speeds relative to one runner) there is a time $t$ at which every $v_i t$ is at least $1/(n+1)$ away from the nearest whole number. Such a set is called *lonely*. The conjecture is open in general.

**Bounded speeds.** One way in is to assume that the largest speed $v_n$ is not much bigger than $n$. Tao (2018) proved the conjecture when all speeds are at most $1.2n$, for every $n$. Bohman–Peng and Pomerance (2021–22) went almost to $2n$, but only "for $n$ large enough", with constants nobody has written down. Bonfioli (2026) proved that the whole window $[1, 2n]$ is lonely whenever $2n+1$ is prime.

**The main idea: pair numbers around one prime.** Take the largest prime $P \le 2n+1$. For each small number $s$, the pair $\{s, P - s\}$ has this property: if neither $s$ nor $P - s$ is a speed, there is an explicit time that makes the set lonely. Separately, every number between $v_n/2$ and $n+1$ that is missing from the set also gives an explicit lonely time. Counting the speeds these facts force gives more than $n$, which is impossible. The result is:

$$v_n \le 2P - 2n - 3 \implies \text{lonely}$$

When $2n+1$ is itself prime this recovers Bonfioli's theorem. The proof is half a page and uses nothing beyond modular inverses.

**From one prime to a percentage.** Primes are dense enough that $P$ is always close to $2n$. A published explicit estimate for gaps between primes (Dusart 2010) then gives, for every $n$ above five million:

$$v_n \le 1.99\, n \implies \text{lonely}$$

Below five million we check each $n$ exactly with a prime sieve. The prime argument covers all but a few hundred small $n$, and those are handled by computer.

**What we can say for every $n$.**

- $v_n \le 1.93\,n$ implies lonely. This is proved for all $n$ except 57 values (all at most 679), which rest on computation.
- $v_n \le 1.98\,n$ implies lonely. This is proved for all $n$ except 341 values (all at most 2810), which rest on computation.
- Every $n$-subset of $[1, 2n]$ is lonely for every $n \le 128$, whether $2n+1$ is prime or not (computed).

**How the computations can be checked.** For most of the computed cases the program writes a *certificate*: a list of times with weights that, by a short lemma, rules out every non-lonely set. A second program, which shares no code with the first, re-checks each certificate in exact fractions. The certificates are stored in the repository under `computations/lonely-runner/generaln/all/certs/`. One certificate, for $n = 124$, is small enough to check by hand. The cases $n \le 51$ rest on an exhaustive search that writes no certificate; a second, independent program agrees with it up to $n = 13$.

**Limits.** When $2n+1$ is not prime, this method stops a few steps below $2n$. A computer search shows why: for every such $n \le 40$, no argument that uses only "simple" times (denominator at most $2n+2$) can reach $v_n \le 2n - 1$. Times with larger denominators do close the window for $n \le 128$, but we have no argument that works for every $n$. The strict version ("more than $1/(n+1)$") fails already at $v_n = 2n$, for the speeds $2, 4, \dots, 2n$.

**Novelty, honestly.** We did not find these statements in the literature we searched. The key lemma is elementary, though, and may be known. The work was done with AI assistance and has not been refereed.
