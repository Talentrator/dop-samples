"""Checks for rgb-led: ask the real board for colors, and compare what its own receiver saw on the LED's pin.

Nobody watches the LED while grading. A chip that can record its own output pin is the next best thing.
"""

import os
import re

import pytest

import bench

PROJECT = "/app/color"
PLAIN = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (0, 0, 0)]
MIXED = [(200, 17, 90), (3, 128, 64), (85, 170, 1)]


@pytest.fixture(scope="session")
def built():
    return bench.build("esp32c5-build", PROJECT, ".bin")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    typed = "".join(f"{r} {g} {b}\n" for r, g, b in PLAIN + MIXED).encode()
    r = bench.console(start="ready", send=typed, boot=1.5, settle=2.0)
    r.lines = [l for l in r.lines if not re.match(r"(\[[0-9;]*m)?[EWIDV] \(\d+\) ", l)]     # ESP-IDF's own log
    return r



def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


@pytest.mark.parametrize("name, start", [("plain", 1), ("mixed", 1 + len(PLAIN))])
def test_colors(run, name, start):
    want = ["led %d %d %d" % c for c in (PLAIN if name == "plain" else MIXED)]
    got = run.lines[start:start + len(want)]
    assert got == want, f"{name} colors: want {want}, got {got}"


def test_red_is_red(run):
    assert run.lines[1:2] == ["led 255 0 0"], f"asked for 255 0 0, the pin carried {run.lines[1:2]}"


def test_one_answer_per_line(run):
    assert len(run.lines) - 1 == len(PLAIN + MIXED), f"sent {len(PLAIN + MIXED)} lines, got {run.lines[1:]}"
