# AGENTS.md — Development Guidelines

## Project intent

MutCheck is an undergraduate software engineering portfolio project. Changes must remain small, readable, and easy to explain. Correctness and testability matter more than abstractions or early optimization.

Do not implement the application while this planning-only request is active. Future implementation should begin from the requirements in `SPEC.md`.

## Core constraints

- Use Python 3.11 or newer.
- Use Streamlit for the user interface.
- Use pytest for automated testing.
- Keep the core mutation-analysis logic independent of Streamlit.
- Do not add sequence alignment, indels, frameshift prediction or correction, reading-frame detection, FASTA parsing, alternative genetic codes, protein-function prediction, or pathogenicity features.
- Do not interpret mutations clinically or predict the full biological consequences of stop-codon changes.
- Prefer standard-library modules and minimal dependencies.

## Coding conventions

- Follow PEP 8 formatting.
- Use descriptive, snake_case function and variable names.
- Use type hints for public functions and data structures.
- Keep functions focused on one responsibility.
- Prefer immutable records or simple data classes for structured results.
- Avoid unnecessary inheritance, metaprogramming, and framework-specific logic in core modules.
- Use constants for the standard genetic code and stop-codon representation.
- Raise or return explicit validation errors; do not rely on uncaught exceptions for user input.
- Normalize input once at the boundary and keep core functions consistent about accepting normalized sequences.
- Position numbering in public results must be 1-based unless explicitly documented otherwise.

## Suggested implementation structure

- `mutcheck/analysis.py`: validation, comparison, classification, and identity functions.
- `mutcheck/genetic_code.py`: standard genetic code mapping and stop codon definitions.
- `streamlit_app.py`: input widgets and result presentation.
- `tests/`: pytest unit tests.

A package layout is preferred for testability, but a simpler equivalent is acceptable if it remains clear.

## Validation rules

- Trim whitespace and convert input to uppercase.
- Remove internal whitespace only if it is whitespace; never silently remove arbitrary characters.
- Accept lowercase input and normalize it to uppercase.
- Accept only `A`, `T`, `G`, and `C` after whitespace normalization.
- Require both sequences to be non-empty.
- Require equal sequence lengths.
- Require each length to be divisible by 3.
- Reject invalid characters with a message naming the invalid character set or characters.

## Mutation analysis rules

- Accept raw sequence text only; do not add FASTA parsing or header support.
- Compare sequences at identical 1-based nucleotide positions.
- Divide sequences into 3-base codons starting at position 1.
- Assume input has been supplied as aligned, 5'-to-3' coding-strand DNA in the correct reading frame at a codon boundary. Equal lengths divisible by three do not prove the reading frame.
- Report every nucleotide substitution in its own result row.
- Report amino-acid/codon changes once per changed codon, even if the codon has multiple nucleotide substitutions.
- Use only three-letter amino-acid abbreviations and `STOP`.
- Use exactly these four classifications:
  - synonymous = same amino acid or stop-to-stop;
  - missense = amino acid to a different amino acid;
  - nonsense = amino acid to `STOP`;
  - stop-loss = `STOP` to amino acid.
- Do not report identical codons as mutations.
- Report only substitutions; never infer a deletion or insertion.
- Sequence identity is identical positions divided by sequence length, rounded to 2 decimal places.
- Codon translation must not be described or implemented as protein-function or pathogenicity prediction.

## Testing requirements

- Add pytest tests for every public core function.
- Test invalid input as behavior, not only implementation details.
- Include known-codon examples for synonymous, missense, nonsense, and stop-loss mutations.
- Test sequence identity at 100%, 0%, and intermediate values.
- Test lowercase normalization and whitespace handling.
- Test both directions and all stop-codon changes where practical.
- Keep tests independent of network access and Streamlit runtime behavior.
- A core test suite should run with `pytest` from the repository root.
- Do not use random-only test cases for mutation classification; include stable biological examples.

## Streamlit guidelines

- Keep widgets and layout simple.
- Disable or avoid partial analysis while validation is failing.
- Show validation errors above results.
- Render sequence identity and tables clearly.
- Avoid overly technical implementation jargon in the UI.
- Keep all scientific calculations in the core module, not in Streamlit callbacks.

## Documentation requirements

- Update `README.md` for project purpose or setup changes.
- Update `SPEC.md` for requirement or scope changes.
- Document assumptions that affect scientific interpretation.
- Add run and test instructions only after the implementation is ready, rather than documenting unsupported commands.

## Git and review practices

- Use small, focused commits.
- Keep planning-only changes separate from application implementation commits.
- Review changes for scope creep, especially alignment or pathogenicity features.
- Ensure no credentials or biological datasets requiring access controls are committed.

## Definition of done for future implementation

- All acceptance criteria in `SPEC.md` are covered by implementation or explicitly resolved.
- pytest passes from the repository root.
- Streamlit starts locally and displays validation and result states.
- Core mutation logic has no UI dependencies.
- README and specification remain consistent with delivered behavior.
