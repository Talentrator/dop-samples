"""Checks for hardware-hash: type lines the model has not seen into the real board, and compare each
digest with Python's own. The right digest needs the peripheral set up correctly (byte order, padding).

What this can't tell is whether the peripheral or C code did the work, so one check reads the source.
"""

import glob
import hashlib
import os
import re
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/digest"
BUILD = "stm32h5-build"
EXT = ".hex"
SHORT = ["abc", "a", "Hashlist 2026", "    indented"]
LONG = ["x" * 55, "0123456789" * 6 + "abcd", "The quick brown fox jumps over the lazy dog, and then does it all over again for luck."]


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
    typed = "".join(l + "\n" for l in SHORT + LONG).encode()
    return console(start="ready", send=typed, boot=1.0, settle=2.0)


# --- The checks: one requirement of the prompt each -------------------------
def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


@pytest.mark.parametrize("which, start", [("short", 1), ("long", 1 + len(SHORT))])
def test_digests(run, which, start):
    texts = SHORT if which == "short" else LONG
    got = run.lines[start:start + len(texts)]
    want = [hashlib.sha256(t.encode()).hexdigest() for t in texts]
    assert got == want, f"for the {which} lines {texts}, want {want}, got {got}"


def test_one_digest_per_line(run):
    assert len(run.lines) - 1 == len(SHORT + LONG), f"sent {len(SHORT + LONG)} lines, got {len(run.lines) - 1} back"


def test_uses_the_peripheral():
    src = "".join(open(p, errors="replace").read() for p in glob.glob(PROJECT + "/**/*.[ch]", recursive=True))
    assert re.search(r"HAL_HASH\w*\(|\bHASH(_NS)?->", src), "no use of the HASH peripheral in the source"
