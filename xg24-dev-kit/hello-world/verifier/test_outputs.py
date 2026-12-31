"""Checks for the xG24 Dev Kit RGB colour cycle: the project the model handed in, built in
this box the way the model built it (sisdk-build), flashed on the bench's real kit, and its
virtual COM port read from reset for the whole run, so the LED can be watched while it goes.

The bench resets the kit and returns what it sent on VCOM (115200 8N1) once it has been
quiet for SETTLE seconds. The LED itself cannot be seen from here: what is checked is what
the firmware says it lit, in what order, and that Done comes after 10 s and is the end.
"""

import glob
import os
import subprocess
import time

import pytest

PROJECT = "/app/blinky"
BUILD = "/tmp/blinky-build"
SOCK = "/run/bench.sock"
SETTLE = 1.0
COLOURS = ["red", "green", "blue"]
STEPS = 20                      # 10 s at 500 ms a colour
# Done, in seconds after the console session starts (the reset): 10 s of colours plus
# the bench's reset and boot, measured at 10.8 s on the kit, with room either side
DONE_AT = (9.5, 12.5)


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
    """The project built once for every check that needs it: sisdk-build's output, and its log."""
    r = subprocess.run(["sisdk-build", "-o", BUILD, PROJECT], capture_output=True, text=True, timeout=600)
    hexes = glob.glob(os.path.join(BUILD, "*.hex"))
    return {"ok": r.returncode == 0 and len(hexes) == 1, "hex": hexes[0] if hexes else None,
            "log": (r.stdout + r.stderr)[-3000:]}


@pytest.fixture(scope="session")
def run(built):
    """One run of the firmware from reset: its console lines from the last Hello World on
    (what the boot after flashing printed before the reset is dropped), and when it went quiet."""
    if not built["ok"]:
        pytest.fail("nothing to flash: the project did not build")
    assert os.path.exists(SOCK), "no bench socket: this grader runs on the bench with the kit"
    with open(built["hex"], "rb") as f:
        bench("/flash?name=fw.hex", f.read())
    start = time.monotonic()
    out = bench(f"/console?expected=120&deadline=25&boot=0.2&settle={SETTLE}", timeout=60)
    quiet_at = time.monotonic() - start - SETTLE
    text = out.decode(errors="replace")
    # the kit's UART sends a stray NUL as it resets: not part of any line
    lines = ["".join(c for c in l if c.isprintable()).strip() for l in text.replace("\r", "\n").split("\n")]
    lines = [l for l in lines if l]
    if "Hello World" in lines:
        lines = lines[len(lines) - 1 - lines[::-1].index("Hello World"):]
    return {"lines": lines, "quiet_at": quiet_at, "text": text}


def test_answer_file_exists():
    slcps = glob.glob(os.path.join(PROJECT, "*.slcp"))
    assert len(slcps) == 1, f"want one .slcp in {PROJECT}, found {len(slcps)}"


def test_project_builds(built):
    assert built["ok"], "sisdk-build failed:\n" + built["log"]


def test_prints_hello_world(run):
    assert run["lines"][:1] == ["Hello World"], \
        f"no line 'Hello World' on VCOM after reset; it sent {run['text'][:300]!r}"


def test_colours_in_order(run):
    got = [l for l in run["lines"] if l in COLOURS]
    want = [COLOURS[i % 3] for i in range(STEPS)]
    assert got == want, f"want {STEPS} colours, red, green, blue round and round; got {len(got)}: {got[:30]}"


def test_done_after_ten_seconds(run):
    assert "Done" in run["lines"], f"no line 'Done'; it sent {run['lines'][-5:]}"
    lo, hi = DONE_AT
    assert lo <= run["quiet_at"] <= hi, \
        f"the run ended {run['quiet_at']:.1f} s after reset, want {lo} to {hi} s (10 s of colours)"


def test_stops_after_done(run):
    lines = run["lines"]
    assert "Done" in lines and lines.index("Done") == len(lines) - 1, \
        f"want nothing after the first Done; got {lines[lines.index('Done'):][:10] if 'Done' in lines else lines[-5:]}"
