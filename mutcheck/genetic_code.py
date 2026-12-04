"""Standard genetic code mapping for MutCheck.

Codons are uppercase DNA (coding-strand) triplets. Amino acids use
three-letter abbreviations, and the three stop codons translate to ``STOP``.
"""

STOP = "STOP"

STOP_CODONS = frozenset({"TAA", "TAG", "TGA"})

GENETIC_CODE: dict[str, str] = {
    "TTT": "Phe", "TTC": "Phe", "TTA": "Leu", "TTG": "Leu",
    "TCT": "Ser", "TCC": "Ser", "TCA": "Ser", "TCG": "Ser",
    "TAT": "Tyr", "TAC": "Tyr", "TAA": STOP, "TAG": STOP,
    "TGT": "Cys", "TGC": "Cys", "TGA": STOP, "TGG": "Trp",
    "CTT": "Leu", "CTC": "Leu", "CTA": "Leu", "CTG": "Leu",
    "CCT": "Pro", "CCC": "Pro", "CCA": "Pro", "CCG": "Pro",
    "CAT": "His", "CAC": "His", "CAA": "Gln", "CAG": "Gln",
    "CGT": "Arg", "CGC": "Arg", "CGA": "Arg", "CGG": "Arg",
    "ATT": "Ile", "ATC": "Ile", "ATA": "Ile", "ATG": "Met",
    "ACT": "Thr", "ACC": "Thr", "ACA": "Thr", "ACG": "Thr",
    "AAT": "Asn", "AAC": "Asn", "AAA": "Lys", "AAG": "Lys",
    "AGT": "Ser", "AGC": "Ser", "AGA": "Arg", "AGG": "Arg",
    "GTT": "Val", "GTC": "Val", "GTA": "Val", "GTG": "Val",
    "GCT": "Ala", "GCC": "Ala", "GCA": "Ala", "GCG": "Ala",
    "GAT": "Asp", "GAC": "Asp", "GAA": "Glu", "GAG": "Glu",
    "GGT": "Gly", "GGC": "Gly", "GGA": "Gly", "GGG": "Gly",
}


def translate_codon(codon: str) -> str:
    """Translate one uppercase DNA codon with the standard genetic code.

    Raises:
        ValueError: if the codon is not exactly three of A, T, G, and C.
    """
    if len(codon) != 3:
        raise ValueError(f"Codon '{codon}' must contain exactly three nucleotides.")
    try:
        return GENETIC_CODE[codon]
    except KeyError as error:
        raise ValueError(
            f"Codon '{codon}' must contain only uppercase A, T, G, and C."
        ) from error
