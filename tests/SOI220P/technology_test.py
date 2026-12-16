"""Tests for the cornerstone_forge.SOI220P technology definition."""

import json
import pathlib

import photonforge as pf
import pytest
from photonforge._live_viewer import pdks as live_viewer_pdks

from cornerstone_forge import SOI220P as pdk
from cornerstone_forge.SOI220P._layers import _connections, _layer_specs, _thicknesses
from cornerstone_forge.SOI220P._ports import _ports
from cornerstone_forge.SOI220P.technology import soi220p_pdk

# ---------------------------------------------------------------------------
# Load technology test
# ---------------------------------------------------------------------------


def test_load_technology():
    """Test that the technology can be loaded without errors."""
    tech = pdk.soi220p_pdk()
    pf.config.default_technology = tech
    print(
        f"Loaded technology '{tech.name}' version"
        f"{tech.version} with {len(tech.layers)} layers"
        f" and {len(tech.ports)} port specs."
    )


# ---------------------------------------------------------------------------
# LiveViewer test
# ---------------------------------------------------------------------------


def test_technology_loaded_in_liveviewer():
    """Test that the LiveViewer finds this PDK and loads its technology."""
    # Each photonforge.pdk entry point is a PDK of its own, named after the entry point.
    installed = {p["name"]: p for p in live_viewer_pdks.installed()}
    assert "Cornerstone SOI220P" in installed, "PDK not discovered by the LiveViewer"
    pdk_info = installed["Cornerstone SOI220P"]
    assert pdk_info["compatible"], pdk_info["reason"]

    result = live_viewer_pdks.load(pdk_info)
    assert "error" not in result, result.get("error")
    assert not result["failed"], f"cells that fail to load in the LiveViewer: {result['failed']}"
    assert result["technology"] == soi220p_pdk().name


# ---------------------------------------------------------------------------
# Export test
# ---------------------------------------------------------------------------


def test_export(tmp_path):
    """Test that the technology can be exported and re-imported without loss of information."""
    tech = pdk.soi220p_pdk()
    tech_file = tmp_path / "tech.phf"
    pf.write_phf(tech_file, tech)
    tech_loaded = pf.load_phf(tech_file)["technologies"][0]
    assert tech_loaded.name == tech.name
    assert tech_loaded.version == tech.version
    assert tech_loaded.layers == tech.layers
    assert tech_loaded.ports == tech.ports
    assert tech_loaded.extrusion_specs == tech.extrusion_specs
    assert tech_loaded.background_medium == tech.background_medium
    assert tech_loaded == tech


def test_demo():
    """Test that the demo script runs without errors."""
    _ = pdk.plot_cross_section()


# ---------------------------------------------------------------------------
# Port spec correctness
# ---------------------------------------------------------------------------

port_specs = _ports(_thicknesses)


def test_strip_1310nm_port_spec():
    """Test that the strip_1310nm port spec has the expected parameters.

    Note: spec.width is the port simulation area width, not the waveguide
    width, which instead comes from the first path_profiles entry.
    """
    spec = port_specs["strip_1310nm"]
    assert spec.width == pytest.approx(0.8)
    assert spec.path_profiles[0][0] == pytest.approx(0.4)  # wg_lf (strip core) width
    assert spec.num_modes == 1
    assert spec.polarization == "TE"


def test_rib_1310nm_port_spec():
    """Test that the rib_1310nm_TE port spec has the expected parameters.

    Note: spec.width is the port simulation area width, not the waveguide
    width, which instead comes from the first path_profiles entry.
    """
    spec = port_specs["rib_1310nm_TE"]
    assert spec.width == pytest.approx(1.0)
    assert spec.path_profiles[0][0] == pytest.approx(0.4)  # wg_lf (rib core) width
    assert spec.path_profiles[1][0] == pytest.approx(10.4)  # rib_slab width
    assert spec.num_modes == 1
    assert spec.polarization == "TE"


def test_strip_1550nm_port_spec():
    """Test that the strip_1550nm port spec has the expected parameters.

    Note: spec.width is the port simulation area width, not the waveguide
    width, which instead comes from the first path_profiles entry.
    """
    spec = port_specs["strip_1550nm"]
    assert spec.width == pytest.approx(1.0)
    assert spec.path_profiles[0][0] == pytest.approx(0.45)  # wg_lf (strip core) width
    assert spec.num_modes == 1
    assert spec.polarization == "TE"


