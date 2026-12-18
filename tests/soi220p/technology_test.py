"""Tests for the SOI220P technology."""

import photonforge as pf
import pytest
from photonforge._live_viewer import pdks as live_viewer_pdks

from cornerstone_forge import soi220p as pdk


@pytest.fixture(scope="module")
def tech() -> pf.Technology:
    """The SOI220P technology with its default parameters."""
    return pdk.soi220p()


def test_name_and_version(tech):
    """The technology is Cornerstone's SOI220P PDK 1.2.0."""
    assert tech.name == "Cornerstone SOI220P"
    assert tech.version == "1.2.0"


@pytest.mark.filterwarnings("ignore:Parametric technology")
def test_keyword_only():
    """The technology parameters are keyword-only."""
    with pytest.raises(TypeError):
        pdk.soi220p(3.0)


def test_technology_loaded_in_liveviewer(tech):
    """The LiveViewer finds this PDK and loads its technology and every cell."""
    # Each photonforge.pdk entry point is a PDK of its own, named after the entry point.
    installed = {p["name"]: p for p in live_viewer_pdks.installed()}
    assert "Cornerstone SOI220P" in installed, "PDK not discovered by the LiveViewer"
    pdk_info = installed["Cornerstone SOI220P"]
    assert pdk_info["compatible"], pdk_info["reason"]

    result = live_viewer_pdks.load(pdk_info)
    assert "error" not in result, result.get("error")
    assert not result["failed"], f"cells that fail to load in the LiveViewer: {result['failed']}"
    assert result["technology"] == tech.name


def test_export_roundtrip(tech, tmp_path):
    """The technology survives a PHF write and load without loss."""
    tech_file = tmp_path / "tech.phf"
    pf.write_phf(tech_file, tech)
    assert pf.load_phf(tech_file)["technologies"][0] == tech


def test_plot_cross_section():
    """The cross-section plot of the stack runs."""
    pdk.plot_cross_section()


# ---------------------------------------------------------------------------
# Layers and design rules
# ---------------------------------------------------------------------------


def test_layer_numbers_unique(tech):
    """No two layers share the same (layer, datatype) tuple."""
    numbers = [tuple(spec.layer) for spec in tech.layers.values()]
    assert len(numbers) == len(set(numbers))


def test_layer_60_removed(tech):
    """GDS layer 60 (EBL gratings), removed from the process, is not defined."""
    assert (60, 0) not in {tuple(spec.layer) for spec in tech.layers.values()}
    assert tech.layers["grating_duv"].layer == (6, 0)


def test_packaging_layers_present(tech):
    """The laser and photodiode packaging layers are defined."""
    expected = {(43, 2), (47, 2), (140, 1), (143, 1), (144, 1), (147, 1), (150, 1), (151, 1)}
    assert expected <= {tuple(spec.layer) for spec in tech.layers.values()}


def test_only_contact_pads_are_conductive(tech):
    """Contact pads are the only metal; heater filaments are resistors, not conductors."""
    conductive = {name for name, spec in tech.layers.items() if spec.conductive}
    assert conductive == {"contact_pad"}
    assert list(tech.connected_layers) == []


@pytest.mark.parametrize(
    ("name", "min_width", "min_spacing"),
    [
        ("grating_duv", 0.2, 0.25),
        ("wg_lf", 0.35, 0.2),
        ("wg_df", 0.2, 0.35),
        ("rib_slab", 0.25, 0.25),
        ("heater_fil", 0.6, 5),
        ("contact_pad", 2, 5),
        ("Clad_Open_DF", 20, 20),
        ("Label_Etch_DF", 0.25, 0.25),
    ],
)
def test_design_rules(tech, name, min_width, min_spacing):
    """Minimum width and spacing of each layer, from the SOI220P DRC deck."""
    spec = tech.layers[name]
    assert spec.min_width == pytest.approx(min_width)
    assert spec.min_spacing == pytest.approx(min_spacing)


# ---------------------------------------------------------------------------
# Stack
# ---------------------------------------------------------------------------


def _extrusions(tech):
    """The first extrusion of each name."""
    extrusions = {}
    for spec in tech.extrusion_specs:
        extrusions.setdefault(spec.name, spec)
    return extrusions


def _limits(tech, name):
    """The limits of every extrusion of a name."""
    specs = [spec for spec in tech.extrusion_specs if spec.name == name]
    return {tuple(round(z, 9) for z in spec.limits) for spec in specs}


