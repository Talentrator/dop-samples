"""Checks for modem-at-commands: type AT commands into the real board and read the modem's own answers.

There is no network, but the modem still answers questions about itself and changes state: the grader
turns flight mode on and asks again. Leave commands that print an identity (AT+CGSN, the IMEI) out of
your tasks: the console output is kept with the run.
"""

import os

import pytest

import bench

PROJECT = "/app/modem"
TYPED = ["AT", "AT+CGMM", "AT+CFUN?", "AT+CFUN=4", "AT+CFUN?", "AT+NOSUCHTHING"]


@pytest.fixture(scope="session")
def built():
    return bench.build("ncs-build", PROJECT, ".hex")


@pytest.fixture(scope="session")
def run(built):
    if not built.ok:
        pytest.fail("nothing to flash: the project did not build")
    bench.flash(built.file)
    return bench.console(start="ready", send="".join(c + "\n" for c in TYPED).encode(), boot=4.0, settle=6.0)


@pytest.fixture(scope="session")
def answers(run):
    """The console's lines after "ready", cut after each final OK or ERROR."""
    out, now = [], []
    for line in run.lines[1:]:
        now.append(line)
        if line == "OK" or line.startswith(("ERROR", "+CME ERROR")):
            out.append(now)
            now = []
    return out + [["(nothing)"]] * (len(TYPED) - len(out))



def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built.ok, "the build failed:\n" + built.log


def test_says_ready(run):
    assert run.lines[:1] == ["ready"], f"want 'ready' first; the console sent {run.text[:200]!r}"


def test_answers_every_command(answers):
    assert len(answers) == len(TYPED) and ["(nothing)"] not in answers, f"sent {TYPED}, got {answers}"


def test_names_the_modem(answers):
    assert "nRF9151" in answers[1][0] and answers[1][-1] == "OK", f"AT+CGMM answered {answers[1]}"


def test_reports_the_mode_it_was_put_in(answers):
    assert answers[2][0] == "+CFUN: 0", f"AT+CFUN? before the change answered {answers[2]}, want +CFUN: 0"
    assert answers[4][0] == "+CFUN: 4", f"AT+CFUN? after AT+CFUN=4 answered {answers[4]}, want +CFUN: 4"


def test_ok_and_error(answers):
    assert answers[0] == ["OK"], f"AT answered {answers[0]}"
    assert answers[5][-1] != "OK", f"a command that does not exist answered {answers[5]}"
