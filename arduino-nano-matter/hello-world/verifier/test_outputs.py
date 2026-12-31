"""Checks for the Arduino Nano Matter hello + RGB blink sketch: the sketch the model handed in,
built in this box the way the model built it (nano-matter-build), flashed on the bench's real
Nano Matter, and its Serial console read from reset for the whole run, so the RGB LED can be
watched while it goes.

The bench resets the board and returns what the sketch sent on Serial (through the board's
SAMD11 USB bridge) once it has been quiet for a moment. The LED itself cannot be seen from
here: what is checked is what the sketch says it did, line by line, and when it went quiet.
"""

import glob
import os
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/hello_blink"
BUILD = "nano-matter-build"
EXT = ".hex"
SKETCH = os.path.join(PROJECT, "hello_blink.ino")
START = "Hello World"
COLOURS = ["red", "green", "blue"]
STEPS = 20                      # 10 s at 500 ms a colour
# From the start of the console session to the last line: the bench's reset (one OpenOCD run),
# the sketch's start and its 10 s. Measured on the kit with the reference answer: see
# test_runs_for_10_seconds: about 10.5 s. Allow about +-1.5 s around it.
RUN_S = (9.0, 12.0)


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
    return console(start=START, settle=1.5, deadline=25)


# --- The checks: one requirement of the prompt each -------------------------
def test_answer_file_exists():
    assert os.path.isfile(SKETCH), f"want the sketch at {SKETCH}"


def test_sketch_builds(built):
    assert built.ok, "nano-matter-build failed:\n" + built.log


def test_prints_hello_world_first(run):
    assert run.lines[:1] == [START], f"want '{START}' as the first line after reset; it sent {run.text[:200]!r}"


def test_switches_red_green_blue(run):
    got = run.lines[1:1 + STEPS]
    want = [COLOURS[i % 3] for i in range(STEPS)]
    assert got == want, f"want {STEPS} colour lines red, green, blue, red, ... after '{START}'; got {run.lines[1:STEPS + 3]}"


def test_ends_with_done(run):
    after = run.lines[1 + STEPS:]
    assert after == ["done"], f"want one line 'done' after the {STEPS} colours and nothing more; got {after[:5]}"


def test_runs_for_10_seconds(run):
    assert run.seconds is not None, "still printing 25 s after the reset"
    lo, hi = RUN_S
    assert lo <= run.seconds <= hi, (f"the sketch's last line came {run.seconds:.2f} s after the reset; "
                                         f"for a 10 s run want {lo} to {hi} s")
