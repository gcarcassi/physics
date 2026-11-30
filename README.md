physics
=======

Works on foundations of physics

## Building the book

All papers are chapters of one book, with shared cross-references and a single bibliography:

    python3 tools/build_book.py          # builds book/book.pdf with latexmk
    python3 tools/build_book.py --force  # rebuild from scratch

## Related work

Later and complementary work from the Assumptions of Physics project (G. Carcassi, C. A. Aidala and collaborators):

1. G. Carcassi, T. Thrien, C. A. Aidala, *Reverse Physics for Quantum Mechanics*, [arXiv:2608.27543](https://arxiv.org/abs/2608.27543).
2. G. Carcassi, C. A. Aidala, T. Thrien, *What non-additive integral for ensemble spaces?*, [arXiv:2602.01470](https://arxiv.org/abs/2602.01470).
3. G. Carcassi, R. Rozite, C. A. Aidala, *Response to "Are Hilbert Spaces Unphysical? Hardly, My Dear!"*, [arXiv:2507.09738](https://arxiv.org/abs/2507.09738).
4. G. Carcassi, M. Landini, C. A. Aidala, *Classical mechanics as the high-entropy limit of quantum mechanics*, [arXiv:2411.00972](https://arxiv.org/abs/2411.00972).
5. G. Carcassi, A. Oldofredi, C. A. Aidala, *A No-Go Theorem for ψ-ontic Models? Yes! Response to Criticisms*, [arXiv:2412.19182](https://arxiv.org/abs/2412.19182).

### How they connect

- **Determinism and reversibility ⇒ unitary evolution.** The complete derivation reaches the Schroedinger equation from irreducibility plus deterministic and reversible evolution. Paper 1 proves the same equivalence in the standard vector-space formalism, under stated background assumptions (affine evolution of mixtures, time independence). Together they approach it from both ends: from physical assumptions to the structure, and from the formalism back to the assumptions.
- **Irreducibility and the ensemble space.** The derivation distinguishes classical from quantum by what the whole says about its parts. Paper 1 puts the distinction in the ensemble space: classical ensembles decompose uniquely into pure states, quantum ones in infinitely many ways. Paper 2 builds on this view, representing ensembles by non-additive measures that are additive exactly in the classical (simplex) case, and asks which integral recovers expectation values. It reports that neither the Sugeno nor the Choquet integral does, so this is open.
- **Measurement.** The derivation treats measurement as a non-deterministic process that the deterministic and reversible evolution cannot describe. Paper 1 describes nonselective projective measurement as Lindblad equilibration, which is consistent with that split, since it is an open, non-unitary process.
- **Classical limit.** The derivation gets classical and quantum mechanics as parallel specializations (infinitesimal reducibility and irreducibility). Paper 4 gets the classical one as the high-entropy limit of the quantum one, as non-relativistic mechanics follows from relativity at low velocity. These do not conflict, but how the two pictures meet has not been worked out here.
- **Realist models and mixtures.** Paper 5 argues that models treating mixtures as classical probability distributions over ontic states cannot reproduce quantum statistical mechanics, which supports the same point: quantum mixtures are not classical mixtures. Paper 3 defends the claim that Hilbert spaces have unphysical features, concerning how coordinate transformations act on states, and is more peripheral to the derivation.

These are connections noticed while reading the abstracts and, for papers 1, 2, 3, 4 and 5, the main text; none has been checked line by line against the derivation.
