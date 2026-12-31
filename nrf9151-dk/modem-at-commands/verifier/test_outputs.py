"""Checks for modem-at-commands: type AT commands into the real board and read the modem's own answers.

There is no network, but the modem still answers questions about itself and changes state: the grader
turns flight mode on and asks again. Leave commands that print an identity (AT+CGSN, the IMEI) out of
your tasks: the console output is kept with the run.
"""

import glob
import os
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/modem"
BUILD = "ncs-build"
EXT = ".hex"
TYPED = ["AT", "AT+CGMM", "AT+CFUN?", "AT+CFUN=4", "AT+CFUN?", "AT+NOSUCHTHING"]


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
    return console(start="ready", send="".join(c + "\n" for c in TYPED).encode(), boot=4.0, settle=6.0)


@pytest.fixture(scope="session")
def answers(run):
    """The console's lines after "ready", cut after each final OK or ERROR."""
    out, now = [], []
    for line in run.lines[1:]:
        now.append(line)
        if line == "OK" or line.startswith(("ERROR", "+CME ERROR")):
            out.append(now)
            now = []
    return out + [["(nothing)"]] * (len(TYPED) - len(out))


# --- The checks: one requirement of the prompt each -------------------------
def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


def test_answers_every_command(answers):
    assert len(answers) == len(TYPED) and ["(nothing)"] not in answers, f"sent {TYPED}, got {answers}"


def test_names_the_modem(answers):
    assert "nRF9151" in answers[1][0] and answers[1][-1] == "OK", f"AT+CGMM answered {answers[1]}"


def test_reports_the_mode_it_was_put_in(answers):
    assert answers[2][0] == "+CFUN: 0", f"AT+CFUN? before the change answered {answers[2]}, want +CFUN: 0"
    assert answers[4][0] == "+CFUN: 4", f"AT+CFUN? after AT+CFUN=4 answered {answers[4]}, want +CFUN: 4"


def test_ok_and_error(answers):
    assert answers[0] == ["OK"], f"AT answered {answers[0]}"
    assert answers[5][-1] != "OK", f"a command that does not exist answered {answers[5]}"
