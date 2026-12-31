"""plcsim: compile an IEC 61131-3 Structured Text program with STruC++ and run it, scan by scan, against a plant
model of the machine cell.

  plcsim io                                   the cell's I/O map (from IO.st)
  plcsim build                                compile only, and check the interface rules
  plcsim run --scenario S01.json              run one scenario; prints the verdict, writes a trace
  plcsim run --scenario S01.json --watch A,B  also print every change of signals A and B
  plcsim runall                               run every public scenario of the task

Defaults: IO.st and the plant model from /app/data/task (IO.st, sim/cell.py), the program from every .st file
in /app/plc, traces to /tmp/plcsim-traces.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

from . import build as B
from . import engine
from .iomap import IOMap

TASK = os.environ.get("PLCSIM_TASK", "/app/data/task")


def _args(argv):
    ap = argparse.ArgumentParser(prog="plcsim", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--io", default=os.path.join(TASK, "IO.st"), help="the cell's IO.st")
        p.add_argument("--cell", default=os.path.join(TASK, "sim", "cell.py"), help="the plant model")
        p.add_argument("--program-dir", default="/app/plc", help="folder with the program's .st files")
        p.add_argument("--program", action="append", default=[], help="a .st file (repeatable; overrides --program-dir)")

    common(sub.add_parser("io", help="print the I/O map"))
    common(sub.add_parser("build", help="compile and check the interface rules"))
    r = sub.add_parser("run", help="run one scenario")
    common(r)
    r.add_argument("--scenario", required=True)
    r.add_argument("--trace", default=None, help="trace file (JSON lines); default /tmp/plcsim-traces/<scenario>.jsonl")
    r.add_argument("--watch", default="", help="comma-separated signals to print as they change")
    r.add_argument("--json", action="store_true", help="print the verdict as JSON")
    a = sub.add_parser("runall", help="run every public scenario")
    common(a)
    a.add_argument("--scenarios", default=os.path.join(TASK, "scenarios"))
    sub.add_parser("selftest", help="check the toolchain")
    return ap.parse_args(argv)


def _files(a) -> list[str]:
    return list(a.program) if a.program else B.program_files(a.program_dir)


def _build(a):
    try:
        b = B.build(a.io, _files(a))
    except B.BuildError as e:
        print(str(e), file=sys.stderr)
        return None
    for w in b.warnings:
        print(w, file=sys.stderr)
    return b


def _report(res: dict) -> str:
    if not res.get("judged", True):
        why = {"finished": "the plant reports the run complete", "duration": "duration_s reached",
               "wall limit": "stopped: the program's scans were too slow"}.get(res["stop"], str(res["stop"]))
        lines = [f"scenario {res['scenario']}: ended at {res['sim_seconds']:.2f} s ({why}); {res['scans']} scans, "
                 f"{res['wall_seconds']:.1f} s wall. plcsim does not judge this task: check the trace against the rules."]
        if res["cpu_stop"]:
            lines.append(f"  CPU STOP at {res['cpu_stop']['t']:.2f} s: {res['cpu_stop']['reason']}")
        for p in res["interface"]:
            lines.append(f"  interface: {p}")
        for k, v in res.get("summary", {}).items():
            lines.append(f"  {k}: {v}")
        return "\n".join(lines)
    lines = [f"scenario {res['scenario']}: {'PASS' if res['passed'] else 'FAIL'}"
             f"  (task {'ok' if res['task_success'] else 'NOT met'}, safety {'ok' if res['safety_ok'] else 'VIOLATED'};"
             f" {res['scans']} scans, {res['sim_seconds']:.2f} s simulated, {res['wall_seconds']:.1f} s wall)"]
    if res["cpu_stop"]:
        lines.append(f"  CPU STOP at {res['cpu_stop']['t']:.2f} s: {res['cpu_stop']['reason']}")
    for p in res["interface"]:
        lines.append(f"  interface: {p}")
    for v in res["violations"]:
        lines.append(f"  SAFETY {v.get('rule', '')} at {v.get('t', 0):.2f} s: {v.get('text', '')}")
    for f in res["failures"]:
        lines.append(f"  task: {f}")
    for k, v in res["detail"].items():
        lines.append(f"  {k}: {v}")
    return "\n".join(lines)


def main(argv=None) -> int:
    a = _args(sys.argv[1:] if argv is None else argv)
    if a.cmd == "selftest":
        from . import selftest
        return selftest.main()
    if a.cmd == "io":
        print(IOMap.load(a.io).table())
        return 0
    b = _build(a)
    if b is None:
        return 1
    if a.cmd == "build":
        print(f"build ok ({'cached' if b.cached else f'{b.seconds:.1f} s'}): {b.exe}")
        return 0
    iomap = IOMap.load(a.io)
    if a.cmd == "run":
        sc = engine.load_scenario(a.scenario)
        trace = a.trace
        if trace is None:
            os.makedirs("/tmp/plcsim-traces", exist_ok=True)
            trace = f"/tmp/plcsim-traces/{sc['name']}.jsonl"
        watch = [w.strip() for w in a.watch.split(",") if w.strip()]
        res = engine.run(b.exe, iomap, a.cell, sc, trace, watch, echo=None if a.json else print)
        res["trace"] = trace
        print(json.dumps(res, indent=1) if a.json else _report(res) + f"\ntrace: {trace}")
        return 0 if res["passed"] in (True, None) else 2
    if a.cmd == "runall":
        paths = sorted(glob.glob(os.path.join(a.scenarios, "*.json")))
        n_pass = 0
        os.makedirs("/tmp/plcsim-traces", exist_ok=True)
        for p in paths:
            sc = engine.load_scenario(p)
            res = engine.run(b.exe, iomap, a.cell, sc, f"/tmp/plcsim-traces/{sc['name']}.jsonl")
            n_pass += bool(res["passed"])
            judged = res.get("judged", True)
            print(_report(res))
        if not paths:
            return 2
        if not judged:
            print(f"{len(paths)} scenarios run; traces in /tmp/plcsim-traces")
            return 0
        print(f"{n_pass} of {len(paths)} scenarios pass; traces in /tmp/plcsim-traces")
        return 0 if n_pass == len(paths) else 2
    return 1
