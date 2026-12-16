"""C-band (1550 nm) component wrappers for the SOI220P PDK."""

import photonforge as pf

from ._utils import _import_component_with_ports, _load_data_model

components = {}


####################################################################
# RIB waveguide components
####################################################################
def SOI220_1550nm_TE_rib_1x2_MMI(technology: pf.Technology) -> pf.Component:
    """1x2 MMI splitter, TE rib waveguide, 1550 nm."""
    mmi = _import_component_with_ports("SOI220_1550nm_TE_rib_1x2_MMI", technology)
    mmi.add_model(pf.Tidy3DModel(port_symmetries=[("P1", "P3", "P2")]), "Tidy3D")
    return mmi


components["SOI220_1550nm_TE_rib_1x2_MMI"] = SOI220_1550nm_TE_rib_1x2_MMI


####################################################################
def SOI220_1550nm_TE_rib_2x2_MMI(technology: pf.Technology) -> pf.Component:
    """2x2 MMI coupler, TE rib waveguide, 1550 nm."""
    mmi = _import_component_with_ports("SOI220_1550nm_TE_rib_2x2_MMI", technology)
    # P1/P2 are the top/bottom inputs, P3/P4 the top/bottom outputs.
    mmi.add_model(
        pf.Tidy3DModel(port_symmetries=[("P2", "P1", "P4", "P3"), ("P3", "P4", "P1", "P2")]),
        "Tidy3D",
    )
    return mmi


components["SOI220_1550nm_TE_rib_2x2_MMI"] = SOI220_1550nm_TE_rib_2x2_MMI


####################################################################
def SOI220_1550nm_TE_rib_90deg_bend(technology: pf.Technology) -> pf.Component:
    """90-degree bend, TE rib waveguide, 1550 nm."""
    bend = _import_component_with_ports("SOI220_1550nm_TE_rib_90deg_bend", technology)
    bend.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1")]), "Tidy3D")
    bend.add_model(_load_data_model("SOI220_1550nm_TE_rib_90deg_bend", ["P1", "P2"]), "Data")
    return bend


components["SOI220_1550nm_TE_rib_90deg_bend"] = SOI220_1550nm_TE_rib_90deg_bend


####################################################################
def SOI220_1550nm_TE_rib_GC(technology: pf.Technology) -> pf.Component:
    """Grating coupler, TE rib waveguide, 1550 nm."""
    return _import_component_with_ports("SOI220_1550nm_TE_rib_GC", technology)


components["SOI220_1550nm_TE_rib_GC"] = SOI220_1550nm_TE_rib_GC


####################################################################
def SOI220_1550nm_TE_rib_MZI(technology: pf.Technology) -> pf.Component:
    """Thermally tuned Mach-Zehnder interferometer, TE rib waveguide, 1550 nm.

    Note:
        The optical inputs and outputs are routed to on-cell grating couplers, so the
        component exposes fiber ports and the heater's electrical ports only.
    """
    return _import_component_with_ports("SOI220_1550nm_TE_rib_MZI", technology)


components["SOI220_1550nm_TE_rib_MZI"] = SOI220_1550nm_TE_rib_MZI


####################################################################
def SOI220_1550nm_TE_rib_crossing(technology: pf.Technology) -> pf.Component:
    """Waveguide crossing, TE rib waveguide, 1550 nm."""
    crossing = _import_component_with_ports("SOI220_1550nm_TE_rib_crossing", technology)
    crossing.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1", "P4", "P3")]), "Tidy3D")
    return crossing


components["SOI220_1550nm_TE_rib_crossing"] = SOI220_1550nm_TE_rib_crossing


####################################################################
def SOI220_1550nm_TE_rib_waveguide(technology: pf.Technology) -> pf.Component:
    """Straight waveguide, TE rib, 1550 nm."""
    straight = _import_component_with_ports("SOI220_1550nm_TE_rib_waveguide", technology)
    straight.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1")]), "Tidy3D")
    return straight


components["SOI220_1550nm_TE_rib_waveguide"] = SOI220_1550nm_TE_rib_waveguide


####################################################################
def SOI220_1550nm_TE_rib_MM2SM_taper(technology: pf.Technology) -> pf.Component:
    """Multimode to single-mode taper, TE rib waveguide, 1550 nm.

    ``P1`` is on the multimode (``rib_1550nm_MM``) side, ``P2`` on the single-mode side.
    """
    taper = _import_component_with_ports("SOI220_1550nm_TE_rib_MM2SM_taper", technology)
    taper.add_model(pf.Tidy3DModel(), "Tidy3D")
    return taper


components["SOI220_1550nm_TE_rib_MM2SM_taper"] = SOI220_1550nm_TE_rib_MM2SM_taper


####################################################################
def SOI220_1550nm_TE_rib2strip_taper(technology: pf.Technology) -> pf.Component:
    """Rib to strip waveguide converter, TE, 1550 nm.

    ``P1`` is on the rib side, ``P2`` on the strip side.
    """
    taper = _import_component_with_ports("SOI220_1550nm_TE_rib2strip_taper", technology)
    taper.add_model(pf.Tidy3DModel(), "Tidy3D")
    return taper