def test_rib_1550nm_port_spec():
    """Test that the rib_1550nm_TE port spec has the expected parameters.

    Note: spec.width is the port simulation area width, not the waveguide
    width, which instead comes from the first path_profiles entry.
    """
    spec = port_specs["rib_1550nm_TE"]
    assert spec.width == pytest.approx(1.5)
    assert spec.path_profiles[0][0] == pytest.approx(0.45)  # wg_lf (rib core) width
    assert spec.path_profiles[1][0] == pytest.approx(10.45)  # rib_slab width
    assert spec.num_modes == 1
    assert spec.polarization == "TE"


def test_optical_port_domains_match_convergence_study():
    """Test that the optical port specs use the domains selected by the convergence study.

    The study (notebooks/SOI220P/optical_ports_boundary_web.ipynb) exports the smallest converged
    limits and width of each spec to outputs/optimal_port_specs.json.
    """
    study = pathlib.Path(__file__).parents[2] / "notebooks/SOI220P/outputs/optimal_port_specs.json"
    optimal = json.loads(study.read_text())
    assert set(optimal) == {name for name, spec in port_specs.items() if name != "dc"}
    for name, domain in optimal.items():
        spec = port_specs[name]
        assert spec.limits == pytest.approx((domain["limits_zmin"], domain["limits_zmax"])), name
        assert spec.width == pytest.approx(domain["width"]), name


def test_dc_port_spec():
    """Test that the dc (electrical) port spec has zero default radius."""
    spec = port_specs["dc"]
    assert spec.default_radius == 0
    assert spec.width == pytest.approx(80)


def test_all_port_specs_present():
    """Test that all required port spec keys are present in _ports."""
    required = {
        "strip_1310nm",
        "rib_1310nm_TE",
        "strip_1550nm",
        "rib_1550nm_TE",
        "strip_1550nm_MM",
        "rib_1550nm_MM",
        "dc",
    }
    assert required <= set(port_specs.keys())


@pytest.mark.parametrize(
    ("name", "core_width", "slab_width"),
    [("strip_1550nm_MM", 10.0, None), ("rib_1550nm_MM", 10.0, 20.0)],
)
def test_multimode_port_specs(name, core_width, slab_width):
    """Test the multimode port specs used by the MM2SM tapers."""
    spec = port_specs[name]
    assert spec.path_profiles[0][0] == pytest.approx(core_width)
    if slab_width is not None:
        assert spec.path_profiles[1][0] == pytest.approx(slab_width)
    assert spec.width > core_width
    assert spec.num_modes == 1
    assert spec.polarization == "TE"


# ---------------------------------------------------------------------------
# Layer specs
# ---------------------------------------------------------------------------


def test_layer_numbers_unique():
    """Test that no two layers share the same (layer, datatype) tuple."""
    seen: dict[tuple, str] = {}
    for name, spec in _layer_specs.items():
        key = tuple(spec.layer)
        assert key not in seen, f"Layer number {key} is used by both '{seen[key]}' and '{name}'"
        seen[key] = name


def test_layer_60_removed():
    """Test that GDS layer 60 (EBL gratings), removed from the process, is not defined."""
    assert "grating_ebl" not in _layer_specs
    assert all(tuple(spec.layer) != (60, 0) for spec in _layer_specs.values())
    assert _layer_specs["grating_duv"].layer == (6, 0)


def test_packaging_layers_present():
    """Test that the SOI220P laser and photodiode packaging layers are defined."""
    expected = {(43, 2), (47, 2), (140, 1), (143, 1), (144, 1), (147, 1), (150, 1), (151, 1)}
    assert expected <= {tuple(spec.layer) for spec in _layer_specs.values()}


# ---------------------------------------------------------------------------
# Layer thicknesses
# ---------------------------------------------------------------------------


def test_thicknesses_keys():
    """Test that all process layer thickness entries are present."""
    required = {
        "box",
        "strip",
        "rib_slab",
        "duv_gratings",
        "tox",
        "heater_fil",
        "contact_pad",
    }
    assert required <= set(_thicknesses.keys())


def test_duv_grating_thickness_matches_70nm_etch():
    """Test that DUV-etched grating regions keep 220 nm - 70 nm = 150 nm of silicon."""
    assert _thicknesses["duv_gratings"] == pytest.approx(_thicknesses["strip"] - 0.07)


