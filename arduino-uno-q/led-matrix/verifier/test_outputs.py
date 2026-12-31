"""Checks for the Arduino UNO Q HASHLIST scroller: the sketch the model handed in, built in this
box the way the model built it (unoq-build), flashed on the bench's real UNO Q, and its Monitor
console read from reset for the whole run, so the LED matrix can be watched while it goes.

The bench resets the board and returns what the sketch sent on its Monitor (through the board's
arduino-router to its USB serial port) once it has been quiet for a moment. The matrix
itself cannot be seen from here: what is checked is the frames the sketch says it showed, as
8 rows of 13 '#'/'.' characters each: that they are well formed, start and end blank, move one
column left at a time, spell HASHLIST in that order, and come 100 ms apart.
"""

import glob
import os
import re
import subprocess
import time
from dataclasses import dataclass

import pytest

# --- Settings: what changes from task to task -------------------------------
PROJECT = "/app/hashlist"
BUILD = "unoq-build"
EXT = ".hex"
SKETCH = os.path.join(PROJECT, "hashlist.ino")
ROWS, COLS = 8, 13
STEP_S = 0.1
# The session's end, less (frames - 1) steps: the bench's reset (two OpenOCD runs and two router
# calls over adb) and the sketch's start. Measured on the kit with the reference answer and with
# an ArduinoGraphics one: 1.33 to 1.38 s. Allow about +-0.65 s around it.
OVERHEAD = (0.7, 2.0)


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
    return console(start="BEGIN", settle=1.5, deadline=25)


@pytest.fixture(scope="session")
def frames(run):
    """The frames, in the order printed: each a list of ROWS strings of COLS '#'/'.'; or a failure
    saying what is wrong with the first one that is not."""
    lines = run.lines
    assert lines[:1] == ["BEGIN"], f"no line 'BEGIN' on the Monitor after reset; it sent {run.text[:300]!r}"
    got, i = [], 1
    while i < len(lines) and lines[i].startswith("FRAME"):
        want = f"FRAME {len(got)}"
        assert lines[i] == want, (f"want {want!r}" + (f" or END after FRAME {len(got) - 1}" if got else "")
                                  + f", got {lines[i]!r}")
        rows = lines[i + 1:i + 1 + ROWS]
        bad = [r for r in rows if not re.fullmatch(r"[#.]{%d}" % COLS, r)]
        assert len(rows) == ROWS and not bad, \
            f"{want} wants {ROWS} rows of {COLS} '#'/'.'; got {rows[:ROWS]}"
        got.append(rows)
        i += 1 + ROWS
    assert got, f"no 'FRAME 0' after BEGIN; it sent {lines[1:4]}"
    return {"frames": got, "after": lines[i:]}


def band(frames):
    """The picture that went past: frame 0's columns, then each later frame's new right-hand column."""
    cols = [[r[c] for r in frames[0]] for c in range(COLS)]
    for f in frames[1:]:
        cols.append([r[COLS - 1] for r in f])
    return cols


def glyphs(cols):
    """The letters in a band, split at blank columns: each a tuple of its columns."""
    out, cur = [], []
    for c in cols + [["."] * ROWS]:
        if "#" in c:
            cur.append("".join(c))
        elif cur:
            out.append(tuple(cur))
            cur = []
    return out


# --- The checks: one requirement of the prompt each -------------------------
def test_answer_file_exists():
    assert os.path.isfile(SKETCH), f"want the sketch at {SKETCH}"


def test_sketch_builds(built):
    assert built.ok, "unoq-build failed:\n" + built.log


def test_frames_start_and_end_blank(frames):
    f = frames["frames"]
    assert all(set(r) == {"."} for r in f[0]), f"FRAME 0 is not blank: {f[0]}"
    assert len(f) > 1 and all(set(r) == {"."} for r in f[-1]), f"the last frame is not blank: {f[-1]}"


def test_scrolls_left_one_column_a_frame(frames):
    f = frames["frames"]
    assert len(f) > COLS, f"only {len(f)} frames: too few to scroll the text across"
    for n in range(1, len(f)):
        moved = [r[1:] for r in f[n - 1]]
        now = [r[:-1] for r in f[n]]
        assert moved == now, (f"FRAME {n} is not FRAME {n - 1} moved one column left:\n"
                              + "\n".join(f"{a}   {b}" for a, b in zip(f[n - 1], f[n])))


def test_spells_hashlist(frames):
    g = glyphs(band(frames["frames"]))
    assert len(g) == 8, f"want the 8 letters of HASHLIST, apart by blank columns; saw {len(g)} shapes"
    short = [i for i, x in enumerate(g) if sum(1 for row in range(ROWS) if any(col[row] == "#" for col in x)) < 5]
    assert not short, f"letters {short} are under 5 rows tall"
    #        H  A  S  H  L  I  S  T: the two Hs alike, the two Ss alike, the six letters all different
    assert g[0] == g[3] and g[2] == g[6], "the 1st and 4th letters (H) or the 3rd and 7th (S) differ"
    distinct = {g[i] for i in (0, 1, 2, 4, 5, 7)}
    assert len(distinct) == 6, "H, A, S, L, I and T are not six different shapes"


def test_ends_with_end(frames):
    assert frames["after"] == ["END"], f"want a line 'END' after the last frame and nothing more; got {frames['after'][:5]}"


def test_frames_100ms_apart(run, frames):
    assert run.seconds is not None, "still printing 25 s after the reset"
    n = len(frames["frames"])
    overhead = run.seconds - STEP_S * (n - 1)
    lo, hi = OVERHEAD
    assert lo <= overhead <= hi, (f"{n} frames went past in {run.seconds:.2f} s from reset; at 100 ms a frame "
                                  f"that leaves {overhead:.2f} s for reset and start, want {lo} to {hi} s")
