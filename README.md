# The Multiplicative Merino–Welsh Conjecture for Multigraphs of Treewidth at Most Three

**James Kurz** · Independent Researcher · [james.kurz@gmail.com](mailto:james.kurz@gmail.com) · [ORCID 0009-0005-1784-7675](https://orcid.org/0009-0005-1784-7675)

Equality has a simple signature in the Merino–Welsh inequality for loopless, bridgeless multigraphs of treewidth at most three. Each block with edges must be a pair of parallel edges. In every other case the two orientation counts multiply to more than the square of the number of maximal spanning forests.

[Read the paper (PDF)](paper/paper.pdf) · [LaTeX source](paper/paper.tex) · [Exact verifier](verify/verify_tw3.py)

## Main theorems

For a finite multigraph $G$, the Tutte polynomial evaluations $T_G(2,0)$, $T_G(0,2)$, and $T_G(1,1)$ count acyclic orientations (with no directed cycles), totally cyclic orientations (in which every edge lies on a directed cycle), and maximal spanning forests, respectively.

- **Treewidth at most three (Theorem 1.1).** Every finite loopless, bridgeless multigraph $G$ of treewidth at most $3$ satisfies $T_G(2,0) T_G(0,2) \ge T_G(1,1)^2$, with equality if and only if every $2$-connected block of $G$ consists of two parallel edges (a digon). This extends the treewidth-$2$ theorem of Noble and Royle and the pathwidth-$3$ theorem of Ok to all partial $3$-trees with arbitrary edge multiplicities. The proof is computer-assisted and self-contained.
- **Planar duals (Corollary 1.2).** Every finite loopless, bridgeless planar multigraph whose planar dual has treewidth at most $3$ satisfies the same inequality and equality characterization.
- **Subdivision inequality (Section 6).** Proposition 6.1 records an unconditional five-line inequality $\rho(H + S) \ge \frac{16}{17}\min\{\rho(H), \rho(H + P)\}$ and its dual for connected bridgeless $H$; Corollary 6.2 notes a conditional consequence for digon/path multigraphs assuming Chen's $\rho(2K) \ge 7/4$ bound (`arXiv:2612.32558`). Theorem 1.1 does not depend on Section 6 or on external preprints.

## Reproducing the checks

The exact-integer verifier uses only Python 3's standard library (`fractions.Fraction` and arbitrary-precision integers) and runs in under 30 seconds:

```sh
./verify_all.sh
```

To skip the temporary-directory LaTeX build check, run `./verify_all.sh --no-latex`.

## Layout

- [`paper/`](paper/): Manuscript (`paper.tex` and `paper.pdf`).
- [`verify/verify_tw3.py`](verify/verify_tw3.py): Independent zero-shared-code verifier checking all two-link pairs, special links, $K_4$ torsos, closed base cores, three-terminal piece certificates, random gluing cross-checks, and negative controls.
- [`verify/lemma_checks.py`](verify/lemma_checks.py): Exact sanity checks for Proposition 6.1 and Corollary 6.2.
- [`verify/`](verify/): Exact rational/integer certificate files (`links_cert.json`, `torso_cert.json`, `pieces_stars.json.gz`, `pieces_0.json.gz`, `pieces_1.json.gz`).

## About

**Scope.** Correctness of all finite reductions rests on exact arbitrary-precision integer arithmetic in [`verify/verify_tw3.py`](verify/verify_tw3.py), which shares no code with certificate search and independently enumerates every case. The structural graph-theoretic reductions in the manuscript (minimal-counterexample link structure, smooth tree decompositions, and SPQR leaf torsos) are prose proofs.

**Authorship and AI disclosure.** I set the mathematical goals and directed the research. AI systems contributed substantially to proof exploration, certificate search, verification code, and exposition. I have not checked every line of every proof or certificate table by hand, and the manuscript has not yet undergone external human peer review. I take responsibility for the claims and welcome corrections at [james.kurz@gmail.com](mailto:james.kurz@gmail.com).

**License and citation.** Verification scripts and certificates are released under the [MIT License](LICENSE). The manuscript, figures, and documentation are released under [CC BY 4.0](paper/LICENSE.md). Citation metadata is in [CITATION.cff](CITATION.cff).
