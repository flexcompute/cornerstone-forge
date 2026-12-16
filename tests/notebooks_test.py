"""Tests that the notebooks are stored executed, with their outputs.

These read the notebook files only: no kernel runs and nothing reaches the cloud.

A notebook whose front matter (the raw cell at the top) sets ``execute: enabled: false`` is
not meant to be executed in one go, e.g. because it waits for keyboard input: it is skipped.
"""

import json
import pathlib

import pytest
import yaml

NOTEBOOKS_DIR = pathlib.Path(__file__).parents[1] / "notebooks"
NOTEBOOKS = sorted(
    p for p in NOTEBOOKS_DIR.glob("**/*.ipynb") if ".ipynb_checkpoints" not in p.parts
)


def _front_matter(notebook: dict) -> dict:
    """Return the YAML front matter of a notebook (its first cell, if raw), or an empty dict."""
    cells = notebook["cells"]
    if not cells or cells[0]["cell_type"] != "raw":
        return {}
    text = "".join(cells[0]["source"]).strip()
    if not text.startswith("---"):
        return {}
    return yaml.safe_load(text.strip("-")) or {}


def test_notebooks_found():
    """Test that the notebooks folder holds notebooks to check."""
    assert NOTEBOOKS, f"no notebooks found in {NOTEBOOKS_DIR}"


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda p: p.relative_to(NOTEBOOKS_DIR).as_posix())
def test_notebook_is_executed(path: pathlib.Path):
    """Test that every code cell ran once, top to bottom, without an error."""
    notebook = json.loads(path.read_text(encoding="utf-8"))
    if _front_matter(notebook).get("execute", {}).get("enabled") is False:
        pytest.skip(f"{path.name} sets 'execute: enabled: false' in its front matter")

    code_cells = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
    counts = [cell.get("execution_count") for cell in code_cells]
    assert counts == list(range(1, len(code_cells) + 1)), (
        f"{path.name} is not executed top to bottom (execution counts {counts}): run it with "
        "'jupyter nbconvert --to notebook --execute --inplace' before committing (see "
        "docs/developers/notebooks.qmd)"
    )

    errors = [
        f"{output['ename']}: {output['evalue']}"
        for cell in code_cells
        for output in cell.get("outputs", [])
        if output.get("output_type") == "error"
    ]
    assert not errors, f"{path.name} has error outputs: {errors}"
