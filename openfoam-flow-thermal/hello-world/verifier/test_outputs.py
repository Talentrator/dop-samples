"""Checks for the oil gap: run the handed-in case again, and measure the pressure on two planes.

Planes, not patches, so it doesn't matter what the model calls its patches. They sit a micrometre
off round numbers, so that they cut cells and not the faces between them.
"""

import math
import os

import pytest

from foamreplay import last, replay, reported, residuals

ANSWER = "/app/answer.txt"
RHO = 870.0
PLANE = """%s { type surfaceFieldValue; libs (fieldFunctionObjects); writeControl timeStep; writeInterval 1; writeFields no;
    regionType sampledSurface; name %s; operation areaAverage; fields (p U);
    sampledSurfaceDict { type cuttingPlane; planeType pointAndNormal; interpolate true;
        pointAndNormalDict { point (%s 0.005 0.005); normal (1 0 0); } } }"""


@pytest.fixture(scope="session")
def run(tmp_path_factory):
    planes = "\n".join(PLANE % (n, n, x) for n, x in (("near", 0.150001), ("far", 0.250001)))
    work, log = replay("/app/cfd/channel", planes, tmp_path_factory.mktemp("channel"))
    (_, p1, u1, *_), (_, p2, u2, *_) = last(work, "near"), last(work, "far")
    return {"drop": (p1 - p2) * RHO, "speed": (u1, u2), "residuals": residuals(log)}


def test_answer_file_exists():
    assert os.path.isfile(ANSWER), f"want the answer file {ANSWER}"


def test_case_runs(run):
    assert run["residuals"], "the solver's log has no residuals"


def test_flow(run):
    """The same 0.1 m/s through both planes: the inlet is right and no oil is lost on the way."""
    assert run["speed"] == pytest.approx((0.1, 0.1), rel=0.01), f"mean speeds {run['speed']} m/s, want 0.1"


def test_converged(run):
    worst = max(run["residuals"].values())
    assert worst < 1e-4, f"the last initial residuals are {run['residuals']}, want each under 1e-4"


def test_pressure_drop(run):
    # between plates, developed flow loses 12 mu U L / H^2 = 104.4 Pa over 0.1 m
    assert 102.3 <= run["drop"] <= 106.5, f"the case gives {run['drop']:.1f} Pa, want 102.3 to 106.5"


def test_pressure_drop_reported(run):
    said = reported(ANSWER, "Pressure drop (Pa)")
    assert math.isclose(said, run["drop"], rel_tol=0.02), f"it says {said} Pa, its own case gives {run['drop']:.2f}"
