"""Checks for hello-world: build the project as the model did, run it on the real board, read the console.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the
0.5 s steps show up as the time the whole run takes.
"""

import os
import re

import pytest

import bench

PROJECT = "/app/blinky"
LED = ["LED on", "LED off"] * 10
END_S = (9.0, 12.0)     # 10 s of blinking plus the reset, measured on the board, 1.5 s either side

CRASH = re.compile(r"Guru Meditation|abort\(\) was called|assert failed|panic|Backtrace:|Stack memory:|task_wdt|stack overflow", re.I)
IDF_LOG = re.compile(r"(\[[0-9;]*m)?[EWIDV] \(\d+\) ")      # ESP-IDF's own log lines, which the prompt allows


@pytest.fixture(scope="session")
def built():
    return bench.build("esp32c5-build", PROJECT, ".bin")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    r = bench.console(start="hello world")
    r.lines = [l for l in r.lines if not IDF_LOG.match(l)]
    return r


def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_runs_without_crash(run):
    assert run.lines, "the console sent nothing"
    assert not CRASH.search(run.text), f"the firmware crashed: {CRASH.search(run.text).group(0)!r}"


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
