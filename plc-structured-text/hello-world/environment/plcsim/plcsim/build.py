"""Compile a program: IO.st and the program's .st files through STruC++ to C++14, then g++ into a host executable.

Only the IEC 61131-3 libraries STruC++ ships are loaded (standard function blocks, standard functions and its
additional blocks: PID, RAMP, HYSTERESIS, INTEGRAL, DERIVATIVE, RTC); OSCAT and the PLCopen motion library are
not. Builds are cached by content under $PLCSIM_CACHE (default /tmp/plcsim-cache).
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import time
from dataclasses import dataclass, field

VERSION = "1.0.0"
HERE = os.path.dirname(os.path.abspath(__file__))
LIBS = ("iec-standard-fb.stlib", "iec-std-functions.stlib", "additional-function-blocks.stlib")
CXXFLAGS = ["-std=c++14", "-O1", "-fwrapv", "-ffp-contract=off", "-fno-fast-math", "-w",
            "-fsanitize=integer-divide-by-zero", "-fsanitize-trap=integer-divide-by-zero"]


class BuildError(RuntimeError):
    def __init__(self, stage: str, text: str):
        super().__init__(f"{stage} failed:\n{text}")
        self.stage = stage
        self.text = text


@dataclass
class Build:
    exe: str
    workdir: str
    cached: bool
    seconds: float
    warnings: list[str] = field(default_factory=list)


def strucpp_path() -> str:
    p = os.environ.get("PLCSIM_STRUCPP") or shutil.which("strucpp")
    if not p:
        raise BuildError("setup", "strucpp is not on PATH")
    return os.path.realpath(p)


def _cache_root() -> str:
    root = os.environ.get("PLCSIM_CACHE", "/tmp/plcsim-cache")
    os.makedirs(root, exist_ok=True)
    return root


def _libdir(sp: str) -> str:
    d = os.path.join(_cache_root(), "stlib")
    if not os.path.isdir(d):
        tmp = d + f".{os.getpid()}"
        os.makedirs(tmp, exist_ok=True)
        for lib in LIBS:
            src = os.path.join(os.path.dirname(sp), "libs", lib)
            if os.path.exists(src):
                os.symlink(src, os.path.join(tmp, lib))
        try:
            os.rename(tmp, d)
        except OSError:
            shutil.rmtree(tmp, ignore_errors=True)
    return d


def strip_comments(text: str) -> str:
    text = re.sub(r"\(\*.*?\*\)", " ", text, flags=re.S)
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    text = re.sub(r"'(?:[^'$]|\$.)*'", "''", text)
    return re.sub(r'"(?:[^"$]|\$.)*"', '""', text)


def interface_problems(files: list[str]) -> list[str]:
    """What a hand-in may not do: the I/O, the configuration and the task belong to IO.st."""
    problems = []
    has_main = False
    for path in files:
        code = strip_comments(open(path, encoding="utf-8", errors="replace").read())
        name = os.path.basename(path)
        if re.search(r"\bAT\s*%", code, re.I):
            problems.append(f"{name}: declares a located variable (AT %...); the I/O is declared in IO.st only")
        if re.search(r"\bCONFIGURATION\b|\bRESOURCE\b|\bEND_CONFIGURATION\b", code, re.I):
            problems.append(f"{name}: declares a CONFIGURATION or RESOURCE; IO.st holds the only one")
        if re.search(r"^\s*TASK\b", code, re.I | re.M):
            problems.append(f"{name}: declares a TASK; IO.st holds the only one")
        if re.search(r"\bPROGRAM\s+Main\b", code, re.I):
            has_main = True
    if not has_main:
        problems.append("no PROGRAM Main in the hand-in")
    return problems


def program_files(program_dir: str) -> list[str]:
    if not os.path.isdir(program_dir):
        return []
    return sorted(os.path.join(program_dir, f) for f in os.listdir(program_dir)
                  if f.lower().endswith(".st") and os.path.isfile(os.path.join(program_dir, f)))


def build(io_st: str, files: list[str], quiet: bool = True) -> Build:
    t0 = time.monotonic()
    if not files:
        raise BuildError("interface", "no .st files to compile")
    problems = interface_problems(files)
    if problems:
        raise BuildError("interface", "\n".join(problems))
    sp = strucpp_path()
    h = hashlib.sha256(VERSION.encode())
    for path in [io_st] + list(files):
        h.update(os.path.basename(path).encode() + b"\0")
        with open(path, "rb") as f:
            h.update(f.read() + b"\0")
    key = h.hexdigest()[:24]
    work = os.path.join(_cache_root(), key)
    exe = os.path.join(work, "plc")
    if os.path.isfile(exe):
        return Build(exe, work, True, time.monotonic() - t0)
    tmp = work + f".tmp{os.getpid()}"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    srcs = []
    for i, path in enumerate([io_st] + list(files)):
        dst = os.path.join(tmp, f"{i:02d}_{os.path.basename(path)}")
        shutil.copyfile(path, dst)
        srcs.append(dst)
    cmd = [sp, "--no-default-libs", "-L", _libdir(sp)] + srcs + ["-o", os.path.join(tmp, "prog.cpp")]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    text = (p.stdout + p.stderr).replace(tmp + "/", "")
    text = re.sub(r"\b\d\d_(\S+\.st)", r"\1", text)
    if p.returncode != 0 or not os.path.isfile(os.path.join(tmp, "prog.hpp")):
        shutil.rmtree(tmp, ignore_errors=True)
        raise BuildError("strucpp", text.strip())
    warnings = [ln.strip() for ln in text.splitlines() if "warning" in ln.lower()]
    hpp = open(os.path.join(tmp, "prog.hpp"), encoding="utf-8", errors="replace").read()
    m = re.search(r"class\s+Configuration_(\w+)\s*:\s*public\s+ConfigurationInstance", hpp)
    if not m:
        shutil.rmtree(tmp, ignore_errors=True)
        raise BuildError("strucpp", "no CONFIGURATION in the compiled output (IO.st must declare one)")
    host = open(os.path.join(HERE, "host.cpp.in"), encoding="utf-8").read().replace("@CONFIG@", m.group(1))
    with open(os.path.join(tmp, "host.cpp"), "w") as f:
        f.write(host)
    inc = os.path.join(os.path.dirname(sp), "runtime", "include")
    cxx = os.environ.get("PLCSIM_CXX", "g++")
    cmd = [cxx] + CXXFLAGS + ["-I", inc, "-I", tmp, os.path.join(tmp, "prog.cpp"), os.path.join(tmp, "host.cpp"),
                              "-o", os.path.join(tmp, "plc")]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        err = (p.stdout + p.stderr).replace(tmp + "/", "")
        shutil.rmtree(tmp, ignore_errors=True)
        raise BuildError("g++", err.strip()[-6000:])
    try:
        os.rename(tmp, work)
    except OSError:  # a parallel build of the same program won
        shutil.rmtree(tmp, ignore_errors=True)
    return Build(exe, work, False, time.monotonic() - t0, warnings)
