"""Checks for speaker-microphone: have the real board play tones and say what its microphones heard.

The speaker and the microphones are on the same board, so the sound itself closes the loop. Silence is
asked for between tones: firmware that repeats the number it was given, or guesses, trips on it.
"""

import glob
import os
import re
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/echo"
BUILD = "box3-build"
EXT = ".bin"
TONES = [700, 0, 1830, 2650, 0, 950]


# --- The board: the same in every hardware sample ---------------------------
# The bench is a small HTTP service on a Unix socket. The brief describes its three calls:
# /flash erases the board and flashes it, /console resets it and reads what it prints, /reset only resets it.
SOCK = "/run/bench.sock"


def _post(path, data=b"", timeout=180):
    r = subprocess.run(
        ["curl", "-sS", "--fail-with-body", "--max-time", str(timeout), "--unix-socket", SOCK,
         "--data-binary", "@-", f"http://bench{path}"],
        input=data, capture_output=True,
    )
    assert r.returncode == 0, f"the bench refused {path}: {(r.stdout + r.stderr).decode(errors='replace')[-500:]}"
    return r.stdout


@dataclass
class Build:
    ok: bool
    file: str               # the firmware to flash
    log: str                # the end of the build's output


def build():
    """Build the model's project with the box's own command, the way the model built it."""
    out = "/tmp/build"
    r = subprocess.run([BUILD, "-o", out, PROJECT], capture_output=True, text=True, timeout=900)
    file = os.path.join(out, os.path.basename(PROJECT) + EXT)
    if not os.path.isfile(file):
        found = glob.glob(os.path.join(out, "**", "*" + EXT), recursive=True)
        file = found[0] if len(found) == 1 else file
    return Build(r.returncode == 0 and os.path.isfile(file), file, (r.stdout + r.stderr)[-3000:])


def flash(file):
    """Erase the board and flash the firmware."""
    assert os.path.exists(SOCK), "no bench socket: this grader runs on the bench with the board"
    with open(file, "rb") as f:
        _post("/flash?name=fw" + EXT, f.read())


@dataclass
class Run:
    lines: list             # printable, stripped, not empty; from the last `start` line on
    text: str               # everything the board sent, as it came
    seconds: float          # from the reset to the last byte; None if it was still printing at the deadline


def console(start=None, send=b"", boot=0.2, settle=1.5, deadline=30):
    """Reset the board, wait `boot` seconds, type `send`, and read until it is quiet for `settle` seconds.

    `start` is the first line the firmware prints. The boot right after flashing can leave text from before
    the reset, so only what follows the last `start` line counts. `settle` has to be longer than the longest
    pause between two lines, and when something is typed, longer than `boot` plus the time to the first reply."""
    t = time.monotonic()
    out = _post(f"/console?expected=1&settle={settle}&deadline={deadline}&boot={boot}", send, deadline + 60)
    took = time.monotonic() - t
    text = out.decode(errors="replace")
    lines = ["".join(c for c in l if c.isprintable()).strip() for l in text.replace("\r", "\n").split("\n")]
    lines = [l for l in lines if l]
    if start in lines:
        lines = lines[len(lines) - 1 - lines[::-1].index(start):]
    return Run(lines, text, took - settle if took < deadline else None)


# --- One build and one run, shared by the checks ----------------------------
@pytest.fixture(scope="session")
def built():
    return build()


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    flash(built.file)
    typed = "".join(f"{f}\n" for f in TONES).encode()
    r = console(start="ready", send=typed, boot=4.0, settle=8.0)
    r.lines = [l for l in r.lines if not re.match(r"(\[[0-9;]*m)?[EWIDV] \(\d+\) ", l)]     # ESP-IDF's own log
    return r


@pytest.fixture(scope="session")
def heard(run):
    got = [int(m.group(1)) for l in run.lines if (m := re.fullmatch(r"heard (\d+)", l))]
    return list(zip(TONES, got + [None] * (len(TONES) - len(got))))


# --- The checks: one requirement of the prompt each -------------------------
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
