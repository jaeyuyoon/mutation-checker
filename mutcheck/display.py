"""Presentation helpers for showing highlighted sequences.

This module only formats results that the analysis module has already
computed. It contains no mutation logic and has no Streamlit dependency, so
it can be tested directly.
"""

from html import escape

from mutcheck.analysis import CODON_LENGTH

CODONS_PER_ROW = 15
CHANGE_MARKER = "*"

HIGHLIGHT_STYLE = (
    "background-color:#fde047;color:#111827;font-weight:700;"
    "border-radius:2px;padding:0;"
)
CONTAINER_STYLE = (
    "overflow-x:auto;max-width:100%;padding:0.75rem;"
    "border:1px solid rgba(128,128,128,0.35);border-radius:0.5rem;"
)
PRE_STYLE = (
    "margin:0;padding:0;background:none;white-space:pre;"
    "font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;"
    "font-size:0.9rem;line-height:1.5;"
)


def highlight_nucleotide(nucleotide: str) -> str:
    """Wrap one nucleotide in a highlighted HTML ``mark`` element."""
    return f'<mark style="{HIGHLIGHT_STYLE}">{escape(nucleotide)}</mark>'


def format_sequence_row(
    sequence: str, start: int, end: int, changed_positions: set[int]
) -> str:
    """Return HTML for ``sequence[start:end]`` with codons separated by spaces.

    ``start`` and ``end`` are 0-based slice bounds. ``changed_positions``
    holds 1-based nucleotide positions to highlight.
    """
    parts = []
    for index in range(start, end):
        if index > start and index % CODON_LENGTH == 0:
            parts.append(" ")
        nucleotide = sequence[index]
        if index + 1 in changed_positions:
            parts.append(highlight_nucleotide(nucleotide))
        else:
            parts.append(escape(nucleotide))
    return "".join(parts)


def format_marker_row(start: int, end: int, changed_positions: set[int]) -> str:
    """Return a text row with a marker under each changed nucleotide."""
    parts = []
    for index in range(start, end):
        if index > start and index % CODON_LENGTH == 0:
            parts.append(" ")
        parts.append(CHANGE_MARKER if index + 1 in changed_positions else " ")
    return "".join(parts).rstrip()


def build_highlighted_alignment(
    reference: str,
    experimental: str,
    changed_positions: set[int],
    codons_per_row: int = CODONS_PER_ROW,
) -> str:
    """Return HTML showing both sequences with changed nucleotides highlighted.

    Sequences are split into rows of ``codons_per_row`` codons. Each row is
    labeled with the 1-based position of its first nucleotide. The container
    scrolls horizontally rather than widening the page.
    """
    row_length = codons_per_row * CODON_LENGTH
    label_width = len(str(len(reference)))
    # Matches the width of the "Ref <label>  " prefix so markers line up.
    blank_label = " " * (len("Ref ") + label_width + len("  "))

    lines = []
    for start in range(0, len(reference), row_length):
        end = min(start + row_length, len(reference))
        label = str(start + 1).rjust(label_width)
        reference_row = format_sequence_row(
            reference, start, end, changed_positions
        )
        experimental_row = format_sequence_row(
            experimental, start, end, changed_positions
        )
        lines.append(f"Ref {label}  {reference_row}")
        lines.append(f"Exp {label}  {experimental_row}")
        markers = format_marker_row(start, end, changed_positions)
        lines.append(f"{blank_label}{markers}".rstrip())

    body = "\n".join(lines).rstrip()
    return (
        f'<div class="mutcheck-alignment" style="{CONTAINER_STYLE}">'
        f'<pre style="{PRE_STYLE}">{body}</pre></div>'
    )


def build_legend() -> str:
    """Return a short HTML legend explaining the highlighting."""
    return (
        '<div class="mutcheck-legend" style="font-size:0.85rem;">'
        f"{highlight_nucleotide('A')} and {CHANGE_MARKER} mark a changed "
        "nucleotide. Sequences are normalized and grouped into codons; the "
        "number at the start of each row is the 1-based position of its "
        "first nucleotide.</div>"
    )