components["SOI220_1550nm_TE_rib2strip_taper"] = SOI220_1550nm_TE_rib2strip_taper


####################################################################
# STRIP waveguide components
####################################################################
def SOI220_1550nm_TE_strip_1x2_MMI(technology: pf.Technology) -> pf.Component:
    """1x2 MMI splitter, TE strip waveguide, 1550 nm."""
    mmi = _import_component_with_ports("SOI220_1550nm_TE_strip_1x2_MMI", technology)
    mmi.add_model(pf.Tidy3DModel(port_symmetries=[("P1", "P3", "P2")]), "Tidy3D")
    return mmi


components["SOI220_1550nm_TE_strip_1x2_MMI"] = SOI220_1550nm_TE_strip_1x2_MMI


####################################################################
def SOI220_1550nm_TE_strip_1x2_Ysplitter(technology: pf.Technology) -> pf.Component:
    """1x2 Y-splitter, TE strip waveguide, 1550 nm."""
    splitter = _import_component_with_ports("SOI220_1550nm_TE_strip_1x2_Ysplitter", technology)
    splitter.add_model(pf.Tidy3DModel(port_symmetries=[("P1", "P3", "P2")]), "Tidy3D")
    return splitter


components["SOI220_1550nm_TE_strip_1x2_Ysplitter"] = SOI220_1550nm_TE_strip_1x2_Ysplitter


####################################################################
def SOI220_1550nm_TE_strip_2x2_MMI(technology: pf.Technology) -> pf.Component:
    """2x2 MMI coupler, TE strip waveguide, 1550 nm."""
    mmi = _import_component_with_ports("SOI220_1550nm_TE_strip_2x2_MMI", technology)
    # P1/P2 are the top/bottom inputs, P3/P4 the top/bottom outputs.
    mmi.add_model(
        pf.Tidy3DModel(port_symmetries=[("P2", "P1", "P4", "P3"), ("P3", "P4", "P1", "P2")]),
        "Tidy3D",
    )
    return mmi


components["SOI220_1550nm_TE_strip_2x2_MMI"] = SOI220_1550nm_TE_strip_2x2_MMI


####################################################################
def SOI220_1550nm_TE_strip_90deg_bend(technology: pf.Technology) -> pf.Component:
    """90-degree bend, TE strip waveguide, 1550 nm."""
    bend = _import_component_with_ports("SOI220_1550nm_TE_strip_90deg_bend", technology)
    bend.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1")]), "Tidy3D")
    bend.add_model(_load_data_model("SOI220_1550nm_TE_strip_90deg_bend", ["P1", "P2"]), "Data")
    return bend


components["SOI220_1550nm_TE_strip_90deg_bend"] = SOI220_1550nm_TE_strip_90deg_bend


####################################################################
def SOI220_1550nm_TE_strip_GC(technology: pf.Technology) -> pf.Component:
    """Grating coupler, TE strip waveguide, 1550 nm."""
    gc = _import_component_with_ports("SOI220_1550nm_TE_strip_GC", technology)
    # The S-parameter data lists the waveguide port first, then the fiber port.
    gc.add_model(_load_data_model("SOI220_1550nm_TE_strip_GC", ["P1", "FPvertical_1"]), "Data")
    return gc


components["SOI220_1550nm_TE_strip_GC"] = SOI220_1550nm_TE_strip_GC


####################################################################
def SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0(technology: pf.Technology) -> pf.Component:
    """Apodized focusing grating coupler, TE strip waveguide, 1550 nm.

    Note:
        No S-parameter data is available yet for this cell, so no model is attached.
    """
    return _import_component_with_ports(
        "SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0", technology
    )


components["SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0"] = (
    SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0
)


####################################################################
def SOI220_1550nm_TE_strip_MZI(technology: pf.Technology) -> pf.Component:
    """Thermally tuned Mach-Zehnder interferometer, TE strip waveguide, 1550 nm.

    Note:
        The optical inputs and outputs are routed to on-cell grating couplers, so the
        component exposes fiber ports and the heater's electrical ports only.
    """
    return _import_component_with_ports("SOI220_1550nm_TE_strip_MZI", technology)


components["SOI220_1550nm_TE_strip_MZI"] = SOI220_1550nm_TE_strip_MZI


####################################################################
def SOI220_1550nm_TE_strip_crossing(technology: pf.Technology) -> pf.Component:
    """Waveguide crossing, TE strip waveguide, 1550 nm."""
    crossing = _import_component_with_ports("SOI220_1550nm_TE_strip_crossing", technology)
    crossing.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1", "P4", "P3")]), "Tidy3D")
    crossing.add_model(
        _load_data_model("SOI220_1550nm_TE_strip_crossing", ["P1", "P2", "P3", "P4"]), "Data"
    )
    return crossing


components["SOI220_1550nm_TE_strip_crossing"] = SOI220_1550nm_TE_strip_crossing


