# MutCheck

MutCheck is a lightweight DNA mutation analysis tool for wet-lab researchers and biology students. It compares a reference coding DNA sequence with an experimental coding DNA sequence and summarizes nucleotide substitutions and their predicted effects on the encoded amino acid sequence.

## Project purpose

The project provides a simple, readable way to:

- identify nucleotide substitutions and 1-based positions;
- translate DNA codons using the standard genetic code;
- detect amino acid changes;
- classify changed codons as synonymous, missense, nonsense, or stop-loss; and
- calculate sequence identity.

The application is designed as an educational portfolio project, not as a clinical decision-support or diagnostic tool.

## Target users

- undergraduate and graduate biology students learning codon translation and mutation classification;
- wet-lab researchers who need a quick, local comparison of two coding sequences; and
- software engineering students demonstrating a small, testable Python application.

## Problem being solved

It can be difficult to inspect short coding sequences manually and consistently interpret substitution effects. MutCheck reduces that work by applying explicit validation and deterministic codon analysis rules.

Users must supply raw DNA sequences that are aligned, on the 5'-to-3' coding strand, and in the correct reading frame starting at a codon boundary. MutCheck normalizes lowercase and whitespace but does not support FASTA headers or sequence alignment.

MutCheck uses three-letter amino-acid abbreviations and `STOP`. It includes synonymous, missense, nonsense, and stop-loss codon changes. Codon-level results are not a prediction of actual protein function, pathogenicity, or the full consequences of premature stop codons.

## Current project stage

This repository is in the planning stage. The requirements and development conventions are documented in [`SPEC.md`](SPEC.md) and [`AGENTS.md`](AGENTS.md). The application has not been implemented yet.

## Technology plan

- Python
- Streamlit
- pytest

## Project scope boundaries

MutCheck will **not** perform insertions or deletions, sequence alignment, FASTA parsing, reading-frame detection, frameshift analysis, protein-function prediction, or pathogenicity prediction. The current design accepts only substitution-style comparisons of equal-length, codon-length-aligned coding sequences.