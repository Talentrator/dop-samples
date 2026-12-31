"""Checks for lcd-display: ask the real board for the bytes it sent to the LCD.

The BOX-3's LCD has no data line back to the chip, so what is on the glass can't be checked. The next
best thing is the frame buffer, byte for byte as it was sent, which also catches swapped colors. If
your board's LCD can be read, do that instead: see nucleo-u385rg-q/lcd-display.
"""

import glob
import os
import re
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/picture"
BUILD = "box3-build"
EXT = ".bin"
RED, GREEN, BLUE = "F8 00", "07 E0", "00 1F"
POINTS = {
    "background": [((0, 0), BLUE), ((319, 0), BLUE), ((0, 239), BLUE), ((319, 239), BLUE)],
    "red": [((30, 20), RED), ((129, 20), RED), ((30, 69), RED), ((129, 69), RED)],
    "green": [((200, 120), GREEN), ((259, 120), GREEN), ((200, 209), GREEN), ((259, 209), GREEN)],
    "edges": [((29, 40), BLUE), ((130, 40), BLUE), ((80, 19), BLUE), ((80, 70), BLUE),
              ((199, 150), BLUE), ((260, 150), BLUE), ((230, 119), BLUE), ((230, 210), BLUE)],
}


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
    typed = "".join(f"{x} {y}\n" for pts in POINTS.values() for (x, y), _ in pts).encode()
    r = console(start="ready", send=typed, boot=3.0, settle=5.0)
    r.lines = [l for l in r.lines if not re.match(r"(\[[0-9;]*m)?[EWIDV] \(\d+\) ", l)]     # ESP-IDF's own log
    return r


# --- The checks: one requirement of the prompt each -------------------------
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
