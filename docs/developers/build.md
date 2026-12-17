# Build & Workflow Reference

Common day-to-day commands for working on Cornerstone Forge. They assume the virtual
environment from [Contributor Installation](installation.md) is active.

---

## Running tests

```bash
# All PDKs
pytest

# Single PDK
pytest tests/soi220p/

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

## Continuous integration

GitHub Actions runs three workflows, from `.github/workflows/`:

- `tests.yml`, on pull requests and pushes to `main`, runs `pytest` on Linux and macOS with
  Python 3.10 and 3.14, without a Tidy3D API key. It then builds the wheel and loads the PDK from
  it in a clean environment.
- `docs.yml`, on pushes to `main`, builds the website with `mkdocs build --strict` and deploys it
  to GitHub Pages.
- `build-packages.yml`, on version tags, builds, checks and publishes the release to PyPI (see
  [Releasing](#releasing)).

---

## Changelog

Note every change that users of the package would notice under **Unreleased** in `CHANGELOG.md`,
in the section that fits (**Added**, **Changed**, **Fixed** or **Removed**), and mark breaking
changes with ⚠️. The website shows the same file as its Changelog page.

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

1. Create the subpackage, following the structure of `soi220p`, which is the structure of the
   other PhotonForge PDKs:

    ```
    cornerstone_forge/<package>/
    ├── __init__.py          ← public API: technology, component, component_names, ...
    ├── technology.py        ← media, layers, masks, extrusions and port specs, in one function
    ├── component.py         ← component(cell_name): any cell of the library
    ├── _component_data.py   ← ports and models of each cell (generated)
    ├── floorplan.py         ← parametric cells, if any
    └── library/             ← foundry GDS cells
    tools/<platform>/
    ├── component_converter.py  ← foundry cell data → _component_data.py
    ├── medium_converter.py     ← fits the media to the foundry data; prints them for technology.py
    ├── extrusion_profile.py    ← shows plot_cross_section()
    ├── example_grating_data.py ← simulates the grating S matrix the example design loads (SOI220P)
    ├── material_data/          ← foundry refractive-index data
    └── cell_data/              ← foundry port descriptions (YAML)
    ```

    The subpackage, `<package>`, is the platform name in lower case, as Python packages are
    named (`soi220p` for SOI220P); its tests follow it (`tests/<package>/`). Folders that are not
    Python packages (`tools/`, `docs/notebooks/` and `docs/pdks/`) use Cornerstone's name of the
    platform, `<platform>`. Users import the PDK with `from cornerstone_forge import <package>`.
    The technology function is named after the platform too (`soi220p`) and takes keyword
    arguments only.

2. Declare it in `pyproject.toml`:
    - an entry point under `[project.entry-points."photonforge.pdk"]`, named
      `"Cornerstone <platform>"`, so that PhotonForge's LiveViewer lists it;
    - its `library/` files under `[tool.setuptools.package-data]`. setuptools only ships the
      non-Python files listed there.

3. Add its tests under `tests/<package>/`. Test module names may repeat those of other PDKs
   (e.g. `technology_test.py`) because pytest runs in `importlib` import mode.

4. Put example notebooks (executed Jupyter `.ipynb` files, see [Notebooks](notebooks.md)) under
   `docs/notebooks/<platform>/`, and any development-only scripts, tools or source data (not
   shipped in the wheel) under `tools/<platform>/`.

5. Add a reference page at `docs/pdks/<platform>.md` (or an executed `.ipynb`, as for SOI220P),
   and add it and the notebooks to the `nav` of `mkdocs.yml`.

6. Add it to the PDK table of the README, and note it in `CHANGELOG.md`.
