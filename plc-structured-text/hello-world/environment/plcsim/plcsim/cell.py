"""Base class and device models for plant models (a task's sim/cell.py).

Time is in integer milliseconds throughout. Positions are in mm. Every model is deterministic: no wall clock,
and any randomness comes from the scenario file.
"""
from __future__ import annotations


class CellBase:
    """A plant model. plcsim calls, every scan: sense(t) -> inputs; PLC scan; actuate(t, outputs, powered);
    advance(t, dt). It calls on_power(t, on) when the supply goes off or comes back."""

    def __init__(self, scenario: dict, dt_ms: int):
        self.sc = scenario
        self.dt = dt_ms
        self._events: list = []
        self.violations: list = []
        self.failures: list = []

    # -- what plcsim calls
    def sense(self, t: int) -> dict:
        raise NotImplementedError

    def actuate(self, t: int, out: dict, powered: bool) -> None:
        raise NotImplementedError

    def advance(self, t: int, dt: int) -> None:
        raise NotImplementedError

    def on_power(self, t: int, on: bool) -> None:
        pass

    def finished(self, t: int) -> bool:
        return False

    def verdict(self) -> dict:
        return {"task_success": not self.failures, "violations": self.violations, "failures": self.failures}

    # -- helpers
    def event(self, t: int, **kw) -> None:
        self._events.append({"t": t / 1000.0, **kw})

    def violate(self, t: int, rule: str, text: str) -> None:
        """Record a safety violation (each rule and text once)."""
        if any(v["rule"] == rule and v["text"] == text for v in self.violations):
            return
        v = {"t": t / 1000.0, "rule": rule, "text": text}
        self.violations.append(v)
        self._events.append({"violation": v})

    def take_events(self) -> list:
        ev, self._events = self._events, []
        return ev


class Cylinder:
    """A pneumatic cylinder with two end switches.

    valve "mono": 5/2 spring-return valve, one solenoid (extend). Coil off or air gone: the valve returns, and
        with air the rod retracts; with no air it stops where it is.
    valve "bi": 5/2 double-solenoid (detented) valve, extend and retract coils; it keeps the last position it was
        switched to while neither coil is on. Both coils on: the valve does not move.
    The rod moves at a constant rate: full stroke in extend_ms / retract_ms. `stuck` stops it moving.
    """

    def __init__(self, extend_ms: int, retract_ms: int, valve: str = "mono", pos: float = 0.0):
        self.extend_ms = extend_ms
        self.retract_ms = retract_ms
        self.valve = valve
        self.pos = pos            # 0 retracted .. 1 extended
        self.spool = "ret"        # valve spool: "ext" or "ret"
        self.stuck = False
        self.air = True

    def command(self, extend: bool, retract: bool = False) -> None:
        if self.valve == "mono":
            self.spool = "ext" if extend else "ret"
        else:
            if extend and not retract:
                self.spool = "ext"
            elif retract and not extend:
                self.spool = "ret"

    def step(self, dt: int) -> None:
        if not self.air or self.stuck:
            return
        if self.spool == "ext" and self.pos < 1.0:
            self.pos = min(1.0, self.pos + dt / self.extend_ms)
        elif self.spool == "ret" and self.pos > 0.0:
            self.pos = max(0.0, self.pos - dt / self.retract_ms)

    @property
    def at_home(self) -> bool:
        return self.pos <= 0.0

    @property
    def at_work(self) -> bool:
        return self.pos >= 1.0


class Button:
    """A momentary push button driven by the operator: press(t_on, t_off)."""

    def __init__(self):
        self.presses: list[tuple[int, int]] = []

    def press(self, t_on: int, hold_ms: int = 300) -> None:
        self.presses.append((t_on, t_on + hold_ms))

    def state(self, t: int) -> bool:
        return any(a <= t < b for a, b in self.presses)


class Ramp:
    """A drive's speed with a linear ramp: speed follows the setpoint at `ramp_ms` from 0 to full."""

    def __init__(self, full: float, ramp_ms: int):
        self.full = full
        self.ramp_ms = ramp_ms
        self.v = 0.0

    def step(self, run: bool, dt: int) -> float:
        """Advance the speed one step; return the distance moved (trapezoid)."""
        v0 = self.v
        target = self.full if run else 0.0
        dv = self.full * dt / self.ramp_ms if self.ramp_ms else self.full
        if self.v < target:
            self.v = min(target, self.v + dv)
        elif self.v > target:
            self.v = max(target, self.v - dv)
        return (v0 + self.v) / 2.0 * dt / 1000.0
