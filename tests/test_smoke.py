"""Minimal smoke test for the initial project setup."""

from pathlib import Path


def test_project_files_exist():
    """Confirm the initial package and application files are present."""
    project_root = Path(__file__).resolve().parents[1]

    assert (project_root / "streamlit_app.py").is_file()
    assert (project_root / "mutcheck" / "__init__.py").is_file()
    assert (project_root / "requirements.txt").is_file()
