# Changelog

All notable changes to Cornerstone Forge, newest first.

## Unreleased

### Changed

- ⚠️ The silicon sidewalls are tilted 6° from vertical by default (was 0°), as Cornerstone reports
  for its silicon etches: `sidewall_angle_si` defaults to 6°. The drawn width is the top width, so
  a 450 nm strip is about 496 nm wide at its bottom. The other layers stay vertical.
- The example design notebook and the S matrix of its grating coupler are simulated again, with
  the tilted sidewalls.

## v0.4.0 (2026-12-17)

This release gives Cornerstone Forge the structure of the other PhotonForge PDKs and aligns the
SOI220P technology with Cornerstone's current PDK, release 1.2.0
([cornerstone-uos/cornerstone-pdk@8ee990c](https://github.com/cornerstone-uos/cornerstone-pdk/tree/8ee990c/SOI220P)),
and with the process flow of its design guideline. It is the first release published to PyPI.
Package version `0.4.0`, technology version `1.2.0`.

### Added

- Releases are published to PyPI from version tags (`build-packages.yml`, with trusted
  publishing).
- Opt-in cloud simulation tests: tests marked `simulation` run only with
  `pytest --run-simulations`, and every other test is blocked from reaching the Tidy3D cloud. CI
  runs without a Tidy3D API key.
- Minimum width and spacing of the SOI220P layers, from Cornerstone's SOI220P DRC deck.
- The notebooks are stored executed, with their results, and a test checks that they are.
- The `Clad_Open_DF` layer (22/0), which Cornerstone offers for SOI220P as an additional service:
  the top oxide is removed where it is drawn. Its design rules are those of Cornerstone's SiN
  PDKs.
- Monte Carlo random variables for the thickness tolerances of Cornerstone's process overview,
  uniform within each tolerance.
- The port symmetries of the Tidy3D models are validated in simulation, with
  `Tidy3DModel.test_port_symmetries` (#2).

### Changed

- ⚠️ The SOI220P subpackage is `cornerstone_forge.soi220p`, in lower case as Python packages are,
  and has the structure of the other PhotonForge PDKs. `soi220p()` replaces `soi220p_pdk()`
  and takes keyword arguments only; its technology is "Cornerstone SOI220P", version 1.2.0
  (Cornerstone's PDK release). Cells load with `component(cell_name, technology)`, listed in
  `component_names`: the per-cell functions, the `components` dict and the per-band name lists
  are removed, and the floorplans are `floorplan`, `floorplan_5_5mm_x_4_9mm` and
  `floorplan_11_47mm_x_4_9mm`. The cells' ports and models come from a table generated from
  Cornerstone's cell data, which is no longer shipped, so pyyaml is no longer needed.
- ⚠️ The fiber ports of the grating couplers are Gaussian beams in the top oxide (SMF-28 waist,
  Cornerstone's 6.9° coupling angle), centered where they couple best: 4.35 µm (1550 nm), 3.2 µm
  (1310 nm) or 6.9 µm (apodized focusing grating) into the grating from Cornerstone's ports, which
  mark its edge and lose about 3 dB. The apodized focusing grating has a Tidy3D model, with its
  TE symmetry about y = 0. The uniform gratings have no model: with their 350 µm taper, a Tidy3D
  simulation would cost hundreds of FlexCredits.
- ⚠️ The stack always includes the silicon substrate, and `soi220p()` no longer takes
  `include_substrate`. The substrate, BOX and top oxide cover the whole component, instead of
  1 µm around the silicon. The port modes are unchanged.
- ⚠️ The SOI220P stack follows Cornerstone's process overview of 15 December 2026: a 2 µm BOX
  (was 3 µm), a 1 µm top oxide (was 2 µm), and 0.22 µm heater filaments (was 0.15 µm). As in the
  process flow of Cornerstone's design guideline (50th call), the top oxide follows the silicon,
  the heater filaments follow the oxide, and the contact pads follow the oxide and the heaters.
  Layer descriptions, colors and fill patterns follow Cornerstone's files, and the floorplan layer
  is `Floorplan` (was `FloorPlan`).
- ⚠️ Sidewalls are vertical by default: `sidewall_angle_si` defaults to 0° (was 5°), and
  `sidewall_angle_tin` is removed, so the heater filaments are always vertical, like the contact
  pads.
- ⚠️ The optical port specs use domains on which their mode has converged, from a rewritten
  convergence study, with a margin for technology changes: they extend 0.4 µm below and above the
  silicon core, instead of 0.5 µm vertical domains that clipped the modes. The strip
  port specs are single-mode TE, like the rib specs. In ring
  simulations, the clipped ports cost about 4.5 % of power per coupler pass.
- ⚠️ The component factories and `component()` take `technology` instead of `tech`, as other
  PhotonForge cells do (positional calls are unchanged).
- ⚠️ `contact_pad` is the only conductive layer: heater filaments are no longer connected to the
  pads. The port specs no longer set `target_neff`.
- ⚠️ The electrical connections of the cells (`E<n>`) are terminals, instead of ports: the
  rectangular section of their contact pad, without its lead to the heater. The `dc` port spec is
  removed.
- Packaging uses setuptools and pip extras (`test`, `dev`, `notebooks`, `docs`) instead of uv, and
  ruff 0.14.1. PhotonForge 2.3 or newer is required.
- The documentation website is built with MkDocs (Read the Docs theme and mkdocs-jupyter) instead
  of Quarto. Notebooks live in `docs/notebooks/`, and the SOI220P reference page is an executed
  notebook. The user installation and usage pages are folded into the README, which is the home
  page. Notebook pages link to download the notebook. Release notes are this changelog.
- The example design notebook needs 4 FDTD simulations (about 14 FlexCredits) instead of about 40
  (up to 94 FlexCredits): the coupler arms use waveguide models and the coupling regions port
  symmetries. Its grating couplers are the apodized focusing gratings, whose S matrix the notebook
  loads from a Touchstone file next to it, simulated with their Tidy3D model by
  `tools/SOI220P/example_grating_data.py`.

### Fixed

- The multimode port specs carry their fundamental TE mode: their target effective index
  selected the TE6 mode.
- The silicon of the DUV-etched gratings follows the light-field waveguide etch, as the strips do:
  grating polygons that extend beyond `wg_lf` no longer add silicon there.
- The floorplan cells are built on the technology they are given (they failed in the LiveViewer)
  and placed at their position (a non-zero position shrank them).
- The "Testing Variations" updates of the example design notebook selected no component.
- The LiveViewer test for PhotonForge 2.2 and newer.

### Removed

- ⚠️ `cornerstone_forge.si_220nm_passive`, deprecated since SOI220P replaced it, and the
  placeholder subpackages of the platforms that are not available yet (`SOI220A`, `SOI340`,
  `SOI500`, `SiN200`, `SiN300`, `Si_sus_bias` and `Ge_on_Si`).
- `notebooks/SOI220P/outputs/optimal_port_specs.json`, the Quarto website and `uv.lock`.
- ⚠️ The S-parameter data models of the 90° bends, strip crossings and strip grating couplers.
  Their data came from the previous PDK with no recorded source, and Cornerstone does not publish
  S parameters for SOI220P: the package only ships data that Cornerstone backs or that is reliably
  measured (#30). The bends and crossings use their Tidy3D models, and the uniform grating
  couplers have no model.

**Full Changelog**: https://github.com/flexcompute/cornerstone-forge/compare/v0.3.1-alpha...v0.4.0

## v0.3.1-alpha (2026-12-04)

This release migrates Cornerstone Forge to Cornerstone's **SOI220P** PDK
([cornerstone-uos/cornerstone-pdk@5ec39c6](https://github.com/cornerstone-uos/cornerstone-pdk/tree/5ec39c6/SOI220P)),
which replaces the SI 220 nm passive PDK, and moves the documentation website to Quarto.
Package version `0.3.1`, technology version `0.3.1`.

### Main features

#### SOI220P PDK

- New subpackage `cornerstone_forge.SOI220P`, with the technology factory `soi220p_pdk()`
  (technology name `cornerstone-SOI220P-forge`).
- All 42 upstream SOI220P cells are wrapped, in the O-band, C-band and band-agnostic catalogues.
  This includes the new apodized focusing grating coupler and the laser and photodiode packaging
  templates.
- New packaging layers for the laser and photodiode templates: `LD_Trench`, `LD_BottomContacts`,
  `PD_BBox`, `LD_BBox`, `LD_Waveguide`, `PD_Active`, `PD_Exclusion` and `LD_Exclusion`.
- New multimode port specs `strip_1550nm_MM` and `rib_1550nm_MM` (10 µm core).
- Fiber ports (`vertical_te` in the PDK YAML files) are declared as `pf.FiberPort`, named
  `FP<name>` (e.g. `FPvertical_1`).
- Port symmetries are declared on the Tidy3D models of the MMIs, Y-splitters, crossings, bends
  and straight waveguides. They match the geometry of every cell, but have not been validated in
  simulation yet (#2).
- S-parameter data is kept for the cells whose layout did not change in SOI220P: the 90° bends,
  strip crossings and strip grating couplers.
- The port widths of `strip_1310nm` (0.7937 µm), `rib_1310nm_TE` (1.2999 µm) and `strip_1550nm`
  (0.9259 µm) come from a new convergence study with the local Tidy3D mode solver.
- The PhotonForge LiveViewer PDK entry point now loads SOI220P.
- Placeholder modules for the other Cornerstone technologies (`SOI220A`, `SOI340`, `SOI500`,
  `SiN200`, `SiN300`, `Si_sus_bias` and `Ge_on_Si`) warn on import that they are coming soon.

#### Quarto documentation website

- The website is now a Quarto project (`_quarto.yml`), replacing MkDocs. It is built and deployed
  to GitHub Pages by `.github/workflows/docs.yml`.
- The SOI220P reference page shows the technology, its layers and port specs, and a gallery of all
  components, computed at build time.
- A Notebooks section publishes the SOI220P notebooks, each with an author and an abstract.
- The notebooks that only solve for modes (sidewall angle sensitivity and port boundary
  optimisation) use the local Tidy3D mode solver from `tidy3d-extras`, at no FlexCredit cost.
  They are disabled by `run_mode_solves = False` until the website build has a Tidy3D API key (#1).
- New `pdk_review.qmd` notebook to review the ports of every component in the LiveViewer.
- Release notes are published on the website, under **Users**.

### ⚠️ Breaking changes

- `cornerstone_forge.si_220nm_passive` no longer provides any PDK content. Importing it emits a
  `FutureWarning`; use `cornerstone_forge.SOI220P` instead.
- `cornerstone_forge.si_220nm_active` has been removed.
- Cell names follow the SOI220P convention (e.g. `SOI220_1550nm_TE_strip_2x2_MMI`).
- Electrical ports are named `E<n>` instead of `P<n>` (e.g. the MZI heater ports are `E1` and
  `E2`), so that they no longer clash with optical ports of the same number.
- GDS layer 60 (EBL gratings) is gone, together with the `grating_ebl` layer and the
  `ebeam_gratings_thickness` parameter.
- S-parameter data was removed for the cells whose layout changed (MMIs, rib crossings, rib and EBL
  grating couplers); these cells now use their Tidy3D models.
- The documentation dependency group `docs` was removed. Install `--group notebooks` to build the
  website.

**PRs:** #26, #27
**Full Changelog**: https://github.com/flexcompute/cornerstone-forge/compare/v0.2.1-alpha...v0.3.1-alpha

## v0.2.1-alpha (2026-11-10)

Patch release in response to the upstream Cornerstone SOI220P update. Package version `0.3.1`, technology version `0.2.11`.

### What's changed

#### GDS layer 60 → layer 6
- Layer `(60, 0)` `Si_Etch0_EBL_DF_94nm` (EBL gratings) was removed from the Cornerstone SOI220P process. Gratings are now only on `(6, 0)` `Si_Etch1_DUV_DF_70nm`.
- PDK cells with geometry on layer 60 are remapped to layer 6 when loaded.
- The `grating_ebl` layer and its extrusions have been removed. `ebeam_gratings_thickness` is deprecated and ignored.

#### New cell
- `SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0`: apodized focusing grating coupler, TE strip, 1550 nm. Ports: `P1` (`strip_1550nm`) and `FPvertical_1`.

#### Deprecations
- All cells using the old Cornerstone naming convention (`SOI220nm_*`, `Cell0_SOI220_Full_1550nm_Packaging_Template`) emit a `FutureWarning` and will be replaced by their SOI220P equivalents (#23).

### ⚠️ Breaking changes
- The `"grating_ebl"` layer alias no longer exists. Use `"grating_duv"`.
- `SOI220nm_1550nm_TE_RIB_EBL_Apodised_Grating_Coupler` is now on layer 6 and is extruded with the DUV grating etch.

**PR:** #24
**Full Changelog**: https://github.com/flexcompute/cornerstone-forge/compare/v0.2.0-alpha...v0.2.1-alpha

## v0.2.0-alpha (2026-10-21)

### What's changed
* fix: replace import-time material fitting by @lucas-flexcompute in https://github.com/flexcompute/cornerstone-forge/pull/13
* Lower Python requirement to match PhotonForge by @lucas-flexcompute in https://github.com/flexcompute/cornerstone-forge/pull/12
* Refactor/refactor as single package by @David-GERARD in https://github.com/flexcompute/cornerstone-forge/pull/14
* Feat/migrate notebooks to quarto by @David-GERARD in https://github.com/flexcompute/cornerstone-forge/pull/15
* Enable support for PhotonForge 2.0.0 by @David-GERARD in https://github.com/flexcompute/cornerstone-forge/pull/20

### New Contributors
* @lucas-flexcompute made their first contribution in https://github.com/flexcompute/cornerstone-forge/pull/13

**Full Changelog**: https://github.com/flexcompute/cornerstone-forge/compare/v0.1.0-alpha...v0.2.0-alpha

## v0.1.0-alpha (2026-09-29)

### Main features

Cornerstone Forge provides PhotonForge-ready implementations of Cornerstone silicon photonics PDKs.

#### uv workspace + packages for each PDKs repo organisation

The repository is structured as a uv workspace with separate Python packages aligned to the PDK organisation: `csforge-si_220nm_passive` and `csforge-si_220nm_active`.  
This enables shared tooling and dependency management at the root while keeping each PDK package independently versionable and maintainable.

#### GitHub Pages documentation website

Documentation is built with MkDocs and organized for both users and developers, with a dedicated passive-PDK reference section.  
The project includes a documentation workflow intended for publishing a GitHub Pages documentation website.

### Features implemented (chronological)

1. **2026-09-22 — Initial project baseline (PR #3)**
   - Workspace structure with multi-package layout for `csforge-si_220nm_passive` and `csforge-si_220nm_active`.
   - Passive SOI 220 nm technology stack implementation (materials, layers, extrusions, ports, utilities, and technology factory).
   - Passive component catalogue integration backed by GDS/YAML assets and S-parameter data across O-band/C-band plus band-agnostic cells.
   - Public package APIs for component discovery and instantiation.
   - Initial test suite for package, technology, components, and models.
   - Documentation setup (root docs, user/developer guides, passive PDK reference) with MkDocs configuration.
   - Contributor/developer tooling and CI workflows (`pytest`, Ruff/pre-commit, docs workflow).

2. **2026-09-22 — Passive PDK example design notebook (PR #7)**
   - Added `csforge-si_220nm_passive/notebooks/example-design.ipynb` as an initial practical design/example notebook for the passive PDK.
