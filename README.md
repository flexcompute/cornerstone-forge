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

A single package provides every PDK:

```bash
pip install cornerstone-forge
```

It requires Python 3.10 or newer and installs PhotonForge and Tidy3D as dependencies. To work on
the PDKs themselves, install from source by following the [contributor setup](#contributor-setup)
below.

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

The [SOI220P reference](https://flexcompute.github.io/cornerstone-forge/pdks/SOI220P/) lists the technology, its port specs and every
component, and the [example design notebook](https://flexcompute.github.io/cornerstone-forge/notebooks/SOI220P/example-design/) builds a
complete circuit with them.

---

## Contributor setup

### Prerequisites

- Python ≥ 3.10
- Git

### Steps

```bash
# 1. Clone (or fork then clone)
git clone https://github.com/<your-username>/cornerstone-forge
cd cornerstone-forge

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install the package in editable mode, with the test and dev tools
pip install -e ".[test,dev]"

# 4. Install pre-commit hooks
pre-commit install

# 5. Verify
pytest
```

> **Note** — The optional extras are `test`, `dev` (ruff, pre-commit), `notebooks` (Jupyter,
> nbconvert, `tidy3d-extras`) and `docs` (MkDocs, to build the documentation website). Combine
> them as needed, e.g. `pip install -e ".[test,dev,notebooks]"`.

### Common commands

| Task | Command |
|------|---------|
| Run tests | `pytest` |
| Run tests, cloud simulations included (uses FlexCredits) | `pytest --run-simulations` |
| Lint | `ruff check .` |
| Format | `ruff format .` |
| Preview docs | `mkdocs serve` |
| Build docs | `mkdocs build --strict` |

### Notebooks

The notebooks in `docs/notebooks/<technology>/` are Jupyter notebooks (`.ipynb`), stored executed
with their outputs, so they can be read, and published on the documentation website, without
running anything.

> **Note** — Running a notebook submits Tidy3D cloud simulations (which consume FlexCredits) or
> solves modes locally with `tidy3d-extras` (which needs a Tidy3D API key); each notebook says which
> at the top. See [Notebooks](https://flexcompute.github.io/cornerstone-forge/developers/notebooks/) in the contributor documentation to edit
> and re-execute them.

---

## Repository layout

```
cornerstone-forge/
├── pyproject.toml                  # cornerstone-forge project config
├── CHANGELOG.md                    # Release notes
├── mkdocs.yml                      # Documentation website (MkDocs)
├── overrides/                      # Templates replacing the website theme's own
├── docs/                           # Documentation website sources
│   ├── developers/                 # Contributor guides
│   ├── pdks/                       # One reference page per PDK
│   └── notebooks/SOI220P/          # Executed Jupyter notebooks (.ipynb)
├── .github/workflows/              # CI: tests, documentation website, PyPI releases
├── src/cornerstone_forge/
│   ├── SOI220P/                    # SOI 220 nm passive PDK
│   ├── si_220nm_passive/           # Deprecated, use SOI220P
│   └── SOI220A/, SOI340/, ...      # Other technologies (coming soon)
├── tests/                          # conftest.py: opt-in cloud simulations
│   └── SOI220P/
└── tools/
    └── SOI220P/                    # Dev-only scripts, tools and source data (not shipped)
```

---

## Contributing

Contributions are welcome. Please ensure that:

- All tests pass: `pytest`
- Code is lint-clean: `pre-commit run --all-files`
- New public functions include Google-style docstrings
- Notebooks you changed are re-executed and committed with their outputs
- Changes users would notice are noted under **Unreleased** in `CHANGELOG.md`

See the [contributor documentation](https://flexcompute.github.io/cornerstone-forge/developers/tools/) for the tools, workflows and
releases.
