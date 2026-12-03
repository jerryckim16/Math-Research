# asym17 results

Data for `notes/lonely-runner/asymptotic17.md`.

| file | what | made by |
| --- | --- | --- |
| `ladder_k4to8.jsonl` | one record per $(k,p)$: $k = 4,5,6$ all primes up to 997, $k = 7$ up to 797, $k = 8$ up to 647 (743 records) | `ladder.py` |
| `ladder_k9.jsonl` | $k = 9$, all primes $11 \le p \le 647$ (114 records) | `ladder.py` |
| `summary.json` | per-$k$ thresholds and stable lists | `summarize.py results/ladder_*.jsonl` |
| `nearbase_k*.json` | one-entry modifications $([k]\setminus\{r\})\cup\{x\}$, $x \le 200$: the primes at which each is a level-one base (complete for all primes) | `nearbase.py K 200 20000` |
| `nearbase2_k*.json` | two-entry modifications by multiples $\le 4$ | `nearbase.py two K 4 20000` |
| `tailclose_k*.json` | retained lifts at 2, 3, 5 of those bases | `tailclose.py` |

Record fields of the ladders: `nodes`, `minimal_covers`, `covers_by_size`
(covergen); `bases_with_repeats` (a base containing several minimal-cover
orbits is counted once per orbit); `in_F2`, `in_F3`, `in_F2F3` (bases with
repeats that have a retained 2-lift, 3-lift, both); `hard_orbits` (unit orbits
with retained lifts at 2, 3 and 5), `hard_list`, `hard_heights`;
`level_one_orbits`, `level_one_list`, `level_one_heights` (only when level one
has at most 300 bases; `ladder_k9.jsonl` has the list only when there are at
most 12 orbits, and no heights); `cascade_hist` (closing levels of the hard
orbits along `chain`), `open`, `capped`, `gate`.

Not done: the $k = 17, 18$ ladders at $p = 79, 83$ (stopped; see the note, §4).

Caveat for `nearbase_k*.json`: pairs with $v \bmod p$ in the orbit of $(1,\dots,k)$ are left out, but reductions of *other* tight instances are not (e.g. at $k = 5$ the top row is a reduction of $(1,3,4,5,9)$). The note uses these files only for $k = 7, 17, 18$.
