# Build & Workflow Reference

Common day-to-day commands for working on Cornerstone Forge. They assume the virtual
environment from [Contributor Installation](installation.md) is active.

---

## Running tests

```bash
# All PDKs
pytest

# Single PDK
pytest tests/SOI220P/

# Verbose with test names
pytest -v

# Stop on first failure
pytest -x

# Include the tests that run Tidy3D cloud simulations (uses FlexCredits)
pytest --run-simulations
```

Tests that submit Tidy3D cloud jobs are marked `simulation` and skipped by default; see
[Developer Tools](tools.md#simulation-tests-are-opt-in).

---

## Linting and formatting

```bash
# Check for lint issues
ruff check .

# Auto-fix safe issues
ruff check --fix .

# Format all files
ruff format .

# Check formatting without writing changes
ruff format --check .
```

Run both together (same as pre-commit):

```bash
pre-commit run --all-files
```

---

## Building the documentation

The website is built with [MkDocs](https://www.mkdocs.org/), configured in `mkdocs.yml`, from the
Markdown pages and notebooks in `docs/`. It needs the `docs` extra. The notebooks are rendered from
their stored outputs, so building the website runs nothing.

```bash
# Live preview with hot-reload
mkdocs serve

# Build the static site to build/, failing on any warning (as CI does)
mkdocs build --strict
```

The built site is written to `build/`. This directory is git-ignored.

---

## pip cheatsheet

| Task | Command |
|------|---------|
| Install the package and all tools | `pip install -e ".[test,dev,notebooks,docs]"` |
| Add a runtime dep | add it to `dependencies` in `pyproject.toml`, then `pip install -e .` |
| Add a tool dep | add it to the matching extra in `[project.optional-dependencies]` |
| Build the wheel and sdist | `python -m build` (needs `pip install build`) |
| Show installed packages | `pip list` |

---

## Releasing

Releases are published to [PyPI](https://pypi.org/project/cornerstone-forge/) by the
`build-packages.yml` workflow, with trusted publishing: no API token is stored in the repository.

1. Set the new `version` in `pyproject.toml`, following
   [PEP 440](https://peps.python.org/pep-0440/) (e.g. `0.4.0`, or `0.4.0a0` for an alpha), turn the
   **Unreleased** section of `CHANGELOG.md` into a section for the new version, and merge to `main`.
2. Tag the merge commit with the version and push the tag:

    ```bash
    git tag v0.4.0          # or v0.4.0-alpha for version 0.4.0a0
    git push origin v0.4.0
    ```

The workflow checks that the tag matches the package version, builds the wheel and sdist, checks
their metadata, loads every component from the built wheel, and uploads both to PyPI. Running it
by hand (`workflow_dispatch`) builds and checks without uploading.

---

## Adding a new PDK

Each PDK is a subpackage of `cornerstone_forge`, shipped in the same `cornerstone-forge` package.

1. Create the subpackage, following the structure of `SOI220P`:

    ```
    src/cornerstone_forge/<technology>/
    ├── __init__.py
    ├── technology.py
    ├── oband.py / cband.py
    ├── _layers.py
    ├── _ports.py
    ├── _extrusions.py
    ├── _media.py
    └── _utils.py
    ```

    Users then import it with `from cornerstone_forge import <technology>`.

2. Declare it in `pyproject.toml`:
    - an entry point under `[project.entry-points."photonforge.pdk"]`, so that PhotonForge's
      LiveViewer lists it;
    - its data files (GDS, YAML, CSV, ...) under `[tool.setuptools.package-data]`. setuptools only
      ships the non-Python files listed there.

3. Add its tests under `tests/<technology>/`. Test module names may repeat those of other PDKs
   (e.g. `technology_test.py`) because pytest runs in `importlib` import mode.

4. Put example notebooks (executed Jupyter `.ipynb` files, see [Notebooks](notebooks.md)) under
   `docs/notebooks/<technology>/`, and any development-only scripts, tools or source data (not
   shipped in the wheel) under `tools/<technology>/`.

5. Add a reference page at `docs/pdks/<technology>.md` (or an executed `.ipynb`, as for SOI220P),
   and add it and the notebooks to the `nav` of `mkdocs.yml`.
