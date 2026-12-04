# MutCheck Specification

## 1. Overview

MutCheck compares a reference coding DNA sequence with an experimental coding DNA sequence to identify nucleotide substitutions and their codon-level effects.

## 2. Functional requirements

### FR-1: Sequence normalization

Normalize each input by trimming whitespace, removing internal whitespace, and converting lowercase letters to uppercase. Do not silently remove any characters other than whitespace.

### FR-2: Input validation

Reject input that is empty, contains characters other than `A`, `T`, `G`, and `C`, has a length different from the other sequence, or is not divisible by 3. Display a clear sequence-specific error and stop before partial results.

Accept raw DNA text only. FASTA headers and annotations are unsupported. Users must supply aligned 5'-to-3' coding-strand DNA sequences in the correct reading frame, starting at a codon boundary. Equal length and divisibility by three are structural checks; they do not prove a biologically correct reading frame. The application will not detect or correct reading frames.

### FR-3: Nucleotide substitutions

Report every differing nucleotide separately with a 1-based nucleotide position, reference and experimental nucleotide, 1-based codon index, and reference and experimental codon.

### FR-4: Codon translation

Translate complete codons using the standard genetic code. Amino acids use three-letter abbreviations and stop codons use `STOP`.

### FR-5: Codon classifications

Report amino-acid/codon changes once per changed codon:

- **Synonymous**: same amino acid or stop-to-stop;
- **Missense**: amino acid to different amino acid;
- **Nonsense**: amino acid to `STOP`;
- **Stop-loss**: `STOP` to amino acid.

Identical codons are not mutations and are not reported. Codon translation does not predict protein function, pathogenicity, or the full consequences of premature stop codons.

### FR-6: Sequence identity

Calculate identity as $100 \times \text{identical nucleotide positions} / \text{sequence length}$ and display it rounded to two decimal places.

## 3. Scope

Included: substitution detection, whitespace/case normalization, standard genetic-code translation, four classifications, sequence identity, and clear validation.

Excluded: insertions, deletions, alignment, reading-frame detection or correction, frameshifts, FASTA parsing, alternative genetic codes, protein-function prediction, pathogenicity, and clinical prediction.

## 4. Technology stack

- Python 3.11 or newer
- Streamlit
- pytest
- Standard-library or minimal dependencies

## 5. Project layout

```text
mutcheck/
  __init__.py
  analysis.py
  genetic_code.py
  display.py
streamlit_app.py
requirements.txt
pyproject.toml
tests/
  test_analysis.py
  test_display.py
  test_genetic_code.py
  test_smoke.py
README.md
SPEC.md
AGENTS.md
.gitignore
```

## 6. Acceptance criteria

- Raw lowercase and whitespace sequences normalize successfully.
- Empty, invalid, unequal-length, and incomplete-codon inputs produce clear errors.
- FASTA headers are rejected as invalid DNA text.
- Nucleotide positions and codon indices use 1-based numbering.
- Synonymous, missense, nonsense, and stop-loss changes are distinguishable.
- Amino-acid/codon changes are reported once per changed codon.
- Sequence identity uses the specified formula and two-decimal precision.
- The Streamlit interface opens and smoke tests pass.
