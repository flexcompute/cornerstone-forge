# Contributor Installation

Follow these steps to set up a local development environment for Cornerstone Forge.

---

## Prerequisites

| Tool | Minimum version | Install |
|------|----------------|---------|
| Python | 3.10 | [python.org](https://www.python.org/downloads/) |
| Git | any | [git-scm.com](https://git-scm.com/) |

---

## 1 — Fork and clone

Fork the repository on GitHub, then clone your fork:

```bash
git clone https://github.com/<your-username>/cornerstone-forge
cd cornerstone-forge
```

---

## 2 — Install dependencies

Create and activate a virtual environment at the repository root, then install the package with
the test and development extras:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[test,dev]"
```

This installs:

- All shared dependencies (`photonforge`, etc.)
- `cornerstone-forge` itself in editable mode (all PDK subpackages)
- Test and development tools (pytest, ruff, pre-commit)

To edit and run the notebooks, install the notebook dependencies (see
[Notebooks](notebooks.md) for the full setup, including VS Code):

```bash
pip install -e ".[test,dev,notebooks]"
```

To build the documentation website, install the `docs` extra:

```bash
pip install -e ".[test,dev,docs]"
```

---

## 3 — Install pre-commit hooks

```bash
pre-commit install
```

This registers the hooks so that `ruff check` and `ruff format` run automatically on every `git commit`.

---

## 4 — Verify the setup

Run the test suite to confirm everything is working:

```bash
pytest
```

All tests should pass. You can also check that linting is clean:

```bash
ruff check .
ruff format --check .
```

---

## 5 — (Optional) Preview the documentation

With the `docs` extra installed:

```bash
mkdocs serve
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser; the preview reloads when a
page changes.

---

## Updating dependencies

Dependencies are declared in `pyproject.toml`: runtime dependencies in `dependencies`, and tool
dependencies in the `test`, `dev`, `notebooks` and `docs` extras under
`[project.optional-dependencies]`.
After editing them, reinstall:

```bash
pip install -e ".[test,dev]"
```
