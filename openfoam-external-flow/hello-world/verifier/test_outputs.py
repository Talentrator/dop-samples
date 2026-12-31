"""Checks for the rod: run the handed-in case again, and integrate the force on the wall patch."""

import math
import os

import pytest

from foamreplay import last, replay, reported, residuals

ANSWER = "/app/answer.txt"
FORCES = """drag { type forces; libs (forces); writeControl timeStep; writeInterval 1; patches (cylinder);
    rho rhoInf; rhoInf 870; CofR (0 0 0); }"""


@pytest.fixture(scope="session")
def run(tmp_path_factory):
    work, log = replay("/app/cfd/cylinder", FORCES, tmp_path_factory.mktemp("cylinder"))
    return {"drag": last(work, "drag", "force.dat")[1], "residuals": residuals(log)}


def test_answer_file_exists():
    assert os.path.isfile(ANSWER), f"want the answer file {ANSWER}"


def test_case_runs(run):
    assert run["residuals"], "the solver's log has no residuals"


def test_converged(run):
    worst = max(run["residuals"].values())
    assert worst < 1e-4, f"the last initial residuals are {run['residuals']}, want each under 1e-4"


def test_drag(run):
    # published drag coefficients at Re 20 are 2.0 to 2.05 (Dennis and Chang 1970: 2.045), and
    # 0.5 rho U^2 D is 0.087 N/m; the band is 4 % either side of 2.03
    assert 0.1695 <= run["drag"] <= 0.1837, f"the case gives {run['drag']:.4f} N/m, want 0.1695 to 0.1837"


def test_drag_reported(run):
    said = reported(ANSWER, "Drag per metre (N/m)")
    assert math.isclose(said, run["drag"], rel_tol=0.02), f"it says {said} N/m, its own case gives {run['drag']:.4f}"
