"""Tests for the SOI220P component catalogue and component() entry point."""

import photonforge as pf
import pytest
import yaml

from cornerstone_forge import SOI220P as pdk
from cornerstone_forge.SOI220P._utils import _GDS_DIR

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def tech() -> pf.Technology:
    """Build the PDK technology once for the entire module and set it as default."""
    t = pdk.soi220p_pdk()
    pf.config.default_technology = t
    return t


# ---------------------------------------------------------------------------
# Component catalogue structure
# ---------------------------------------------------------------------------


def test_components_are_callable():
    """Test that every entry in the components dict is a callable factory."""
    for name, factory in pdk.components.items():
        assert callable(factory), f"components['{name}'] is not callable"


def test_component_names_non_empty():
    """Test that the component catalogue contains at least one entry."""
    assert len(pdk.component_names) > 0


def test_all_components_covered():
    """Test that component_names equals the union of all band catalogues."""
    combined = set(
        pdk.oband_component_names + pdk.cband_component_names + pdk.allband_component_names
    )
    assert combined == set(pdk.component_names)


def test_band_catalogues_are_pairwise_disjoint():
    """Test that no component name appears in more than one band catalogue."""
    oband = set(pdk.oband_component_names)
    cband = set(pdk.cband_component_names)
    allband = set(pdk.allband_component_names)
    overlaps = (oband & cband) | (oband & allband) | (cband & allband)
    assert overlaps == set(), f"Band catalogues share component names: {overlaps}"


# ---------------------------------------------------------------------------
# component() entry point
# ---------------------------------------------------------------------------


def test_component_unknown_name_raises(tech):
    """Test that requesting an unknown name raises ValueError."""
    with pytest.raises(ValueError, match="not found in the library"):
        pdk.component("does_not_exist", technology=tech)


def test_component_uses_explicit_technology(tech):
    """Test that component() accepts an explicit technology argument."""
    name = pdk.oband_component_names[0]
    c = pdk.component(name, technology=tech)
    assert isinstance(c, pf.Component)


def test_component_uses_default_technology(tech):
    """Test that component() falls back to pf.config.default_technology."""
    # tech fixture already set pf.config.default_technology
    name = pdk.oband_component_names[0]
    c = pdk.component(name)
    assert isinstance(c, pf.Component)


def test_component_warns_on_incompatible_technology():
    """Test that component() warns when the default technology name is not recognised.

    The warning is only issued when technology=None so the default is inspected.
    The subsequent component load raises KeyError (missing port specs), which is
    expected and suppressed here — only the warning is under test.
    """
    foreign_tech = pf.basic_technology()
    saved = pf.config.default_technology
    pf.config.default_technology = foreign_tech
    try:
        with pytest.warns(RuntimeWarning, match="does not seem compatible"):
            try:
                pdk.component(pdk.oband_component_names[0])
            except Exception:
                pass
    finally:
        pf.config.default_technology = saved


# ---------------------------------------------------------------------------
# Instantiation — all bands
# ---------------------------------------------------------------------------


def test_oband_components(tech):
    """Test that every O-band component instantiates as a pf.Component."""
    for name in pdk.oband_component_names:
        c = pdk.component(name, technology=tech)
        assert isinstance(c, pf.Component), f"{name} did not return a Component"


def test_cband_components(tech):
    """Test that every C-band component instantiates as a pf.Component."""
    for name in pdk.cband_component_names:
        c = pdk.component(name, technology=tech)
        assert isinstance(c, pf.Component), f"{name} did not return a Component"


def test_allband_components(tech):
    """Test that every band-agnostic component instantiates as a pf.Component."""
    for name in pdk.allband_component_names:
        c = pdk.component(name, technology=tech)
        assert isinstance(c, pf.Component), f"{name} did not return a Component"


# ---------------------------------------------------------------------------
# Naming conventions
# ---------------------------------------------------------------------------

_OBAND_PREFIXES = ("SOI220_1310nm_",)
_CBAND_PREFIXES = ("SOI220_1550nm_", "SOI220_Full_LD_", "SOI220_Half_LD_", "SOI220_PD_")


def test_oband_naming_convention():
    """Test that all O-band names start with the 1310 nm prefix."""
    for name in pdk.oband_component_names:
        assert name.startswith(_OBAND_PREFIXES), (
            f"O-band component '{name}' does not start with any of {_OBAND_PREFIXES}"
        )


