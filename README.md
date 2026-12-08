# Cornerstone Forge

[PhotonForge](https://docs.flexcompute.com/projects/photonforge/en/latest/) implementation of [Cornerstone's silicon photonics PDKs](https://github.com/cornerstone-uos/cornerstone-pdk).

The `cornerstone-forge` package bundles one subpackage per Cornerstone technology. Each subpackage provides a parametric `pf.Technology` definition and a pre-loaded component catalogue that plug directly into PhotonForge's simulation and layout environment.

**Documentation:** <https://flexcompute.github.io/cornerstone-forge/>

---

## Available PDKs

| Subpackage | Technology | Bands | Status |
|------------|-----------|-------|--------|
| `cornerstone_forge.SOI220P` | SOI 220 nm — passive, with heaters | O-band (1310 nm), C-band (1550 nm) | Available |
| `cornerstone_forge.SOI220A` | SOI 220 nm — active | — | Coming soon |
| `cornerstone_forge.SOI340` | SOI 340 nm — passive, with heaters | — | Coming soon |
| `cornerstone_forge.SOI500` | SOI 500 nm — passive, with heaters | — | Coming soon |
| `cornerstone_forge.SiN200` | SiN 200 nm, with heaters (visible) | — | Coming soon |
| `cornerstone_forge.SiN300` | SiN 300 nm, with heaters | — | Coming soon |
| `cornerstone_forge.Si_sus_bias` | Suspended Si (3.8 µm) | — | Coming soon |
| `cornerstone_forge.Ge_on_Si` | Germanium on silicon (mid-IR) | — | Coming soon |

> **Note** — `cornerstone_forge.si_220nm_passive` is deprecated: Cornerstone replaced the SI 220 nm passive PDK with SOI220P. Use `cornerstone_forge.SOI220P` instead.

---

## Installation

> **Coming soon** — `cornerstone-forge` will be published to PyPI.

To use the PDKs today, install from source by following the [contributor setup](#contributor-setup) below.

---

## Quick start

```python
import photonforge as pf
from cornerstone_forge import SOI220P as pdk

# Register the technology globally
pf.config.default_technology = pdk.soi220p_pdk()

# Pick a component from the catalogue
mmi = pdk.component("SOI220_1550nm_TE_strip_1x2_MMI")
print(list(mmi.ports.keys()))  # ['P1', 'P2', 'P3']
```

---

## Contributor setup

### Prerequisites

- Python ≥ 3.10
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Git
- [Quarto CLI](https://quarto.org/docs/get-started/) (only needed to edit and run the notebooks)

### Steps

```bash
# 1. Clone (or fork then clone)
git clone https://github.com/<your-username>/cornerstone-forge
cd cornerstone-forge

# 2. Install the package and all dependencies (including dev tools)
uv sync --group dev

# 3. Install pre-commit hooks
uv run pre-commit install

# 4. Verify
uv run pytest
```

> **Note** — This project is a single [uv project](https://docs.astral.sh/uv/concepts/projects/).
> `uv sync` installs `cornerstone-forge` in editable mode into the root `.venv/`.

### Common commands

| Task | Command |
|------|---------|
| Run tests | `uv run pytest` |
| Lint | `uv run ruff check .` |
| Format | `uv run ruff format .` |
| Preview docs | `uv run --group notebooks quarto preview` |
| Build docs | `uv run --group notebooks quarto render` |
| Preview a notebook | `uv run --group notebooks quarto preview notebooks/SOI220P/example-design.qmd` |

### Notebooks (Quarto)

The notebooks in `notebooks/<technology>/` are [Quarto](https://quarto.org/) documents (`.qmd`).

1. Download and install the Quarto CLI from the [Quarto website](https://quarto.org/docs/get-started/).
2. Install the notebook dependencies (Jupyter kernel) into the project's `.venv/`:

    ```bash
    uv sync --group dev --group notebooks
    uv run --group notebooks quarto check jupyter   # Python path must point to .venv/
    ```

3. In VS Code, install the [Quarto extension](https://marketplace.visualstudio.com/items?itemName=quarto.quarto)
   (plus the Python and Jupyter extensions to run cells), then run **>Python: Select Interpreter** in the VSCode command space (top of the window).
   and choose `./.venv/bin/python`. **Run Cell** and **Quarto: Preview** then use the project environment.
4. From the terminal, always run Quarto through uv so it uses `.venv/`:
   `uv run --group notebooks quarto preview <file>.qmd` or `uv run --group notebooks quarto render <file>.qmd`.

> **Note** — Notebooks set `run_fdtd = False` by default, so rendering them never submits
> Tidy3D cloud simulations (which consume FlexCredits). Set it to `True` to run them.

---

## Repository layout

```
cornerstone-forge/
├── pyproject.toml                  # cornerstone-forge project config
├── _quarto.yml                     # Documentation website (Quarto)
├── docs/
│   └── pdks/                       # One reference page per PDK
├── src/cornerstone_forge/
│   ├── SOI220P/                    # SOI 220 nm passive PDK
│   ├── si_220nm_passive/           # Deprecated, use SOI220P
│   └── SOI220A/, SOI340/, ...      # Other technologies (coming soon)
├── tests/
│   └── SOI220P/
├── notebooks/                      # Quarto (.qmd) notebooks
│   └── SOI220P/
└── tools/
    └── SOI220P/                    # Dev-only scripts and source data (not shipped)
```

---

## Contributing

Contributions are welcome. Please ensure that:

- All tests pass: `uv run pytest`
- Code is lint-clean: `uv run pre-commit run --all-files`
- New public functions include Google-style docstrings
