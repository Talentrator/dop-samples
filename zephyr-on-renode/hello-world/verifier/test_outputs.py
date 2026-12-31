"""Checks for hello-world on Renode: build the project, run it on the simulated board, watch the LED's pin.

A simulator shows what a bench can't: the LED itself. Its changes are timed in simulated time, which
does not depend on how fast this machine is, so the timing checks can be tight and never flake.
"""

import os
import re
import subprocess

import pytest

PROJECT = "/app/blinky"
BUILD = "/tmp/build"
RUN_S = 13
HOOK = r"""
def mc_watch_led(name, path):
    machine = monitor.Machine
    out = open(str(path), "w")
    def changed(led, on):
        out.write("%.3f %d\n" % (machine.ElapsedVirtualTime.TimeElapsed.TotalMilliseconds, on))
        out.flush()
    machine[str(name)].StateChanged += changed
"""


@pytest.fixture(scope="session")
def built():
    r = subprocess.run(["west", "build", "-p", "always", "-b", "nrf52840dk/nrf52840", "-d", BUILD, PROJECT],
                       capture_output=True, text=True, timeout=600, cwd=os.environ.get("ZEPHYR_BASE"))
    return r.returncode == 0, (r.stdout + r.stderr)[-3000:]


@pytest.fixture(scope="session")
def run(built):
    """The console's lines after the boot banner, and LED1's changes: (milliseconds since the start, on or off)."""
    if not built[0]:
        pytest.fail("nothing to run: the project did not build")
    with open("/tmp/hook.py", "w") as f:
        f.write(HOOK)
    with open("/tmp/run.resc", "w") as f:
        f.write("\n".join(["mach create", "machine LoadPlatformDescription @platforms/boards/nrf52840dk_nrf52840.repl",
                            f"sysbus LoadELF @{BUILD}/zephyr/zephyr.elf", "sysbus.uart0 CreateFileBackend @/tmp/uart.txt true",
                            "include @/tmp/hook.py", 'watch_led "sysbus.gpio0.led0" "/tmp/led.txt"',
                            f'emulation RunFor "{RUN_S}"', "quit"]) + "\n")
    r = subprocess.run(["renode", "--disable-gui", "--plain", "-P", "-1", "/tmp/run.resc"],
                       capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
    assert os.path.exists("/tmp/led.txt") and os.path.exists("/tmp/uart.txt"), f"the simulation broke: {r.stdout[-1500:]}"
    with open("/tmp/uart.txt", errors="replace") as f:
        lines = [l.strip() for l in f if l.strip() and not l.startswith("***")]
    with open("/tmp/led.txt") as f:
        changes = [(float(l.split()[0]), l.split()[1] == "1") for l in f]
    while changes and not changes[0][1]:        # setting the pin up can count as switching it off
        changes.pop(0)
    return lines, changes


def test_answer_file_exists():
    assert os.path.isdir(PROJECT), f"want the project folder {PROJECT}/"


def test_project_builds(built):
    assert built[0], "the build failed:\n" + built[1]


def test_console(run):
    assert run[0] == ["hello world", "done"], f"want hello world, then done; got {run[0]}"


def test_blinks_ten_times(run):
    n = sum(1 for _, on in run[1] if on)
    assert n == 10, f"LED1 went on {n} times in {RUN_S} s, want 10"


def test_half_a_second_each(run):
    at = [t for t, _ in run[1]]
    each = [round(b - a) for a, b in zip(at, at[1:])]
    assert each and all(495 <= ms <= 505 for ms in each), f"want 500 ms each, got {each[:6] or 'no blinking'}"


def test_ends_dark(run):
    assert run[1], "LED1 never went on"
    assert not run[1][-1][1], "LED1 is still on at the end"
