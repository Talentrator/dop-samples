"""Checks for the Arduino Nano Matter hello + RGB blink sketch: the sketch the model handed in,
built in this box the way the model built it (nano-matter-build), flashed on the bench's real
Nano Matter, and its Serial console read from reset for the whole run, so the RGB LED can be
watched while it goes.

The bench resets the board and returns what the sketch sent on Serial (through the board's
SAMD11 USB bridge) once it has been quiet for SETTLE seconds. The LED itself cannot be seen from
here: what is checked is what the sketch says it did, line by line, and when it went quiet.
"""

import glob
import os
import subprocess
import time

import pytest

PROJECT = "/app/hello_blink"
SKETCH = os.path.join(PROJECT, "hello_blink.ino")
BUILD = "/tmp/hello_blink-build"
SOCK = "/run/bench.sock"
SETTLE = 1.5
START = "Hello World"
COLOURS = ["red", "green", "blue"]
STEPS = 20                      # 10 s at 500 ms a colour
# From the start of the console session to the last line: the bench's reset (one OpenOCD run),
# the sketch's start and its 10 s. Measured on the kit with the reference answer: see
# test_runs_for_10_seconds: about 10.5 s. Allow about +-1.5 s around it.
RUN_S = (9.0, 12.0)


def bench(path, data=b"", timeout=180):
    """POST to the bench service on its Unix socket; its body, or the bench's refusal as a failure."""
    r = subprocess.run(
        ["curl", "-sS", "--fail-with-body", "--max-time", str(timeout), "--unix-socket", SOCK,
         "--data-binary", "@-", f"http://bench{path}"],
        input=data, capture_output=True,
    )
    assert r.returncode == 0, f"the bench refused {path}: {(r.stdout + r.stderr).decode(errors='replace')[-500:]}"
    return r.stdout


@pytest.fixture(scope="session")
def built():
    """The sketch built once for every check that needs it: nano-matter-build's output, and its log."""
    r = subprocess.run(["nano-matter-build", "-o", BUILD, PROJECT], capture_output=True, text=True, timeout=900)
    hexes = [h for h in glob.glob(os.path.join(BUILD, "*.hex")) if not h.endswith(".sketch.hex")]
    return {"ok": r.returncode == 0 and len(hexes) == 1, "hex": hexes[0] if hexes else None,
            "log": (r.stdout + r.stderr)[-3000:]}


@pytest.fixture(scope="session")
def run(built):
    """One run of the sketch from reset: its Serial lines from the last 'Hello World' on (what the
    boot after flashing printed before the bench's reset is dropped), and when it went quiet."""
    if not built["ok"]:
        pytest.fail("nothing to flash: the sketch did not build")
    assert os.path.exists(SOCK), "no bench socket: this grader runs on the bench with the board"
    with open(built["hex"], "rb") as f:
        bench("/flash?name=fw.hex", f.read())
    start = time.monotonic()
    out = bench(f"/console?expected=100&deadline=25&boot=0.2&settle={SETTLE}", timeout=60)
    quiet_at = time.monotonic() - start - SETTLE
    text = out.decode(errors="replace")
    lines = ["".join(c for c in l if c.isprintable()).strip() for l in text.replace("\r", "\n").split("\n")]
    lines = [l for l in lines if l]
    if START in lines:
        lines = lines[len(lines) - 1 - lines[::-1].index(START):]
    return {"lines": lines, "quiet_at": quiet_at, "text": text}


def test_answer_file_exists():
    assert os.path.isfile(SKETCH), f"want the sketch at {SKETCH}"


def test_sketch_builds(built):
    assert built["ok"], "nano-matter-build failed:\n" + built["log"]


def test_prints_hello_world_first(run):
    assert run["lines"][:1] == [START], f"want '{START}' as the first line after reset; it sent {run['text'][:200]!r}"


def test_switches_red_green_blue(run):
    got = run["lines"][1:1 + STEPS]
    want = [COLOURS[i % 3] for i in range(STEPS)]
    assert got == want, f"want {STEPS} colour lines red, green, blue, red, ... after '{START}'; got {run['lines'][1:STEPS + 3]}"


def test_ends_with_done(run):
    after = run["lines"][1 + STEPS:]
    assert after == ["done"], f"want one line 'done' after the {STEPS} colours and nothing more; got {after[:5]}"


def test_runs_for_10_seconds(run):
    lo, hi = RUN_S
    assert lo <= run["quiet_at"] <= hi, (f"the sketch's last line came {run['quiet_at']:.2f} s after the reset; "
                                         f"for a 10 s run want {lo} to {hi} s")
