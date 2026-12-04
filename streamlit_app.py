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
from mutcheck.display import build_highlighted_alignment, build_legend

EXAMPLE_REFERENCE = "ATGGAACTG"
EXAMPLE_EXPERIMENTAL = "ATGCAACTG"
REFERENCE_KEY = "reference_input"
EXPERIMENTAL_KEY = "experimental_input"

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


def load_example() -> None:
    """Fill both input fields with the example sequences."""
    st.session_state[REFERENCE_KEY] = EXAMPLE_REFERENCE
    st.session_state[EXPERIMENTAL_KEY] = EXAMPLE_EXPERIMENTAL


st.set_page_config(page_title="MutCheck", page_icon="🧬", layout="centered")
st.title("MutCheck")
st.write(
    "Compare a reference coding DNA sequence with an experimental coding DNA "
    "sequence to find nucleotide substitutions and codon-level changes."
)
st.caption(
    "Paste raw, aligned 5'→3' coding-strand DNA (A, T, G, C) of equal length, "
    "divisible by 3, starting at a codon boundary."
)

with st.expander("How to use MutCheck", expanded=False):
    st.markdown(
        "1. Paste a **reference** and an **experimental** sequence, or click "
        "**Load Example** and edit the sequences if you like.\n"
        "2. Click **Analyze**.\n"
        "3. Review the summary, the highlighted sequences, and the two "
        "result tables.\n\n"
        "**Input details**\n"
        "- Spaces, line breaks, and lowercase letters are accepted and "
        "removed or converted before analysis. No other characters are "
        "removed.\n"
        "- FASTA headers (lines starting with `>`), RNA (`U`), and ambiguity "
        "codes such as `N` are rejected.\n"
        "- Equal length and divisibility by 3 are structural checks only; "
        "MutCheck does not detect or correct reading frames.\n"
        "- Insertions, deletions, and alignment are not supported.\n\n"
        "**Results**\n"
        "- Positions and codon numbers are 1-based.\n"
        "- Each changed codon is classified as synonymous, missense, "
        "nonsense, or stop-loss using the standard genetic code.\n"
        "- Identity = 100 × identical positions / length, rounded to two "
        "decimals."
    )

with st.form("mutation_form"):
    reference_input = st.text_area(
        "Reference DNA sequence",
        key=REFERENCE_KEY,
        height=120,
        placeholder=EXAMPLE_REFERENCE,
    )
    experimental_input = st.text_area(
        "Experimental DNA sequence",
        key=EXPERIMENTAL_KEY,
        height=120,
        placeholder=EXAMPLE_EXPERIMENTAL,
    )
    analyze_col, example_col = st.columns(2)
    with analyze_col:
        analyze_clicked = st.form_submit_button(
            "Analyze", type="primary", width="stretch"
        )
    with example_col:
        st.form_submit_button(
            "Load Example", on_click=load_example, width="stretch"
        )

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

        st.subheader("Highlighted sequences")
        changed_positions = {item.position for item in result.substitutions}
        st.html(
            build_highlighted_alignment(
                result.reference, result.experimental, changed_positions
            )
        )
        st.html(build_legend())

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
