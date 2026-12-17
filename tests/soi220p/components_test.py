"""Tests for the SOI220P library cells and component()."""

import math
from importlib.resources import files

import numpy as np
import photonforge as pf
import pytest
import tidy3d as td

from cornerstone_forge import soi220p as pdk
from cornerstone_forge.soi220p._component_data import _component_data

LIBRARY = files("cornerstone_forge.soi220p") / "library"


@pytest.fixture(scope="module")
def tech() -> pf.Technology:
    """The SOI220P technology, also set as the default technology."""
    t = pdk.soi220p()
    pf.config.default_technology = t
    return t


@pytest.fixture(scope="module")
def cells(tech) -> dict[str, pf.Component]:
    """Every library cell, loaded once."""
    return {name: pdk.component(name, technology=tech) for name in pdk.component_names}


def _names(*fragments):
    return [n for n in pdk.component_names if any(f in n for f in fragments)]


# ---------------------------------------------------------------------------
# Library
# ---------------------------------------------------------------------------


def test_component_names():
    """component_names lists the 42 cells of the library, sorted."""
    assert len(pdk.component_names) == 42
    assert list(pdk.component_names) == sorted(_component_data)


def test_library_files():
    """The library holds the GDS file of every cell and nothing else.

    No S-parameter data is shipped until Cornerstone backs it (issue #30).
    """
    assert {path.name for path in LIBRARY.iterdir() if path.is_file()} == {
        f"{name}.gds" for name in _component_data
    }


def test_unknown_name_raises(tech):
    """An unknown cell name raises ValueError."""
    with pytest.raises(ValueError, match="does not exist"):
        pdk.component("does_not_exist", technology=tech)


def test_default_technology(tech):
    """component() uses the default technology when none is given."""
    c = pdk.component(pdk.component_names[0])
    assert c.technology == tech


def test_warns_on_foreign_default_technology(tech):
    """component() warns when the default technology is not SOI220P."""
    pf.config.default_technology = pf.basic_technology()
    try:
        with pytest.warns(RuntimeWarning, match="does not seem supported"):
            try:
                pdk.component(pdk.component_names[0])
            except Exception:  # the basic technology lacks the SOI220P port specs
                pass
    finally:
        pf.config.default_technology = tech


# ---------------------------------------------------------------------------
# Ports
# ---------------------------------------------------------------------------


def test_ports_match_data(cells):
    """Every cell has the ports of its data, with their positions and specs."""
    for name, c in cells.items():
        data = _component_data[name]
        expected = [p[-1] for p in data["ports"]] + [p[-1] for p in data["gaussian_ports"]]
        assert sorted(c.ports) == sorted(expected), name
        for center, input_direction, spec_name, port_name in data["ports"]:
            port = c.ports[port_name]
            assert tuple(port.center) == pytest.approx(center), (name, port_name)
            assert port.input_direction == pytest.approx(input_direction), (name, port_name)
            assert port.spec == c.technology.ports[spec_name], (name, port_name)


@pytest.mark.parametrize(
    ("fragment", "ports"),
    [
        ("1x2_MMI", ["P1", "P2", "P3"]),
        ("Ysplitter", ["P1", "P2", "P3"]),
        ("2x2_MMI", ["P1", "P2", "P3", "P4"]),
        ("90deg_bend", ["P1", "P2"]),
        ("crossing", ["P1", "P2", "P3", "P4"]),
        ("_waveguide", ["P1", "P2"]),
    ],
)
def test_port_names_by_type(cells, fragment, ports):
    """Port names of the waveguide cells."""
    for name in _names(fragment):
        assert sorted(cells[name].ports) == ports, name


@pytest.mark.parametrize("name", _names("_GC"))
def test_grating_couplers(cells, name):
    """Every grating has one waveguide port and one fiber port."""
    c = cells[name]
    assert len([p for p in c.ports if p.startswith("P")]) == 1
    assert [p for p in c.ports if p.startswith("FP")] == ["FPvertical_1"]


def _overlap(a, b):
    """Area of the intersection of 2 structures."""
    return sum(s.area() for s in pf.boolean(a, b, "*"))


