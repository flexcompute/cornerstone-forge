"""Tests for the S-parameter data models of the SOI220P cells."""

import csv
import re
from pathlib import Path

import numpy as np
import photonforge as pf
import pytest

from cornerstone_forge import SOI220P as pdk
from cornerstone_forge.SOI220P._component_data import _component_data

CELL_DATA_DIR = Path(__file__).parents[2] / "tools" / "SOI220P" / "cell_data"
CELLS_WITH_DATA = [name for name, data in _component_data.items() if data["s_matrix"]]


@pytest.fixture(scope="module")
def tech() -> pf.Technology:
    """The SOI220P technology."""
    return pdk.soi220p()


def _csv_elements(name):
    """S-matrix elements of a cell from Cornerstone's CSV, keyed as PhotonForge does."""
    port_names = _component_data[name]["s_matrix"]
    with open(CELL_DATA_DIR / f"{name}.csv", newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    frequencies = np.array([pf.C_0 / float(row["wavelength_μm"]) for row in rows])
    elements = {}
    for column in rows[0]:
        match = re.fullmatch(r"s_(\d+)@TE0_(\d+)@TE0_re", column)
        if match:
            out_port, in_port = (port_names[int(i) - 1] for i in match.groups())
            re_part = np.array([float(row[column]) for row in rows])
            im_part = np.array([float(row[column[:-2] + "im"]) for row in rows])
            elements[(f"{in_port}@0", f"{out_port}@0")] = re_part + 1j * im_part
    return frequencies, elements


def test_cells_with_data():
    """The 8 cells with Cornerstone data: 90° bends, strip gratings and strip crossings."""
    assert len(CELLS_WITH_DATA) == 8
    for name in CELLS_WITH_DATA:
        assert ("90deg_bend" in name) or ("strip_GC" in name) or ("strip_crossing" in name)


@pytest.mark.parametrize("name", CELLS_WITH_DATA)
def test_data_matches_cornerstone_csv(tech, name):
    """The Data model holds exactly the S parameters of Cornerstone's CSV."""
    c = pdk.component(name, technology=tech)
    assert c.active_model_name == "Data"
    s_matrix = c.models["Data"].parametric_kwargs["s_matrix"]
    frequencies, elements = _csv_elements(name)
    assert np.array_equal(s_matrix.frequencies, frequencies)
    assert set(s_matrix.elements) == set(elements)
    for key, values in elements.items():
        assert np.array_equal(s_matrix.elements[key], values), key


@pytest.mark.parametrize("name", CELLS_WITH_DATA)
def test_data_reciprocity(tech, name):
    """S_ij ≈ S_ji: the cells are passive and reciprocal (within the data's FDTD noise)."""
    elements = pdk.component(name, technology=tech).models["Data"].parametric_kwargs["s_matrix"]
    elements = elements.elements
    for (port_in, port_out), values in elements.items():
        assert np.allclose(values, elements[(port_out, port_in)], atol=2e-2), (port_in, port_out)
