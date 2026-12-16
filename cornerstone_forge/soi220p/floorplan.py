"""This module defines floorplan components for the SOI220P PDK."""

import photonforge as pf
import photonforge.typing as pft


@pf.parametric_component
def floorplan(
    x_width_mm: pft.PositiveFloat = 11.47,
    y_width_mm: pft.PositiveFloat = 4.9,
    position: pft.Coordinate = (0.0, 0.0),
    technology: pf.Technology | None = None,
) -> pf.Component:
    """Floorplan component for the SOI220P PDK.

    Args:
        x_width_mm: Width of the floorplan in the x direction, in millimeters.
        y_width_mm: Width of the floorplan in the y direction, in millimeters.
        position: Position of the bottom-left corner of the floorplan, in microns.
        technology: Technology for the floorplan. Defaults to ``pf.config.default_technology``.

    Returns:
        A Component representing the floorplan.

    """
    if technology is None:
        technology = pf.config.default_technology

    if "Floorplan" not in technology.layers:
        raise ValueError("Floorplan layer not found in technology layers.")

    c = pf.Component(technology=technology)
    c.add(
        "Floorplan",
        pf.Rectangle(position, (position[0] + x_width_mm * 1000, position[1] + y_width_mm * 1000)),
    )
    return c


def floorplan_11_47mm_x_4_9mm(
    position: pft.Coordinate = (0.0, 0.0),
    technology: pf.Technology | None = None,
) -> pf.Component:
    """11.47mm x 4.9mm floorplan component for the SOI220P PDK.

    Args:
        position: Position of the bottom-left corner of the floorplan, in microns.
        technology: Technology for the floorplan. Defaults to ``pf.config.default_technology``.

    Returns:
        A Component representing the floorplan.

    """
    return floorplan(x_width_mm=11.47, y_width_mm=4.9, position=position, technology=technology)


def floorplan_5_5mm_x_4_9mm(
    position: pft.Coordinate = (0.0, 0.0),
    technology: pf.Technology | None = None,
) -> pf.Component:
    """5.5mm x 4.9mm floorplan component for the SOI220P PDK.

    Args:
        position: Position of the bottom-left corner of the floorplan, in microns.
        technology: Technology for the floorplan. Defaults to ``pf.config.default_technology``.

    Returns:
        A Component representing the floorplan.

    """
    return floorplan(x_width_mm=5.5, y_width_mm=4.9, position=position, technology=technology)
