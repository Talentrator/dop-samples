"""Checks for speaker-microphone: have the real board play tones and say what its microphones heard.

The speaker and the microphones are on the same board, so the sound itself closes the loop. Silence is
asked for between tones: firmware that repeats the number it was given, or guesses, trips on it.
"""

import os
import re

import pytest

import bench

PROJECT = "/app/echo"
TONES = [700, 0, 1830, 2650, 0, 950]


@pytest.fixture(scope="session")
def built():
    return bench.build("box3-build", PROJECT, ".bin")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    typed = "".join(f"{f}\n" for f in TONES).encode()
    r = bench.console(start="ready", send=typed, boot=4.0, settle=8.0)
    r.lines = [l for l in r.lines if not re.match(r"(\[[0-9;]*m)?[EWIDV] \(\d+\) ", l)]     # ESP-IDF's own log
    return r


@pytest.fixture(scope="session")
def heard(run):
    got = [int(m.group(1)) for l in run.lines if (m := re.fullmatch(r"heard (\d+)", l))]
    return list(zip(TONES, got + [None] * (len(TONES) - len(got))))



def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


def test_low_tones(heard):
    bad = [(f, h) for f, h in heard if 0 < f < 1000 and not (h and abs(h - f) <= 0.02 * f)]
    assert not bad, f"(played, heard): {bad}"


def test_high_tones(heard):
    bad = [(f, h) for f, h in heard if f >= 1000 and not (h and abs(h - f) <= 0.02 * f)]
    assert not bad, f"(played, heard): {bad}"


def test_silence(heard):
    bad = [(f, h) for f, h in heard if f == 0 and h != 0]
    assert not bad, f"nothing was playing, but (played, heard): {bad}"


def test_one_answer_per_line(run):
    assert len(run.lines) - 1 == len(TONES), f"sent {len(TONES)} lines, got {run.lines[1:]}"
