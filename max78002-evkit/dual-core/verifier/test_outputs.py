"""Checks for dual-core: start a long count on the real board, then ping it while the count runs.

Which core did the work can't be seen from outside, but its effect can: "pong" has to come BEFORE the
count, although it was asked for after it.
"""

import os

import pytest

import bench

PROJECT = "/app/primes"
LIMIT, COUNT = 47123, 4861      # the primes up to 47123


@pytest.fixture(scope="session")
def built():
    return bench.build("max78002-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    return bench.console(start="ready", send=f"primes {LIMIT}\nping\n".encode(), boot=1.0, settle=11.0, deadline=40)



def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


def test_counts_the_primes(run):
    got = [l for l in run.lines if l.startswith("primes ")]
    assert got == [f"primes {COUNT}"], f"primes {LIMIT}: want ['primes {COUNT}'], got {got}"


def test_answers_ping(run):
    assert run.lines.count("pong") == 1, f"want one 'pong'; got {run.lines}"


def test_pong_comes_while_counting(run):
    assert "pong" in run.lines, "no 'pong'"
    assert run.lines[1:2] == ["pong"], f"'pong' came after the count: the console was blocked. Got {run.lines}"


def test_nothing_else(run):
    assert len(run.lines) == 3, f"want ready, pong and the count; got {run.lines}"
