"""Checks for flash-storage: reset the real board several times and see what it remembers.

Every bench.console() call resets the board first, so four calls are four starts. The flash is erased
before the firmware goes in, so nothing is left from another answer.
"""

import os

import pytest

import bench

PROJECT = "/app/memory"


@pytest.fixture(scope="session")
def built():
    return bench.build("ncs-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    def start(send=b""):
        r = bench.console(send=send, boot=1.0, settle=1.5)
        at = [i for i, l in enumerate(r.lines) if l.startswith("boots ")]
        return r.lines[at[-1]:] if at else r.lines
    return [start(), start(b"save heron42\n"), start(b"save Zebra\n"), start()]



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
