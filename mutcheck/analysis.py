"""Core DNA mutation analysis for MutCheck.

This module has no Streamlit dependency. Public results use 1-based
nucleotide positions and codon indices.
"""

from dataclasses import dataclass

from mutcheck.genetic_code import STOP, translate_codon

VALID_NUCLEOTIDES = frozenset("ATGC")
CODON_LENGTH = 3

SYNONYMOUS = "synonymous"
MISSENSE = "missense"
NONSENSE = "nonsense"
STOP_LOSS = "stop-loss"
CLASSIFICATIONS = (SYNONYMOUS, MISSENSE, NONSENSE, STOP_LOSS)


@dataclass(frozen=True)
class Substitution:
    """One differing nucleotide position."""

    position: int
    reference_nucleotide: str
    experimental_nucleotide: str
    codon_index: int
    reference_codon: str
    experimental_codon: str


@dataclass(frozen=True)
class CodonChange:
    """One changed codon and its amino-acid classification."""

    codon_index: int
    reference_codon: str
    experimental_codon: str
    reference_amino_acid: str
    experimental_amino_acid: str
    classification: str


@dataclass(frozen=True)
class AnalysisResult:
    """All results for one reference/experimental sequence pair."""

    reference: str
    experimental: str
    length: int
    substitutions: list[Substitution]
    codon_changes: list[CodonChange]
    identity: float


def normalize_sequence(sequence: str) -> str:
    """Remove all whitespace and convert letters to uppercase.

    No other characters are removed, so invalid text is still caught by
    validation.
    """
    return "".join(sequence.split()).upper()


def _validate_single_sequence(label: str, raw: str, sequence: str) -> None:
    """Check one normalized sequence for emptiness and invalid characters."""
    if not sequence:
        raise ValueError(
            f"{label} sequence is empty. Enter raw DNA using only A, T, G, and C."
        )

    if raw.lstrip().startswith(">"):
        raise ValueError(
            f"{label} sequence appears to start with a FASTA header ('>'). "
            "FASTA is not supported; paste raw DNA only, without a header line."
        )

    invalid_characters = sorted(set(sequence) - VALID_NUCLEOTIDES)
    if invalid_characters:
        first_position = next(
            index + 1
            for index, nucleotide in enumerate(sequence)
            if nucleotide not in VALID_NUCLEOTIDES
        )
        raise ValueError(
            f"{label} sequence contains invalid character(s): "
            f"{', '.join(repr(character) for character in invalid_characters)} "
            f"(first at position {first_position}). "
            "Only A, T, G, and C are allowed."
        )


def validate_sequences(reference: str, experimental: str) -> tuple[str, str]:
    """Normalize and validate a pair of coding DNA sequences.

    Returns:
        The normalized reference and experimental sequences.

    Raises:
        ValueError: with a sequence-specific message for the first problem found.
    """
    normalized_reference = normalize_sequence(reference)
    normalized_experimental = normalize_sequence(experimental)

    _validate_single_sequence("Reference", reference, normalized_reference)
    _validate_single_sequence("Experimental", experimental, normalized_experimental)

    if len(normalized_reference) != len(normalized_experimental):
        raise ValueError(
            "Reference and experimental sequences must have equal lengths "
            f"(reference: {len(normalized_reference)} nt, "
            f"experimental: {len(normalized_experimental)} nt). "
            "Insertions, deletions, and alignment are not supported."
        )

    if len(normalized_reference) % CODON_LENGTH != 0:
        raise ValueError(
            f"Sequence length ({len(normalized_reference)} nt) must be divisible "
            "by 3 so that every codon is complete."
        )

    return normalized_reference, normalized_experimental


def _codon_bounds(codon_index: int) -> slice:
    """Return the slice for a 1-based codon index."""
    start = (codon_index - 1) * CODON_LENGTH
    return slice(start, start + CODON_LENGTH)


def find_substitutions(reference: str, experimental: str) -> list[Substitution]:
    """Report every differing nucleotide separately, using 1-based numbering."""
    substitutions = []
    for index, (reference_nucleotide, experimental_nucleotide) in enumerate(
        zip(reference, experimental)
    ):
        if reference_nucleotide == experimental_nucleotide:
            continue
        codon_index = index // CODON_LENGTH + 1
        codon = _codon_bounds(codon_index)
        substitutions.append(
            Substitution(
                position=index + 1,
                reference_nucleotide=reference_nucleotide,
                experimental_nucleotide=experimental_nucleotide,
                codon_index=codon_index,
                reference_codon=reference[codon],
                experimental_codon=experimental[codon],
            )
        )
    return substitutions


def classify_codon_change(
    reference_amino_acid: str, experimental_amino_acid: str
) -> str:
    """Classify a changed codon as synonymous, missense, nonsense, or stop-loss."""
    if reference_amino_acid == experimental_amino_acid:
        return SYNONYMOUS
    if experimental_amino_acid == STOP:
        return NONSENSE
    if reference_amino_acid == STOP:
        return STOP_LOSS
    return MISSENSE


def find_codon_changes(reference: str, experimental: str) -> list[CodonChange]:
    """Report each changed codon once; unchanged codons are skipped."""
    changes = []
    codon_count = len(reference) // CODON_LENGTH
    for codon_index in range(1, codon_count + 1):
        codon = _codon_bounds(codon_index)
        reference_codon = reference[codon]
        experimental_codon = experimental[codon]
        if reference_codon == experimental_codon:
            continue

        reference_amino_acid = translate_codon(reference_codon)
        experimental_amino_acid = translate_codon(experimental_codon)
        changes.append(
            CodonChange(
                codon_index=codon_index,
                reference_codon=reference_codon,
                experimental_codon=experimental_codon,
                reference_amino_acid=reference_amino_acid,
                experimental_amino_acid=experimental_amino_acid,
                classification=classify_codon_change(
                    reference_amino_acid, experimental_amino_acid
                ),
            )
        )
    return changes


def calculate_sequence_identity(reference: str, experimental: str) -> float:
    """Return 100 * identical positions / length, rounded to two decimals."""
    if not reference:
        raise ValueError("Sequence length must be greater than zero.")
    if len(reference) != len(experimental):
        raise ValueError("Sequences must have equal lengths to calculate identity.")

    identical_positions = sum(
        reference_nucleotide == experimental_nucleotide
        for reference_nucleotide, experimental_nucleotide in zip(
            reference, experimental
        )
    )
    return round(100 * identical_positions / len(reference), 2)


def count_classifications(codon_changes: list[CodonChange]) -> dict[str, int]:
    """Count changed codons in each of the four classifications."""
    counts = {classification: 0 for classification in CLASSIFICATIONS}
    for change in codon_changes:
        counts[change.classification] += 1
    return counts


def analyze_sequences(reference: str, experimental: str) -> AnalysisResult:
    """Normalize, validate, and analyze a pair of raw DNA sequences."""
    reference, experimental = validate_sequences(reference, experimental)
    return AnalysisResult(
        reference=reference,
        experimental=experimental,
        length=len(reference),
        substitutions=find_substitutions(reference, experimental),
        codon_changes=find_codon_changes(reference, experimental),
        identity=calculate_sequence_identity(reference, experimental),
    )
