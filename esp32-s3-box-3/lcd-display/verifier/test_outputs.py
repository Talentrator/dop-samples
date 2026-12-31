"""Checks for lcd-display: ask the real board for the bytes it sent to the LCD.

The BOX-3's LCD has no data line back to the chip, so what is on the glass can't be checked. The next
best thing is the frame buffer, byte for byte as it was sent, which also catches swapped colors. If
your board's LCD can be read, do that instead: see nucleo-u385rg-q/lcd-display.
"""

import os
import re

import pytest

import bench

PROJECT = "/app/picture"
RED, GREEN, BLUE = "F8 00", "07 E0", "00 1F"
POINTS = {
    "background": [((0, 0), BLUE), ((319, 0), BLUE), ((0, 239), BLUE), ((319, 239), BLUE)],
    "red": [((30, 20), RED), ((129, 20), RED), ((30, 69), RED), ((129, 69), RED)],
    "green": [((200, 120), GREEN), ((259, 120), GREEN), ((200, 209), GREEN), ((259, 209), GREEN)],
    "edges": [((29, 40), BLUE), ((130, 40), BLUE), ((80, 19), BLUE), ((80, 70), BLUE),
              ((199, 150), BLUE), ((260, 150), BLUE), ((230, 119), BLUE), ((230, 210), BLUE)],
}


@pytest.fixture(scope="session")
def built():
    return bench.build("box3-build", PROJECT, ".bin")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    typed = "".join(f"{x} {y}\n" for pts in POINTS.values() for (x, y), _ in pts).encode()
    r = bench.console(start="ready", send=typed, boot=3.0, settle=5.0)
    r.lines = [l for l in r.lines if not re.match(r"(\[[0-9;]*m)?[EWIDV] \(\d+\) ", l)]     # ESP-IDF's own log
    return r



def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


@pytest.mark.parametrize("group", POINTS)
def test_pixels(run, group):
    got = {" ".join(l.split()[:2]): " ".join(l.split()[2:]) for l in run.lines if len(l.split()) == 4}
    bad = [f"({x},{y}) was sent as {got.get(f'{x} {y}', '(nothing)')}, want {want}"
           for (x, y), want in POINTS[group] if got.get(f"{x} {y}") != want]
    assert not bad, "; ".join(bad)