####################################################################
def SOI220_1550nm_TE_strip_waveguide(technology: pf.Technology) -> pf.Component:
    """Straight waveguide, TE strip, 1550 nm."""
    straight = _import_component_with_ports("SOI220_1550nm_TE_strip_waveguide", technology)
    straight.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1")]), "Tidy3D")
    return straight


components["SOI220_1550nm_TE_strip_waveguide"] = SOI220_1550nm_TE_strip_waveguide


####################################################################
def SOI220_1550nm_TE_strip_MM2SM_taper(technology: pf.Technology) -> pf.Component:
    """Multimode to single-mode taper, TE strip waveguide, 1550 nm.

    ``P1`` is on the multimode (``strip_1550nm_MM``) side, ``P2`` on the single-mode side.
    """
    taper = _import_component_with_ports("SOI220_1550nm_TE_strip_MM2SM_taper", technology)
    taper.add_model(pf.Tidy3DModel(), "Tidy3D")
    return taper


components["SOI220_1550nm_TE_strip_MM2SM_taper"] = SOI220_1550nm_TE_strip_MM2SM_taper


####################################################################
# Laser integration templates (DC1550HP01 DFB laser)
####################################################################
def SOI220_Full_LD_DC1550HP01_Integrated(technology: pf.Technology) -> pf.Component:
    """DC1550HP01 laser integration template for a full cell, strip waveguide output."""
    return _import_component_with_ports("SOI220_Full_LD_DC1550HP01_Integrated", technology)


components["SOI220_Full_LD_DC1550HP01_Integrated"] = SOI220_Full_LD_DC1550HP01_Integrated


####################################################################
def SOI220_Full_LD_DC1550HP01_Integrated_or_GC(technology: pf.Technology) -> pf.Component:
    """DC1550HP01 laser integration template for a full cell, ``Integrated_or_GC`` variant."""
    return _import_component_with_ports("SOI220_Full_LD_DC1550HP01_Integrated_or_GC", technology)


components["SOI220_Full_LD_DC1550HP01_Integrated_or_GC"] = (
    SOI220_Full_LD_DC1550HP01_Integrated_or_GC
)


####################################################################
def SOI220_Full_LD_DC1550HP01_Integrated_with_GC(technology: pf.Technology) -> pf.Component:
    """DC1550HP01 laser integration template for a full cell, with a grating coupler."""
    return _import_component_with_ports("SOI220_Full_LD_DC1550HP01_Integrated_with_GC", technology)


components["SOI220_Full_LD_DC1550HP01_Integrated_with_GC"] = (
    SOI220_Full_LD_DC1550HP01_Integrated_with_GC
)


####################################################################
def SOI220_Half_LD_DC1550HP01_Integrated(technology: pf.Technology) -> pf.Component:
    """DC1550HP01 laser integration template for a half cell, strip waveguide output."""
    return _import_component_with_ports("SOI220_Half_LD_DC1550HP01_Integrated", technology)


components["SOI220_Half_LD_DC1550HP01_Integrated"] = SOI220_Half_LD_DC1550HP01_Integrated


####################################################################
def SOI220_Half_LD_DC1550HP01_Integrated_or_GC(technology: pf.Technology) -> pf.Component:
    """DC1550HP01 laser integration template for a half cell, ``Integrated_or_GC`` variant."""
    return _import_component_with_ports("SOI220_Half_LD_DC1550HP01_Integrated_or_GC", technology)


components["SOI220_Half_LD_DC1550HP01_Integrated_or_GC"] = (
    SOI220_Half_LD_DC1550HP01_Integrated_or_GC
)


####################################################################
def SOI220_Half_LD_DC1550HP01_Integrated_with_GC(technology: pf.Technology) -> pf.Component:
    """DC1550HP01 laser integration template for a half cell, with a grating coupler."""
    return _import_component_with_ports("SOI220_Half_LD_DC1550HP01_Integrated_with_GC", technology)


components["SOI220_Half_LD_DC1550HP01_Integrated_with_GC"] = (
    SOI220_Half_LD_DC1550HP01_Integrated_with_GC
)


####################################################################
# Photodiode integration templates (FCI300B1 photodiode)
####################################################################
def SOI220_PD_FCI300B1_Integrated(technology: pf.Technology) -> pf.Component:
    """FCI300B1 photodiode integration template, fed by a strip waveguide at 1550 nm."""
    return _import_component_with_ports("SOI220_PD_FCI300B1_Integrated", technology)


components["SOI220_PD_FCI300B1_Integrated"] = SOI220_PD_FCI300B1_Integrated


####################################################################
def SOI220_PD_FCI300B1_Plain(technology: pf.Technology) -> pf.Component:
    """FCI300B1 photodiode footprint without optical access (no ports)."""
    return _import_component_with_ports("SOI220_PD_FCI300B1_Plain", technology)


components["SOI220_PD_FCI300B1_Plain"] = SOI220_PD_FCI300B1_Plain


####################################################################
####################################################################
component_names = list(components.keys())

if __name__ == "__main__":
    from .technology import soi220p_pdk

    tech = soi220p_pdk()
    for name in component_names:
        print(f"{name}: {list(components[name](tech).ports)}")
