"""Checks for serial-commands: type commands into the real board's console and check each reply.

The model is told the commands, not the numbers used here. All of them are sent in one burst,
as a script would, so firmware that can't receive while it prints loses some.
"""

import glob
import os
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/shell"
BUILD = "nano-matter-build"
EXT = ".hex"
SESSION = [
    ("pin?", "pin 1"), ("led on", "ok"), ("pin?", "pin 0"), ("led off", "ok"), ("pin?", "pin 1"),        # active low
    ("sum 2 3", "sum 5"), ("sum 70000 80000", "sum 150000"), ("sum -7 3", "sum -4"), ("sum 5 -12", "sum -7"),
    ("reboot", "error"), ("sum 1", "error"),
]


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
    typed = "".join(cmd + "\n" for cmd, _ in SESSION).encode()
    return console(start="ready", send=typed, boot=1.0, settle=2.0)


def replies(run, wanted):
    """(command, wanted reply, reply got) for the commands that start with one of `wanted`."""
    got = run.lines[1:] + ["(nothing)"] * len(SESSION)
    return [(c, w, g) for (c, w), g in zip(SESSION, got) if c.startswith(wanted)]


# --- The checks: one requirement of the prompt each -------------------------
def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


def test_one_reply_per_command(run):
    assert len(run.lines) - 1 == len(SESSION), f"sent {len(SESSION)} commands, got {len(run.lines) - 1} replies: {run.lines[1:]}"


def test_led_commands(run):
    bad = [r for r in replies(run, ("led", "pin")) if r[1] != r[2]]
    assert not bad, f"(command, want, got): {bad}"


def test_sums_of_positive_numbers(run):
    bad = [r for r in replies(run, "sum") if "-" not in r[0] and r[1] != "error" and r[1] != r[2]]
    assert not bad, f"(command, want, got): {bad}"


def test_sums_with_negative_numbers(run):
    bad = [r for r in replies(run, "sum") if "-" in r[0] and r[1] != r[2]]
    assert not bad, f"(command, want, got): {bad}"


def test_bad_commands_say_error(run):
    bad = [(c, w, g) for c, w, g in replies(run, "") if w == "error" and g != w]
    assert not bad, f"(command, want, got): {bad}"
