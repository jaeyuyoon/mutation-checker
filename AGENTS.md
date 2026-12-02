# AGENTS.md — Development Guidelines

## Project intent

MutCheck is an undergraduate software engineering portfolio project. Keep changes small, readable, testable, and easy to explain. Prefer correctness and clarity over abstractions or optimization.

## Core constraints

- Use Python 3.11 or newer.
- Use Streamlit for the interface and pytest for testing.
- Keep mutation-analysis logic separate from Streamlit.
- Do not implement alignment, indels, frameshift or reading-frame detection, FASTA parsing, alternative genetic codes, protein-function prediction, or pathogenicity features.
- Do not interpret mutations clinically or predict the full consequences of stop-codon changes.
- Prefer the standard library and minimal dependencies.

## Coding conventions

- Follow PEP 8.
- Use descriptive snake_case names and type hints on public functions.
- Keep functions small and focused.
- Prefer simple data classes or dictionaries over unnecessary abstractions.
- Use constants for codon and stop-codon definitions.
- Normalize input once at the application boundary.
- Use 1-based numbering in public nucleotide and codon results.

## Validation rules

- Trim outer and internal whitespace and convert lowercase letters to uppercase.
- Reject empty input and characters other than `A`, `T`, `G`, and `C` after normalization.
- Require equal sequence lengths and lengths divisible by three.
- Reject FASTA headers and other non-DNA text.
- Assume users provide aligned, 5'-to-3' coding-strand DNA at a codon boundary in the correct reading frame.

## Mutation analysis rules

- Report each nucleotide substitution separately.
- Report amino-acid/codon changes once per changed codon.
- Use three-letter amino-acid abbreviations and `STOP`.
- Use exactly four classifications:
  - synonymous: same amino acid or stop-to-stop;
  - missense: amino acid to a different amino acid;
  - nonsense: amino acid to `STOP`;
  - stop-loss: `STOP` to amino acid.
- Do not report unchanged codons as mutations.
- Calculate sequence identity as $100 \times \text{number of identical nucleotide positions} / \text{sequence length}$, rounded to two decimal places.
- Do not describe codon translation as protein-function or pathogenicity prediction.

## Testing requirements

- Use pytest for core and smoke tests.
- Keep tests independent of Streamlit runtime behavior where possible.
- Cover normalization, validation, identity, and each mutation class during implementation.
- Include stable known-codon examples rather than only randomized test data.

## Streamlit guidelines

- Keep the UI small and readable.
- Display validation errors before results.
- Keep scientific calculations in core modules, not callbacks.

## Definition of done

- Acceptance criteria in `SPEC.md` are implemented or intentionally documented as future scope.
- `pytest` passes from the repository root.
- `streamlit run streamlit_app.py` starts locally.
- Core mutation logic has no Streamlit dependencies.
