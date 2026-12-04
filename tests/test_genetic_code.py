"""Tests for the standard genetic code mapping."""

from itertools import product

import pytest

from mutcheck.genetic_code import GENETIC_CODE, STOP, STOP_CODONS, translate_codon


def test_all_64_codons_are_mapped():
    expected_codons = {"".join(bases) for bases in product("ATGC", repeat=3)}
    assert len(GENETIC_CODE) == 64
    assert set(GENETIC_CODE) == expected_codons


def test_exactly_three_stop_codons():
    stop_codons = {codon for codon, amino_acid in GENETIC_CODE.items() if amino_acid == STOP}
    assert stop_codons == STOP_CODONS == {"TAA", "TAG", "TGA"}


def test_twenty_amino_acids_use_three_letter_abbreviations():
    amino_acids = set(GENETIC_CODE.values()) - {STOP}
    assert len(amino_acids) == 20
    assert all(len(name) == 3 and name[0].isupper() for name in amino_acids)


@pytest.mark.parametrize(
    ("codon", "amino_acid"),
    [
        ("ATG", "Met"),
        ("TGG", "Trp"),
        ("GAA", "Glu"),
        ("CAA", "Gln"),
        ("TTT", "Phe"),
        ("AGA", "Arg"),
        ("AGT", "Ser"),
        ("GGG", "Gly"),
        ("TAA", "STOP"),
        ("TAG", "STOP"),
        ("TGA", "STOP"),
    ],
)
def test_known_codon_translations(codon, amino_acid):
    assert translate_codon(codon) == amino_acid


def test_codon_amino_acid_counts_match_standard_code():
    assert sum(amino_acid == "Leu" for amino_acid in GENETIC_CODE.values()) == 6
    assert sum(amino_acid == "Ser" for amino_acid in GENETIC_CODE.values()) == 6
    assert sum(amino_acid == "Arg" for amino_acid in GENETIC_CODE.values()) == 6
    assert sum(amino_acid == "Met" for amino_acid in GENETIC_CODE.values()) == 1


@pytest.mark.parametrize("codon", ["AT", "ATGC", ""])
def test_translate_rejects_wrong_length(codon):
    with pytest.raises(ValueError, match="exactly three"):
        translate_codon(codon)


@pytest.mark.parametrize("codon", ["ATN", "atg", "AUG"])
def test_translate_rejects_non_uppercase_dna(codon):
    with pytest.raises(ValueError, match="only uppercase"):
        translate_codon(codon)
