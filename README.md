physics
=======

Works on foundations of physics: the papers and notes of Gabriele Carcassi, with co-authors credited in each chapter of the book.

## Building the book

All papers are chapters of one book, with shared cross-references and a single bibliography:

    python3 tools/build_book.py          # builds book/book.pdf with latexmk
    python3 tools/build_book.py --force  # rebuild from scratch

## The tiny edition

A condensed edition of the book for quick reading: 9pt type, narrow margins, supporting arguments (rationales, justifications, proofs) in footnotesize and a two-column bibliography, with shorter linking text and a condensed introduction. It is 48 pages (the full book is 96) and keeps every proposition, label and cross-reference. Each chapter has a `tiny_` copy next to the original (`2015CompleteDerivation/tiny_completeDerivation.tex`, ...) together with `book/tiny_book.tex`, `book/tiny_preamble.tex` and `book/tiny_references.tex`.

    python3 tools/build_book.py --tiny           # builds book/tiny_book.pdf (or: make tiny)
    python3 tools/book_graph.py --tiny --stats   # the graph of the tiny edition

The tiny edition also cites some further reading that the full book does not, listed below under "Discrete models and measurement". Edits to the full text are not copied into the `tiny_` files automatically.

## The book as a graph

![fig](book/graph.svg)

`tools/book_graph.py` reads the book's LaTeX source and builds a graph of it: parts, chapters, sections and every theorem-like statement (assumptions, propositions, theorems), with the references between them. It uses only the standard library, apart from `latexmk` for the PDF.

    make graph                                   # JSON, Graphviz and a PDF map in build/graph/
    python3 tools/book_graph.py --stats          # counts, cross-chapter links, problems found
    python3 tools/book_graph.py --selftest

Edges are read off the text and nothing is inferred: `ref` (a `\ref` within a chapter), `xref` (a `\ref` into another chapter) and `cites` (a `\cite`). A reference inside a justification, proof or rationale is charged to the statement it supports, so "proposition P refers to Q" means P's justification uses Q; a reference in the linking text of `book/book.tex` is charged to the chapter. It also reports undefined references, duplicate labels and missing bibliography entries. The design follows `oai_tree.py` from the [openai_math_yang_mills](https://github.com/brentharts/openai_math_yang_mills) fork (a tree of categories read from the source files, every edge traceable to a line of text, a JSON graph, and a document that lists the problems), but it does not reuse that code, which is built around Lean statements and sympy.

## Related work

Later and complementary work from the Assumptions of Physics project (G. Carcassi, C. A. Aidala and collaborators):

