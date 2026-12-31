"""Checks for led-control: ask the real board for every combination of its LEDs, and check the pin levels.

Nobody watches the LEDs while grading. The reply names pins and levels, not LEDs, so that firmware
which has the wiring wrong can't report itself right.
"""

import os

import pytest

import bench

PROJECT = "/app/leds"
PIN = {"PB1": 0, "PB4": 1, "PB2": 2}        # LD1, LD2, LD3: the bit each pin follows, active low
ONE, MANY = [1, 2, 4], [0, 7, 5, 3, 6]


@pytest.fixture(scope="session")
def built():
    return bench.build("stm32wb0-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    typed = "".join(f"leds {n}\n" for n in ONE + MANY).encode()
    return bench.console(start="ready", send=typed, boot=1.0, settle=2.0)


def want(n):
    return " ".join(f"{p}={0 if n >> PIN[p] & 1 else 1}" for p in ("PB1", "PB2", "PB4"))



def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


def test_one_led_at_a_time(run):
    got = run.lines[1:4]
    assert got == [want(n) for n in ONE], f"leds {ONE}: want {[want(n) for n in ONE]}, got {got}"


def test_all_off(run):
    assert run.lines[4:5] == [want(0)], f"leds 0: want {want(0)}, got {run.lines[4:5]}"


def test_combinations(run):
    got = run.lines[5:]
    assert got == [want(n) for n in MANY[1:]], f"leds {MANY[1:]}: want {[want(n) for n in MANY[1:]]}, got {got}"
