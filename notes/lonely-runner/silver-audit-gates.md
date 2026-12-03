# Lonely runner: cross-check of Silver's 18-runner gate certificates against our own pipeline

*Best read on the [progress site](https://jerryckim16.github.io/Math-Research/notes/lonely-runner/silver-audit-gates.html), where all the math is typeset. GitHub's own preview does not render the math in long files.*

> **Draft, work in progress.** This page is written by a research agent and has not yet been reviewed by the coordinator. Treat its claims as unreviewed until this notice is removed.

Scope: D. H. Silver claims $\mathrm{LRC}(17)$ (18 runners; Zenodo 10.5281/zenodo.24641893, v1.0.1, record 24662550, 2026-11-29, unrefereed; read in `literature.md` §1.1). His sieve needs 91 gate primes
$$P_{17}=\{31,53,71\}\cup\{173\le q\le 719 \text{ prime},\ q\ne181\},$$
with margin $0.0094$ nats, so every one of the 91 certificates is load-bearing. This note cross-checks his **gate certificates** (the file `certificates-k17-v1.0.0.tar`) against our own, independently written level-one generator and cascade. The small-prime trees (31, 53, 71) are covered by another agent and are not checked here. The product bound, the forced divisor and the hypotheses H1–H4, H6 of his pages are out of scope.

His material is treated as untrusted data: it was read, never executed. Code: `computations/lonely-runner/silver/gates/`. Labels follow `README.md`.

## 0. Summary

| # | Statement | Label |
| --- | --- | --- |
| 1 | The tarball has the published SHA-256 `45cb8b6a…1a42`. All 105,432 files listed in its `SHA256SUMS` match. For all 91 primes, the file pinned by `data/k17_primes.tsv` (CERT page, clean package or small-prime manifest) has the pinned hash | checked |
| 2 | All 31 census-type pages and all 57 clean summaries pass our re-derivation of their internal arithmetic (sizes add up, $f=1$ rows $=h\times$ 16-class rows, family counts $U=N\binom{h+f-1}{f}$, TOTAL line, pass A = pass B, three equal $\le16$ orbit sets, closed + tight $\le$ improper, lift row counts) | checked (arithmetic on stated numbers only) |
| 3 | **Canonical forms agree.** His orbit canonical form (`audcanon`, "least image over all units") is byte-identical to ours (`gate251/cover_canon.c`): our canonicalisation of his $\le16$-class rows at 331, 337, 367, 379, 397 reproduces all ten SHA-256 values on his pages | checked |
| 4 | **251 and 269.** His $\le16$-class orbit sets equal ours **exactly** (full SHA-256 of the sorted orbit list reproduced by our own enumeration: 251 `e4044540…540b`; 269 `24d93592…ca52b`). By size: 897 / 1,272,419 at 251 and 508 / 734,021 at 269, as in our gate runs. At size 17 his generator emits rows with repeats (592,569,438 and 449,468,455 rows) against our 481,355,971 and 360,040,272 orbits: the necessary inequality rows $\ge$ orbits holds; an exact comparison at size 17 is impossible from his data (the 17-class rows are streamed, not stored) | computed (exact set equality at $\le16$; inequality only at 17) |
| 5 | **Census primes 173, 179, 197, 211.** Our generator reproduces his $\le16$-class orbit set exactly (full SHA-256 equal at 179, 197, 211; 16-hex prefix equal at 173, the only part his page prints). At **173** we ran our **full level one** (2.3 CPU-h): 1,266,310,054 orbits, sizes 14 / 15 / 16 / 17 = 1,305 / 384,138 / 35,772,293 / 1,230,152,318; his 17-class rows number 1,808,681,528 $\ge$ 1,230,152,318 | computed |
| 6 | $\tau_{17}$ (least cover size) agrees with ours at all 20 census primes where we have it | computed (ours) vs read (his) |
| 7 | **Clean primes.** For each of the 57 clean primes his package holds the complete level-one list. Our `covcheck` accepts **every row** (533,298,389 rows in all) as a minimal cover. Where the list has at most $10^7$ rows (48 primes) our canonicalisation reproduces his stated orbit counts exactly. At the **43 primes 431 and 449–719** every orbit of his list went through our cascade and every base closes (5.5 million bases; the tight base $(1,\dots,17)$ at level 18, all others at level 2, 3 or 9). So at these 43 primes the gate holds under **our** lemmas, given his level-one list. At the other 14 (347–443) 20,000 random 17-class rows and up to 300 16-class rows were replayed (61,000–86,000 bases each), and all close | computed |
| 8 | **Census replays** through our cascade (rows we can obtain: his $\le16$ lists and the C1 cross-check shard at 331–397; our own lists, now known to be equal to his, at 173–251): all 3,092,723 rows of the C1 shard at 331, 337, 367, 379, 397 (3.4 million bases), 300 random 16-class orbits at 173–251 and 331–397, and random samples of 3,000 ($f=2$) and 2,000 ($f=3$) bases from a few 15- and 14-class orbits: **every base closes**. The tight base closes at level 18 at all 29 census primes, without a tight clause | computed (samples) |
| 9 | **No discrepancy found.** Nothing in the data contradicts any of the 88 gate certificates in scope | — |
| 10 | **Coverage** (§6): 45 primes full (251, 269 independently; 43 clean primes from his complete list), 23 sampled, 20 census primes only through ledger, page arithmetic, $\tau_{17}$ (where we have it) and the tight base, 3 small primes out of scope. **Unchecked:** completeness of his size-17 enumeration (his H5) at every prime, except as an inequality at 173, 251, 269; completeness of his clean lists; his own testers (H4, H6), which our replays do not exercise | — |

The two pipelines use **different lemma sets** (§2.3). Our replays show that the sampled bases close under *our* lemmas, which independently confirms the gate for those bases; they do not test his testers line by line.

## 1. The certificate data

`certificates-k17-v1.0.0.tar` (3,750,727,680 bytes) was downloaded from `zenodo.org/api/records/24662550/files/certificates-k17-v1.0.0.tar/content` into a fresh scratch directory. SHA-256 `45cb8b6ac0729551b25b6256dc18cd02403bac41503d9ce7e49ca929fd8d1a42`, as published. It unpacks to `evidence_k17_final/` (3.7 GB, 105,434 files). `sha256sum -c SHA256SUMS` passes for all 105,432 listed files; only `SHA256SUMS` and `freeze.log` are unlisted. (`freeze.log` records a failed `cd claude_k17route/pkg_cs/241`; the 241 directory is present and its 4,391 unit records match its page.)

What each route ships:

| route (`k17_primes.tsv`) | primes | what the tarball holds | rows available? |
| --- | --- | --- | --- |
| small-prime-tree | 31, 53, 71 | `small/*.out.ok` manifests, replay logs | not in scope |
| census-a | 173–283 except 251, 269 (19 primes) | `census/<q>/`: the CERT page (= `check.out`), `PLAN.txt`, `VERDICT.txt`, unit records `meta/`, `PKG_SHA256.txt` (hashes of the package files) | **no**: the package files themselves are not in the tarball |
| census-a, "direct census" (`claude_cert17`) | 251, 269 | `cert17/CERT_<q>.txt` and `FILES_SHA256.txt` (hashes only) | no |
| census-b | 293–317 (5 primes) | as census-a | no |
| census-b, `pkg_v3` | 331, 337, 367, 379, 397 | as above, plus the package `census/k17census_<q>.tgz`: the $\le16$-class rows (`cov/capped15`, `capped16`, `passA/small_*`), the C1 cross-check shard (`x/xs_ref.txt.xz`, all rows of one sampled shard, sizes 16 and 17), logs | $\le16$ all; 17 one shard |
| clean | 347–719 except 367, 379, 397 (57 primes) | `clean/k17_<q>.tgz`: **the complete level-one list** `covers.txt.xz`, the gate summary, shard table, logs | **all** |

The ledger hashes in `k17_primes.tsv` are the SHA-256 of `CERT_<q>.txt` (census), of `k17_<q>.tgz` (clean) and of `small_<q>_*.out.ok` (small primes). All 91 match (`summarize_silver.py`).

So at census-type primes the 17-class level one (the bulk of every census certificate) is **not available as data**: his generator streamed it into the testers. His own final audit says the same ("no independent enumeration of the 17-class covers exists", hypothesis H5).

## 2. Definitions, and how the two pipelines differ

### 2.1 The same level-one objects

Fix $K=17$, a prime $q$, $h=(q-1)/2$. Folded class $v$ covers folded time $a$ iff $18\,d_q(av)<q$. A **minimal cover** is a set of classes that covers $1,\dots,h$ and from which no class can be dropped. Units act by multiplication. Both projects use exactly this relation (his pages: "relation $18\,d_q(ac)<q$"; ours: `covergen.c`, `midprimes17.md` §1). His "row with $f=17-s$" over an $s$-class orbit $C$ is a level-one base $C+$ (multiset of $f$ classes), i.e. one of our expanded bases (`gate251/expand.c`). So his row counts and our base counts satisfy the same identity $\sum_C\binom{h+16-|C|}{17-|C|}$ when taken over orbits.

### 2.2 Canonical forms and what is counted

- **Ours.** `covergen` with the orderly rule (Toner's Lemma B.1) prints one cover per unit orbit. `cover_canon` maps a cover to the lexicographically least sorted tuple among its unit images.
- **His canonical form** (`audcanon`, "least image over all units"). Our `cover_canon` output, sorted with `LC_ALL=C sort -u`, reproduces the SHA-256 of his sorted orbit lists byte for byte: at 331, 337, 367, 379, 397, both `capped15` and `capped16`, ten hashes (test `test_canon_reproduces_his_sha_on_337`, negative control: dropping a row changes the hash). So the two canonical forms are **identical**, and a SHA-256 equality below is an exact equality of orbit sets.
- **His generator** (`sbdd2`/`sbdd4`) is *not* one row per orbit: it "lists a member of every unit orbit" (his H5), with repeats. At $\le16$ classes his checker canonicalises the rows; at 17 classes it does not. The repeat factor is about 1.23–1.29 at 251 and 269 and about 1.47 at 173 (table in §3). So at size 17 only **rows $\ge$ orbits** can be compared.

### 2.3 Different lemma sets

| | ours (`midprimes17.md` §1–2; `gate251.md`) | his census route (pages, `audit/AUDIT.md`) |
| --- | --- | --- |
| levels | chain 2, then 3, 3, 2, 2 (levels 2, 3, 9, 18, 36) | dyadic 2, 4, …, 64 |
| witness | grid witness on $\frac1{Lq}\mathbb Z$ | the same badness test at every level |
| other closures | gcd clause; Lemma S at every $d\mid L$ | "closed": the Lemma-S cost $g\lceil 2d/(18g)\rceil$ at dyadic $d$ ("weighted shift with $d\mid l$"); a parity clause ($\ge16$ even coordinates); **tight lifts** at moduli $lq\ge336$ (his H4, computer-assisted) |
| reduction | Remark L, every base expanded | Lemma R (his H3): rows $C+F$ over all orbits |
| tight orbit $(1,\dots,17)$ | closes at level 18 by Lemma S, no tight clause | disposed of by the tight clause at level 2 ($q<336$) or level 1 ($q\ge336$) |

Both rest on $\mathrm{LRC}(m)$, $m\le15$ or $\le16$, through the shift lemma (ours: Lemma S needs $m\le15$; his pages: H1, $m\le16$). Because the lemma sets differ, a base closing under ours is an independent confirmation for that base; a base that failed to close under ours would **not** by itself be a discrepancy in his certificate.

## 3. 251 and 269 (both closed independently in `gate251.md`, `gate269.md`)

| | 251, ours | 251, his | 269, ours | 269, his |
| --- | --- | --- | --- | --- |
| 15-class orbits | 897 | 897 (1,168 rows) | 508 | 508 (653 rows) |
| 16-class orbits | 1,272,419 | 1,272,419 (1,583,875 rows) | 734,021 | 734,021 (945,716 rows) |
| $\le16$ orbit list, SHA-256 | `e4044540ae6e0c05…6bb5540b` (our run, §4) | `e4044540ae6e0c05…6bb5540b` (`capped16.canon`, `full_le16.canon`, `mycov16.canon`) | `24d935926c8f9a58…94e2ca52b` (our run, §4) | `24d935926c8f9a58…94e2ca52b` (same three files) |
| 17-class | 481,355,971 orbits | 592,569,438 rows (ratio 1.231) | 360,040,272 orbits | 449,468,455 rows (ratio 1.248) |
| level-one bases / rows tested | 647,472,221 | 797,617,688 | 462,993,946 | 580,789,259 |
| $f=2$ rows ($N_{15}\binom{h+1}{2}$) | 7,063,875 | 7,063,875 | 4,594,860 | 4,594,860 |
| $\tau_{17}$ | 15 | 15 | 15 | 15 |
| result | every base closes (levels 2/3/9/18) | OPEN = 0 at levels $\le64$, both testers | every base closes | OPEN = 0 |

- **Agreement.** The $\le16$-class orbit sets are equal (exact, by SHA-256 of identical canonical forms). These sets carry the $f=1$ and $f=2$ families of his certificate, so his family rows are generated from exactly our orbits.
- **Size 17.** Each orbit must appear at least once among his rows; it does (rows/orbits 1.231 and 1.248, close to his $\le16$ ratios 1.245 and 1.288). That is a necessary condition, not an equality. His rows are not stored, so nothing sharper can be done from the published data.
- **Totals.** The rows tested differ from our bases only through the repeats: with his 16- and 17-class row counts in place of our orbit counts, our identity gives his TOTAL exactly ($592{,}569{,}438+125\cdot1{,}583{,}875+7{,}063{,}875=797{,}617{,}688$; $449{,}468{,}455+134\cdot945{,}716+4{,}594{,}860=580{,}789{,}259$).
- **Conclusion at 251 and 269.** Two independent closures of the same gate, with different code, different lemma sets and the same exact $\le16$ level one. This is the strongest check in this note: both gates are confirmed twice.

## 4. Census primes: level one with our generator

`run_capped16.sh` runs our `covergen` with the new switch `LRC_KMAX=16` (only covers on $\le16$ classes, relation unchanged; it is the existing branch-2 mechanism of `LRC_TWOBRANCH`, tested to equal the $\le16$ part of a full run at $p=79$ and $101$), canonicalises and hashes. `run_level1.sh` runs the full level one in 256 resumable shards.

| $q$ | our run | our orbits by size | his page | equal? |
| --- | --- | --- | --- | --- |
| 173 | full level one, 256 shards, $1.71\cdot10^{10}$ nodes, 8,294 CPU-s | 14: 1,305; 15: 384,138; 16: 35,772,293; **17: 1,230,152,318** | $\le16$: same counts, sha `780c67360c845bb7`; 17-class rows 1,808,681,528 | $\le16$ **equal** (our sha `780c67360c845bb7c77c…`); 17: rows $\ge$ orbits (ratio 1.470; his 16-class ratio 1.474) |
| 179 | capped 16, $4.99\cdot10^8$ nodes, 371 s | 14: 7; 15: 16,199; 16: 4,501,777 | same, `148d5b5f2c60a3f6` | **equal** (`148d5b5f…bd1a`) |
| 197 | capped 16, $1.27\cdot10^9$ nodes, 901 s | 14: 21; 15: 24,423; 16: 9,445,445 | same, `3a49b4445c693e63` | **equal** (`3a49b444…69af`) |
| 211 | capped 16, $2.10\cdot10^9$ nodes, 1,016 s | 14: 13; 15: 12,628; 16: 5,399,788 | same, `882a39fa10b5e21a` | **equal** (`882a39fa…e4b8`) |
| 251 | capped 16, $5.68\cdot10^9$ nodes, 2,286 s | 15: 897; 16: 1,272,419 | full sha in `FILES_SHA256.txt` | **equal** (full 64-hex) |
| 269 | capped 16, $8.61\cdot10^9$ nodes, 4,736 s | 15: 508; 16: 734,021 | full sha in `FILES_SHA256.txt` | **equal** (full 64-hex) |

At 173 our bases number $1{,}230{,}152{,}318+86\cdot35{,}772{,}293+384{,}138\binom{87}{2}+1{,}305\binom{88}{3}=5{,}886{,}835{,}254$ against his 7,922,734,654 rows tested; the difference is again only the repeats of his 16- and 17-class rows. We did not run our cascade on all of 173 (§5 has samples).

**$\tau_{17}$.** Our values (`smallp/results/tau17.txt`, `midprimes17.md` item 11) at 173, 179, 191, 193, 197, 199, 211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281 equal his least cover sizes on all 20 pages (13 at 191, 193, 199; 15 at 251, 263, 269, 277; 14 elsewhere).

Not run (cost): 191 (Knuth estimate $3.7\cdot10^{10}$ nodes for the full level one, about 4–8 CPU-h), and capped-16 runs above 211 other than 251, 269 (263: $1.5\cdot10^{10}$ nodes; 331: $1.2\cdot10^{11}$; 379: $5\cdot10^{11}$).

## 5. Replays through our cascade

Pipeline (`replay_orbits.sh`, `replay_clean.sh`): our `covcheck.c` (every row is a minimal cover, classes distinct and in range), then the production pipeline of `gate251`: `expand` (all bases containing the cover) $\to$ `xcascq` chain 2 $\to$ `xcascq` chain 3,3,2,2 on the bases still open. A replay **passes** if every row is a minimal cover and every base closes (none open, capped, or with a level-one witness).

### 5.1 Clean primes (his complete level-one lists)

Columns: rows in `covers.txt.xz`; his stated orbits (17-class + 16-class); ours, from canonicalising his rows; what was replayed (all orbits, or random 17-class / 16-class samples; "rows" means sampled from rows, with no orbit count, for lists above $10^7$ rows); bases through our cascade; closing levels. `covcheck` accepted every row at every prime.

| $q$ | rows | his orbits | our orbits | replayed | bases | closing level: bases |
| --- | --- | --- | --- | --- | --- | --- |
| 347 | 133,547,575 | 117,996,034 + 30,712 | not counted | rows 20,000 / 300 | 71,900 | 2: 71,215; 3: 685 |
| 349 | 84,989,850 | 76,570,711 + 17,479 | not counted | rows 20,000 / 300 | 72,200 | 2: 71,741; 3: 459 |
| 353 | 21,832,070 | 19,537,118 + 3,422 | not counted | rows 20,000 / 300 | 72,800 | 2: 72,394; 3: 406 |
| 359 | 11,818,245 | 10,580,882 + 3,124 | not counted | rows 20,000 / 300 | 73,700 | 2: 72,898; 3: 802 |
| 373 | 23,558,634 | 21,262,414 + 3,130 | not counted | rows 20,000 / 300 | 75,800 | 2: 75,457; 3: 343 |
| 383 | 108,701,525 | 101,201,126 + 21,093 | not counted | rows 20,000 / 300 | 77,300 | 2: 76,672; 3: 628 |
| 389 | 26,117,445 | 23,529,408 + 3,986 | not counted | rows 20,000 / 300 | 78,200 | 2: 77,706; 3: 494 |
| 401 | 43,892,620 | 39,605,029 + 5,811 | not counted | rows 20,000 / 300 | 80,000 | 2: 79,250; 3: 750 |
| 409 | 3,405,961 | 3,100,278 + 301 | 3,100,278 + 301 | 20,000 / 300 | 81,200 | 2: 81,071; 3: 129 |
| 419 | 7,717,279 | 7,135,175 + 618 | 7,135,175 + 618 | 20,000 / 300 | 82,700 | 2: 82,537; 3: 163 |
| 421 | 4,673,381 | 4,341,885 + 364 | 4,341,885 + 364 | 20,000 / 300 | 83,000 | 2: 82,799; 3: 201 |
| 431 | 178,004 | 157,855 + 7 | 157,855 + 7 | all | 159,360 | 2: 159,354; 3: 5; 18: 1 |
| 433 | 44,892,235 | 40,723,029 + 4,696 | not counted | rows 20,000 / 300 | 84,800 | 2: 84,383; 3: 417 |
| 439 | 8,833,675 | 8,363,606 + 612 | 8,363,606 + 612 | 20,000 / 300 | 85,700 | 2: 85,559; 3: 141 |
| 443 | 3,279,912 | 3,011,939 + 187 | 3,011,939 + 187 | 20,000 / 300 | 61,327 | 2: 61,267; 3: 60 |
| 449 | 927,154 | 804,177 + 54 | 804,177 + 54 | all | 816,273 | 2: 816,138; 3: 134; 18: 1 |
| 457 | 1,569,463 | 1,425,662 + 74 | 1,425,662 + 74 | all | 1,442,534 | 2: 1,442,474; 3: 59; 18: 1 |
| 461 | 1,243,646 | 1,132,527 + 86 | 1,132,527 + 86 | all | 1,152,307 | 2: 1,152,226; 3: 80; 18: 1 |
| 463 | 480,265 | 423,084 + 7 | 423,084 + 7 | all | 424,701 | 2: 424,696; 3: 4; 18: 1 |
| 467 | 88,795 | 78,837 + 2 | 78,837 + 2 | all | 79,303 | 2: 79,302; 18: 1 |
| 479 | 188,091 | 175,254 + 25 | 175,254 + 25 | all | 181,229 | 2: 181,154; 3: 74; 18: 1 |
| 487 | 788,281 | 719,436 + 40 | 719,436 + 40 | all | 729,156 | 2: 729,134; 3: 20; 9: 1; 18: 1 |
| 491 | 206,653 | 193,048 + 6 | 193,048 + 6 | all | 194,518 | 2: 194,499; 3: 18; 18: 1 |
| 499 | 24,874 | 21,727 + 3 | 21,727 + 3 | all | 22,474 | 2: 22,473; 18: 1 |
| 503 | 2,831 | 2,659 + 0 | 2,659 + 0 | all | 2,659 | 2: 2,657; 3: 1; 18: 1 |
| 509 | 165,102 | 151,641 + 7 | 151,641 + 7 | all | 153,419 | 2: 153,417; 3: 1; 18: 1 |
| 521 | 3,487 | 3,319 + 0 | 3,319 + 0 | all | 3,319 | 2: 3,318; 18: 1 |
| 523 | 63,168 | 59,838 + 3 | 59,838 + 3 | all | 60,621 | 2: 60,610; 3: 10; 18: 1 |
| 541 | 83,263 | 79,054 + 0 | 79,054 + 0 | all | 79,054 | 2: 79,052; 9: 1; 18: 1 |
| 547 | 10,128 | 9,355 + 0 | 9,355 + 0 | all | 9,355 | 2: 9,354; 18: 1 |
| 557 | 1,836 | 1,747 + 0 | 1,747 + 0 | all | 1,747 | 2: 1,745; 3: 1; 18: 1 |
| 563 | 2,912 | 2,797 + 0 | 2,797 + 0 | all | 2,797 | 2: 2,796; 18: 1 |
| 569 | 315 | 307 + 1 | 307 + 1 | all | 591 | 2: 590; 18: 1 |
| 571 | 384 | 363 + 0 | 363 + 0 | all | 363 | 2: 362; 18: 1 |
| 577 | 4,309 | 3,949 + 0 | 3,949 + 0 | all | 3,949 | 2: 3,948; 18: 1 |
| 587 | 185 | 182 + 0 | 182 + 0 | all | 182 | 2: 181; 18: 1 |
| 593 | 55 | 55 + 0 | 55 + 0 | all | 55 | 2: 54; 18: 1 |
| 599 | 214 | 201 + 0 | 201 + 0 | all | 201 | 2: 200; 18: 1 |
| 601 | 166 | 160 + 0 | 160 + 0 | all | 160 | 2: 159; 18: 1 |
| 607 | 97 | 93 + 0 | 93 + 0 | all | 93 | 2: 92; 18: 1 |
| 613 | 1,858 | 1,835 + 0 | 1,835 + 0 | all | 1,835 | 2: 1,833; 3: 1; 18: 1 |
| 617 | 1,443 | 1,430 + 1 | 1,430 + 1 | all | 1,738 | 2: 1,737; 18: 1 |
| 619 | 469 | 464 + 0 | 464 + 0 | all | 464 | 2: 461; 3: 2; 18: 1 |
| 631 | 180 | 176 + 0 | 176 + 0 | all | 176 | 2: 175; 18: 1 |
| 641 | 96 | 96 + 0 | 96 + 0 | all | 96 | 2: 95; 18: 1 |
| 643 | 41 | 41 + 0 | 41 + 0 | all | 41 | 2: 39; 3: 1; 18: 1 |
| 647 | 11 | 10 + 0 | 10 + 0 | all | 10 | 2: 9; 18: 1 |
| 653 | 37 | 36 + 0 | 36 + 0 | all | 36 | 2: 35; 18: 1 |
| 659 | 42 | 42 + 0 | 42 + 0 | all | 42 | 2: 40; 3: 1; 18: 1 |
| 661 | 23 | 23 + 0 | 23 + 0 | all | 23 | 2: 22; 18: 1 |
| 673 | 10 | 10 + 0 | 10 + 0 | all | 10 | 2: 9; 18: 1 |
| 677 | 2 | 2 + 0 | 2 + 0 | all | 2 | 2: 1; 18: 1 |
| 683 | 2 | 2 + 0 | 2 + 0 | all | 2 | 2: 1; 18: 1 |
| 691 | 67 | 64 + 0 | 64 + 0 | all | 64 | 2: 63; 18: 1 |
| 701 | 4 | 4 + 0 | 4 + 0 | all | 4 | 2: 3; 18: 1 |
| 709 | 18 | 18 + 0 | 18 + 0 | all | 18 | 2: 17; 18: 1 |
| 719 | 1 | 1 + 0 | 1 + 0 | all | 1 | 18: 1 |

- At the 14 sampled primes the tight base was also replayed on its own. It closes at level 18 at each.
- At 443 there are only 187 16-class orbits, and all were replayed (hence 61,327 bases). 569 and 617 hold one 16-class orbit each, which brings in $h$ bases.
- At every full-replay prime the 17-class orbits number exactly his "K-row orbits", and the bases add up: $N_{17} + h\,N_{16}$ (for example 431: $157{,}855 + 7\cdot215 = 159{,}360$).
- **Reading.** At the 43 full-replay primes this is a second, independent closure of the gate *from his level one*. Our expansion reaches every base orbit (`gate251/expand.c`, Remark L), and our cascade closes them all. What it does not check is that his list is complete (H5).

### 5.2 Census primes

Inputs. At 331–397 the rows are **his** (from `k17census_<q>.tgz`): the C1 shard `x/xs_ref.txt.xz` and his $\le16$-class lists. At 173–251 they come from **our** own $\le16$-class orbit lists, which §4 shows are equal to his. The 15-class orbits are all of his at 331–397 (81, 4, 4, 5, 1 of them) and 20 random ones at 173–251; the 14-class orbits are 3–5 random ones at 173–211 (there are none at 251). The $f=2$ and $f=3$ bases carry a repeated class, so none closes at level 2. They are expensive at small primes (about 12 bases per second at 173), so only random samples of bases were replayed. Every row passed `covcheck`, and so did all of his 16-class rows at 397, 337, 367, 379, 331 (36,701 / 66,988 / 68,447 / 94,140 / 538,717 rows).

| $q$ | input | rows | bases | closing level: bases | result |
| --- | --- | --- | --- | --- | --- |
| 173 | 300 random 16-class orbits, all bases | 300 | 25,800 | 2: 13,608; 3: 12,030; 9: 162 | all close |
| 173 | 15-class orbits (see above); 3,000 random bases | 20 | 3,000 | 3: 2,736; 9: 264 | all close |
| 173 | 3–5 random 14-class orbits; 2,000 random bases | 5 | 2,000 | 9: 2,000 | all close |
| 179 | 300 random 16-class orbits, all bases | 300 | 26,700 | 2: 18,506; 3: 8,149; 9: 45 | all close |
| 179 | 15-class orbits (see above); 3,000 random bases | 20 | 3,000 | 3: 2,868; 9: 132 | all close |
| 179 | 3–5 random 14-class orbits; 2,000 random bases | 4 | 2,000 | 9: 2,000 | all close |
| 197 | 300 random 16-class orbits, all bases | 300 | 29,400 | 2: 22,809; 3: 6,573; 9: 18 | all close |
| 197 | 15-class orbits (see above); 3,000 random bases | 20 | 3,000 | 3: 2,903; 9: 97 | all close |
| 197 | 3–5 random 14-class orbits; 2,000 random bases | 3 | 2,000 | 9: 2,000 | all close |
| 211 | 300 random 16-class orbits, all bases | 300 | 31,500 | 2: 26,065; 3: 5,422; 9: 13 | all close |
| 211 | 15-class orbits (see above); 3,000 random bases | 20 | 3,000 | 3: 2,931; 9: 69 | all close |
| 211 | 3–5 random 14-class orbits; 2,000 random bases | 3 | 2,000 | 9: 2,000 | all close |
| 251 | 300 random 16-class orbits, all bases | 300 | 37,500 | 2: 34,386; 3: 3,114 | all close |
| 251 | 15-class orbits (see above); 3,000 random bases | 20 | 3,000 | 3: 2,985; 9: 15 | all close |
| 331 | 300 random 16-class orbits, all bases | 300 | 49,500 | 2: 47,682; 3: 1,818 | all close |
| 331 | 15-class orbits (see above); 3,000 random bases | 81 | 3,000 | 3: 2,998; 9: 2 | all close |
| 331 | his C1 shard, every row | 2,121,774 | 2,367,282 | 2: 2,355,919; 3: 11,363 | all close |
| 337 | 300 random 16-class orbits, all bases | 300 | 50,400 | 2: 49,068; 3: 1,332 | all close |
| 337 | 15-class orbits (see above); 3,000 random bases | 4 | 3,000 | 3: 2,996; 9: 4 | all close |
| 337 | his C1 shard, every row | 246,403 | 260,932 | 2: 260,513; 3: 419 | all close |
| 367 | 300 random 16-class orbits, all bases | 300 | 54,900 | 2: 52,664; 3: 2,236 | all close |
| 367 | 15-class orbits (see above); 3,000 random bases | 4 | 3,000 | 3: 2,999; 9: 1 | all close |
| 367 | his C1 shard, every row | 364,244 | 396,276 | 2: 395,098; 3: 1,178 | all close |
| 379 | 300 random 16-class orbits, all bases | 300 | 56,700 | 2: 55,623; 3: 1,077 | all close |
| 379 | 15-class orbits (see above); 3,000 random bases | 5 | 3,000 | 3: 3,000 | all close |
| 379 | his C1 shard, every row | 309,130 | 330,374 | 2: 329,879; 3: 495 | all close |
| 397 | 300 random 16-class orbits, all bases | 300 | 59,400 | 2: 57,866; 3: 1,534 | all close |
| 397 | 15-class orbits (see above); 3,000 random bases | 1 | 3,000 | 3: 3,000 | all close |
| 397 | his C1 shard, every row | 51,172 | 53,536 | 2: 53,515; 3: 21 | all close |

**Tight base.** The base $(1,2,\dots,17)$ was also run alone through our cascade, at all 29 census primes and the 14 sampled clean primes (43 runs). It closes at level 18 at every one (Lemma S; no tight clause). At 191, 199, 271, 331 it is not a minimal cover (it contains a smaller one), but it is still a level-one base, and it closes.

The C1 shard is the only place in the tarball with 17-class rows of a census prime: 3,090,838 of its 3,092,723 rows have 17 classes, the rest 16. All of them close, almost all at level 2.

## 6. Coverage of the 91 primes

Legend. **L**: ledger hash and page or summary arithmetic checked (§1, §2). **T**: $\tau_{17}$ equal to ours. **O16**: his $\le16$-class orbit set reproduced exactly by our own generator. **O17**: our full 17-class orbit count, compared as an inequality with his rows. **G**: the whole gate closed by our own independent pipeline. **C**: every row of his level-one list checked as a minimal cover by our code, and his orbit counts reproduced. **R-full**: every orbit of his list replayed through our cascade, all bases close. **R-s**: a random sample replayed, all close. "—": not checked here.

| status | primes | count | route | codes |
| --- | --- | --- | --- | --- |
| **full** | 251 | 1 | census-a | L T O16 O17 G R-s |
| **full** | 269 | 1 | census-a | L T O16 O17 G |
| **full** | 431, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503, 509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601, 607, 613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691, 701, 709, 719 | 43 | clean | L C R-full Tt |
| sampled | 173 | 1 | census-a | L T O16 O17 R-s Tt |
| sampled | 179, 197, 211 | 3 | census-a | L T O16 R-s Tt |
| sampled | 331, 337, 367, 379, 397 | 5 | census-b | L C16 R-s Tt |
| sampled | 347, 349, 353, 359, 373, 383, 389, 401, 433 | 9 | clean | L C(rows) R-s Tt |
| sampled | 409, 419, 421, 439, 443 | 5 | clean | L C R-s Tt |
| not checked (ledger and page only) | 191, 193, 199, 223, 227, 229, 233, 239, 241, 257, 263, 271, 277, 281 | 14 | census-a | L T Tt |
| not checked (ledger and page only) | 283 | 1 | census-a | L Tt |
| not checked (ledger and page only) | 293, 307, 311, 313, 317 | 5 | census-b | L Tt |
| not checked (out of scope) | 31, 53, 71 | 3 | small-prime-tree | L |

Totals: full 45; sampled 23; not checked (ledger and page only) 20; not checked (out of scope) 3; 91 in all. Per-prime detail is in `computations/lonely-runner/silver/gates/results/coverage.tsv`.

- **Full** at 251 and 269 means our own level one and our own cascade, independent of his data. At the 43 clean primes it means every orbit of **his** level-one list was closed by our cascade, so it is conditional on his list being complete.
- **Sampled** means that samples of bases close under our lemmas. The $\le16$-class level one is also verified exactly where O16 is listed. The bulk of the level one (17-class rows) is not checked, except for the C1 shard at 331–397 and the inequality at 173.
- **Tt**: the tight base closes under our lemmas (level 18). **C16**: every row of his $\le16$-class lists passes `covcheck`. **C(rows)**: every row passes `covcheck`, with no orbit count (lists above $10^7$ rows).

## 7. Discrepancies and remarks

- **No discrepancy** in any number compared (§3–§5).
- **H1 wording.** His pages list "H1 LRC($m$) for every $m\le16$ (LRC(16) is OPEN; assumed by the whole $K=17$ sieve)", and his final audit (`audit/claude_audit_k17final/AUDIT.md` §5) states the theorem as conditional on $\mathrm{LRC}(m)$, $m\le16$. The paper (§5, H1) says H1 is "discharged by induction" from his $K\le16$ work. That is a statement-level difference between his own documents, not a computational one; it does not affect the gates checked here.
- **H5 is the weak point at census primes**, and the published data cannot remove it: the 17-class rows were never stored. Our 173, 251 and 269 enumerations give the necessary inequality only. A real check would need either his rows (not published) or our full cascade at each census prime (our cost model: about $63\,(q/251)^{6.6}$ CPU-h per prime for the whole pipeline).
- At clean primes the full list is published and our replay can use all of it; but completeness of that list (H5 again) is not checked: our generator is far too slow there (Knuth estimates $1.1\cdot10^{13}$ nodes at 449, $2.2\cdot10^{14}$ at 719, against his $7\cdot10^{10}$ and $9\cdot10^{11}$ with `sbdd4`).

## 8. Reproduction

Scratch layout: tarball in a fresh directory, unpacked elsewhere (`evidence_k17_final/`); scripts take paths as arguments.

1. `python3 -I summarize_silver.py EVIDENCE k17_primes.tsv OUT.json` (page arithmetic, ledger hashes).
2. `run_level1.sh WORK 173` with `LO`/`HI` ranges (256 shards, 2.3 CPU-h); `run_capped16.sh WORK p` for $p=179,197,211,251,269$.
3. `run_clean_batch.sh WORK EVIDENCE q…` (clean primes); `run_census_replays.sh WORK INPUTS` (census inputs, via `replay_orbits.sh WORK p FILE TAG`, with `BASES=n` to sample bases).
4. `python3 -I collect_results.py WORK results/` writes `results/summary.json` and `results/coverage.tsv`.
5. Tests: `python3 -m pytest -q test_silver_gates.py` (6 tests, about 15 s; set `SILVER_EVIDENCE` for the one that reads his package).

CPU used: about 7.6 CPU-h, on at most 2 cores. Full level one at 173: 2.3 h. Capped runs: 179, 197, 211 0.64 h; 251 0.64 h; 269 1.32 h. Clean replays: about 1.8 h. Census replays: about 0.75 h, including an aborted unsampled $f=3$ run at 173.
