"""Tests for normalization, validation, and mutation analysis."""

import pytest

from mutcheck.analysis import (
    MISSENSE,
    NONSENSE,
    STOP_LOSS,
    SYNONYMOUS,
    Substitution,
    analyze_sequences,
    calculate_sequence_identity,
    classify_codon_change,
    count_classifications,
    find_codon_changes,
    find_substitutions,
    normalize_sequence,
    validate_sequences,
)

# --- Normalization -----------------------------------------------------------


def test_normalize_removes_outer_and_internal_whitespace_and_uppercases():
    assert normalize_sequence("  a tg\n\tGaA\r\n ") == "ATGGAA"


def test_normalize_keeps_non_whitespace_characters():
    assert normalize_sequence("at-g1") == "AT-G1"


def test_validate_returns_normalized_sequences():
    reference, experimental = validate_sequences(" atg gaa ", "ATG\ngag")
    assert (reference, experimental) == ("ATGGAA", "ATGGAG")


# --- Validation --------------------------------------------------------------


@pytest.mark.parametrize(
    ("reference", "experimental", "message"),
    [
        ("", "ATG", "Reference sequence is empty"),
        ("   \n", "ATG", "Reference sequence is empty"),
        ("ATG", "", "Experimental sequence is empty"),
        ("ATG", " \t ", "Experimental sequence is empty"),
    ],
)
def test_empty_input_is_rejected(reference, experimental, message):
    with pytest.raises(ValueError, match=message):
        validate_sequences(reference, experimental)


@pytest.mark.parametrize(
    ("reference", "experimental", "message"),
    [
        ("ATGX", "ATGA", r"Reference sequence contains invalid character\(s\): 'X'"),
        ("ATG", "ANG", r"Experimental sequence contains invalid character\(s\): 'N'"),
        ("AUG", "ATG", "'U'"),
        ("AT-G", "ATGG", "'-'"),
        ("ATG1", "ATGA", "'1'"),
    ],
)
def test_invalid_characters_are_rejected(reference, experimental, message):
    with pytest.raises(ValueError, match=message):
        validate_sequences(reference, experimental)


def test_invalid_character_error_reports_first_position():
    with pytest.raises(ValueError, match="first at position 4"):
        validate_sequences("ATG NAA", "ATGGAA")


@pytest.mark.parametrize(
    "fasta_text",
    [">seq1\nATGGAA", "  >my gene\nATGGAA", ">ATGGAA"],
)
def test_fasta_header_is_rejected(fasta_text):
    with pytest.raises(ValueError, match="Reference sequence .*FASTA header"):
        validate_sequences(fasta_text, "ATGGAA")


def test_fasta_header_in_experimental_is_rejected():
    with pytest.raises(ValueError, match="Experimental sequence .*FASTA header"):
        validate_sequences("ATGGAA", ">sample\nATGGAA")


def test_unequal_lengths_are_rejected_with_lengths():
    with pytest.raises(ValueError, match=r"equal lengths \(reference: 3 nt, experimental: 6 nt\)"):
        validate_sequences("ATG", "ATGGAA")


@pytest.mark.parametrize("sequence", ["AT", "ATGA", "ATGGA"])
def test_length_not_divisible_by_three_is_rejected(sequence):
    with pytest.raises(ValueError, match="divisible by 3"):
        validate_sequences(sequence, sequence)


def test_analyze_rejects_invalid_input_before_any_results():
    with pytest.raises(ValueError):
        analyze_sequences("ATGGAA", "ATGGA")


# --- Nucleotide substitutions ------------------------------------------------


def test_substitution_uses_one_based_position_and_codon_index():
    substitutions = find_substitutions("ATGGAACTG", "ATGCAACTG")
    assert substitutions == [
        Substitution(
            position=4,
            reference_nucleotide="G",
            experimental_nucleotide="C",
            codon_index=2,
            reference_codon="GAA",
            experimental_codon="CAA",
        )
    ]


def test_first_and_last_positions_are_one_based():
    substitutions = find_substitutions("ATGGAA", "TTGGAT")
    assert [item.position for item in substitutions] == [1, 6]
    assert [item.codon_index for item in substitutions] == [1, 2]


def test_each_substitution_is_reported_separately():
    substitutions = find_substitutions("GAA", "CAG")
    assert [(s.position, s.reference_nucleotide, s.experimental_nucleotide) for s in substitutions] == [
        (1, "G", "C"),
        (3, "A", "G"),
    ]
    assert all(s.experimental_codon == "CAG" for s in substitutions)


def test_identical_sequences_have_no_substitutions():
    assert find_substitutions("ATGGAA", "ATGGAA") == []


# --- Classification ----------------------------------------------------------


