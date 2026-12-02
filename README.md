# MutCheck

MutCheck is a lightweight DNA mutation analysis application for wet-lab researchers and biology students. It compares two equal-length coding DNA sequences and will identify substitutions and their codon-level amino-acid effects.

## Project purpose

MutCheck helps users inspect:

- nucleotide substitutions and 1-based positions;
- standard genetic-code translations;
- amino-acid changes;
- synonymous, missense, nonsense, and stop-loss classifications; and
- sequence identity.

This project is educational and is not intended for clinical diagnosis or pathogenicity prediction.

## Target users

- Undergraduate and graduate biology students;
- Wet-lab researchers seeking a simple substitution comparison; and
- Students building a small, testable Python portfolio project.

## Implemented at Checkpoint 2

- Initial project structure;
- Minimal runnable Streamlit interface;
- Reference and experimental DNA input fields;
- Project title and setup documentation; and
- A pytest smoke test.

## Planned at Checkpoint 3

- Sequence normalization and validation;
- Nucleotide substitution reporting;
- Standard codon translation;
- Codon classification;
- Sequence identity calculation; and
- Result tables.

Full mutation analysis is not implemented in this checkpoint.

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

Open the local URL printed by Streamlit.

## Run tests

```bash
python -m pytest
```

## Example input

Use raw DNA text without FASTA headers:

```text
Reference:
ATGGAACTG

Experimental:
ATGCAACTG
```

Both sequences should be aligned coding-strand DNA in the correct reading frame starting at a codon boundary. MutCheck does not support FASTA headers, sequence alignment, insertions, deletions, frameshifts, or reading-frame detection.

## Scope limitations

The current interface does not validate or analyze sequences. Future codon translation will use three-letter amino-acid names and `STOP`; it will not predict protein function, pathogenicity, or the complete biological consequences of premature stop codons.

See [`SPEC.md`](SPEC.md) for requirements and [`AGENTS.md`](AGENTS.md) for development conventions.