"""The conveyor's rules, checked in every scan against what a correct program does."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("conveyor_cell", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cell.py"))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

LATE_MS = 50        # the prompt's 50 ms: an output may follow its cause by five scans


class Cell(_mod.Cell):
    JUDGED = True

    def __init__(self, scenario, dt_ms):
        super().__init__(scenario, dt_ms)
        self.should = {"Motor_Run": False, "Jam_Lamp": False}
        self.since = {"Motor_Run": -10_000, "Jam_Lamp": -10_000}
        self.held = True            # Start as it was in the last scan; at power-up it counts as held

    def _want(self, t, name, value):
        if self.should[name] != value:
            self.should[name] = value
            self.since[name] = t

    def actuate(self, t, out, powered):
        super().actuate(t, out, powered)
        if not powered:
            self.held = True        # a button held down while power returns is not a new press
            self._want(t, "Motor_Run", False)
            self._want(t, "Jam_Lamp", False)
            return
        s = self.seen
        pressed = s["Start_PB"] and not self.held
        self.held = s["Start_PB"]
        if s["Jam"]:
            self._want(t, "Jam_Lamp", True)
        elif pressed:
            self._want(t, "Jam_Lamp", False)
        if s["Jam"] or not s["Stop_OK"]:
            self._want(t, "Motor_Run", False)
        elif pressed:
            self._want(t, "Motor_Run", True)
        for name, rule in (("Motor_Run", "motor"), ("Jam_Lamp", "lamp")):
            if out[name] != self.should[name] and t - self.since[name] > LATE_MS:
                self.violate(t, rule, f"{name} is {int(out[name])} and has to be {int(self.should[name])}")

    def verdict(self):
        return {"task_success": True, "violations": self.violations, "failures": [], "detail": {"belt_mm": round(self.moved)}}
