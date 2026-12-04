"""Smoke tests for project structure and the Streamlit interface."""

import ast
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_PATH = PROJECT_ROOT / "streamlit_app.py"


def test_project_files_exist():
    assert APP_PATH.is_file()
    assert (PROJECT_ROOT / "mutcheck" / "__init__.py").is_file()
    assert (PROJECT_ROOT / "requirements.txt").is_file()


@pytest.mark.parametrize("module", ["analysis.py", "genetic_code.py"])
def test_core_modules_do_not_import_streamlit(module):
    tree = ast.parse((PROJECT_ROOT / "mutcheck" / module).read_text())
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    assert "streamlit" not in imported


# --- Streamlit app smoke tests (headless, via streamlit.testing) -------------

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

# The first run imports Streamlit and can exceed AppTest's 3-second default.
APP_TIMEOUT_SECONDS = 30


def run_app(reference: str | None = None, experimental: str | None = None):
    app = AppTest.from_file(str(APP_PATH), default_timeout=APP_TIMEOUT_SECONDS).run()
    if reference is not None:
        app.text_area(key="reference_input").input(reference)
        app.text_area(key="experimental_input").input(experimental)
        click(app, "Analyze")
    return app


def click(app, label: str):
    """Click the button with the given label and rerun the app."""
    (button,) = [button for button in app.button if button.label == label]
    button.click().run()


def test_app_starts_without_errors():
    app = run_app()
    assert not app.exception
    assert app.title[0].value == "MutCheck"
    assert len(app.text_area) == 2
    assert [button.label for button in app.button] == ["Analyze", "Load Example"]


def test_app_shows_results_for_valid_input():
    app = run_app("ATGGAACTG", "atg caa ctg")
    assert not app.exception
    assert not app.error
    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Length (nt)"] == "9"
    assert metrics["Substitutions"] == "1"
    assert metrics["Changed codons"] == "1"
    assert metrics["Identity"] == "88.89%"
    assert metrics["Missense"] == "1"
    assert len(app.dataframe) == 2


def test_app_shows_error_and_no_results_for_invalid_input():
    app = run_app(">seq1\nATG", "ATG")
    assert not app.exception
    assert "FASTA header" in app.error[0].value
    assert len(app.metric) == 0
    assert len(app.dataframe) == 0

    assert len(app.html) == 0


# --- Usability features ------------------------------------------------------


def test_detailed_instructions_are_collapsed_by_default():
    app = run_app()
    (expander,) = app.expander
    assert expander.label == "How to use MutCheck"
    assert expander.proto.expanded is False


def test_essential_assumptions_stay_visible():
    app = run_app()
    visible_text = " ".join(caption.value for caption in app.caption)
    assert "raw, aligned" in visible_text
    assert "divisible by 3" in visible_text


def test_load_example_fills_both_inputs():
    app = run_app()
    click(app, "Load Example")
    assert not app.exception
    assert app.text_area(key="reference_input").value == "ATGGAACTG"
    assert app.text_area(key="experimental_input").value == "ATGCAACTG"
    assert len(app.metric) == 0  # loading does not analyze


def test_load_example_then_analyze():
    app = run_app()
    click(app, "Load Example")
    click(app, "Analyze")
    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Identity"] == "88.89%"
    assert metrics["Missense"] == "1"


def test_loaded_example_can_be_edited_before_analysis():
    app = run_app()
    click(app, "Load Example")
    app.text_area(key="experimental_input").input("ATGGAGCTG")
    click(app, "Analyze")
    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Synonymous"] == "1"
    assert metrics["Missense"] == "0"


def test_highlighted_sequences_and_legend_are_shown():
    app = run_app("atg gaa ctg", "ATGCAACTG")
    alignment, legend = (element.proto.body for element in app.html)
    assert "ATG" in alignment and "CTG" in alignment  # normalized uppercase
    assert alignment.count("<mark") == 2
    assert "changed" in legend
    # Existing results are still present alongside the highlighting.
    assert len(app.dataframe) == 2
    assert len(app.metric) == 8


def test_long_sequences_render_in_scrollable_rows():
    reference = "ATG" * 200
    experimental = "ATG" * 199 + "TAG"
    app = run_app(reference, experimental)
    assert not app.exception
    alignment = app.html[0].proto.body
    assert "overflow-x:auto" in alignment
    assert alignment.count("Ref ") > 1
