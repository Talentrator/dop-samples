"""Checks for hardware-hash: type lines the model has not seen into the real board, and compare each
digest with Python's own. The right digest needs the peripheral set up correctly (byte order, padding).

What this can't tell is whether the peripheral or C code did the work, so one check reads the source.
"""

import glob
import hashlib
import os
import re

import pytest

import bench

PROJECT = "/app/digest"
SHORT = ["abc", "a", "Hashlist 2026", "    indented"]
LONG = ["x" * 55, "0123456789" * 6 + "abcd", "The quick brown fox jumps over the lazy dog, and then does it all over again for luck."]


@pytest.fixture(scope="session")
def built():
    return bench.build("stm32h5-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    typed = "".join(l + "\n" for l in SHORT + LONG).encode()
    return bench.console(start="ready", send=typed, boot=1.0, settle=2.0)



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