# ---------------------------------------------------------------------------
# Electrical connections and design rules
# ---------------------------------------------------------------------------


def test_only_contact_pads_are_conductive():
    """Test that contact pads are the only metal and that no layers connect across boundaries.

    Heater filaments are resistive devices, not conductors.
    """
    conductive = {name for name, spec in _layer_specs.items() if spec.conductive}
    assert conductive == {"contact_pad"}
    assert _connections == []


@pytest.mark.parametrize(
    ("name", "min_width", "min_spacing"),
    [
        ("grating_duv", 0.2, 0.25),
        ("wg_lf", 0.35, 0.2),
        ("wg_df", 0.2, 0.35),
        ("rib_slab", 0.25, 0.25),
        ("heater_fil", 0.6, 5),
        ("contact_pad", 2, 5),
        ("Label_Etch_DF", 0.25, 0.25),
    ],
)
def test_design_rules(name, min_width, min_spacing):
    """Test the minimum width and spacing of each layer against the SOI220P DRC deck."""
    spec = _layer_specs[name]
    assert spec.min_width == pytest.approx(min_width)
    assert spec.min_spacing == pytest.approx(min_spacing)


# ---------------------------------------------------------------------------
# Technology
# ---------------------------------------------------------------------------


def test_technology_name():
    """Test that the technology has the expected name."""
    tech = soi220p_pdk()
    assert tech.name == "cornerstone-SOI220P-forge"


def test_technology_version():
    """Test that the technology version string is set to the subpackage version."""
    tech = soi220p_pdk()
    assert tech.version == pdk.__version__


def test_technology_has_layers():
    """Test that the technology exposes all PDK layers."""
    tech = soi220p_pdk()
    for layer_name in _layer_specs:
        assert layer_name in tech.layers, f"Layer '{layer_name}' missing from technology"


def test_technology_has_ports():
    """Test that the technology exposes all port specs."""
    tech = soi220p_pdk()
    for port_name in port_specs:
        assert port_name in tech.ports, f"Port spec '{port_name}' missing from technology"


def test_technology_substrate_adds_two_extrusion():
    """Test that include_substrate=True adds exactly two extrusions to the stack."""
    tech_no_sub = soi220p_pdk(include_substrate=False)
    tech_with_sub = soi220p_pdk(include_substrate=True)
    assert len(tech_with_sub.extrusion_specs) == len(tech_no_sub.extrusion_specs) + 2


def test_technology_export_roundtrip(tmp_path):
    """Test that the technology survives a write/load roundtrip without data loss."""
    tech = soi220p_pdk()
    tech_file = tmp_path / "tech.phf"
    pf.write_phf(tech_file, tech)
    tech_loaded = pf.load_phf(tech_file)["technologies"][0]
    assert tech_loaded == tech


def test_area_outside_of_layout_is_air():
    """Test that the area outside of the layout is assigned the background medium."""
    # Test that the background is air
    tech = soi220p_pdk()
    assert tech.background_medium.permittivity == 1.0

    # Test that a point far outside the layout is assigned the background medium
    # Gaussian port will return an error if it intersects multiple media,
    # so we place it far from the layout to ensure it only intersects the background medium
    c2 = pf.Component("test_component_2", technology=tech)
    c2.add_reference(
        pf.parametric.straight(technology=tech, port_spec=tech.ports["rib_1550nm_TE"], length=5.0)
    )
    gaussian_port_x = pf.GaussianPort(
        center=(
            -5.0,
            0.0,
            0.0,
        ),
        input_vector=(1, 0, 0),
        waist_radius=2.0,
        polarization_angle=0,  # for TE mode, in this case
    )
    gaussian_port_y = pf.GaussianPort(
        center=(
            0.0,
            -10.0,
            0.0,
        ),
        input_vector=(0, 1, 0),
        waist_radius=2.0,
        polarization_angle=0,  # for TE mode, in this case
    )
    gaussian_port_z = pf.GaussianPort(
        center=(
            0.0,
            0.0,
            +5.0,
        ),
        input_vector=(0, 0, 1),
        waist_radius=2.0,
        polarization_angle=0,  # for TE mode, in this case
    )

    c2.add_port([gaussian_port_x, gaussian_port_y, gaussian_port_z])
    pf.tidy3d_plot(c2, x=0.2)
