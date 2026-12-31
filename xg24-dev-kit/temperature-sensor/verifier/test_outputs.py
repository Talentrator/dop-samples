"""Checks for temperature-sensor: read the real board's sensor, and hold the values to what a room can be.

The bench is in a room, not a climate chamber, so the checks are ranges: right unit, right scale, and
five readings that agree with each other.
"""

import os
import re

import pytest

import bench

PROJECT = "/app/climate"
LINE = re.compile(r"temperature (-?\d+\.\d) humidity (\d+\.\d)")


@pytest.fixture(scope="session")
def built():
    return bench.build("sisdk-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    return bench.console(start="ready", settle=1.5)


@pytest.fixture(scope="session")
def readings(run):
    got = [tuple(map(float, m.groups())) for l in run.lines if (m := LINE.fullmatch(l))]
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


def test_temperature_is_a_rooms(readings):
    assert all(10 <= t <= 45 for t, _ in readings), f"degrees Celsius: {[t for t, _ in readings]}"


def test_humidity_is_a_rooms(readings):
    assert all(5 <= h <= 95 for _, h in readings), f"percent: {[h for _, h in readings]}"


def test_readings_agree(readings):
    ts = [t for t, _ in readings]
    assert len(ts) == 5 and max(ts) - min(ts) <= 1.0, f"five readings in 2.5 s: {ts}"
