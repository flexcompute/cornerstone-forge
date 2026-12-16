"""Technology for Cornerstone's SOI220P (SOI 220 nm passive) PDK.

Layers, design rules, thicknesses and their tolerances follow Cornerstone's SOI220P PDK 1.2.0,
as documented on 15 December 2026:

- process overview: https://github.com/cornerstone-uos/cornerstone-pdk/blob/main/SOI220P/process_overview.yaml
- layers: https://github.com/cornerstone-uos/cornerstone-pdk/blob/main/SOI220P/layers.lyp
- DRC deck: https://github.com/cornerstone-uos/cornerstone-pdk/blob/main/SOI220P/drc_rules.lydrc
"""

from typing import Literal

import photonforge as pf
import photonforge.typing as pft
import tidy3d as td

_Media = pft.Medium | dict[Literal["optical", "electrical"], pft.Medium]

# Si and SiO2: pole-residue fits of Cornerstone's refractive-index data
# (tools/SOI220P/material_data), with RMS errors of 2.7e-7 and 9.1e-8. Computed by
# tools/SOI220P/medium_converter.py.
_si = td.PoleResidue(
    name="Si",
    frequency_range=(td.C_0 / 1.696618164, td.C_0 / 1.20036),
    eps_inf=3.7371244591392223,
    poles=(
        (
            (-2.4749310695950344 - 5409336334076108j),
            (0.011698101037747616 + 2.149535736029855e16j),
        ),
    ),
)
_sio2 = td.PoleResidue(
    name="SiO2",
    frequency_range=(td.C_0 / 1.696618164, td.C_0 / 1.20036),
    eps_inf=1.0,
    poles=(
        (
            (-107180818797.50146 - 2.107698565181634e16j),
            (120918337033.9588 + 1.1802170411030126e16j),
        ),
        (
            (-2710098717904.57 - 1335787689340574.2j),
            (-414.5364296905884 + 12403.74851713746j),
        ),
        (
            (-11929149.301192597 - 49382888497796.734j),
            (1340462.9927088812 + 386932412752946.4j),
        ),
    ),
)

# TiN heater: refractive index at 1550 nm from
# https://refractiveindex.info/?shelf=main&book=TiN&page=Shkondin; thermal conductivity
# (W/(μm·K)) and specific heat capacity (J/(kg·K)) from
# https://www.flexcompute.com/tidy3d/examples/notebooks/ThermallyTunedRingResonator/
_tin = td.MultiPhysicsMedium(
    optical=td.Medium(permittivity=3.2303**2, name="TiN"),
    heat=td.SolidMedium(conductivity=28e-6, capacity=598, name="TiN"),
    name="TiN",
)

# Electrical permittivities of the oxide and silicon (typical values), and the air above the
# top oxide
_sio2_electrical = td.Medium(permittivity=4.2, name="SiO2")
_si_electrical = td.Medium(permittivity=12.3, name="Si")
_air = td.Medium(permittivity=1, name="Air")

# Contact pads: aluminum, as in gdsfactory's Cornerstone PDK
# (https://github.com/gdsfactory/cspdk/blob/main/cspdk/si220/cband/tech.py).
_al = td.material_library["Al"]["Rakic1995"]

# Cross-layer electrical connections: none. contact_pad is the only conductive layer; heater
# filaments are resistors, and a conductive filament would join the two terminals of a heater.
_connected_layers = []


