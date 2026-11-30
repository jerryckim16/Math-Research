# Lonely runners with bounded speeds (draft)

`main.tex` is a short paper draft (amsart) on the general-$n$ Lonely Runner results
of this repository: Theorem P (pairing with one prime), Theorem A ($v_n \le 1.93n$ for
every $n$, via Dusart's explicit prime-gap theorem), Theorem B ($v_n \le 1.98n$ for
every $n$, with fractional hitting certificates), the computed dense window
$[1, 2n]$ for $n \le 128$, and the limits of the method. `summary.md` is a one-page
plain-language summary.

## Build

The paper uses only standard packages (`amsart`, `amssymb`, `booktabs`, `geometry`,
`hyperref`) and an inline bibliography, so no BibTeX run is needed:

```
cd papers/general-n
pdflatex main.tex
pdflatex main.tex     # second run resolves cross-references
```

`latexmk -pdf main.tex` also works. The draft has not been compiled yet: the session
that wrote it had no TeX installation, so it was only checked statically (balanced
braces and environments, every `\ref` and `\cite` defined).

## Sources

Every statement is taken from the reviewed notes, with the same hypotheses and
evidence labels:

| paper | note |
| --- | --- |
| Lemmas 2.1, 2.2 (divisibility, coprime pair) | `notes/lonely-runner/general-n.md` §1 (Lemmas A, B) |
| Lemmas 3.1, 3.2, Theorem 3.3 | `notes/lonely-runner/general-n-all.md` §2 (Lemma P, Lemma P⁺, Theorem P) |
| Propositions 4.1, 4.2, Theorem 4.3, Corollary 4.4 | `general-n-all.md` §3–5 (Dusart, Theorem A, Corollary P2) |
| Lemmas 5.1, 5.2 (fractional hitting, branching) | `notes/lonely-runner/general-n-window.md` §1 (Lemmas F, F′) |
| Lemma 5.4 (matching criterion) | `notes/lonely-runner/general-n-explicit.md` §2 (Lemmas C, C′) |
| Theorem 5.9 ($1.98n$) and the computed results of §5 | `general-n-window.md` §2–4, `general-n.md` §3.3 |
| §6 (obstruction, strict form) | `general-n-window.md` §5–6 |

Code and data are under `computations/lonely-runner/generaln/` and
`computations/lonely-runner/generaln/all/`; §5 of the paper lists the files.

## Open items before circulation

- Compile with `pdflatex` and fix any errors; confirm the theorem numbers in the
  table above against the PDF.
- Add the author list.
- Complete the two bibliography entries whose titles are given as descriptions
  (Rosenfeld; Trakulthongchai), and confirm the Perarnau–Serra survey title and
  Pomerance's journal details.
