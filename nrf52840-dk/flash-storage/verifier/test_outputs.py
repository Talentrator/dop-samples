"""Checks for flash-storage: reset the real board several times and see what it remembers.

Every console() call resets the board first, so four calls are four starts. The flash is erased
before the firmware goes in, so nothing is left from another answer.
"""

import glob
import os
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/memory"
BUILD = "ncs-build"
EXT = ".hex"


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
    def start(send=b""):
        r = console(send=send, boot=1.0, settle=1.5)
        at = [i for i, l in enumerate(r.lines) if l.startswith("boots ")]
        return r.lines[at[-1]:] if at else r.lines
    return [start(), start(b"save heron42\n"), start(b"save Zebra\n"), start()]


# --- The checks: one requirement of the prompt each -------------------------
def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_prints_both_lines(run):
    for lines in run:
        assert len(lines) >= 2 and lines[0].startswith("boots ") and lines[1].startswith("word "), f"got {lines}"


def test_counts_every_start(run):
    n = [int(l[0].split()[1]) if l and l[0].startswith("boots ") and l[0].split()[-1].isdigit() else None for l in run]
    assert None not in n and [b - n[0] for b in n] == [0, 1, 2, 3], f"four starts in a row counted {n}"


def test_no_word_at_first(run):
    assert run[0][1:2] == ["word none"], f"before any save: {run[0]}"


def test_says_saved(run):
    assert run[1][2:] == ["saved"] and run[2][2:] == ["saved"], f"after 'save': {run[1]}, {run[2]}"


def test_remembers_the_last_word(run):
    got = [l[1] if len(l) > 1 else None for l in run[2:]]
    assert got == ["word heron42", "word Zebra"], f"after a reset, want the word just saved; got {got}"