def test_cband_naming_convention():
    """Test that all C-band names start with a 1550 nm, laser or photodiode prefix."""
    for name in pdk.cband_component_names:
        assert name.startswith(_CBAND_PREFIXES), (
            f"C-band component '{name}' does not start with any of {_CBAND_PREFIXES}"
        )


# ---------------------------------------------------------------------------
# Ports
# ---------------------------------------------------------------------------

_GDS_CELLS = [n for n in pdk.component_names if (_GDS_DIR / f"{n}.yaml").exists()]


@pytest.mark.parametrize("name", _GDS_CELLS)
def test_all_yaml_ports_attached(tech, name: str):
    """Test that every port in the YAML spec is attached, i.e. no two port names clash."""
    with open(_GDS_DIR / f"{name}.yaml") as f:
        n_yaml_ports = len(yaml.safe_load(f).get("ports", []))
    c = pdk.component(name, technology=tech)
    assert len(c.ports) == n_yaml_ports, (
        f"{name}: {n_yaml_ports} ports in the YAML spec, {len(c.ports)} attached"
    )


@pytest.mark.parametrize(
    "name", [n for n in pdk.component_names if "1x2_MMI" in n or "Ysplitter" in n]
)
def test_1x2_splitter_has_three_ports(tech, name: str):
    """Test that every 1x2 MMI and Y-splitter has exactly three ports."""
    c = pdk.component(name, technology=tech)
    assert sorted(c.ports) == ["P1", "P2", "P3"], f"{name}: got {sorted(c.ports)}"


@pytest.mark.parametrize("name", [n for n in pdk.component_names if "2x2_MMI" in n])
def test_2x2_mmi_has_four_ports(tech, name: str):
    """Test that every 2x2 MMI has exactly four ports."""
    c = pdk.component(name, technology=tech)
    assert len(c.ports) == 4, f"{name}: expected 4 ports, got {len(c.ports)}"


@pytest.mark.parametrize("name", [n for n in pdk.component_names if "90deg_bend" in n])
def test_bend_has_two_ports(tech, name: str):
    """Test that every 90-degree bend has exactly two ports."""
    c = pdk.component(name, technology=tech)
    assert len(c.ports) == 2, f"{name}: expected 2 ports, got {len(c.ports)}"


@pytest.mark.parametrize("name", [n for n in pdk.component_names if "crossing" in n])
def test_crossing_has_four_ports(tech, name: str):
    """Test that every waveguide crossing has exactly four ports."""
    c = pdk.component(name, technology=tech)
    assert len(c.ports) == 4, f"{name}: expected 4 ports, got {len(c.ports)}"


@pytest.mark.parametrize("name", [n for n in pdk.component_names if n.endswith("_waveguide")])
def test_waveguide_has_two_ports(tech, name: str):
    """Test that every straight waveguide has exactly two ports."""
    c = pdk.component(name, technology=tech)
    assert len(c.ports) == 2, f"{name}: expected 2 ports, got {len(c.ports)}"


@pytest.mark.parametrize("name", [n for n in pdk.component_names if "_GC" in n and "_LD_" not in n])
def test_grating_coupler_has_one_port(tech, name: str):
    """Test that every grating coupler has one waveguide port and one fiber port."""
    c = pdk.component(name, technology=tech)
    waveguide_ports = [p for p in c.ports if not p.startswith("FP")]
    fiber_ports = [p for p in c.ports if p.startswith("FP")]
    assert len(waveguide_ports) == 1, (
        f"{name}: expected 1 waveguide port, got {len(waveguide_ports)}"
    )
    assert len(fiber_ports) == 1, f"{name}: expected 1 fiber port, got {len(fiber_ports)}"


@pytest.mark.parametrize("name", [n for n in pdk.component_names if "_MZI" in n])
def test_mzi_has_two_electrical_ports(tech, name: str):
    """Test that every MZI exposes exactly two electrical ports, E1 and E2.

    Fiber ports (``FP*``, for the on-cell grating couplers that access the MZI)
    are excluded, since their count is device-specific.
    """
    c = pdk.component(name, technology=tech)
    non_fiber_ports = sorted(p for p in c.ports if not p.startswith("FP"))
    assert non_fiber_ports == ["E1", "E2"], f"{name}: expected ports E1, E2, got {non_fiber_ports}"