@pf.parametric_technology
def soi220p(
    *,
    box_thickness: pft.PositiveDimension = 2.0,
    waveguide_thickness: pft.PositiveDimension = 0.22,
    rib_slab_thickness: pft.PositiveDimension = 0.1,
    duv_gratings_thickness: pft.PositiveDimension = 0.15,
    tox_thickness: pft.PositiveDimension = 1.0,
    heater_fil_thickness: pft.PositiveDimension = 0.22,
    contact_pad_thickness: pft.PositiveDimension = 0.22,
    sidewall_angle_si: pft.Angle = 5.0,
    sidewall_angle_tin: pft.Angle = 5.0,
    sio2: _Media = {"optical": _sio2, "electrical": _sio2_electrical},
    si: _Media = {"optical": _si, "electrical": _si_electrical},
    tin: _Media = _tin,
    al: _Media = _al,
    air: _Media = _air,
) -> pf.Technology:
    """Technology for Cornerstone's SOI220P (SOI 220 nm passive) PDK 1.2.0.

    Args:
        box_thickness: Bottom oxide (BOX) thickness.
        waveguide_thickness: Silicon thickness of the strip waveguides.
        rib_slab_thickness: Silicon thickness of the rib slab.
        duv_gratings_thickness: Silicon thickness left in DUV-etched grating regions (the 220 nm
          strip minus the 70 nm shallow etch).
        tox_thickness: Top oxide thickness.
        heater_fil_thickness: Heater filament (TiN) thickness.
        contact_pad_thickness: Contact pad (Al) thickness.
        sidewall_angle_si: Sidewall angle (in degrees) of the silicon layers.
        sidewall_angle_tin: Sidewall angle (in degrees) of the heater filaments.
        sio2: Oxide medium, for the BOX and the top oxide.
        si: Silicon medium, for the substrate and the waveguides.
        tin: Heater filament medium.
        al: Contact pad medium.
        air: Medium above the top oxide, also used as background medium.

    Returns:
        Technology: SOI220P technology definition.

    Note:
        The silicon substrate, BOX and top oxide cover the whole component, except that the top
        oxide is removed where ``Clad_Open_DF`` is drawn. The top oxide is conformal: over
        silicon, its top surface rises by the thickness of the silicon below, and the heater
        filaments and contact pads sit on it.

        The silicon follows the light-field polarity of the waveguide etch, in which every cell
        of the library is drawn: silicon remains where ``wg_lf`` is drawn, minus any ``wg_df``.
        Cornerstone's process overview also covers the dark-field polarity, ``wg_lf or not
        wg_df``, which would fill a light-field design with silicon.

        The thickness tolerances of the process overview are the technology's random variables,
        uniform within the tolerance, for Monte Carlo analyses.
    """
    # Layers of the process overview, with their descriptions and design rules, in the colors and
    # fill patterns of Cornerstone's layer properties (layers.lyp).
    layers = {
        "grating_duv": pf.LayerSpec(
            layer=(6, 0),
            description=(
                "[Si_Etch1_DUV_DF_70nm] DUV-defined grating couplers. Layer will be etched."
            ),
            color="#ff000018",
            pattern="\\\\",
            min_width=0.2,
            min_spacing=0.25,
        ),
        "wg_lf": pf.LayerSpec(
            layer=(3, 0),
            description=(
                "[Si_Etch2_LF_120nm] Waveguide layer, defines both strip and rib. Layer will be "
                "protected."
            ),
            color="#9580ff18",
            pattern="\\\\",
            min_width=0.35,
            min_spacing=0.2,
        ),
        "wg_df": pf.LayerSpec(
            layer=(4, 0),
            description=(
                "[Si_Etch2_DF_120nm] Waveguide layer, defines both strip and rib. Layer will be "
                "etched."
            ),
            color="#0000ff18",
            pattern="\\\\",
            min_width=0.2,
            min_spacing=0.35,
        ),
        "rib_slab": pf.LayerSpec(
            layer=(5, 0),
            description="[Si_Etch3_LF_100nm_to_BOX] Rib protect layer. Layer will be protected.",
            color="#00ffff18",
            pattern="\\\\",
            min_width=0.25,
            min_spacing=0.25,
        ),
        "heater_fil": pf.LayerSpec(
            layer=(39, 0),
            description="[Heat_Fil_LF] Heater filaments (light), layer will become metal.",
            color="#ffcb1118",
            pattern="xx",
            min_width=0.6,
            min_spacing=5,
        ),
        "contact_pad": pf.LayerSpec(
            layer=(41, 0),
            description="[Heat_CP_LF] Heater contact pads (light), layer will become metal.",
            color="#60606018",
            pattern="\\",
            conductive=True,
            min_width=2,
            min_spacing=5,
        ),
        # Offered for SOI220P as an additional service (changelog of the PDK 1.1.0), defined as in
        # Cornerstone's SiN200 and SiN300 PDKs, whose design rules it takes
        "Clad_Open_DF": pf.LayerSpec(
            layer=(22, 0),
            description="[Clad_Open_DF] Area for oxide etching (dark), layer will be etched.",
            color="#ffae4b18",
            pattern="xx",
            min_width=20,
            min_spacing=20,
        ),
        "Floorplan": pf.LayerSpec(
            layer=(99, 0),
            description="[Floorplan] Cell outline",
            color="#f3ff8018",
            pattern="hollow",
        ),
        "Label_Etch_DF": pf.LayerSpec(
            layer=(100, 0),
            description=(
                "[Label_Etch_DF] Labels (dark), will be etched, will not be checked in DRC"
            ),
            color="#00408018",
            pattern="/",
            min_width=0.25,
            min_spacing=0.25,
        ),
        # Packaging layers for laser and photodiode integration (information only)
        "LD_Trench": pf.LayerSpec(
            layer=(47, 2),
            description=(
                "[LD_Trench] Packaging - laser slot definition for laser integration (etch till "
                "Si substrate + 5um Si etch) (darkfield)."
            ),
            color="#80000018",
            pattern=".",
        ),
        "LD_BottomContacts": pf.LayerSpec(
            layer=(43, 2),
            description=(
                "[LD_BottomContacts] Packaging - bottom contacts for laser integration within the "
                "laser slot (lightfield)"
            ),
            color="#ff00ff18",
            pattern="xx",
        ),
        "PD_BBox": pf.LayerSpec(
            layer=(140, 1),
            description="[PD_BBox] PD bounding box",
            color="#9580ff18",
            pattern="hollow",
        ),
        "LD_BBox": pf.LayerSpec(
            layer=(143, 1),
            description="[LD_BBox] laser die bounding box",
            color="#80500018",
            pattern="hollow",
        ),
        "LD_Waveguide": pf.LayerSpec(
            layer=(144, 1),
            description="[LD_Waveguide] laser waveguide overlay",
            color="#0000ff18",
            pattern="+",
        ),
        "PD_Active": pf.LayerSpec(
            layer=(147, 1),
            description="[PD_Active] active area for photodetector",
            color="#ff00ff18",
            pattern="+",
        ),
        "PD_Exclusion": pf.LayerSpec(
            layer=(150, 1),
            description="[PD_Exclusion] PD Exclusion area",
            color="#80500018",
            pattern="-",
        ),
        "LD_Exclusion": pf.LayerSpec(
            layer=(151, 1),
            description="[LD_Exclusion] laser die exclusion area",
            color="#ff000018",
            pattern="-",
        ),
    }

    t_box = box_thickness
    t_strip = waveguide_thickness
    t_slab = rib_slab_thickness
    t_duv = duv_gratings_thickness
    t_tox = tox_thickness
    t_heater = heater_fil_thickness
    t_pad = contact_pad_thickness

    bounds = pf.MaskSpec()
    wg_lf = pf.MaskSpec((3, 0))
    wg_df = pf.MaskSpec((4, 0))
    slab = pf.MaskSpec((5, 0))
    grating = pf.MaskSpec((6, 0))
    heater = pf.MaskSpec((39, 0))
    pad = pf.MaskSpec((41, 0))
    clad_open = pf.MaskSpec((22, 0))

    # Silicon regions: full-height strip, DUV-etched gratings, and rib slab
    strip_mask = (wg_lf - wg_df) * -grating
    duv_mask = (wg_lf - wg_df) * grating
    slab_mask = slab * -(strip_mask + duv_mask)

    # Heater filaments over each silicon region, and over oxide only
    heater_strip_mask = heater * strip_mask
    heater_duv_mask = heater * duv_mask
    heater_slab_mask = heater * slab_mask
    heater_oxide_mask = heater * -(heater_strip_mask + heater_duv_mask + heater_slab_mask)

    # Contact pads without a heater below, over each silicon region and over oxide
    pad_strip_mask = pad * strip_mask * -heater
    pad_slab_mask = pad * slab_mask * -heater
    pad_duv_mask = pad * duv_mask * -heater
    pad_oxide_mask = pad * bounds * -heater
    pad_no_heater_mask = pad_strip_mask + pad_slab_mask + pad_duv_mask + pad_oxide_mask

    # Contact pads on a heater filament
    pad_heater_strip_mask = pad * strip_mask * heater * -pad_no_heater_mask
    pad_heater_slab_mask = pad * slab_mask * heater * -pad_no_heater_mask
    pad_heater_duv_mask = pad * duv_mask * heater * -pad_no_heater_mask
    pad_heater_oxide_mask = pad * bounds * -pad_no_heater_mask

    # The substrate ends at the bottom of the BOX: a silicon face hidden under the BOX at z = 0
    # still shifts the solved modes (by 3e-4 in the effective index of the strip ports).
    wafer = [
        pf.ExtrusionSpec(bounds, si, (-pf.Z_INF, -t_box), name="Substrate", group="Wafer"),
        pf.ExtrusionSpec(bounds, sio2, (-t_box, 0), name="BOX", group="Wafer"),
        pf.ExtrusionSpec(-clad_open, sio2, (0, t_tox), name="Top oxide", group="Wafer"),
    ]

    silicon = [
        pf.ExtrusionSpec(
            strip_mask, si, (0, t_strip), sidewall_angle_si, name="Strip", group="Silicon"
        ),
        pf.ExtrusionSpec(
            slab_mask, si, (0, t_slab), sidewall_angle_si, name="Rib slab", group="Silicon"
        ),
        pf.ExtrusionSpec(
            duv_mask, si, (0, t_duv), sidewall_angle_si, name="DUV grating", group="Silicon"
        ),
    ]

    # The top oxide is conformal: it rises by the thickness of the silicon below it.
    conformal_oxide = [
        pf.ExtrusionSpec(
            mask * -clad_open,
            sio2,
            (t_tox, t_tox + t),
            name=f"Top oxide over {name}",
            group="Wafer",
        )
        for mask, t, name in (
            (strip_mask, t_strip, "strip"),
            (slab_mask, t_slab, "rib slab"),
            (duv_mask, t_duv, "DUV grating"),
        )
    ]

    metal = [
        pf.ExtrusionSpec(
            mask,
            al,
            (t_tox + t, t_tox + t + t_pad),
            name=f"Contact pad over {name}",
            group="Metal",
        )
        for mask, t, name in (
            (pad_strip_mask, t_strip, "strip"),
            (pad_slab_mask, t_slab, "rib slab"),
            (pad_duv_mask, t_duv, "DUV grating"),
            (pad_oxide_mask, 0, "oxide"),
        )
    ] + [
        pf.ExtrusionSpec(
            mask,
            al,
            (t_tox + t, t_tox + t + t_heater + t_pad),
            name=f"Contact pad on heater over {name}",
            group="Metal",
        )
        for mask, t, name in (
            (pad_heater_strip_mask, t_strip, "strip"),
            (pad_heater_slab_mask, t_slab, "rib slab"),
            (pad_heater_duv_mask, t_duv, "DUV grating"),
            (pad_heater_oxide_mask, 0, "oxide"),
        )
    ]

    heaters = [
        pf.ExtrusionSpec(
            mask,
            tin,
            (t_tox + t, t_tox + t + t_heater),
            sidewall_angle_tin,
            name=f"Heater over {name}",
            group="Heater",
        )
        for mask, t, name in (
            (heater_strip_mask, t_strip, "strip"),
            (heater_slab_mask, t_slab, "rib slab"),
            (heater_duv_mask, t_duv, "DUV grating"),
            (heater_oxide_mask, 0, "oxide"),
        )
    ]

    extrusion_specs = wafer + silicon + conformal_oxide + metal + heaters

    # Port specs carry the fundamental TE mode only, like the PDK cells and their S-parameter
    # data. Their limits (centred on the Si core) and widths are the smallest domains on which
    # every mode has converged: its effective index is within 1e-3 of the one solved on a 4 μm
    # reference domain, and its field decays at the domain boundaries (less than 1% of its energy
    # on the edges, Tidy3D's own check). They come from the convergence study with the local
    # Tidy3D mode solver in docs/notebooks/SOI220P/optical_ports_boundary_web.ipynb. The
    # multimode specs set a target effective index, from a mode solve of their fundamental TE
    # mode, to select that mode among the many the wide waveguides support.
    ports = {
        "strip_1310nm": pf.PortSpec(
            description="Strip waveguide port, single mode at 1310nm, TE polarization.",
            width=0.8,
            limits=(-0.265, 0.485),
            num_modes=1,
            polarization="TE",
            default_radius=10,
            path_profiles=[(0.4, 0, (3, 0))],
        ),
        "rib_1310nm_TE": pf.PortSpec(
            description="Rib waveguide port, single mode at 1310nm, TE polarization.",
            width=1.0,
            limits=(-0.265, 0.485),
            num_modes=1,
            polarization="TE",
            default_radius=25,
            path_profiles=[(0.4, 0, (3, 0)), (10.4, 0, (5, 0))],
        ),
        "strip_1550nm": pf.PortSpec(
            description="Strip waveguide port, single mode at 1550nm, TE polarization.",
            width=1.0,
            limits=(-0.39, 0.61),
            num_modes=1,
            polarization="TE",
            default_radius=10,
            path_profiles=[(0.45, 0, (3, 0))],
        ),
        "rib_1550nm_TE": pf.PortSpec(
            description="Rib waveguide port, single mode at 1550nm, TE polarization.",
            width=1.5,
            limits=(-0.39, 0.61),
            num_modes=1,
            polarization="TE",
            default_radius=25,
            path_profiles=[(0.45, 0, (3, 0)), (10.45, 0, (5, 0))],
        ),
        # Multimode cross-sections, used at the wide end of the MM2SM tapers only (not for bends).
        "strip_1550nm_MM": pf.PortSpec(
            description="Multimode strip waveguide port, fundamental TE mode at 1550nm.",
            width=10.5,
            limits=(-0.39, 0.61),
            num_modes=1,
            polarization="TE",
            target_neff=2.79,
            path_profiles=[(10.0, 0, (3, 0))],
        ),
        "rib_1550nm_MM": pf.PortSpec(
            description="Multimode rib waveguide port, fundamental TE mode at 1550nm.",
            width=11.0,
            limits=(-0.39, 0.61),
            num_modes=1,
            polarization="TE",
            target_neff=2.79,
            path_profiles=[(10.0, 0, (3, 0)), (20.0, 0, (5, 0))],
        ),
        "dc": pf.PortSpec(
            description="Electrical port for DC signals, used for heaters.",
            width=80,
            limits=(t_tox - 1.5, t_tox + t_heater + 1.5),
            default_radius=0,
            path_profiles=[(80, 0, (41, 0))],
            voltage_path=[],
            current_path=[],
        ),
    }

    technology = pf.Technology(
        "Cornerstone SOI220P",
        "1.2.0",
        layers,
        extrusion_specs,
        ports,
        air,
        connected_layers=_connected_layers,
    )

    # Thickness tolerances of the process overview, as uniform distributions
    technology.random_variables = [
        pf.monte_carlo.RandomVariable(name, value_range=(value - tolerance, value + tolerance))
        for name, value, tolerance in (
            ("waveguide_thickness", t_strip, 0.02),
            ("rib_slab_thickness", t_slab, 0.02),
            ("duv_gratings_thickness", t_duv, 0.01),
            ("tox_thickness", t_tox, 0.1),
            ("heater_fil_thickness", t_heater, 0.01),
            ("contact_pad_thickness", t_pad, 0.01),
        )
    ]
    return technology
