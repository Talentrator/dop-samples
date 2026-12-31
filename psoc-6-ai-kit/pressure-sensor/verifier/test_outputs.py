"""Checks for pressure-sensor: read the real board's barometer, and hold the values to what the weather allows.

Nobody knows today's pressure in advance, so the check is a range that covers any weather and any
altitude up to about 1500 m. A slip in the unit or in the compensation lands far outside it.
"""

import os
import re

import pytest

import bench

PROJECT = "/app/barometer"
LINE = re.compile(r"pressure (-?\d+\.\d)")


@pytest.fixture(scope="session")
def built():
    return bench.build("psoc6-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    return bench.console(start="ready", settle=1.5)


@pytest.fixture(scope="session")
def readings(run):
    got = [float(m.group(1)) for l in run.lines if (m := LINE.fullmatch(l))]
    assert got, f"no reading; the console sent {run.lines}"
    return got



def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


def test_five_readings_then_done(run):
    assert len(run.lines) == 7 and all(LINE.fullmatch(l) for l in run.lines[1:6]) and run.lines[6] == "done", \
        f"want ready, five readings, done; got {run.lines}"


def test_pressure_is_the_airs(readings):
    assert all(840 <= p <= 1085 for p in readings), f"hPa: {readings}"


def test_readings_agree(readings):
    assert len(readings) == 5 and max(readings) - min(readings) <= 2.0, f"five readings in 2.5 s: {readings}"
