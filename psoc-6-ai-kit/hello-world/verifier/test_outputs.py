"""Checks for the CY8CKIT-062S2-AI blinky: the ModusToolbox-style application the model handed in,
built in this box the way the model built it (psoc6-build), flashed on the bench's real kit, and
its console (KitProg3 USB-UART, 115200 8N1) read from reset until it goes quiet.

The LEDs themselves cannot be seen from here: a person can watch them while the console is read.
What is checked is what the firmware says: "Hello World" first, then LED1/LED2 alternating, 20
lines in all (one every 500 ms for 10 s), then "Done", and nothing more; and that "Done" arrives
about 10 s after reset.
"""

import os
import subprocess
import time

import pytest

PROJECT = "/app/blinky"
BUILD = "/tmp/blinky-build"
SOCK = "/run/bench.sock"
SETTLE = 2.0                     # the console session ends once the board has been quiet this long
DEADLINE = 25                    # longest console session (a firmware that never stops runs to here)
# when the firmware's last line arrives, from the bench's reset: the reference ends at 10.1 s
DONE_AT = (8.5, 11.8)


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
    """The project built once for every check that needs it: psoc6-build's .hex, and its log."""
    r = subprocess.run(["psoc6-build", "-o", BUILD, PROJECT], capture_output=True, text=True, timeout=900)
    hexes = [os.path.join(BUILD, f) for f in os.listdir(BUILD) if f.endswith(".hex")] if os.path.isdir(BUILD) else []
    return {"ok": r.returncode == 0 and len(hexes) == 1, "hex": hexes[0] if hexes else None,
            "log": (r.stdout + r.stderr)[-3000:]}


@pytest.fixture(scope="session")
def run(built):
    """One run of the firmware from the bench's reset: the console's lines without non-printable
    characters (the reset can send a NUL), the raw text, and how long the session lasted."""
    if not built["ok"]:
        pytest.fail("nothing to flash: the project did not build")
    assert os.path.exists(SOCK), "no bench socket: this grader runs on the bench with the kit"
    with open(built["hex"], "rb") as f:
        bench("/flash?name=fw.hex", f.read())
    t0 = time.monotonic()
    out = bench(f"/console?expected=1&settle={SETTLE}&deadline={DEADLINE}&boot=0", timeout=DEADLINE + 60)
    took = time.monotonic() - t0
    text = out.decode(errors="replace")
    lines = ["".join(c for c in l if c.isprintable()).strip() for l in text.replace("\r", "\n").split("\n")]
    lines = [l for l in lines if l]
    # the boot right after flashing can print before the bench's own reset: keep the last start
    if "Hello World" in lines:
        lines = lines[len(lines) - 1 - lines[::-1].index("Hello World"):]
    return {"lines": lines, "text": text, "took": took}


def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the application in {PROJECT}/"
    srcs = [f for _, _, fs in os.walk(PROJECT) for f in fs if f.endswith((".c", ".cpp"))]
    assert srcs, f"want C or C++ sources in {PROJECT}/"


def test_project_builds(built):
    assert built["ok"], "psoc6-build failed:\n" + built["log"]


def test_prints_hello_world_first(run):
    assert run["lines"][:1] == ["Hello World"], \
        f"want 'Hello World' as the first line; the console sent {run['text'][-300:]!r}"


def test_led_lines_alternate(run):
    leds = [l for l in run["lines"] if l in ("LED1", "LED2")]
    want = ["LED1", "LED2"] * 10
    assert leds == want, f"want LED1, LED2, ... alternating, 20 lines; got {len(leds)}: {leds[:6]}...{leds[-3:]}"


def test_done_last_and_nothing_else(run):
    assert run["lines"] == ["Hello World"] + ["LED1", "LED2"] * 10 + ["Done"], \
        (f"want exactly Hello World, 20 LED lines, Done; got {len(run['lines'])} lines, "
         f"ending {run['lines'][-3:]}")


def test_stops_after_10_seconds(run):
    end = run["took"] - SETTLE
    lo, hi = DONE_AT
    assert lo <= end <= hi, (f"the firmware's output ended {end:.1f} s after reset "
                             f"(console session {run['took']:.1f} s); want 'Done' about 10 s in ({lo}-{hi} s)")