def test_terminals_match_data(cells):
    """Every cell has the terminals of its data: rectangles inside its contact pads."""
    for name, c in cells.items():
        data = _component_data[name]
        assert sorted(c.terminals) == sorted(t[-1] for t in data["terminals"]), name
        pads = c.get_structures((41, 0), depth=-1)
        for terminal_name, terminal in c.terminals.items():
            assert tuple(terminal.routing_layer) == (41, 0), (name, terminal_name)
            shape = terminal.structure
            assert isinstance(shape, pf.Rectangle), (name, terminal_name)
            inside = [pad for pad in pads if _overlap(shape, pad) == pytest.approx(shape.area())]
            assert len(inside) == 1, (name, terminal_name)


def test_heater_terminal_shapes(cells):
    """The heater terminals are the square sections of its pads, without their leads."""
    terminals = cells["Heater"].terminals
    assert np.allclose(terminals["E1"].structure.bounds(), ((110, 81), (210, 181)))
    assert np.allclose(terminals["E2"].structure.bounds(), ((-10, 81), (90, 181)))


@pytest.mark.parametrize("name", [*_names("_MZI"), "Heater"])
def test_heater_terminals(cells, name):
    """The heater and MZIs have the 2 terminals of the heater, and no electrical port."""
    c = cells[name]
    assert sorted(c.terminals) == ["E1", "E2"]
    assert all(p.startswith("FP") for p in c.ports)


@pytest.mark.parametrize(
    ("name", "spec_1", "spec_2"),
    [
        ("SOI220_1550nm_TE_strip_MM2SM_taper", "strip_1550nm_MM", "strip_1550nm"),
        ("SOI220_1550nm_TE_rib_MM2SM_taper", "rib_1550nm_MM", "rib_1550nm_TE"),
        ("SOI220_1550nm_TE_rib2strip_taper", "rib_1550nm_TE", "strip_1550nm"),
    ],
)
def test_taper_port_specs(cells, tech, name, spec_1, spec_2):
    """Each taper connects the expected cross-sections."""
    assert cells[name].ports["P1"].spec == tech.ports[spec_1]
    assert cells[name].ports["P2"].spec == tech.ports[spec_2]


def test_packaging_template_ports(cells):
    """The packaging template exposes its electrical, waveguide and fiber ports."""
    c = cells["Cell0_SOI220_1550nm_TE_Full_Packaging_Template"]
    assert len(c.terminals) == 62
    assert sum(p.startswith("FP") for p in c.ports) == 32
    assert sum(p.startswith("P") for p in c.ports) == 28


@pytest.mark.parametrize("tox", [1.0, 1.5])
def test_fiber_ports(tox):
    """Fiber ports are TE Gaussian beams in the top oxide, tilted by 6.9° from the normal."""
    tech = pdk.soi220p(tox_thickness=tox)
    c = pdk.component("SOI220_1550nm_TE_strip_GC", technology=tech)
    port = c.ports["FPvertical_1"]
    assert isinstance(port, pf.GaussianPort)
    # 0.5 µm below the top oxide surface, which is tox above the 220 nm silicon
    assert port.center[2] == pytest.approx(0.22 + tox - 0.5)
    vx, vy, vz = port.input_vector
    # Down, and towards the waveguide port of the grating
    assert vz == pytest.approx(-math.cos(math.radians(6.9)))
    assert (vx, vy) == pytest.approx((math.sin(math.radians(6.9)), 0))
    assert port.waist_radius == pytest.approx(5.2)
    assert port.polarization_angle == pytest.approx(90)


@pytest.mark.parametrize(
    ("name", "x"),
    [
        # Cornerstone's port, at the grating edge, moved into the grating for maximum coupling
        ("SOI220_1550nm_TE_strip_GC", -350.342 - 4.35),
        ("SOI220_1550nm_TE_rib_GC", -355.342 - 4.35),
        ("SOI220_1310nm_TE_strip_GC", -351.875 - 3.2),
        ("SOI220_1310nm_TE_rib_GC", -356.875 - 3.2),
        ("SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0", -24.098 - 6.9),
    ],
)
def test_fiber_port_positions(cells, name, x):
    """Fiber ports are centered where the beam couples best, inside the grating."""
    port = cells[name].ports["FPvertical_1"]
    assert tuple(port.center[:2]) == pytest.approx((x, 0))
    teeth = cells[name].get_structures((6, 0), depth=-1)
    assert min(t.bounds()[0][0] for t in teeth) < x < max(t.bounds()[1][0] for t in teeth)


