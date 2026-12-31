"""Checks for hello-world: build the project as the model did, run it on the real board, read the console.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the
0.5 s steps show up as the time the whole run takes.
"""

import os

import pytest

import bench

PROJECT = "/app/blinky"
LED = ["LED on", "LED off"] * 10
END_S = (8.6, 11.7)     # 10 s of blinking plus the reset; the correct answer measures 10.1 to 10.2 s


@pytest.fixture(scope="session")
def built():
    return bench.build("stm32u3-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    return bench.console(start="hello world")


def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_prints_hello_world_first(run):
    assert run.lines[:1] == ["hello world"], f"want 'hello world' first; the console sent {run.text[:200]!r}"


def test_led_lines_alternate(run):
    led = [l for l in run.lines if l.startswith("LED")]
    assert led == LED, f"want LED on / LED off alternating, 20 lines; got {len(led)}: {led[:6]}"


def test_done_last_and_nothing_else(run):
    assert run.lines == ["hello world", *LED, "done"], f"got {len(run.lines)} lines, ending {run.lines[-3:]}"


def test_blinks_for_10_seconds(run):
    assert run.seconds is not None, "still printing 30 s after the reset"
    assert END_S[0] <= run.seconds <= END_S[1], f"the last line came after {run.seconds:.1f} s, want {END_S}"
