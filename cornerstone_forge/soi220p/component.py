"""Library cells of Cornerstone's SOI220P PDK."""

import warnings
from importlib.resources import as_file, files

import numpy as np
import photonforge as pf

from ._component_data import _component_data

component_names = tuple(sorted(_component_data))

# Depth of the fiber (Gaussian) ports below the top of the top oxide: in the cladding, where the
# coupling angle of the cell data is defined
_FIBER_PORT_DEPTH = 0.5

# Extent of the substrate and of the air included in the simulations of the grating couplers
_GRATING_MARGIN = 1.0


def component(cell_name: str, technology: pf.Technology | None = None) -> pf.Component:
    """Load a cell from the SOI220P library.

    Args:
        cell_name: Name of the cell. The tuple ``component_names`` lists all
          cells.
        technology: Component technology. If ``None``, the default
          technology is used.

    Returns:
        Component with the cell layout, ports and terminals. Fiber ports are
        Gaussian beams in the top oxide, named ``FP<name>``. Electrical
        terminals are the rectangular sections of the contact pads, named
        ``E<n>``. Passive cells carry a ``"Tidy3D"`` model; those with
        Cornerstone's S-parameter data also carry a ``"Data"`` model, which
        is the active one.
    """
    data = _component_data.get(cell_name)
    if data is None:
        raise ValueError(f"Cell name {cell_name!r} does not exist in the SOI220P library.")

    if technology is None:
        technology = pf.config.default_technology
        if not technology.name.startswith("Cornerstone SOI220P"):
            warnings.warn(
                f"Current default technology {technology.name!r} does not seem supported by the "
                "SOI220P component library.",
                RuntimeWarning,
                2,
            )

    library = files("cornerstone_forge.soi220p") / "library"
    with as_file(library / f"{cell_name}.gds") as path:
        c = pf.load_layout(path, technology=technology, cell_names=[cell_name])[cell_name]

    for center, input_direction, spec_name, name in data["ports"]:
        c.add_port(pf.Port(center, input_direction, technology.ports[spec_name]), name)

    for layer, vertices, name in data["terminals"]:
        shape = pf.Rectangle(*vertices)
        c.add_terminal(pf.Terminal(layer, shape), name)

    # The top oxide surface is tox_thickness above the silicon
    tech_kwargs = technology.parametric_kwargs
    z_tox = tech_kwargs.get("waveguide_thickness", 0.22) + tech_kwargs.get("tox_thickness", 1.0)
    z = z_tox - _FIBER_PORT_DEPTH
    for center, input_vector, waist_radius, polarization_angle, name in data["gaussian_ports"]:
        port = pf.GaussianPort(
            (*center, z), input_vector, waist_radius, polarization_angle=polarization_angle
        )
        c.add_port(port, name)

    port_symmetries = data["port_symmetries"]
    if port_symmetries is not None:
        kwargs = {"port_symmetries": port_symmetries} if port_symmetries else {}
        if any(data["symmetry"]):
            kwargs["symmetry"] = data["symmetry"]
        if data["gaussian_ports"]:
            # Grating couplers: the reflections from the substrate below the BOX and from the top
            # oxide surface set their coupling efficiency, so the simulation domain includes both
            z_box = -tech_kwargs.get("box_thickness", 2.0)
            kwargs["bounds"] = (
                (None, None, z_box - _GRATING_MARGIN),
                (None, None, z_tox + _GRATING_MARGIN),
            )
        c.add_model(pf.Tidy3DModel(**kwargs), "Tidy3D")

    port_names = data["s_matrix"]
    if port_names is not None:
        with as_file(library / f"{cell_name}.npz") as path, np.load(path) as npz:
            f, s = npz["f"], npz["s"]
        elements = {
            (f"{port_in}@0", f"{port_out}@0"): s[:, j, i]
            for i, port_in in enumerate(port_names)
            for j, port_out in enumerate(port_names)
            if s[:, j, i].any()
        }
        c.add_model(pf.DataModel(s_matrix=pf.SMatrix(f, elements)), "Data")

    return c
