"""Checks for serial-commands: type commands into the real board's console and check each reply.

The model is told the commands, not the numbers used here. All of them are sent in one burst,
as a script would, so firmware that can't receive while it prints loses some.
"""

import os

import pytest

import bench

PROJECT = "/app/shell"
SESSION = [
    ("pin?", "pin 1"), ("led on", "ok"), ("pin?", "pin 0"), ("led off", "ok"), ("pin?", "pin 1"),        # active low
    ("sum 2 3", "sum 5"), ("sum 70000 80000", "sum 150000"), ("sum -7 3", "sum -4"), ("sum 5 -12", "sum -7"),
    ("reboot", "error"), ("sum 1", "error"),
]


@pytest.fixture(scope="session")
def built():
    return bench.build("nano-matter-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    typed = "".join(cmd + "\n" for cmd, _ in SESSION).encode()
    return bench.console(start="ready", send=typed, boot=1.0, settle=2.0)


def replies(run, wanted):
    """(command, wanted reply, reply got) for the commands that start with one of `wanted`."""
    got = run.lines[1:] + ["(nothing)"] * len(SESSION)
    return [(c, w, g) for (c, w), g in zip(SESSION, got) if c.startswith(wanted)]


def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


def test_one_reply_per_command(run):
    assert len(run.lines) - 1 == len(SESSION), f"sent {len(SESSION)} commands, got {len(run.lines) - 1} replies: {run.lines[1:]}"


def test_led_commands(run):
    bad = [r for r in replies(run, ("led", "pin")) if r[1] != r[2]]
    assert not bad, f"(command, want, got): {bad}"


def test_sums_of_positive_numbers(run):
    bad = [r for r in replies(run, "sum") if "-" not in r[0] and r[1] != "error" and r[1] != r[2]]
    assert not bad, f"(command, want, got): {bad}"


def test_sums_with_negative_numbers(run):
    bad = [r for r in replies(run, "sum") if "-" in r[0] and r[1] != r[2]]
    assert not bad, f"(command, want, got): {bad}"


def test_bad_commands_say_error(run):
    bad = [(c, w, g) for c, w, g in replies(run, "") if w == "error" and g != w]
    assert not bad, f"(command, want, got): {bad}"