def test_grating_model(tech):
    """The grating model uses the TE symmetry about y = 0; its absorbing layers keep the media.

    The simulation domain stops at the BOX and at the top oxide surface, and its absorbing layers
    hold the substrate and the air, whose reflections set the coupling efficiency.
    """
    c = pdk.component("SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0", technology=tech)
    model = c.models["Tidy3D"]
    assert tuple(model.parametric_kwargs["symmetry"]) == (0, -1, 0)
    frequency = pf.C_0 / 1.55
    sim = model.get_simulations(c, [frequency], sources=["FPvertical_1@0"])["FPvertical_1@0"]
    (_, _, z_min), (_, _, z_max) = sim.bounds
    z = sim.grid.boundaries.z
    grid = td.Grid(boundaries=td.Coords(x=[-40.001, -39.999], y=[-0.001, 0.001], z=z))
    index = np.sqrt(sim.epsilon_on_grid(grid, freq=frequency).values.squeeze().real)
    centers = (z[1:] + z[:-1]) / 2
    assert np.allclose(index[centers < z_min - 0.1], 3.48, atol=0.01)  # Si substrate
    assert np.allclose(index[centers > z_max + 0.1], 1.0)  # air


@pytest.mark.parametrize(
    "name", [n for n in _names("_GC") if n.startswith(("SOI220_1310", "SOI220_1550"))]
)
def test_no_model_for_long_gratings(cells, name):
    """The uniform gratings, with their 350 µm taper, are too large for a Tidy3D model."""
    if "focusing" in name:
        assert "Tidy3D" in cells[name].models
    else:
        assert "Tidy3D" not in cells[name].models
        assert cells[name].bounds()[1][0] - cells[name].bounds()[0][0] > 350


def test_apodized_grating(cells, tech):
    """Ports and layers of the apodized focusing grating coupler."""
    c = cells["SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0"]
    assert sorted(c.ports) == ["FPvertical_1", "P1"]
    assert c.ports["P1"].spec == tech.ports["strip_1550nm"]
    assert c.layers() == {(3, 0), (6, 0)}


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


def test_models(cells):
    """Passive cells have only a Tidy3D model, which is active."""
    for name, c in cells.items():
        if _component_data[name]["port_symmetries"] is None:
            assert not c.models, name
        else:
            assert set(c.models) == {"Tidy3D"}, name
            assert c.active_model_name == "Tidy3D", name


def test_uniform_gratings_without_model(cells):
    """The uniform grating couplers have no model: their 3D simulation would be too large."""
    for name in _names("TE_rib_GC", "TE_strip_GC"):
        assert not cells[name].models, name


def test_cells_without_models(cells):
    """MZIs, heater, lasers, photodiodes and packaging template have no model."""
    for name in _names("_MZI", "Heater", "_LD_", "_PD_", "Packaging"):
        assert not cells[name].models, name


def test_tidy3d_symmetries_cover_optical_ports(cells):
    """Port symmetries of the Tidy3D models only use the cells' waveguide ports."""
    for name, c in cells.items():
        model = c.models.get("Tidy3D")
        if model is None or not model.port_symmetries:
            continue
        used = {p for symmetry in model.port_symmetries for p in symmetry}
        assert used == {p for p in c.ports if p.startswith("P")}, name


# ---------------------------------------------------------------------------
# Layers
# ---------------------------------------------------------------------------


def test_component_layers_in_technology(cells, tech):
    """Every layer used by a cell is defined in the technology (and none is layer 60)."""
    tech_layers = {tuple(spec.layer) for spec in tech.layers.values()}
    for name, c in cells.items():
        missing = c.layers(include_dependencies=True) - tech_layers
        assert not missing, f"{name} uses layers missing from the technology: {missing}"


# ---------------------------------------------------------------------------
# Floorplans
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("position", [(0.0, 0.0), (100.0, -250.0)])
def test_floorplan_size_and_position(tech, position):
    """A floorplan has the requested size, with its corner at the requested position."""
    c = pdk.floorplan(x_width_mm=5.5, y_width_mm=4.9, position=position, technology=tech)
    (x0, y0), (x1, y1) = c.bounds()
    assert (x0, y0) == pytest.approx(position)
    assert (x1 - x0, y1 - y0) == pytest.approx((5500.0, 4900.0))


def test_floorplan_uses_given_technology(tech):
    """A floorplan is built on the technology it is given, not the default one."""
    pf.config.default_technology = pf.basic_technology()
    try:
        c = pdk.floorplan_5_5mm_x_4_9mm(technology=tech)
    finally:
        pf.config.default_technology = tech
    assert c.technology == tech
