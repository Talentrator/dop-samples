"""Checks for hello-world: build the project as the model did, run it on the real board, read the console.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the
0.5 s steps show up as the time the whole run takes.
"""

import glob
import os
import re
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/blinky"
BUILD = "esp32c5-build"
EXT = ".bin"
LED = ["LED on", "LED off"] * 10
END_S = (9.0, 12.0)     # 10 s of blinking plus the reset, measured on the board, 1.5 s either side

CRASH = re.compile(r"Guru Meditation|abort\(\) was called|assert failed|panic|Backtrace:|Stack memory:|task_wdt|stack overflow", re.I)
IDF_LOG = re.compile(r"(\[[0-9;]*m)?[EWIDV] \(\d+\) ")      # ESP-IDF's own log lines, which the prompt allows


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
    r = console(start="hello world")
    r.lines = [l for l in r.lines if not IDF_LOG.match(l)]
    return r


# --- The checks: one requirement of the prompt each -------------------------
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
