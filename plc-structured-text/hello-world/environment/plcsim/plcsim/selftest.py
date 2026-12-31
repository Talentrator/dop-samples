"""plcsim selftest: compile a small program, run it 1 s, and check the timing to the scan."""
from __future__ import annotations

import os
import tempfile

from . import build as B
from . import engine
from .iomap import IOMap

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "selftest")


def main() -> int:
    os.environ.setdefault("PLCSIM_CACHE", tempfile.mkdtemp(prefix="plcsim-selftest-"))
    b = B.build(os.path.join(HERE, "IO.st"), [os.path.join(HERE, "Main.st")])
    res = engine.run(b.exe, IOMap.load(os.path.join(HERE, "IO.st")), os.path.join(HERE, "cell.py"),
                     {"name": "selftest", "duration_s": 1.0})
    print(f"plcsim selftest: {'ok' if res['passed'] else 'FAILED'} (build {b.seconds:.1f} s, "
          f"{res['scans']} scans in {res["wall_seconds"]:.3f} s){'' if res['passed'] else ' ' + str(res['failures'])}")
    return 0 if res["passed"] else 1
