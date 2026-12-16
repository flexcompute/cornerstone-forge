"""Keep the test suite off the Tidy3D cloud unless asked.

Tests that submit cloud jobs (FDTD, mode solver, ...) use FlexCredits, so they are opt-in:

- Mark them with ``@pytest.mark.simulation``. They are skipped unless pytest runs with
  ``--run-simulations``.
- Every other test runs with Tidy3D's web requests replaced by a function that raises, so a
  test that reaches the cloud by accident fails before it contacts the server, instead of
  spending credits. That holds whether or not a Tidy3D API key is configured on the machine.
"""

import pytest
from tidy3d.web.core import http_util

# Every Tidy3D web request (folders, uploads, starting tasks, cost estimates) goes through these
# methods of tidy3d's HTTP session manager; older tidy3d versions have module-level functions.
_HTTP_TARGET = getattr(http_util, "HttpSessionManager", http_util)
_HTTP_METHODS = ("get", "post", "put", "delete")


def pytest_addoption(parser):
    """Add the ``--run-simulations`` option."""
    parser.addoption(
        "--run-simulations",
        action="store_true",
        default=False,
        help="Run the tests marked 'simulation': they submit Tidy3D cloud jobs (FlexCredits).",
    )


def pytest_collection_modifyitems(config, items):
    """Skip the tests marked 'simulation' unless ``--run-simulations`` is given."""
    if config.getoption("--run-simulations"):
        return
    skip = pytest.mark.skip(
        reason="submits Tidy3D cloud jobs (uses FlexCredits): pass --run-simulations"
    )
    for item in items:
        if "simulation" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(autouse=True)
def _refuse_cloud_jobs(request, monkeypatch):
    """Make any Tidy3D web request from a test not marked 'simulation' fail."""
    if request.node.get_closest_marker("simulation") is not None:
        # Only reached with --run-simulations: the others were skipped at collection.
        return

    def refuse(*args, **kwargs):
        raise RuntimeError(
            f"{request.node.nodeid} tried to contact the Tidy3D cloud. Mark it with "
            "@pytest.mark.simulation: it then runs only with --run-simulations."
        )

    # raising=True (the default): if tidy3d renames these, every test fails instead of
    # running unguarded.
    for name in _HTTP_METHODS:
        monkeypatch.setattr(_HTTP_TARGET, name, refuse)
