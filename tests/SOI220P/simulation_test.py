"""Tests that submit Tidy3D cloud jobs.

They use FlexCredits, so they only run with ``pytest --run-simulations`` (see
``tests/conftest.py``).
"""

import numpy as np
import photonforge as pf
import pytest

from cornerstone_forge import SOI220P as pdk
from cornerstone_forge.SOI220P._material_fits import medium_si, medium_sio2

pytestmark = pytest.mark.simulation

# Optical port specs and the wavelength (µm) of their band.
_PORT_WAVELENGTHS = {
    "strip_1310nm": 1.31,
    "rib_1310nm_TE": 1.31,
    "strip_1550nm": 1.55,
    "rib_1550nm_TE": 1.55,
}


@pytest.fixture(scope="module")
def tech() -> pf.Technology:
    """Build the PDK technology once for the module."""
    return pdk.soi220p_pdk()


@pytest.mark.parametrize("port_name", sorted(_PORT_WAVELENGTHS))
def test_fundamental_port_mode_is_guided_te(tech, port_name: str):
    """Test that each optical port's fundamental mode is guided by the Si core and is TE.

    A guided mode has an effective index between the cladding (SiO2) and core (Si) indices.
    """
    frequency = pf.C_0 / _PORT_WAVELENGTHS[port_name]
    data = pf.port_modes(
        port_name,
        [frequency],
        technology=tech,
        simulation_data=True,
        verbose=False,
        show_progress=False,
    )

    n_eff = float(data.modes.n_eff.isel(f=0, mode_index=0))
    te_fraction = float(data.modes.pol_fraction.te.isel(f=0, mode_index=0))
    n_sio2 = float(medium_sio2.nk_model(np.array([frequency]))[0][0])
    n_si = float(medium_si.nk_model(np.array([frequency]))[0][0])

    assert n_sio2 < n_eff < n_si, f"{port_name}: n_eff = {n_eff} not in ({n_sio2}, {n_si})"
    assert te_fraction > 0.9, f"{port_name}: TE fraction of mode 0 is {te_fraction}"
