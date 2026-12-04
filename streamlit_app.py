"""Streamlit interface for MutCheck.

All scientific logic lives in ``mutcheck``; this file only collects input
and displays results.
"""

from dataclasses import asdict

import streamlit as st

from mutcheck.analysis import (
    MISSENSE,
    NONSENSE,
    STOP_LOSS,
    SYNONYMOUS,
    analyze_sequences,
    count_classifications,
)

SUBSTITUTION_COLUMNS = {
    "position": "Position (nt)",
    "reference_nucleotide": "Reference nt",
    "experimental_nucleotide": "Experimental nt",
    "codon_index": "Codon",
    "reference_codon": "Reference codon",
    "experimental_codon": "Experimental codon",
}

CODON_CHANGE_COLUMNS = {
    "codon_index": "Codon",
    "reference_codon": "Reference codon",
    "experimental_codon": "Experimental codon",
    "reference_amino_acid": "Reference amino acid",
    "experimental_amino_acid": "Experimental amino acid",
    "classification": "Classification",
}


def to_rows(items: list, columns: dict[str, str]) -> list[dict]:
    """Convert result dataclasses into display rows with readable headers."""
    return [
        {label: asdict(item)[field] for field, label in columns.items()}
        for item in items
    ]


st.set_page_config(page_title="MutCheck", page_icon="🧬", layout="centered")
st.title("MutCheck")
st.write(
    "Compare a reference coding DNA sequence with an experimental coding DNA "
    "sequence to find nucleotide substitutions and codon-level changes."
)

with st.expander("Input assumptions", expanded=True):
    st.markdown(
        "- Paste **raw DNA only** (A, T, G, C). Spaces, line breaks, and "
        "lowercase letters are accepted; FASTA headers are not.\n"
        "- Both sequences must be **aligned 5'→3' coding-strand DNA** of "
        "**equal length**, starting at a codon boundary in the correct "
        "reading frame.\n"
        "- Length must be **divisible by 3**. This is a structural check only; "
        "MutCheck does not detect or correct reading frames.\n"
        "- Insertions, deletions, and alignment are not supported."
    )

with st.form("mutation_form"):
    reference_input = st.text_area(
        "Reference DNA sequence", height=120, placeholder="ATGGAACTG"
    )
    experimental_input = st.text_area(
        "Experimental DNA sequence", height=120, placeholder="ATGCAACTG"
    )
    analyze_clicked = st.form_submit_button("Analyze", type="primary")

if analyze_clicked:
    try:
        result = analyze_sequences(reference_input, experimental_input)
    except ValueError as error:
        st.error(str(error))
    else:
        st.subheader("Summary")
        length_col, substitution_col, codon_col, identity_col = st.columns(4)
        length_col.metric("Length (nt)", result.length)
        substitution_col.metric("Substitutions", len(result.substitutions))
        codon_col.metric("Changed codons", len(result.codon_changes))
        identity_col.metric("Identity", f"{result.identity:.2f}%")

        counts = count_classifications(result.codon_changes)
        class_columns = st.columns(4)
        for column, classification in zip(
            class_columns, (SYNONYMOUS, MISSENSE, NONSENSE, STOP_LOSS)
        ):
            column.metric(classification.capitalize(), counts[classification])

        st.subheader("Nucleotide substitutions")
        if result.substitutions:
            st.dataframe(
                to_rows(result.substitutions, SUBSTITUTION_COLUMNS),
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("No nucleotide substitutions were found.")

        st.subheader("Codon changes")
        if result.codon_changes:
            st.dataframe(
                to_rows(result.codon_changes, CODON_CHANGE_COLUMNS),
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("No codons changed.")

st.caption(
    "MutCheck is an educational tool. Codon translation uses the standard "
    "genetic code and does not predict protein function, pathogenicity, "
    "clinical significance, or the full consequences of stop-codon changes."
)
