"""This module contains the implementation of Cornerstone's SOI220P (SOI 220 nm passive) PDK."""

from .component import component, component_names
from .floorplan import floorplan, floorplan_5_5mm_x_4_9mm, floorplan_11_47mm_x_4_9mm
from .technology import soi220p

__all__ = [
    "component",
    "component_names",
    "floorplan",
    "floorplan_5_5mm_x_4_9mm",
    "floorplan_11_47mm_x_4_9mm",
    "plot_cross_section",
    "soi220p",
]


def plot_cross_section(technology=None):
    """Plot the cross-section of the technology stack using Tidy3D."""
    import photonforge as pf  # noqa: PLC0415

    if technology is None:
        technology = soi220p()

    c = pf.Component("test_component", technology=technology)

    c.add(
        "wg_lf",
        pf.Rectangle((0.0, -2.0), (3.0, 2.0)),
        "grating_duv",
        pf.Rectangle((0.2, -2.0), (0.4, 2.0)),
        pf.Rectangle((0.6, -2.0), (0.8, 2.0)),
        pf.Rectangle((1.2, -2.0), (1.4, 2.0)),
        pf.Rectangle((1.6, -2.0), (1.8, 2.0)),
    )

    c.add(
        "wg_lf",
        pf.Rectangle((3.0, -2.0), (5.2, 2.0)),
        "wg_df",
        pf.Rectangle((3.2, -2.0), (4, 2.0)),
        pf.Rectangle((4.2, -2.0), (5.0, 2.0)),
        "heater_fil",
        pf.Rectangle((3.6, -2.0), (4.6, 2.0)),
        "contact_pad",
        pf.Rectangle((3.0, -2.0), (4.0, 2.0)),
        pf.Rectangle((4.2, -2.0), (5.2, 2.0)),
    )

    c.add(
        "rib_slab",
        pf.Rectangle((5.0, -2.0), (7.0, 2.0)),
        "wg_lf",
        pf.Rectangle((5.4, -2.0), (6.0, 2.0)),
        pf.Rectangle((6.4, -2.0), (7.0, 2.0)),
    )

    ax = pf.tidy3d_plot(c, y=0)

    return ax
