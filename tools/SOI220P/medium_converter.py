"""Fit the SOI220P optical media to Cornerstone's refractive-index data.

The data in ``material_data/`` (``Si.csv``, wavelength in μm, and ``SiO2.csv``, wavelength in
nm) is fitted with a pole-residue model of up to 3 poles, using Tidy3D's
``FastDispersionFitter`` over the wavelength range covered by both data sets. Each fit's RMS
error must be below 1e-5.

Run this script from the repository root and paste the printed media into
``cornerstone_forge/soi220p/technology.py``::

    python tools/SOI220P/medium_converter.py
"""

from pathlib import Path

import numpy as np
import tidy3d as td
from tidy3d.plugins.dispersion import AdvancedFastFitterParam, FastDispersionFitter

MATERIAL_DATA_DIR = Path(__file__).parent / "material_data"
MAX_RMS_ERROR = 1e-5


def fit(wvl_um, n_data, wvl_range):
    """Fit one material and return its model and RMS error."""
    fitter = FastDispersionFitter(wvl_um=wvl_um, n_data=n_data, wvl_range=wvl_range)
    medium, error = fitter.fit(
        max_num_poles=3, advanced_param=AdvancedFastFitterParam(show_progress=False)
    )
    if error >= MAX_RMS_ERROR:
        raise RuntimeError(f"RMS error {error:.3g} exceeds {MAX_RMS_ERROR:.3g}")
    return medium, error


def pole_residue_code(variable, name, medium, wvl_range):
    """Python source of a fitted medium, as it appears in technology.py."""
    poles = "\n".join(f"        (({a!r}), ({b!r}))," for a, b in medium.poles)
    return f"""{variable} = td.PoleResidue(
    name={name!r},
    frequency_range=(td.C_0 / {wvl_range[1]!r}, td.C_0 / {wvl_range[0]!r}),
    eps_inf={medium.eps_inf!r},
    poles=(
{poles}
    ),
)"""


if __name__ == "__main__":
    td.config.logging.level = "ERROR"

    data_si = np.loadtxt(MATERIAL_DATA_DIR / "Si.csv", skiprows=1, delimiter=",")
    data_sio2 = np.loadtxt(MATERIAL_DATA_DIR / "SiO2.csv", skiprows=1, delimiter=",")
    wvl_si, n_si = data_si[:, 0], data_si[:, 1]
    wvl_sio2, n_sio2 = data_sio2[:, 0] * 1e-3, data_sio2[:, 1]
    wvl_range = (
        float(max(wvl_si[0], wvl_sio2[0])),
        float(min(wvl_si[-1], wvl_sio2[-1])),
    )

    for variable, name, wvl, n in (
        ("_si", "Si", wvl_si, n_si),
        ("_sio2", "SiO2", wvl_sio2, n_sio2),
    ):
        medium, error = fit(wvl, n, wvl_range)
        print(f"# {name}: RMS error {error:.2g}")
        print(pole_residue_code(variable, name, medium, wvl_range))
