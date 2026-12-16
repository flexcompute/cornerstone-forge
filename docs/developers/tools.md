# Developer Tools

This page describes the tools used to develop, test, and document Cornerstone Forge.

---

## pip and setuptools

Cornerstone Forge is a single Python package, `cornerstone-forge`, built with
[setuptools](https://setuptools.pypa.io/) and installed with pip into a virtual environment. Each
Cornerstone technology is a subpackage of `cornerstone_forge`, and the root `pyproject.toml` holds
the package metadata, dependencies and tool configuration.

```
cornerstone-forge/              ← project root (pyproject.toml)
└── src/cornerstone_forge/
    ├── SOI220P/                ← PDK subpackage
    ├── SOI220A/, SOI340/, ...  ← placeholder subpackages (coming soon)
    └── si_220nm_passive/       ← deprecated, use SOI220P
```

Tool dependencies are grouped in optional extras:

| Extra | Contents |
|-------|----------|
| `test` | pytest |
| `dev` | ruff, pre-commit |
| `notebooks` | Jupyter kernel, nbconvert, `tidy3d-extras` and the libraries the notebooks import |
| `docs` | MkDocs, mkdocs-jupyter and PyMdown Extensions, to build the documentation website |

Key commands (inside the activated `.venv/`):

| Command | Purpose |
|---------|---------|
| `pip install -e .` | Install the package and its runtime dependencies in editable mode |
| `pip install -e ".[test,dev]"` | Contributor setup |
| `pip install -e ".[test,dev,notebooks,docs]"` | Everything |
| `python -m build` | Build the wheel and sdist into `dist/` (needs `pip install build`) |

---

## pre-commit

[pre-commit](https://pre-commit.com/) runs automated checks before every `git commit`. The configuration lives in `.pre-commit-config.yaml` at the repository root.

Active hooks:

| Hook | Tool | What it does |
|------|------|-------------|
| `ruff-check` | ruff | Lints Python files and auto-fixes safe issues |
| `ruff-format` | ruff | Formats Python files |

The hooks come from [ruff-pre-commit](https://github.com/astral-sh/ruff-pre-commit), pinned to the
same ruff version as the `dev` extra, so they need no virtual environment.

Install the hooks after cloning:

```bash
pre-commit install
```

Run manually against all files:

```bash
pre-commit run --all-files
```

---

## ruff

[ruff](https://docs.astral.sh/ruff/) is the project's linter and formatter, configured in the root `pyproject.toml` under `[tool.ruff]`.

Enabled rule sets include `D` (Google-style docstrings), `E`/`W` (pycodestyle), `F` (pyflakes), `B` (bugbear), `I` (isort), `UP` (pyupgrade), and several others.

```bash
ruff check .          # lint
ruff check --fix .    # lint and auto-fix
ruff format .         # format
ruff format --check . # check formatting without writing
```

---

## pytest

[pytest](https://docs.pytest.org/) is the test runner. Tests live in `tests/`, with one directory
per PDK subpackage (e.g. `tests/SOI220P/`). `tests/conftest.py` (the simulation opt-in below) and
`tests/notebooks_test.py` apply to the whole repository.

```bash
pytest                         # run all tests
pytest tests/SOI220P/          # run one PDK's tests
pytest -v                      # verbose output
```

Test files follow the `*_test.py` naming convention and are organised by topic:

| File | Covers |
|------|--------|
| `technology_test.py` | Technology definition, layers, design rules, thicknesses, port specs, extrusions, LiveViewer discovery |
| `components_test.py` | Component catalogue, port counts, port names, naming conventions |
| `models_test.py` | S-parameter data models loaded from the foundry CSV files |
| `materials_test.py` | Optical material fits against the foundry refractive-index data |
| `package_test.py` | `cornerstone_forge.__version__` matches `pyproject.toml`; deprecated and placeholder modules warn |
| `simulation_test.py` | Port modes solved in the Tidy3D cloud (opt-in, see below) |
| `notebooks_test.py` | Every notebook is stored executed, top to bottom, without errors |

### Simulation tests are opt-in

Tests that submit Tidy3D cloud jobs (FDTD, mode solver, ...) use FlexCredits, so a plain `pytest`
never runs them:

- Mark such a test with `@pytest.mark.simulation` (or set `pytestmark` in its module). It is
  skipped, with a note in the summary, unless pytest runs with `--run-simulations`.
- `tests/conftest.py` blocks Tidy3D's web requests in every other test: a test that reaches the
  cloud without the marker (for instance `component.s_matrix()` on a Tidy3D model, or
  `pf.port_modes()`, which uses the remote mode solver by default) fails with an error that says
  so, before it contacts the server. This holds whether or not a Tidy3D API key is configured.

```bash
pytest --run-simulations                 # everything, cloud simulations included
pytest --run-simulations -m simulation   # only the cloud simulations
```

The simulation tests need a Tidy3D API key. CI has none and never runs them.

---

## Jupyter

The notebooks in `docs/notebooks/<technology>/` are [Jupyter](https://jupyter.org/) notebooks
(`.ipynb`), stored executed with their outputs. The `notebooks` extra installs the Jupyter kernel,
nbconvert, `tidy3d-extras` (local mode solver) and the libraries the notebooks import. Edit them in
VS Code (Python and Jupyter extensions, with the `.venv/` interpreter selected) or any other Jupyter
front end.

```bash
# Re-execute a notebook in place (submits Tidy3D cloud simulations or local mode solves)
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 \
    --ExecutePreprocessor.record_timing=False \
    --NotebookExporter.preprocessors='["nbconvert.preprocessors.CoalesceStreamsPreprocessor"]' \
    <path/to/notebook>.ipynb
```

See [Notebooks](notebooks.md) for what each option does and the full workflow.

---

## Documentation website

The website is built with [MkDocs](https://www.mkdocs.org/) and its Read the Docs theme,
configured in `mkdocs.yml`, from the Markdown pages and notebooks in `docs/`. Its home page is the
README. [mkdocs-jupyter](https://github.com/danielfrg/mkdocs-jupyter)
renders the notebooks from their stored outputs, without running them, so the build needs only the
`docs` extra: no Tidy3D API key, and not even `cornerstone_forge` itself.

```bash
mkdocs serve           # live preview at http://127.0.0.1:8000/cornerstone-forge/
mkdocs build --strict  # build the static site to build/, as CI does
```

`overrides/` holds the templates that replace the theme's own (`custom_dir` in `mkdocs.yml`): the
breadcrumbs bar shows a **Download notebook** link on notebook pages instead of an "Edit on GitHub"
link on every page.
