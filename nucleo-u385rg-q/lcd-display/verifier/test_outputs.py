"""Checks for lcd-display: ask the real board for pixels, which it reads back out of the LCD's memory.

The grader can't see the screen, but this LCD's controller can be read over SPI. The model isn't told
which pixels are asked for: the points sit just inside and just outside every edge.
"""

import os

import pytest

import bench

PROJECT = "/app/picture"
RED, GREEN, BLUE = "F800", "07E0", "001F"
POINTS = {
    "background": [((0, 0), BLUE), ((239, 0), BLUE), ((0, 319), BLUE), ((239, 319), BLUE), ((200, 150), BLUE)],
    "red": [((20, 40), RED), ((139, 40), RED), ((20, 99), RED), ((139, 99), RED), ((80, 70), RED)],
    "green": [((100, 200), GREEN), ((149, 200), GREEN), ((100, 299), GREEN), ((149, 299), GREEN)],
    "edges": [((19, 40), BLUE), ((140, 70), BLUE), ((80, 100), BLUE), ((80, 39), BLUE),
              ((99, 250), BLUE), ((150, 250), BLUE), ((120, 300), BLUE), ((120, 199), BLUE)],
}


@pytest.fixture(scope="session")
def built():
    return bench.build("stm32u3-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    typed = "".join(f"{x} {y}\n" for pts in POINTS.values() for (x, y), _ in pts).encode()
    return bench.console(start="ready", send=typed, boot=3.0, settle=4.0)


def wrong(run, group):
    got = dict(l.rsplit(" ", 1) for l in run.lines if l.count(" ") == 2)
    return [f"({x},{y}) is {got.get(f'{x} {y}', 'missing')}, want {want}"
            for (x, y), want in POINTS[group] if got.get(f"{x} {y}") != want]


def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


@pytest.mark.parametrize("group", POINTS)
def test_pixels(run, group):
    bad = wrong(run, group)
    assert not bad, "; ".join(bad)