@pytest.mark.parametrize(
    ("name", "mm_spec", "sm_spec"),
    [
        ("SOI220_1550nm_TE_strip_MM2SM_taper", "strip_1550nm_MM", "strip_1550nm"),
        ("SOI220_1550nm_TE_rib_MM2SM_taper", "rib_1550nm_MM", "rib_1550nm_TE"),
        ("SOI220_1550nm_TE_rib2strip_taper", "rib_1550nm_TE", "strip_1550nm"),
    ],
)
def test_taper_port_specs(tech, name: str, mm_spec: str, sm_spec: str):
    """Test that each taper connects the expected cross-sections."""
    c = pdk.component(name, technology=tech)
    assert c.ports["P1"].spec == tech.ports[mm_spec]
    assert c.ports["P2"].spec == tech.ports[sm_spec]


def test_packaging_template_ports(tech):
    """Test that the packaging template exposes its electrical, optical and fiber ports."""
    c = pdk.component("Cell0_SOI220_1550nm_TE_Full_Packaging_Template", technology=tech)
    assert sum(p.startswith("E") for p in c.ports) == 62
    assert sum(p.startswith("FP") for p in c.ports) == 32
    assert sum(p.startswith("P") for p in c.ports) == 28


# ---------------------------------------------------------------------------
# Component models
# ---------------------------------------------------------------------------


def test_component_model_matches_optical_ports(tech):
    """Test that every Tidy3D model's port symmetries cover the component's optical ports."""
    for name in pdk.component_names:
        c = pdk.component(name, technology=tech)
        if "Tidy3D" not in c.models or not c.models["Tidy3D"].port_symmetries:
            continue
        # port_symmetries contains (name, Port) tuples from .items(); extract names only
        model_port_names = set()
        for pair in c.models["Tidy3D"].port_symmetries:
            for item in pair:
                model_port_names.add(item[0] if isinstance(item, tuple) else item)
        optical_ports = {p for p in c.ports if not p.startswith(("E", "FP"))}
        assert model_port_names == optical_ports, (
            f"{name}: Tidy3D model ports {model_port_names} != optical ports {optical_ports}"
        )


# ---------------------------------------------------------------------------
# SOI220P apodized focusing grating coupler
# ---------------------------------------------------------------------------

_APODIZED_GC = "SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0"


def test_apodized_gc_ports_and_layers(tech):
    """Test the ports and layers of the apodized focusing grating coupler."""
    c = pdk.component(_APODIZED_GC, technology=tech)
    assert sorted(c.ports) == ["FPvertical_1", "P1"]
    assert isinstance(c.ports["FPvertical_1"], pf.FiberPort)
    assert c.ports["P1"].spec == tech.ports["strip_1550nm"]
    assert c.layers() == {(3, 0), (6, 0)}


# ---------------------------------------------------------------------------
# Layers
# ---------------------------------------------------------------------------


def test_no_component_uses_layer_60(tech):
    """Test that no component has geometry on GDS layer 60, removed from the process."""
    for name in pdk.component_names:
        c = pdk.component(name, technology=tech)
        assert (60, 0) not in c.layers(include_dependencies=True), (
            f"{name} has geometry on layer (60, 0)"
        )


def test_component_layers_in_technology(tech):
    """Test that every layer used by a component is defined in the technology."""
    tech_layers = {tuple(spec.layer) for spec in tech.layers.values()}
    for name in pdk.component_names:
        c = pdk.component(name, technology=tech)
        missing = c.layers(include_dependencies=True) - tech_layers
        assert not missing, f"{name} uses layers missing from the technology: {missing}"


# ---------------------------------------------------------------------------
# Floorplans
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("position", [(0.0, 0.0), (100.0, -250.0)])
def test_floorplan_size_and_position(tech, position):
    """Test that a floorplan has the requested size, with its corner at the requested position."""
    c = pdk.components["floorplan"](
        x_width_mm=5.5, y_width_mm=4.9, position=position, technology=tech
    )
    (x0, y0), (x1, y1) = c.bounds()
    assert (x0, y0) == pytest.approx(position)
    assert (x1 - x0, y1 - y0) == pytest.approx((5500.0, 4900.0))


def test_floorplan_uses_given_technology(tech):
    """Test that a floorplan is built on the technology it is given, not the default one."""
    saved = pf.config.default_technology
    pf.config.default_technology = pf.basic_technology()
    try:
        c = pdk.component("floorplan_5_5mm_x_4_9mm", technology=tech)
    finally:
        pf.config.default_technology = saved
    assert c.technology.name == tech.name