@pytest.mark.parametrize(
    ("reference_amino_acid", "experimental_amino_acid", "expected"),
    [
        ("Glu", "Glu", SYNONYMOUS),
        ("STOP", "STOP", SYNONYMOUS),
        ("Glu", "Gln", MISSENSE),
        ("Gln", "STOP", NONSENSE),
        ("STOP", "Gln", STOP_LOSS),
    ],
)
def test_classify_codon_change(reference_amino_acid, experimental_amino_acid, expected):
    assert classify_codon_change(reference_amino_acid, experimental_amino_acid) == expected


@pytest.mark.parametrize(
    ("reference", "experimental", "reference_amino_acid", "experimental_amino_acid", "classification"),
    [
        ("GAA", "GAG", "Glu", "Glu", SYNONYMOUS),
        ("CTT", "CTC", "Leu", "Leu", SYNONYMOUS),
        ("TAA", "TAG", "STOP", "STOP", SYNONYMOUS),
        ("TAA", "TGA", "STOP", "STOP", SYNONYMOUS),
        ("GAA", "CAA", "Glu", "Gln", MISSENSE),
        ("GAG", "GTG", "Glu", "Val", MISSENSE),
        ("CAA", "TAA", "Gln", "STOP", NONSENSE),
        ("TGG", "TGA", "Trp", "STOP", NONSENSE),
        ("TAA", "CAA", "STOP", "Gln", STOP_LOSS),
        ("TGA", "TGG", "STOP", "Trp", STOP_LOSS),
    ],
)
def test_known_codon_change_examples(
    reference, experimental, reference_amino_acid, experimental_amino_acid, classification
):
    (change,) = find_codon_changes(reference, experimental)
    assert change.codon_index == 1
    assert change.reference_amino_acid == reference_amino_acid
    assert change.experimental_amino_acid == experimental_amino_acid
    assert change.classification == classification


def test_unchanged_codons_are_not_reported():
    changes = find_codon_changes("ATGGAACTG", "ATGCAACTG")
    assert [change.codon_index for change in changes] == [2]


def test_multiple_substitutions_in_one_codon_give_one_codon_change():
    result = analyze_sequences("ATGGAA", "ATGCAG")
    assert len(result.substitutions) == 2
    assert len(result.codon_changes) == 1
    change = result.codon_changes[0]
    assert (change.codon_index, change.reference_codon, change.experimental_codon) == (2, "GAA", "CAG")
    assert change.classification == MISSENSE


def test_count_classifications_includes_all_four_categories():
    changes = find_codon_changes("GAAGAACAATAA", "GAGCAATAACAA")
    assert count_classifications(changes) == {
        SYNONYMOUS: 1,
        MISSENSE: 1,
        NONSENSE: 1,
        STOP_LOSS: 1,
    }
    assert count_classifications([]) == {SYNONYMOUS: 0, MISSENSE: 0, NONSENSE: 0, STOP_LOSS: 0}


# --- Sequence identity -------------------------------------------------------


@pytest.mark.parametrize(
    ("reference", "experimental", "identity"),
    [
        ("ATGC", "ATGC", 100.0),
        ("AAAA", "TTTT", 0.0),
        ("ATGC", "ATGT", 75.0),
        ("ATGGAA", "ATGCAA", 83.33),  # 5/6 = 83.333...
        ("ATGGAACTG", "ATGCAACTG", 88.89),  # 8/9 = 88.888...
        ("ATG", "AAA", 33.33),  # 1/3 = 33.333...
        ("ATG", "ATA", 66.67),  # 2/3 = 66.666...
    ],
)
def test_sequence_identity_rounded_to_two_decimals(reference, experimental, identity):
    assert calculate_sequence_identity(reference, experimental) == identity


def test_identity_rejects_empty_or_unequal_sequences():
    with pytest.raises(ValueError):
        calculate_sequence_identity("", "")
    with pytest.raises(ValueError):
        calculate_sequence_identity("ATG", "AT")


# --- End-to-end analysis -----------------------------------------------------


def test_readme_example():
    result = analyze_sequences("ATGGAACTG", "ATGCAACTG")
    assert result.length == 9
    assert result.identity == 88.89
    assert len(result.substitutions) == 1
    (change,) = result.codon_changes
    assert (change.reference_amino_acid, change.experimental_amino_acid) == ("Glu", "Gln")
    assert change.classification == MISSENSE


def test_analysis_normalizes_raw_input():
    result = analyze_sequences(" atg gaa\n", "ATG\tGAA")
    assert result.reference == result.experimental == "ATGGAA"
    assert result.substitutions == []
    assert result.codon_changes == []
    assert result.identity == 100.0


def test_mixed_example_with_all_classifications():
    reference = "ATG GAA GAA CAA TAA"
    experimental = "ATG GAG CAA TAA CAA"
    result = analyze_sequences(reference, experimental)

    assert result.length == 15
    assert [s.position for s in result.substitutions] == [6, 7, 10, 13]
    assert [(c.codon_index, c.classification) for c in result.codon_changes] == [
        (2, SYNONYMOUS),
        (3, MISSENSE),
        (4, NONSENSE),
        (5, STOP_LOSS),
    ]
    assert result.identity == 73.33  # 11/15