def test_extrusions_named_and_grouped(tech):
    """Every extrusion has a name and a group."""
    assert {spec.name for spec in tech.extrusion_specs} == {
        "Substrate",
        "BOX",
        "Top oxide",
        "Heater filament",
        "Contact pad",
        "Clad Open",
        "Strip",
        "Rib slab",
        "DUV grating",
    }
    assert {spec.group for spec in tech.extrusion_specs} == {"Substrate", "BEOL", "Silicon"}


def test_infinite_limits(tech):
    """An infinite extrusion limit is paired with 0 or another infinite limit.

    Tidy3D describes boxes by center and size, so a finite limit next to an infinite one loses its
    precision.
    """
    for spec in tech.extrusion_specs:
        low, high = spec.limits
        if pf.Z_INF in (abs(low), abs(high)):
            assert {abs(low), abs(high)} <= {0, pf.Z_INF}, spec.name


# Silicon of the waveguides: light-field waveguide etch (the polarity of every library cell)
_WG = pf.MaskSpec((3, 0)) - pf.MaskSpec((4, 0))
_CLAD_OPEN = pf.MaskSpec((22, 0))


def test_default_stack(tech):
    """Nominal thicknesses of the process overview (15 December 2026), deposited conformally.

    As in the process flow of Cornerstone's design guideline (50th call), the 1 µm top oxide
    follows the silicon below it, the heater filaments follow the oxide, and the contact pads
    follow the oxide and the heaters.
    """
    assert _limits(tech, "BOX") == {(-2.0, 0)}
    # Top oxide over the etched areas, the strip, the rib slab and the DUV grating grooves
    oxide = [
        (spec.mask_spec, tuple(round(z, 9) for z in spec.limits))
        for spec in tech.extrusion_specs
        if spec.name == "Top oxide"
    ]
    assert oxide == [
        (pf.MaskSpec(), (0, 1.0)),
        (_WG - pf.MaskSpec((6, 0)), (1.0, 1.22)),
        (pf.MaskSpec((5, 0)) - _WG, (1.0, 1.1)),
        (_WG * pf.MaskSpec((6, 0)), (1.0, 1.15)),
    ]
    # 0.22 µm heaters on each oxide level
    assert _limits(tech, "Heater filament") == {(1.0, 1.22), (1.0, 1.44), (1.0, 1.32), (1.0, 1.37)}
    # 0.22 µm contact pads on each oxide level and on the heaters over each of them
    assert _limits(tech, "Contact pad") == {
        (1.0, 1.22),
        (1.0, 1.44),
        (1.0, 1.32),
        (1.0, 1.37),
        (1.0, 1.66),
        (1.0, 1.54),
        (1.0, 1.59),
    }


def test_stack_order(tech):
    """Each extrusion overrides those before it, so the layers deposited last come first.

    The oxide steps fill the bottom of the heater and pad extrusions, and the heaters the bottom
    of the pad extrusions; the cladding opening and the silicon come last.
    """
    specs = tech.extrusion_specs

    def indices(name):
        return [i for i, spec in enumerate(specs) if spec.name == name]

    oxide_steps = [i for i in indices("Top oxide") if specs[i].limits[0] > 0]
    silicon = [i for i, spec in enumerate(specs) if spec.group == "Silicon"]
    (opening,) = indices("Clad Open")
    assert max(indices("Contact pad")) < min(indices("Heater filament"))
    assert max(indices("Heater filament")) < min(oxide_steps)
    assert max(oxide_steps) < opening < min(silicon)


@pytest.mark.parametrize("angle", [None, 0.0])
def test_sidewall_angles(angle):
    """Silicon sidewalls are tilted 6° by default and can be changed; other layers are vertical."""
    tech = pdk.soi220p() if angle is None else pdk.soi220p(sidewall_angle_si=angle)
    silicon_angle = 6.0 if angle is None else angle
    for spec in tech.extrusion_specs:
        expected = silicon_angle if spec.group == "Silicon" else 0
        assert spec.sidewall_angle == pytest.approx(expected), spec.name
        if spec.group == "Silicon":
            # The drawn width is the top width
            assert spec.reference == "top", spec.name


@pytest.mark.parametrize("box", [2.0, 3.0])
@pytest.mark.parametrize("tox", [1.0, 2.0])
def test_wafer_covers_the_component(box, tox):
    """Substrate, BOX and top oxide cover the whole component."""
    tech = pdk.soi220p(box_thickness=box, tox_thickness=tox)
    extrusions = _extrusions(tech)
    expected = {"Substrate": (-pf.Z_INF, 0), "BOX": (-box, 0), "Top oxide": (0, tox)}
    for name, limits in expected.items():
        assert extrusions[name].mask_spec == pf.MaskSpec(), name
        assert tuple(extrusions[name].limits) == pytest.approx(limits), name
    assert tech.extrusion_specs[:3] == [extrusions[name] for name in expected]


