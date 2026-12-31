"""The I/O map: the located globals of the cell's IO.st, by name.

IO.st declares every input and output once, as a located global inside the CONFIGURATION:

    Conv_Run   AT %QX0.0 : BOOL;   (* conveyor drive run *)
    Enc_mm     AT %ID4   : DINT;   (* encoder position, mm *)

Inputs (%I) are written into the PLC before each scan, outputs (%Q) are read back after it. Byte order is
little-endian, as on both amd64 and arm64.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass

_LINE = re.compile(r"^\s*(\w+)\s+AT\s+%([IQM])([XBWDL])(\d+)(?:\.(\d+))?\s*:\s*(\w+)", re.I | re.M)
# type -> (struct code, byte size)
_TYPES = {
    "BOOL": ("?", 0), "BYTE": ("B", 1), "USINT": ("B", 1), "SINT": ("b", 1),
    "WORD": ("H", 2), "UINT": ("H", 2), "INT": ("h", 2),
    "DWORD": ("I", 4), "UDINT": ("I", 4), "DINT": ("i", 4), "REAL": ("f", 4),
    "LWORD": ("Q", 8), "ULINT": ("Q", 8), "LINT": ("q", 8), "LREAL": ("d", 8),
}
_SIZE = {"X": 0, "B": 1, "W": 2, "D": 4, "L": 8}


@dataclass(frozen=True)
class Point:
    name: str        # as written in IO.st
    area: str        # I, Q or M
    size: str        # X, B, W, D or L
    byte: int
    bit: int
    type: str        # BOOL, INT, DINT, ...

    @property
    def address(self) -> str:
        return f"%{self.area}{self.size}{self.byte}" + (f".{self.bit}" if self.size == "X" else "")


class IOMap:
    def __init__(self, text: str):
        body = re.sub(r"\(\*.*?\*\)", lambda m: " " * len(m.group(0)), text, flags=re.S)
        body = re.sub(r"//[^\n]*", "", body)
        self.points: list[Point] = []
        for m in _LINE.finditer(body):
            name, area, size, byte, bit, typ = m.groups()
            typ = typ.upper()
            if typ not in _TYPES:
                raise ValueError(f"IO.st: {name}: type {typ} is not supported by plcsim")
            if (size.upper() == "X") != (typ == "BOOL"):
                raise ValueError(f"IO.st: {name}: %{area}{size} does not fit type {typ}")
            if size.upper() != "X" and _SIZE[size.upper()] != _TYPES[typ][1]:
                raise ValueError(f"IO.st: {name}: %{area}{size} is not the size of {typ}")
            self.points.append(Point(name, area.upper(), size.upper(), int(byte), int(bit or 0), typ))
        if not self.points:
            raise ValueError("IO.st declares no located variables")
        bits: dict = {}
        for p in self.points:
            span = [(p.byte, p.bit)] if p.size == "X" else [(p.byte + i, b) for i in range(_SIZE[p.size]) for b in range(8)]
            for key in span:
                other = bits.setdefault((p.area,) + key, p.name)
                if other != p.name:
                    raise ValueError(f"IO.st: {p.name} at {p.address} overlaps {other}")
        self.by_name = {p.name: p for p in self.points}
        self.by_upper = {p.name.upper(): p for p in self.points}
        self.inputs = [p for p in self.points if p.area == "I"]
        self.outputs = [p for p in self.points if p.area == "Q"]
        self.n_in = self._extent(self.inputs)
        self.n_out = self._extent(self.outputs)

    @staticmethod
    def _extent(points) -> int:
        n = 0
        for p in points:
            n = max(n, p.byte + max(1, _SIZE[p.size]))
        return max(n, 1)

    @classmethod
    def load(cls, path: str) -> "IOMap":
        with open(path, encoding="utf-8", errors="replace") as f:
            return cls(f.read())

    def pack_inputs(self, values: dict) -> bytes:
        img = bytearray(self.n_in)
        for p in self.inputs:
            v = values.get(p.name, 0)
            if p.size == "X":
                if v:
                    img[p.byte] |= 1 << p.bit
            else:
                code = _TYPES[p.type][0]
                if code in "fd":
                    v = float(v)
                else:
                    v = int(v)
                    bits = 8 * _TYPES[p.type][1]
                    if code.isupper():
                        v &= (1 << bits) - 1
                    else:
                        v = ((v + (1 << (bits - 1))) % (1 << bits)) - (1 << (bits - 1))
                struct.pack_into("<" + code, img, p.byte, v)
        return bytes(img)

    def unpack_outputs(self, img: bytes) -> dict:
        out = {}
        for p in self.outputs:
            if p.size == "X":
                out[p.name] = bool((img[p.byte] >> p.bit) & 1)
            else:
                out[p.name] = struct.unpack_from("<" + _TYPES[p.type][0], img, p.byte)[0]
        return out

    def table(self) -> str:
        rows = [f"{'name':<22} {'dir':<6} {'address':<10} type"]
        for p in self.points:
            rows.append(f"{p.name:<22} {'input' if p.area == 'I' else 'output' if p.area == 'Q' else 'memory':<6} "
                        f"{p.address:<10} {p.type}")
        return "\n".join(rows)
