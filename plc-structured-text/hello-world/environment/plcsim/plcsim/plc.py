"""The PLC as a child process: one host executable per power-up, so a restart is a true cold start."""
from __future__ import annotations

import os
import select
import struct
import subprocess

from .iomap import IOMap

AREA = {0: "I", 1: "Q", 2: "M"}
SIZE = {0: "X", 1: "B", 2: "W", 3: "D", 4: "L"}


class PLCError(RuntimeError):
    pass


class PLC:
    """Start with power on; `scan()` runs one scan; `stop()` is power off."""

    def __init__(self, exe: str, iomap: IOMap, watchdog_s: float = 5.0):
        self.iomap = iomap
        self.watchdog_s = watchdog_s
        self.proc = subprocess.Popen([exe, str(iomap.n_in), str(iomap.n_out)], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)
        self._in = self.proc.stdin.fileno()
        self._out = self.proc.stdout.fileno()
        if self._read(8, 30.0) != b"PLCSIM1\n":           # start-up: process launch, not a scan
            raise PLCError("the PLC host did not start")
        (n,) = struct.unpack("<I", self._read(4))
        self.located = []
        for _ in range(n):
            rec = self._read(8)
            self.located.append((AREA.get(rec[0], "?"), SIZE.get(rec[1], "?"), struct.unpack_from("<H", rec, 2)[0], rec[4]))
        (self.interval_ns,) = struct.unpack("<q", self._read(8))
        self.fault: str | None = None

    def _read(self, n: int, timeout: float | None = None) -> bytes:
        buf = b""
        while len(buf) < n:
            r, _, _ = select.select([self._out], [], [], timeout or self.watchdog_s)
            if not r:
                raise TimeoutError("scan watchdog")
            chunk = os.read(self._out, n - len(buf))
            if not chunk:
                raise PLCError(self._exit_reason())
            buf += chunk
        return buf

    def _exit_reason(self) -> str:
        try:
            rc = self.proc.wait(timeout=2)
        except Exception:
            rc = None
        if rc in (-4, -5):
            return "integer division by zero"
        if rc in (-11, -7):
            return "memory fault (segmentation fault)"
        return f"the PLC host exited (code {rc})"

    def check_located(self) -> list[str]:
        """The compiled program's located variables must be exactly IO.st's."""
        want = sorted((p.area, p.size, p.byte, p.bit if p.size == "X" else 0) for p in self.iomap.points)
        got = sorted((a, s, b, bit if s == "X" else 0) for a, s, b, bit in self.located)
        if want == got:
            return []
        extra = [g for g in got if g not in want]
        missing = [w for w in want if w not in got]
        return [f"located variables differ from IO.st: extra {extra}, missing {missing}"]

    def scan(self, t_ns: int, clock_ns: int, image: bytes) -> bytes:
        """One scan at t_ns since power-up (clock_ns on the real-time clock). Returns the output image.
        Raises PLCError on a runtime fault, TimeoutError on the watchdog."""
        try:
            os.write(self._in, struct.pack("<qq", t_ns, clock_ns) + image)
        except (BrokenPipeError, OSError):
            raise PLCError(self._exit_reason())
        reply = self._read(1 + self.iomap.n_out)
        if reply[0] != 0:
            msg = ""
            try:
                (ln,) = struct.unpack("<I", self._read(4))
                msg = self._read(ln).decode(errors="replace")
            except Exception:
                pass
            self.fault = msg or "runtime fault"
            self.stop()
            raise PLCError(self.fault)
        return reply[1:]

    def stop(self) -> None:
        if self.proc.poll() is None:
            self.proc.kill()
        try:
            self.proc.wait(timeout=5)
        except Exception:
            pass
        for f in (self.proc.stdin, self.proc.stdout):
            try:
                f.close()
            except Exception:
                pass
