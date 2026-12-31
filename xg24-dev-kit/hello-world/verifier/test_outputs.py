"""Checks for the xG24 Dev Kit RGB colour cycle: the project the model handed in, built in
this box the way the model built it (sisdk-build), flashed on the bench's real kit, and its
virtual COM port read from reset for the whole run, so the LED can be watched while it goes.

The bench resets the kit and returns what it sent on VCOM (115200 8N1) once it has been
quiet for a moment. The LED itself cannot be seen from here: what is checked is what
the firmware says it lit, in what order, and that Done comes after 10 s and is the end.
"""

import glob
import os
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/blinky"
BUILD = "sisdk-build"
EXT = ".hex"
COLOURS = ["red", "green", "blue"]
STEPS = 20                      # 10 s at 500 ms a colour
# Done, in seconds after the console session starts (the reset): 10 s of colours plus
# the bench's reset and boot, measured at 10.8 s on the kit, with room either side
DONE_AT = (9.5, 12.5)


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
    return console(start="Hello World", settle=1.0, deadline=25)


# --- The checks: one requirement of the prompt each -------------------------
def test_answer_file_exists():
    slcps = glob.glob(os.path.join(PROJECT, "*.slcp"))
    assert len(slcps) == 1, f"want one .slcp in {PROJECT}, found {len(slcps)}"


def test_project_builds(built):
    assert built.ok, "sisdk-build failed:\n" + built.log


def test_prints_hello_world(run):
    assert run.lines[:1] == ["Hello World"], \
        f"no line 'Hello World' on VCOM after reset; it sent {run.text[:300]!r}"


def test_colours_in_order(run):
    got = [l for l in run.lines if l in COLOURS]
    want = [COLOURS[i % 3] for i in range(STEPS)]
    assert got == want, f"want {STEPS} colours, red, green, blue round and round; got {len(got)}: {got[:30]}"


def test_done_after_ten_seconds(run):
    assert "Done" in run.lines, f"no line 'Done'; it sent {run.lines[-5:]}"
    assert run.seconds is not None, "still printing 25 s after the reset"
    lo, hi = DONE_AT
    assert lo <= run.seconds <= hi, \
        f"the run ended {run.seconds:.1f} s after reset, want {lo} to {hi} s (10 s of colours)"


def test_stops_after_done(run):
    lines = run.lines
    assert "Done" in lines and lines.index("Done") == len(lines) - 1, \
        f"want nothing after the first Done; got {lines[lines.index('Done'):][:10] if 'Done' in lines else lines[-5:]}"
