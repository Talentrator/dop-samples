"""Checks for rgb-led: ask the real board for brightnesses, and compare the duty it measured on the pins.

Nobody watches the LED while grading, so the firmware reads its own output pins back. The measurement
is a sample, so the checks allow a few percent.
"""

import os
import re

import pytest

import bench

PROJECT = "/app/dimmer"
ENDS = [(0, 0, 0), (100, 100, 100)]
ONE = [(100, 0, 0), (0, 60, 0), (0, 0, 25)]
MIXED = [(10, 50, 90), (73, 5, 31)]
ALL = ENDS + ONE + MIXED
SLACK = 3       # percent either side


@pytest.fixture(scope="session")
def built():
    return bench.build("box3-build", PROJECT, ".bin")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    typed = "".join("%d %d %d\n" % c for c in ALL).encode()
    r = bench.console(start="ready", send=typed, boot=1.5, settle=2.0)
    r.lines = [l for l in r.lines if not re.match(r"(\[[0-9;]*m)?[EWIDV] \(\d+\) ", l)]     # ESP-IDF's own log
    return r



def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


@pytest.mark.parametrize("name, wanted", [("off and full", ENDS), ("one color", ONE), ("mixed", MIXED)])
def test_brightness(run, name, wanted):
    got = [tuple(map(int, l.split()[1:])) for l in run.lines[1:] if re.fullmatch(r"led \d+ \d+ \d+", l)]
    got += [()] * (len(ALL) - len(got))
    bad = [(w, g) for w, g in zip(ALL, got) if w in wanted
           and not (len(g) == 3 and all(abs(a - b) <= SLACK for a, b in zip(w, g)))]
    assert not bad, f"{name}: (asked for, measured) {bad}"


def test_one_answer_per_line(run):
    assert len(run.lines) - 1 == len(ALL), f"sent {len(ALL)} lines, got {run.lines[1:]}"
