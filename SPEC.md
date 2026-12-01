# MutCheck Specification

## 1. Overview

MutCheck accepts a reference coding DNA sequence and an experimental coding DNA sequence. It compares the sequences to identify nucleotide substitutions and analyze the effect on translated codons.

The initial release is a small Streamlit application backed by pure Python analysis functions. A browser interface will collect input and display tabular results.

## 2. Functional requirements

### FR-1: Sequence normalization

The application must normalize each input before validation and analysis:

- trim leading and trailing whitespace;
- remove internal whitespace (including spaces and line breaks); and
- convert lowercase letters to uppercase.

Normalization must not silently remove characters other than whitespace.

### FR-2: Input validation

The application must reject input that:

- is empty after whitespace is removed;
- contains characters other than `A`, `T`, `G`, and `C` after normalization;
- has a length different from the other sequence; or
- is not divisible by 3.

The interface accepts raw DNA sequences only. FASTA headers, labels, FASTA-style annotations, and any other non-DNA text are invalid. Lowercase letters and whitespace are accepted because they are normalized before validation.

Users must provide both sequences as aligned 5'-to-3' coding-strand DNA sequences in the correct reading frame, starting at a codon boundary. Equal sequence lengths and lengths divisible by 3 are necessary structural checks, but they do not establish that the user supplied sequences in a correct biological reading frame. MutCheck does not perform sequence alignment or reading-frame detection.

For each error, the application must display a clear message that identifies the affected sequence and reason. Validation must stop analysis and must not display partial mutation results.

### FR-3: Nucleotide substitution detection

For every position where the normalized sequences differ, the system must report:

- 1-based nucleotide position;
- reference nucleotide;
- experimental nucleotide;
- reference codon;
- experimental codon; and
- codon index (1-based).

The system does not report insertions or deletions.

### FR-4: Codon translation

The system must translate complete triplets using the standard genetic code. Both sequences must be length-multiple-of-3, so incomplete trailing codons are not accepted.

Amino-acid output should use three-letter abbreviations. Stop codons should use `STOP` consistently.

### FR-5: Amino-acid change detection

Amino-acid changes must be reported once per changed codon. A changed codon is included even when its nucleotide difference is synonymous. For each changed codon, the system must identify:

- codon index, 1-based;
- reference codon;
- experimental codon;
- reference amino acid;
- experimental amino acid; and
- exactly one of four change classifications.

Classifications are:

- **Synonymous**: both codons encode the same amino acid, including amino-acid-to-amino-acid changes caused by different codons and stop-to-stop changes;
- **Missense**: an amino-acid codon changes to another amino-acid codon;
- **Nonsense**: an amino-acid codon changes to `STOP`;
- **Stop-loss**: `STOP` changes to an amino-acid codon.

Codons that are identical in both sequences are not mutations and are not reported. Amino-acid output uses only three-letter abbreviations and `STOP`; one-letter abbreviations are not used.

Codon translation identifies a local codon change only. It does not predict protein function, biological activity, pathogenicity, or the full consequences of premature stop codons. It does not determine nonsense-mediated decay, transcript stability, protein truncation severity, or downstream effects.

### FR-6: Sequence identity

Sequence identity must be calculated as:

`100 × number of identical nucleotide positions / sequence length`

The result must be shown as a percentage with a precision of 2 decimal places. If there are no differences, identity is 100.00%. Length 0 is rejected, so division by zero is not possible.

### FR-7: Results presentation

The interface must clearly separate:

- normalized sequence summary;
- sequence identity;
- nucleotide substitution table; and
- amino-acid/codon change summary.

Invalid input must produce an error without mutation results.

## 3. Non-functional requirements

- The core analysis module must be independent of Streamlit so it can be unit tested.
- The implementation must prioritize readability and deterministic behavior over optimization.
- The interface must be usable without account setup or external services.
- Test data and test names must be biologically and technically understandable.

## 4. Scope

### Included

- equal-length nucleotide substitutions;
- whitespace/case normalization;
- standard genetic-code translation;
- synonymous, missense, nonsense, and stop-loss classification;
- sequence identity; and
- clear input errors.

### Excluded

- insertions;
- deletions;
- sequence alignment or indel detection;
- reading-frame detection or correction;
- frameshift analysis;
- multiple reading-frame selection;
- FASTA headers and parsed FASTA metadata;
- alternative genetic codes (for example, mitochondrial code); and
- protein-function prediction, pathogenicity, clinical significance, or disease prediction.

## 5. Technology stack

- Python 3.11 or newer;
- Streamlit for the browser interface;
- pytest for unit testing; and
- standard-library or explicitly declared minimal dependencies only.

Suggested development layout:

```text
mutcheck/
  __init__.py
  analysis.py
  genetic_code.py
streamlit_app.py
tests/
README.md
SPEC.md
AGENTS.md
```

The layout may be adjusted if a simpler equivalent remains readable.

## 6. Acceptance criteria

- Valid lowercase sequences are normalized and analyzed successfully.
- Whitespace-only or empty input produces a clear error.
- Invalid nucleotide characters are rejected and shown in a normalized user-facing message.
- Unequal-length sequences produce an equal-length validation error.
- Sequences whose lengths are not divisible by 3 produce a codon-boundary length error.
- Raw FASTA headers or annotations are rejected as invalid DNA text.
- The application does not claim to validate or establish a biological reading frame.
- A substitution table uses 1-based nucleotide positions and 1-based codon indices.
- A synonymous substitution is identified correctly.
- A missense substitution is identified correctly.
- A nonsense substitution is identified correctly.
- A stop-loss substitution is identified correctly.
- Sequence identity is calculated exactly and rounded to 2 decimal places.
- No analysis occurs when validation fails.
- Core functions pass pytest tests independently of the Streamlit interface.

## 7. Planned test cases

Tests should cover at least:

- lowercase and whitespace normalization;
- empty input;
- invalid characters;
- unequal lengths;
- sequence length not divisible by 3;
- equal identity;
- no differences;
- synonymous codon change;
- missense codon change;
- nonsense codon change;
- stop-loss codon change;
- stop-to-stop change;
- a sequence with multiple substitutions across codons; and
- no substitutions.

## 8. Finalized planning decisions

- Amino-acid names use three-letter abbreviations only; stop codons use `STOP`; one-letter codes are out of scope.
- Synonymous codon changes are included in the amino-acid/codon results.
- Every nucleotide substitution appears as a separate result row. Amino-acid/codon changes appear once per changed codon.
- Nucleotide positions and codon indices use 1-based numbering.
- Input accepts raw DNA text only. Lowercase letters and whitespace are normalized, while FASTA headers and annotations are not supported.
- Equal length and divisibility by three are structural validation checks, not biological reading-frame checks. Users are responsible for supplying aligned, 5'-to-3' coding-strand DNA sequences beginning at a codon boundary and in the correct reading frame.
- Exactly four mutation classifications are used: synonymous, missense, nonsense, and stop-loss. Identical codons are not reported as mutations.
- Translation is educational and descriptive only; it does not predict actual protein function or the full consequences of premature stop codons.
