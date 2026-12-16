"""O-band (1310 nm) component wrappers for the SOI220P PDK."""

import photonforge as pf

from ._utils import _import_component_with_ports, _load_data_model

components = {}


####################################################################
# RIB waveguide components
####################################################################
def SOI220_1310nm_TE_rib_1x2_MMI(technology: pf.Technology) -> pf.Component:
    """1x2 MMI splitter, TE rib waveguide, 1310 nm."""
    mmi = _import_component_with_ports("SOI220_1310nm_TE_rib_1x2_MMI", technology)
    mmi.add_model(pf.Tidy3DModel(port_symmetries=[("P1", "P3", "P2")]), "Tidy3D")
    return mmi


components["SOI220_1310nm_TE_rib_1x2_MMI"] = SOI220_1310nm_TE_rib_1x2_MMI


####################################################################
def SOI220_1310nm_TE_rib_2x2_MMI(technology: pf.Technology) -> pf.Component:
    """2x2 MMI coupler, TE rib waveguide, 1310 nm."""
    mmi = _import_component_with_ports("SOI220_1310nm_TE_rib_2x2_MMI", technology)
    # P1/P2 are the top/bottom inputs, P3/P4 the top/bottom outputs.
    mmi.add_model(
        pf.Tidy3DModel(port_symmetries=[("P2", "P1", "P4", "P3"), ("P3", "P4", "P1", "P2")]),
        "Tidy3D",
    )
    return mmi


components["SOI220_1310nm_TE_rib_2x2_MMI"] = SOI220_1310nm_TE_rib_2x2_MMI


####################################################################
def SOI220_1310nm_TE_rib_90deg_bend(technology: pf.Technology) -> pf.Component:
    """90-degree bend, TE rib waveguide, 1310 nm."""
    bend = _import_component_with_ports("SOI220_1310nm_TE_rib_90deg_bend", technology)
    bend.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1")]), "Tidy3D")
    bend.add_model(_load_data_model("SOI220_1310nm_TE_rib_90deg_bend", ["P1", "P2"]), "Data")
    return bend


components["SOI220_1310nm_TE_rib_90deg_bend"] = SOI220_1310nm_TE_rib_90deg_bend


####################################################################
def SOI220_1310nm_TE_rib_GC(technology: pf.Technology) -> pf.Component:
    """Grating coupler, TE rib waveguide, 1310 nm."""
    return _import_component_with_ports("SOI220_1310nm_TE_rib_GC", technology)


components["SOI220_1310nm_TE_rib_GC"] = SOI220_1310nm_TE_rib_GC


####################################################################
def SOI220_1310nm_TE_rib_crossing(technology: pf.Technology) -> pf.Component:
    """Waveguide crossing, TE rib waveguide, 1310 nm."""
    crossing = _import_component_with_ports("SOI220_1310nm_TE_rib_crossing", technology)
    crossing.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1", "P4", "P3")]), "Tidy3D")
    return crossing


components["SOI220_1310nm_TE_rib_crossing"] = SOI220_1310nm_TE_rib_crossing


####################################################################
def SOI220_1310nm_TE_rib_waveguide(technology: pf.Technology) -> pf.Component:
    """Straight waveguide, TE rib, 1310 nm."""
    straight = _import_component_with_ports("SOI220_1310nm_TE_rib_waveguide", technology)
    straight.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1")]), "Tidy3D")
    return straight


components["SOI220_1310nm_TE_rib_waveguide"] = SOI220_1310nm_TE_rib_waveguide


####################################################################
# STRIP waveguide components
####################################################################
def SOI220_1310nm_TE_strip_1x2_MMI(technology: pf.Technology) -> pf.Component:
    """1x2 MMI splitter, TE strip waveguide, 1310 nm."""
    mmi = _import_component_with_ports("SOI220_1310nm_TE_strip_1x2_MMI", technology)
    mmi.add_model(pf.Tidy3DModel(port_symmetries=[("P1", "P3", "P2")]), "Tidy3D")
    return mmi


components["SOI220_1310nm_TE_strip_1x2_MMI"] = SOI220_1310nm_TE_strip_1x2_MMI


