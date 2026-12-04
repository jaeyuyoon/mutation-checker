# MutCheck

MutCheck is a lightweight DNA mutation analysis application for wet-lab researchers and biology students. It compares two equal-length coding DNA sequences, reports every nucleotide substitution, and classifies each changed codon using the standard genetic code.

This project is educational and is not intended for clinical diagnosis or pathogenicity prediction.

## Features

- Normalizes input by removing whitespace and line breaks and converting lowercase letters to uppercase.
- Validates input and shows clear, sequence-specific error messages before any results.
- Translates all 64 codons with the standard genetic code (three-letter amino-acid names and `STOP`).
- Reports each nucleotide substitution with its 1-based position, 1-based codon index, and reference and experimental codons.
- Reports each changed codon once and classifies it as one of the following:
  - **synonymous**: same amino acid, or stop to stop;
  - **missense**: one amino acid to a different amino acid;
  - **nonsense**: amino acid to `STOP`;
  - **stop-loss**: `STOP` to an amino acid.
- Calculates sequence identity as `100 × identical positions / length`, rounded to two decimals.
- Provides a Streamlit interface with the following:
  - a short description and the essential input assumptions, with detailed instructions in a collapsible **How to use MutCheck** section;
  - **Analyze** and **Load Example** buttons directly below the input fields;
  - summary metrics;
  - a highlighted view of both normalized sequences, with a legend; and
  - separate tables for substitutions and codon changes.

## Target users

- Undergraduate and graduate biology students;
- Wet-lab researchers seeking a simple substitution comparison; and
- Students building a small, testable Python portfolio project.

## Project structure

```text
mutcheck/
  analysis.py        # normalization, validation, substitutions, classification, identity
  genetic_code.py    # standard genetic code (64 codons) and translate_codon()
  display.py         # HTML formatting for the highlighted-sequence view
streamlit_app.py     # user interface only; no scientific logic
tests/
  test_analysis.py   # core analysis tests
  test_display.py    # highlighted-sequence formatting tests
  test_genetic_code.py
  test_smoke.py      # project structure and headless Streamlit app tests
pyproject.toml       # pytest configuration
requirements.txt
```

The `mutcheck` package does not depend on Streamlit. `display.py` only formats results the analysis has already computed; it contains no mutation logic.

## Prerequisites

- Python 3.11 or newer;
- `pip`; and
- macOS, Linux, or Windows.

## Installation

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## Run the application

```bash
streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit (usually <http://localhost:8501>).

1. Paste a reference and an experimental sequence, or click **Load Example**. This fills in `ATGGAACTG` and `ATGCAACTG`, which you can edit before analyzing.
2. Click **Analyze**.
3. Review the results, which appear in this order:
   - **Summary:** length, substitutions, changed codons, identity, and a count for each classification.
   - **Highlighted sequences:** both normalized sequences grouped into codons. Each changed nucleotide is highlighted in both rows and marked with `*` underneath, so differences don't rely on color alone. Each row is labeled with the 1-based position of its first nucleotide. Long sequences wrap into rows of 15 codons, and the box scrolls horizontally on narrow screens instead of widening the page.
   - **Nucleotide substitutions** and **Codon changes** tables.

Detailed input rules are in the collapsed **How to use MutCheck** section. If the input is invalid, only an error message is shown.

## Run tests

```bash
pytest
```

The suite covers normalization, validation, all 64 codons, each classification, sequence identity, and sequence highlighting. Headless Streamlit tests check the collapsed instructions, **Load Example** (including editing the loaded sequences), the highlighted view, and long-sequence layout.

## Usage examples

### Example 1: Single missense substitution (the built-in example)

Click **Load Example** to fill in these sequences:

```text
Reference:    ATGGAACTG
Experimental: ATGCAACTG
```

Expected results:

| Metric | Value |
|---|---|
| Length | 9 nt |
| Substitutions | 1 |
| Changed codons | 1 |
| Identity | 88.89% (8/9) |

| Position (nt) | Reference nt | Experimental nt | Codon | Reference codon | Experimental codon |
|---|---|---|---|---|---|
| 4 | G | C | 2 | GAA | CAA |

| Codon | Reference codon | Experimental codon | Reference amino acid | Experimental amino acid | Classification |
|---|---|---|---|---|---|
| 2 | GAA | CAA | Glu | Gln | missense |

Highlighted sequences (the changed `G`/`C` at position 4 is highlighted in both rows):

```text
Ref 1  ATG GAA CTG
Exp 1  ATG CAA CTG
           *
```

### Example 2: All four classifications

Spaces and lowercase are allowed and are removed or converted before analysis:

```text
Reference:    ATG GAA GAA CAA TAA
Experimental: atg gag caa taa caa
```

Expected results: length 15 nt, 4 substitutions (positions 6, 7, 10, 13), 4 changed codons, identity 73.33% (11/15).

| Codon | Reference → Experimental | Amino acids | Classification |
|---|---|---|---|
| 2 | GAA → GAG | Glu → Glu | synonymous |
| 3 | GAA → CAA | Glu → Gln | missense |
| 4 | CAA → TAA | Gln → STOP | nonsense |
| 5 | TAA → CAA | STOP → Gln | stop-loss |

Codon 1 (`ATG`) is unchanged and is not reported.

### Example 3: Two substitutions in one codon

```text
Reference:    ATGGAA
Experimental: ATGCAG
```

The two substitutions (positions 4 and 6) are listed separately. The changed codon is listed once: codon 2, `GAA → CAG`, Glu → Gln, missense. Identity is 66.67%.

### Example error messages

| Input | Message (abridged) |
|---|---|
| Empty reference | `Reference sequence is empty. ...` |
| `ATGXAA` | `Reference sequence contains invalid character(s): 'X' (first at position 4). Only A, T, G, and C are allowed.` |
| `>seq1` followed by DNA | `Reference sequence appears to start with a FASTA header ('>'). ...` |
| 6 nt vs 9 nt | `Reference and experimental sequences must have equal lengths (reference: 6 nt, experimental: 9 nt). ...` |
| 4 nt vs 4 nt | `Sequence length (4 nt) must be divisible by 3 so that every codon is complete.` |

## Input assumptions

- Input must be raw DNA text containing only `A`, `T`, `G`, and `C`. Whitespace and letter case are normalized, and no other characters are removed.
- Both sequences must be **aligned 5'→3' coding-strand DNA** of the same length, starting at a codon boundary in the correct reading frame.
- The equal-length and divisible-by-3 checks are structural only. They do not prove that the reading frame is biologically correct.

## Limitations

MutCheck intentionally does **not** support the following:

- insertions, deletions, frameshifts, or sequence alignment;
- reading-frame detection or correction;
- FASTA parsing (headers are rejected), RNA (`U`), or ambiguity codes such as `N`;
- alternative genetic codes;
- protein-function, pathogenicity, or clinical interpretation; or
- predicting the full consequences of premature or lost stop codons. Codons after a stop codon are translated like any other codon.

See [`SPEC.md`](SPEC.md) for requirements and [`AGENTS.md`](AGENTS.md) for development conventions.
