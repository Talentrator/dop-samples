"""Checks for the CY8CKIT-062S2-AI blinky: the ModusToolbox-style application the model handed in,
built in this box the way the model built it (psoc6-build), flashed on the bench's real kit, and
its console (KitProg3 USB-UART, 115200 8N1) read from reset until it goes quiet.

The LEDs themselves cannot be seen from here: a person can watch them while the console is read.
What is checked is what the firmware says: "Hello World" first, then LED1/LED2 alternating, 20
lines in all (one every 500 ms for 10 s), then "Done", and nothing more; and that "Done" arrives
about 10 s after reset.
"""

import glob
import os
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/blinky"
BUILD = "psoc6-build"
EXT = ".hex"
# when the firmware's last line arrives, from the bench's reset: the reference ends at 10.1 s
DONE_AT = (8.5, 11.8)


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
    return console(start="Hello World", settle=2.0, deadline=25)


# --- The checks: one requirement of the prompt each -------------------------
def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the application in {PROJECT}/"
    srcs = [f for _, _, fs in os.walk(PROJECT) for f in fs if f.endswith((".c", ".cpp"))]
    assert srcs, f"want C or C++ sources in {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "psoc6-build failed:\n" + built.log


def test_prints_hello_world_first(run):
    assert run.lines[:1] == ["Hello World"], \
        f"want 'Hello World' as the first line; the console sent {run.text[-300:]!r}"


def test_led_lines_alternate(run):
    leds = [l for l in run.lines if l in ("LED1", "LED2")]
    want = ["LED1", "LED2"] * 10
    assert leds == want, f"want LED1, LED2, ... alternating, 20 lines; got {len(leds)}: {leds[:6]}...{leds[-3:]}"


def test_done_last_and_nothing_else(run):
    assert run.lines == ["Hello World"] + ["LED1", "LED2"] * 10 + ["Done"], \
        (f"want exactly Hello World, 20 LED lines, Done; got {len(run.lines)} lines, "
         f"ending {run.lines[-3:]}")


def test_stops_after_10_seconds(run):
    assert run.seconds is not None, "still printing 25 s after the reset"
    end = run.seconds
    lo, hi = DONE_AT
    assert lo <= end <= hi, (f"the firmware's output ended {end:.1f} s after reset; "
                             f"want 'Done' about 10 s in ({lo}-{hi} s)")
