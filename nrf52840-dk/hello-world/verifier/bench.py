"""Talk to the real board from a grader: build the answer, flash it, read (and type into) its console.

DOP gives the grader the board as a small HTTP service on the Unix socket /run/bench.sock:

  POST /flash?name=fw.hex     erases the chip and flashes the body
  POST /console?...           resets the board, waits `boot` s, sends the body to the firmware's
                              console input, and returns all it printed from the reset on, once it
                              has been quiet for `settle` s and has sent `expected` bytes, or at `deadline`
  POST /reset                 only resets the board

This file is the same in every sample. Copy it into your own verifier/ next to test_outputs.py.
"""

import glob
import os
import subprocess
import time
from dataclasses import dataclass

SOCK = "/run/bench.sock"


def _post(path: str, data: bytes = b"", timeout: float = 180) -> bytes:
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
    file: str      # the image to flash
    log: str       # the end of the build's output


def build(command: str, project: str, ext: str, out: str = "/tmp/build") -> Build:
    """Build the model's project with the box's own build command, the way the model built it."""
    r = subprocess.run([command, "-o", out, project], capture_output=True, text=True, timeout=900)
    name = os.path.join(out, os.path.basename(project.rstrip("/")) + ext)
    if not os.path.isfile(name):
        found = sorted(glob.glob(os.path.join(out, "**", "*" + ext), recursive=True))
        name = found[0] if len(found) == 1 else name
    return Build(r.returncode == 0 and os.path.isfile(name), name, (r.stdout + r.stderr)[-3000:])


def flash(path: str) -> None:
    assert os.path.exists(SOCK), "no bench socket: this grader runs on the bench with the board"
    with open(path, "rb") as f:
        _post("/flash?name=fw" + os.path.splitext(path)[1], f.read())


@dataclass
class Run:
    lines: list[str]        # printable, stripped, non-empty; from the last `start` line on
    text: str               # everything the board sent, as it came
    seconds: float | None   # from the request to the last byte; None if it was still printing at the deadline


def console(start: str | None = None, send: bytes = b"", settle: float = 1.5, deadline: float = 30,
            boot: float = 0.2) -> Run:
    """Reset the board and return one run of its console.

    `start` is the first line the firmware prints. The boot right after flashing can leave text in
    the buffer before the bench's own reset, so only what follows the LAST `start` line counts.
    `settle` must be longer than the longest pause between two lines. When you `send` something it also has
    to cover `boot` plus the time to the first reply, counted from the last line before that pause."""
    t = time.monotonic()
    out = _post(f"/console?expected=1&settle={settle}&deadline={deadline}&boot={boot}", send, deadline + 60)
    took = time.monotonic() - t
    text = out.decode(errors="replace")
    lines = ["".join(c for c in l if c.isprintable()).strip() for l in text.replace("\r", "\n").split("\n")]
    lines = [l for l in lines if l]
    starts = [i for i, l in enumerate(lines) if l == start]
    if starts:
        lines = lines[starts[-1]:]
    return Run(lines, text, took - settle if took < deadline else None)
