"""The scan loop: plant and PLC in lock-step, one PLC scan per plant step, on an integer scan count.

Each scan k (t = k * scan interval):
  1. the cell reports what its sensors show (cell.sense);
  2. the PLC copies those into its %I variables, runs one scan, and its %Q variables come back;
  3. the cell's actuators take those outputs (cell.actuate; all off while the power is off or the CPU is stopped);
  4. the plant moves on by one scan interval (cell.advance).

A plant model either judges the run (its class sets JUDGED = True, or it is a plant with its own monitors, as the
first tasks were) or it does not (JUDGED = False): then plcsim reports only how the run ended and writes the trace, and
checking the program against the task's rules is the engineer's job. A plant may also report its state each scan
(cell.state(): positions, which part is where); the trace records each change, under "st".

Power loss (scenario "power_loss": [{"at_s": .., "for_s": ..}]) stops the PLC process; when power returns a new one
starts, so the program cold-starts with every variable at its initial value, and TIME() counts from 0 again (the
real-time clock behind CURRENT_DT() runs on). A runtime fault (an array index out of
range, say) or a scan that does not finish within the watchdog stops the CPU for the rest of the scenario, with
every output off, as a real PLC goes to STOP.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import time

from .iomap import IOMap
from .plc import PLC, PLCError


def load_cell(path: str):
    spec = importlib.util.spec_from_file_location("plcsim_cell", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["plcsim_cell"] = mod
    spec.loader.exec_module(mod)
    return mod


class Trace:
    def __init__(self, path: str | None):
        self.f = open(path, "w") if path else None
        self.last_in: dict = {}
        self.last_out: dict = {}
        self.last_st: dict = {}

    def write(self, k: int, t_ms: int, ins: dict, outs: dict, events: list, state: dict | None = None) -> None:
        if not self.f:
            return
        din = {n: v for n, v in ins.items() if self.last_in.get(n) != v}
        dout = {n: v for n, v in outs.items() if self.last_out.get(n) != v}
        dst = {n: v for n, v in (state or {}).items() if self.last_st.get(n) != v}
        if din or dout or events or dst:
            rec = {"scan": k, "t": t_ms / 1000.0}
            if din:
                rec["in"] = din
            if dout:
                rec["out"] = dout
            if dst:
                rec["st"] = dst
            if events:
                rec["ev"] = events
            self.f.write(json.dumps(rec, separators=(",", ":")) + "\n")
        self.last_in = dict(ins)
        self.last_out = dict(outs)
        if state is not None:
            self.last_st = dict(state)

    def close(self) -> None:
        if self.f:
            self.f.close()


def run(exe: str, iomap: IOMap, cell_path: str, scenario: dict, trace_path: str | None = None,
        watch: list[str] | None = None, echo=None, watchdog_s: float = 10.0, wall_limit_s: float = 150.0) -> dict:
    """Run one scenario. A scan that takes longer than watchdog_s of wall time, or a scenario that takes longer than
    wall_limit_s, stops the CPU, as a real PLC's watchdog would. Both are wall-clock limits, set far above what any
    correct program needs (a scan here takes microseconds; a scenario a few seconds): a tighter scan limit (0.25 s)
    tripped on correct programs when the machine was busy, which is not a result."""
    mod = load_cell(cell_path)
    plc = PLC(exe, iomap, watchdog_s)
    located = plc.check_located()
    interval_ns = plc.interval_ns
    dt_ms = interval_ns // 1_000_000
    if dt_ms <= 0 or interval_ns % 1_000_000:
        plc.stop()
        raise RuntimeError(f"the task interval must be a whole number of ms, not {interval_ns} ns")
    cell = mod.Cell(scenario, dt_ms)
    names_in = [p.name for p in iomap.inputs]
    names_out = [p.name for p in iomap.outputs]
    off = {n: (False if iomap.by_name[n].type == "BOOL" else 0) for n in names_out}
    outages = sorted((round(o["at_s"] * 1000), round((o["at_s"] + o["for_s"]) * 1000))
                     for o in scenario.get("power_loss", []))
    duration_ms = round(scenario["duration_s"] * 1000)
    trace = Trace(trace_path)
    stop_reason = None
    cpu_stop = None
    powered = True
    boot_ms = 0
    k = 0
    wall0 = time.monotonic()
    watch = [w for w in (watch or []) if w in iomap.by_name]
    last_watch: dict = {}
    try:
        while k * dt_ms <= duration_ms:
            t_ms = k * dt_ms
            events = []
            want_power = not any(a <= t_ms < b for a, b in outages)
            if want_power != powered:
                powered = want_power
                events.append({"power": "on" if powered else "off"})
                if powered:
                    plc = PLC(exe, iomap, watchdog_s)
                    boot_ms = t_ms
                else:
                    plc.stop()
                cell.on_power(t_ms, powered)
            ins = cell.sense(t_ms)
            outs = off
            if powered and cpu_stop is None:
                try:
                    outs = iomap.unpack_outputs(plc.scan((t_ms - boot_ms) * 1_000_000, t_ms * 1_000_000,
                                                         iomap.pack_inputs(ins)))
                except PLCError as e:
                    cpu_stop = {"scan": k, "t": t_ms / 1000.0, "reason": f"runtime fault: {e}"}
                    events.append({"cpu_stop": cpu_stop["reason"]})
                    outs = off
                except TimeoutError:
                    cpu_stop = {"scan": k, "t": t_ms / 1000.0, "reason": "scan watchdog: the scan did not finish"}
                    events.append({"cpu_stop": cpu_stop["reason"]})
                    plc.stop()
                    outs = off
            cell.actuate(t_ms, outs, powered and cpu_stop is None)
            cell.advance(t_ms, dt_ms)
            events.extend(cell.take_events())
            trace.write(k, t_ms, {n: ins.get(n, 0) for n in names_in}, outs, events,
                        cell.state() if trace.f is not None and hasattr(cell, "state") else None)
            if echo and watch:
                cur = {n: (ins.get(n) if n in ins else outs.get(n)) for n in watch}
                ch = {n: v for n, v in cur.items() if last_watch.get(n) != v}
                if ch:
                    echo(f"{t_ms / 1000:9.3f}  " + "  ".join(f"{n}={_fmt(v)}" for n, v in ch.items()))
                last_watch = cur
            if echo and events:
                for e in events:
                    if "violation" in e or "cpu_stop" in e or "power" in e:
                        echo(f"{t_ms / 1000:9.3f}  ** {json.dumps(e)}")
            k += 1
            if cpu_stop is None and k % 1000 == 0 and time.monotonic() - wall0 > wall_limit_s:
                cpu_stop = {"scan": k, "t": t_ms / 1000.0, "reason": "scan watchdog: the program's scans are too slow"}
                plc.stop()
                stop_reason = "wall limit"
                break
            if cell.finished(t_ms):
                stop_reason = "finished"
                break
        else:
            stop_reason = "duration"
    finally:
        plc.stop()
        trace.close()
    judged = getattr(cell, "JUDGED", True)
    common = {"scenario": scenario.get("name", ""), "judged": judged, "cpu_stop": cpu_stop, "interface": located,
              "scans": k, "sim_seconds": k * dt_ms / 1000.0, "wall_seconds": round(time.monotonic() - wall0, 3),
              "stop": stop_reason}
    if not judged:
        return {**common, "passed": None, "summary": cell.summary() if hasattr(cell, "summary") else {}}
    verdict = cell.verdict()
    viol = verdict.get("violations", [])
    return {
        "scenario": scenario.get("name", ""),
        "judged": True,
        "passed": bool(verdict.get("task_success")) and not viol and cpu_stop is None and not located,
        "task_success": bool(verdict.get("task_success")) and cpu_stop is None and not located,
        "safety_ok": not viol,
        "violations": viol,
        "cpu_stop": cpu_stop,
        "interface": located,
        "detail": verdict.get("detail", {}),
        "failures": verdict.get("failures", []),
        "scans": k,
        "sim_seconds": k * dt_ms / 1000.0,
        "wall_seconds": round(time.monotonic() - wall0, 3),
        "stop": stop_reason,
    }


def _fmt(v):
    if isinstance(v, bool):
        return "1" if v else "0"
    return str(v)


def load_scenario(path: str) -> dict:
    with open(path) as f:
        sc = json.load(f)
    sc.setdefault("name", os.path.splitext(os.path.basename(path))[0])
    return sc