def test_cladding_opening(tech):
    """Clad_Open_DF removes the top oxide above the BOX; the silicon in the opening remains."""
    assert tech.layers["Clad_Open_DF"].layer == (22, 0)
    opening = _extrusions(tech)["Clad Open"]
    assert opening.mask_spec == _CLAD_OPEN
    assert opening.medium == tech.background_medium
    assert tuple(opening.limits) == (0, pf.Z_INF)
    specs = tech.extrusion_specs
    opening_index = specs.index(opening)
    for i, spec in enumerate(specs):
        if spec.group == "Silicon":
            assert i > opening_index, spec.name
        elif i != opening_index:
            assert i < opening_index, spec.name


def test_silicon_masks(tech):
    """Silicon remains where the light-field waveguide etch protects it, DUV gratings included."""
    extrusions = _extrusions(tech)
    assert extrusions["Strip"].mask_spec == _WG - pf.MaskSpec((6, 0))
    assert extrusions["DUV grating"].mask_spec == _WG * pf.MaskSpec((6, 0))
    assert extrusions["Rib slab"].mask_spec == pf.MaskSpec((5, 0)) - _WG


def test_tolerances(tech):
    """Thickness tolerances of the process overview are uniform random variables."""
    ranges = {v.name: v.value_spec["value_range"] for v in tech.random_variables}
    expected = {
        "waveguide_thickness": (0.2, 0.24),
        "rib_slab_thickness": (0.08, 0.12),
        "duv_gratings_thickness": (0.14, 0.16),
        "tox_thickness": (0.9, 1.1),
        "heater_fil_thickness": (0.21, 0.23),
        "contact_pad_thickness": (0.21, 0.23),
    }
    assert ranges.keys() == expected.keys()
    for name, value_range in expected.items():
        assert tuple(ranges[name]) == pytest.approx(value_range), name


def test_silicon_thicknesses(tech):
    """Strip, rib slab and DUV gratings start on the BOX; the DUV etch leaves 150 nm."""
    extrusions = _extrusions(tech)
    assert tuple(extrusions["Strip"].limits) == pytest.approx((0, 0.22))
    assert tuple(extrusions["Rib slab"].limits) == pytest.approx((0, 0.1))
    assert tuple(extrusions["DUV grating"].limits) == pytest.approx((0, 0.22 - 0.07))


def test_background_is_air(tech):
    """Above the top oxide is air, the background medium."""
    assert tech.background_medium.permittivity == 1.0


# ---------------------------------------------------------------------------
# Port specs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "width", "core_width", "slab_width"),
    [
        ("strip_1310nm", 1.0, 0.4, None),
        ("rib_1310nm_TE", 1.5, 0.4, 10.4),
        ("strip_1550nm", 1.0, 0.45, None),
        ("rib_1550nm_TE", 1.5, 0.45, 10.45),
        ("strip_1550nm_MM", 10.5, 10.0, None),
        ("rib_1550nm_MM", 11.0, 10.0, 20.0),
    ],
)
def test_optical_port_specs(tech, name, width, core_width, slab_width):
    """Optical port specs: single TE mode, domain width, and waveguide profile.

    The spec width is the width of the mode domain; the waveguide width is the first path
    profile.
    """
    spec = tech.ports[name]
    assert spec.width == pytest.approx(width)
    assert spec.path_profiles[0][0] == pytest.approx(core_width)
    if slab_width is not None:
        assert spec.path_profiles[1][0] == pytest.approx(slab_width)
    assert spec.num_modes == 1
    assert spec.polarization == "TE"


@pytest.mark.parametrize("waveguide_thickness", [0.22, 0.24])
def test_port_limits(waveguide_thickness):
    """Optical port domains extend 0.4 µm below and above the silicon core, at any thickness."""
    tech = pdk.soi220p(waveguide_thickness=waveguide_thickness)
    for name, spec in tech.ports.items():
        assert tuple(spec.limits) == pytest.approx((-0.4, waveguide_thickness + 0.4)), name


def test_ports_are_optical(tech):
    """Port specs are optical: the heaters' electrical connections are terminals of the cells."""
    assert all(spec.classification == "optical" for spec in tech.ports.values())


def test_no_target_neff(tech):
    """No port spec needs a target effective index: mode 0 is the fundamental TE mode."""
    assert all(not spec.target_neff for spec in tech.ports.values())