####################################################################
def SOI220_1310nm_TE_strip_1x2_Ysplitter(technology: pf.Technology) -> pf.Component:
    """1x2 Y-splitter, TE strip waveguide, 1310 nm."""
    splitter = _import_component_with_ports("SOI220_1310nm_TE_strip_1x2_Ysplitter", technology)
    splitter.add_model(pf.Tidy3DModel(port_symmetries=[("P1", "P3", "P2")]), "Tidy3D")
    return splitter


components["SOI220_1310nm_TE_strip_1x2_Ysplitter"] = SOI220_1310nm_TE_strip_1x2_Ysplitter


####################################################################
def SOI220_1310nm_TE_strip_2x2_MMI(technology: pf.Technology) -> pf.Component:
    """2x2 MMI coupler, TE strip waveguide, 1310 nm."""
    mmi = _import_component_with_ports("SOI220_1310nm_TE_strip_2x2_MMI", technology)
    # P1/P2 are the top/bottom inputs, P3/P4 the top/bottom outputs.
    mmi.add_model(
        pf.Tidy3DModel(port_symmetries=[("P2", "P1", "P4", "P3"), ("P3", "P4", "P1", "P2")]),
        "Tidy3D",
    )
    return mmi


components["SOI220_1310nm_TE_strip_2x2_MMI"] = SOI220_1310nm_TE_strip_2x2_MMI


####################################################################
def SOI220_1310nm_TE_strip_90deg_bend(technology: pf.Technology) -> pf.Component:
    """90-degree bend, TE strip waveguide, 1310 nm."""
    bend = _import_component_with_ports("SOI220_1310nm_TE_strip_90deg_bend", technology)
    bend.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1")]), "Tidy3D")
    bend.add_model(_load_data_model("SOI220_1310nm_TE_strip_90deg_bend", ["P1", "P2"]), "Data")
    return bend


components["SOI220_1310nm_TE_strip_90deg_bend"] = SOI220_1310nm_TE_strip_90deg_bend


####################################################################
def SOI220_1310nm_TE_strip_GC(technology: pf.Technology) -> pf.Component:
    """Grating coupler, TE strip waveguide, 1310 nm."""
    gc = _import_component_with_ports("SOI220_1310nm_TE_strip_GC", technology)
    # The S-parameter data lists the waveguide port first, then the fiber port.
    gc.add_model(_load_data_model("SOI220_1310nm_TE_strip_GC", ["P1", "FPvertical_1"]), "Data")
    return gc


components["SOI220_1310nm_TE_strip_GC"] = SOI220_1310nm_TE_strip_GC


####################################################################
def SOI220_1310nm_TE_strip_crossing(technology: pf.Technology) -> pf.Component:
    """Waveguide crossing, TE strip waveguide, 1310 nm."""
    crossing = _import_component_with_ports("SOI220_1310nm_TE_strip_crossing", technology)
    crossing.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1", "P4", "P3")]), "Tidy3D")
    crossing.add_model(
        _load_data_model("SOI220_1310nm_TE_strip_crossing", ["P1", "P2", "P3", "P4"]), "Data"
    )
    return crossing


components["SOI220_1310nm_TE_strip_crossing"] = SOI220_1310nm_TE_strip_crossing


####################################################################
def SOI220_1310nm_TE_strip_waveguide(technology: pf.Technology) -> pf.Component:
    """Straight waveguide, TE strip, 1310 nm."""
    straight = _import_component_with_ports("SOI220_1310nm_TE_strip_waveguide", technology)
    straight.add_model(pf.Tidy3DModel(port_symmetries=[("P2", "P1")]), "Tidy3D")
    return straight


components["SOI220_1310nm_TE_strip_waveguide"] = SOI220_1310nm_TE_strip_waveguide


####################################################################
####################################################################
component_names = list(components.keys())

if __name__ == "__main__":
    from .technology import soi220p_pdk

    tech = soi220p_pdk()
    for name in component_names:
        print(f"{name}: {list(components[name](tech).ports)}")
