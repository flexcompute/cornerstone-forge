"""Simulate the apodized focusing grating coupler for the example design notebook.

The example design uses the S matrix of the SOI220P apodized focusing grating coupler through a
data model, so that running the notebook does not repeat the 3D FDTD simulations of the grating.
This script computes that S matrix with the cell's Tidy3D model and writes it in Touchstone format
next to the notebook. It submits 2 FDTD simulations to the Tidy3D cloud, which use FlexCredits.
Run from the repository root::

    python tools/SOI220P/example_grating_data.py
"""

from importlib.metadata import version
from pathlib import Path

import numpy as np
import photonforge as pf
import tidy3d as td

from cornerstone_forge import soi220p

CELL = "SOI220_1550nm_TE_strip_apodized_GC_focusing_v1p0"
OUTPUT = Path(__file__).parents[2] / "docs" / "notebooks" / "SOI220P" / f"{CELL}.s2p"

# The grating response is smooth: a 2 nm step resolves it, and the data model of the notebook
# interpolates it on the notebook's wavelength grid.
WAVELENGTHS = np.linspace(1.525, 1.575, 26)

# Mesh refinement of the notebook's simulations
MESH_REFINEMENT = 15

if __name__ == "__main__":
    pf.config.default_technology = soi220p.soi220p()
    pf.config.default_mesh_refinement = MESH_REFINEMENT
    grating = soi220p.component(CELL)
    s_matrix = grating.s_matrix(pf.C_0 / WAVELENGTHS)
    s_matrix.write_snp(
        OUTPUT,
        header=[
            f"S matrix of the Cornerstone SOI220P cell {CELL}",
            "Simulated with its Tidy3D model (3D FDTD) by tools/SOI220P/example_grating_data.py:",
            f"nominal SOI220P stack, mesh refinement {MESH_REFINEMENT}, "
            f"{len(WAVELENGTHS)} wavelengths from {WAVELENGTHS[0]} to {WAVELENGTHS[-1]} µm.",
            f"cornerstone-forge {version('cornerstone-forge')}, PhotonForge {pf.__version__}, "
            f"Tidy3D {td.__version__}.",
            "Simulation results for the example design notebook, not data from Cornerstone.",
        ],
    )
    print(f"Wrote {OUTPUT}")
