"""Tests that the documentation notebooks are stored executed, with their outputs.

The website renders them from their stored outputs. These tests read the notebook files only: no
kernel runs and nothing reaches the cloud.
"""

import json
import pathlib

import pytest

DOCS_DIR = pathlib.Path(__file__).parents[1] / "docs"
NOTEBOOKS = sorted(p for p in DOCS_DIR.glob("**/*.ipynb") if ".ipynb_checkpoints" not in p.parts)


def test_notebooks_found():
    """Test that the notebooks folder holds notebooks to check."""
    assert NOTEBOOKS, f"no notebooks found in {DOCS_DIR}"


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda p: p.relative_to(DOCS_DIR).as_posix())
def test_notebook_is_executed(path: pathlib.Path):
    """Test that every code cell ran once, top to bottom, without an error."""
    notebook = json.loads(path.read_text(encoding="utf-8"))
    code_cells = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
    counts = [cell.get("execution_count") for cell in code_cells]
    assert counts == list(range(1, len(code_cells) + 1)), (
        f"{path.name} is not executed top to bottom (execution counts {counts}): run it with "
        "'jupyter nbconvert --to notebook --execute --inplace' before committing (see "
        "docs/developers/notebooks.md)"
    )

    errors = [
        f"{output['ename']}: {output['evalue']}"
        for cell in code_cells
        for output in cell.get("outputs", [])
        if output.get("output_type") == "error"
    ]
    assert not errors, f"{path.name} has error outputs: {errors}"
