"""Tests for the sequence-highlighting presentation helpers."""

import re

from mutcheck.analysis import analyze_sequences
from mutcheck.display import (
    CHANGE_MARKER,
    build_highlighted_alignment,
    build_legend,
    format_marker_row,
    format_sequence_row,
    highlight_nucleotide,
)


def strip_tags(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html)


def test_highlight_nucleotide_wraps_in_mark():
    html = highlight_nucleotide("C")
    assert html.startswith("<mark")
    assert html.endswith(">C</mark>")


def test_sequence_row_groups_codons_and_highlights_changed_position():
    html = format_sequence_row("ATGCAACTG", 0, 9, {4})
    assert strip_tags(html) == "ATG CAA CTG"
    assert html.count("<mark") == 1
    assert ">C</mark>AA" in html


def test_sequence_row_without_changes_has_no_highlight():
    html = format_sequence_row("ATGGAA", 0, 6, set())
    assert html == "ATG GAA"


def test_marker_row_lines_up_with_codon_spacing():
    assert format_marker_row(0, 9, {4}) == "    " + CHANGE_MARKER
    # "ATG GAA": position 1 is column 0 and position 6 is column 6.
    assert format_marker_row(0, 6, {1, 6}) == "*     *"
    assert format_marker_row(0, 6, set()) == ""


def test_alignment_highlights_same_positions_in_both_sequences():
    result = analyze_sequences("ATGGAACTG", "ATGCAACTG")
    positions = {item.position for item in result.substitutions}
    html = build_highlighted_alignment(result.reference, result.experimental, positions)

    assert html.count("<mark") == 2  # once in each sequence
    lines = strip_tags(html).splitlines()
    assert lines == [
        "Ref 1  ATG GAA CTG",
        "Exp 1  ATG CAA CTG",
        "           *",
    ]


def test_alignment_marker_is_under_changed_nucleotide():
    html = build_highlighted_alignment("ATGGAA", "ATGGAT", {6})
    reference_line, experimental_line, marker_line = strip_tags(html).splitlines()
    column = marker_line.index(CHANGE_MARKER)
    assert reference_line[column] == "A"
    assert experimental_line[column] == "T"


def test_alignment_identical_sequences_have_no_highlights():
    html = build_highlighted_alignment("ATGGAA", "ATGGAA", set())
    assert "<mark" not in html
    assert CHANGE_MARKER not in strip_tags(html)


def test_long_sequence_wraps_into_rows_and_scrolls_horizontally():
    reference = "ATG" * 100  # 300 nt
    experimental = "ATG" * 99 + "TAG"
    html = build_highlighted_alignment(reference, experimental, {298, 299}, codons_per_row=15)

    assert "overflow-x:auto" in html
    lines = strip_tags(html).splitlines()
    reference_lines = [line for line in lines if line.startswith("Ref")]
    assert len(reference_lines) == 300 // 45 + 1  # 6 full rows + 1 partial row
    assert reference_lines[0].startswith("Ref   1  ")
    assert reference_lines[1].startswith("Ref  46  ")
    assert reference_lines[-1].startswith("Ref 271  ")
    assert max(len(line) for line in lines) <= len("Ref 271  ") + 45 + 14
    assert html.count("<mark") == 4


def test_legend_explains_highlighting():
    legend = build_legend()
    assert "<mark" in legend
    assert "changed" in legend
    assert "1-based" in legend