1. G. Carcassi, T. Thrien, C. A. Aidala, *Reverse Physics for Quantum Mechanics*, [arXiv:2608.27543](https://arxiv.org/abs/2608.27543).
2. G. Carcassi, C. A. Aidala, T. Thrien, *What non-additive integral for ensemble spaces?*, [arXiv:2602.01470](https://arxiv.org/abs/2602.01470).
3. G. Carcassi, R. Rozite, C. A. Aidala, *Response to "Are Hilbert Spaces Unphysical? Hardly, My Dear!"*, [arXiv:2507.09738](https://arxiv.org/abs/2507.09738).
4. G. Carcassi, M. Landini, C. A. Aidala, *Classical mechanics as the high-entropy limit of quantum mechanics*, [arXiv:2411.00972](https://arxiv.org/abs/2411.00972).
5. G. Carcassi, A. Oldofredi, C. A. Aidala, *A No-Go Theorem for ψ-ontic Models? Yes! Response to Criticisms*, [arXiv:2412.19182](https://arxiv.org/abs/2412.19182).

### Arrow of time and irreversibility

6. M. Castagnino, O. Lombardi, L. Lara, *The Global Arrow of Time as a Geometrical Property of the Universe*, Foundations of Physics 33(6), 877-912 (2003).
7. I. Wolfson, *Quantum Inaccessibility*, [arXiv:2511.03843](https://arxiv.org/abs/2511.03843).

Both are cited in the derivation (the "Time" paragraph of the infinitesimal reducibility rationale, and the Discussion). Deterministic and reversible evolution cannot define time or an arrow of time, so the book leaves this to another kind of process. Paper 6 defines a global arrow from spacetime geometry alone, without entropy (only the abstract was available when this was written). Paper 7 keeps the dynamics time-symmetric and places irreversibility in the loss of operational access to microstates, which resembles the derivation's unstated part; it is a preprint, and its resolution scale is an adopted operational one, not a sharp fundamental cutoff.

### OpenAI math release (context only)

Manuscripts from the [OpenAI math release](https://github.com/openai/math) ([fork with a physics guide](https://github.com/brentharts/openai_math_yang_mills)), cited in the Discussion of the derivation and in the bibliography. The release describes its manuscripts as raw research data and not all are formally verified, so they are cited as context, not as support. Entry numbers are those of the release's `CONTENTS.md`; summaries were read, not the papers.

8. [267] OpenAI, [Bose-Einstein condensation at positive temperature in the dilute hard-sphere gas](https://github.com/openai/math/blob/main/preprints/Bose-Einstein-condensation-at-positive-temperature-in-the-dilute-hard-sphere-gas-October-5-2026/positive-temperature-hard-spheres.pdf). Cited next to the remark that the classical assumption fails for Bose-Einstein condensates.
9. [364] OpenAI, [The Boltzmann-Grad limit for stable radial potentials on regular kinetic intervals](https://github.com/openai/math/blob/main/preprints/The-Boltzmann-Grad-limit-for-stable-radial-potentials-on-regular-kinetic-intervals-September-23-2026/paper.pdf).
10. [363] OpenAI, [Nonuniqueness with local conservation for the hard-sphere Boltzmann equation](https://github.com/openai/math/blob/main/preprints/Nonuniqueness-with-local-conservation-for-the-hard-sphere-Boltzmann-equation-October-5-2026/paper.pdf). Papers 9 and 10 are cited with the arrow of time: kinetic theory derives an irreversible equation from reversible dynamics.
11. [144] OpenAI, [A smooth three-torus diffeomorphism with simple Lebesgue spectrum](https://github.com/openai/math/blob/main/preprints/A-smooth-three-torus-diffeomorphism-with-simple-Lebesgue-spectrum-September-23-2026/paper.pdf).
12. [145] OpenAI, [Rokhlin's multiple-mixing problem for one transformation](https://github.com/openai/math/blob/main/preprints/Rokhlins-multiple-mixing-problem-for-one-transformation-September-23-2026/paper.pdf).
13. [146] OpenAI, [Positive Metric Entropy for the Standard Map at Large Parameters](https://github.com/openai/math/blob/main/preprints/Positive-Metric-Entropy-for-the-Standard-Map-at-Large-Parameters-September-23-2026/paper.pdf). Papers 11 to 13 are results on invertible measure-preserving maps, which is how the derivation describes deterministic and reversible evolution.
14. [362] OpenAI, [Global classical solutions of the three-dimensional relativistic Vlasov-Maxwell system](https://github.com/openai/math/blob/main/preprints/Global-classical-solutions-of-the-three-dimensional-relativistic-Vlasov-Maxwell-system-September-23-2026/paper.pdf). Distributions over relativistic phase space evolving under their own fields.

In the book graph these appear as yellow note nodes that link to the release. Only the links are used; none of the release is copied here. These connections are thematic: none of these results is used in the derivation.

### Discrete models and measurement (tiny edition only)

15. S. Seifnashri, S.-H. Shao, *Non-Invertible Quantum Cellular Automata I: Microscopic Definition of Non-Invertible Symmetries*, [arXiv:2611.22928](https://arxiv.org/abs/2611.22928).
16. E. Grandjean, T. Grente, *Descriptive complexity for minimal time of cellular automata*, [arXiv:1902.05720](https://arxiv.org/abs/1902.05720).
17. W. Holdhusen, B. M. McAmis, A. Rahmani, *Classical Cellular Automaton for Measurement-Only Entanglement Transitions*, [arXiv:2609.28743](https://arxiv.org/abs/2609.28743).
18. D. A. Bailey, K. A. Lindsey, *A Game of Life on Penrose tilings*, [arXiv:1708.09301](https://arxiv.org/abs/1708.09301).
19. S. Mukherjee, J. R. Hance, *Limits of Absoluteness of Observed Events in Timelike Scenarios: A No-Go Theorem*, [arXiv:2510.26562](https://arxiv.org/abs/2510.26562).

Cellular automata are deterministic local evolutions, and the invertible ones are deterministic and reversible evolutions of a discrete state space. Paper 15 treats the non-invertible quantum ones as locality-preserving channels, which sit outside the class where, by paper 1, deterministic and reversible evolution is unitary. Paper 17 reproduces a measurement-only qubit chain with a classical automaton, which bears on measurement as a process separate from unitary evolution. Papers 16 and 18 are peripheral (logical characterizations of real-time automata; automata on quasiperiodic tilings). Paper 19 is a Wigner's-friend-type no-go result; the tiny edition notes only that it is compatible with reading the state as a description relative to what is accessible. These links are thematic and have not been checked against the derivation. The abstracts were read, not the full texts. Wolfson (*Quantum Inaccessibility*, [arXiv:2511.03843](https://arxiv.org/abs/2511.03843)) is already item 7.

### How they connect

- **Determinism and reversibility ⇒ unitary evolution.** The complete derivation reaches the Schroedinger equation from irreducibility plus deterministic and reversible evolution. Paper 1 proves the same equivalence in the standard vector-space formalism, under stated background assumptions (affine evolution of mixtures, time independence). Together they approach it from both ends: from physical assumptions to the structure, and from the formalism back to the assumptions.
- **Irreducibility and the ensemble space.** The derivation distinguishes classical from quantum by what the whole says about its parts. Paper 1 puts the distinction in the ensemble space: classical ensembles decompose uniquely into pure states, quantum ones in infinitely many ways. Paper 2 builds on this view, representing ensembles by non-additive measures that are additive exactly in the classical (simplex) case, and asks which integral recovers expectation values. It reports that neither the Sugeno nor the Choquet integral does, so this is open.
- **Measurement.** The derivation treats measurement as a non-deterministic process that the deterministic and reversible evolution cannot describe. Paper 1 describes nonselective projective measurement as Lindblad equilibration, which is consistent with that split, since it is an open, non-unitary process.
- **Classical limit.** The derivation gets classical and quantum mechanics as parallel specializations (infinitesimal reducibility and irreducibility). Paper 4 gets the classical one as the high-entropy limit of the quantum one, as non-relativistic mechanics follows from relativity at low velocity. These do not conflict, but how the two pictures meet has not been worked out here.
- **Realist models and mixtures.** Paper 5 argues that models treating mixtures as classical probability distributions over ontic states cannot reproduce quantum statistical mechanics, which supports the same point: quantum mixtures are not classical mixtures. Paper 3 defends the claim that Hilbert spaces have unphysical features, concerning how coordinate transformations act on states, and is more peripheral to the derivation.

These connections come from reading abstracts and summaries of the papers, not from checking each against the derivation line by line.
