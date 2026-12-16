"""Band-agnostic component wrappers for the SOI220P PDK."""

import photonforge as pf

from ._utils import _import_component_with_ports
from .parametric.floorplan import (
    floorplan,
    floorplan_5_5mm_x_4_9mm,
    floorplan_11_47mm_x_4_9mm,
)

components = {
    "floorplan": floorplan,
    "floorplan_11_47mm_x_4_9mm": floorplan_11_47mm_x_4_9mm,
    "floorplan_5_5mm_x_4_9mm": floorplan_5_5mm_x_4_9mm,
}


####################################################################
def Cell0_SOI220_1550nm_TE_Full_Packaging_Template(technology: pf.Technology) -> pf.Component:
    """Full-cell packaging template with fiber array grating couplers and DC pads.

    Electrical pads are exposed as ``E1`` to ``E62``, the grating coupler waveguide ends as
    ``P<n>`` and the fiber ports as ``FPvertical_<n>``.
    """
    return _import_component_with_ports(
        "Cell0_SOI220_1550nm_TE_Full_Packaging_Template", technology
    )


components["Cell0_SOI220_1550nm_TE_Full_Packaging_Template"] = (
    Cell0_SOI220_1550nm_TE_Full_Packaging_Template
)


####################################################################
def Heater(technology: pf.Technology) -> pf.Component:
    """TiN heater filament with its two contact pads (``E1``, ``E2``)."""
    return _import_component_with_ports("Heater", technology)


components["Heater"] = Heater


####################################################################
####################################################################
component_names = list(components.keys())
